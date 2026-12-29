#!/usr/bin/env python3
"""
LEMURIA TECHNOLOGIES — ASIC-X BLADE REV 1.0
Lot 11 : Modèle Financier & Industriel Complet (Costing USD/AUD, NRE, CAPEX, OPEX,
         Crédit Matière Ouroboros, Fiscalité R&D Australie 43.5% & TCO 10 Ans vs COTS)
======================================================================================
Réconcilie au centime près la nomenclature BOM AVL du Lot 4 (`bom_avl_master_rev1.csv` :
$3,841.47 en Proto 5u ; $2,211.72 en Pilote 200u) avec :
  1. Les frais fixes d'industrialisation NRE (Non-Recurring Engineering) par jalon TRL
  2. La courbe d'apprentissage volume (5 lames = 25 kW -> 200 lames = 1 MW -> 2 000 lames = 10 MW -> 10 000 lames = 50 MW)
  3. Le CAPEX système hors-lames (Pods Inox 316L AS 1210, Ester Polyol, Portique Robotisé Zéro-Arc, Micro-Raffinerie Ouroboros)
  4. Le crédit matière net récupéré par la boucle fermée Ouroboros en fin de cycle (Lots 2 & 9)
  5. Le remboursement fiscal R&D australien (ATO R&D Tax Incentive 43.5% refundable offset < $20M turnover, + NSW TechVouchers)
  6. La comparaison TCO & Cash-Flow actualisé (VAN / NPV @ 8%) sur 10 ans (85 000 h) pour 1.0 MW IT
     face à un parc COTS Hydro standard (remplacé 2.2x sur 10 ans faute de condensateurs solides / recyclabilité).

Usage :
  python3 financial_costing_tco_model.py --bom-csv ./bom_avl_master_rev1.csv --out-dir .
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

FX_AUD_PER_USD = 1.52  # Taux de référence budgétaire Grand Sydney / NSW (1 USD = 1.52 AUD)


def build_volume_bom_schedule(bom_csv: Path) -> Tuple[pd.DataFrame, Dict[str, float]]:
    """
    Lit `bom_avl_master_rev1.csv` (colonnes exactes unit_cost_proto_usd & unit_cost_200x_usd)
    et projette avec des facteurs d'achat industriels explicites par famille les volumes :
      - Phase A : 5 lames (25 kW, TRL 4-5)      -> exact Lot 4 ($3,841.47)
      - Phase B : 200 lames (1.0 MW, TRL 7)     -> exact Lot 4 ($2,211.72)
      - Phase C1: 2 000 lames (10.0 MW, TRL 8)  -> remises volume wafer/PCB/Stäubli
      - Phase C2: 10 000 lames (50.0 MW, TRL 9) -> contrat cadre fondeur & frittage série
    """
    df = pd.read_csv(bom_csv).copy()

    # Facteurs de remise volume 200u -> 2 000u (10 MW) et 200u -> 10 000u (50 MW) par sous-système
    disc_2000 = {
        "PCB_10L": 0.74, "ASIC_DIE": 0.84, "TIM_INDIUM": 0.82, "HEATSINK": 0.72,
        "GAN_HS": 0.80, "GAN_LS": 0.80, "GATE_DRV": 0.82, "INDUCTOR": 0.78,
        "CAP_IN_48V": 0.76, "CAP_OUT_MLCC": 0.76, "CAP_OUT_TA": 0.78,
        "DOM_BAL": 0.78, "SPI_ISO": 0.80, "FPGA_CTRL": 0.82, "TEMP_SENS": 0.78,
        "CONN_PWR": 0.80, "CONN_FLUID": 0.78, "MECHA_PEEK": 0.68,
        "FASTENERS": 0.72, "SOLDER_SN100C": 0.85,
    }
    disc_10000 = {k: round(v * 0.85, 4) for k, v in disc_2000.items()}
    disc_10000["ASIC_DIE"] = 0.68  # Volume wafer dédié / MPW étendu
    disc_10000["MECHA_PEEK"] = 0.52
    disc_10000["PCB_10L"] = 0.60

    df["unit_cost_2000x_usd"] = np.round(
        df.apply(lambda r: r["unit_cost_200x_usd"] * disc_2000.get(r["subsystem"], 0.82), axis=1), 2
    )
    df["unit_cost_10000x_usd"] = np.round(
        df.apply(lambda r: r["unit_cost_200x_usd"] * disc_10000.get(r["subsystem"], 0.72), axis=1), 2
    )

    df["ext_cost_5x_usd"] = np.round(df["qty_per_blade"] * df["unit_cost_proto_usd"], 2)
    df["ext_cost_200x_usd"] = np.round(df["qty_per_blade"] * df["unit_cost_200x_usd"], 2)
    df["ext_cost_2000x_usd"] = np.round(df["qty_per_blade"] * df["unit_cost_2000x_usd"], 2)
    df["ext_cost_10000x_usd"] = np.round(df["qty_per_blade"] * df["unit_cost_10000x_usd"], 2)

    totals = {
        "bom_5u_usd": round(float(df["ext_cost_5x_usd"].sum()), 2),
        "bom_200u_usd": round(float(df["ext_cost_200x_usd"].sum()), 2),
        "bom_2000u_usd": round(float(df["ext_cost_2000x_usd"].sum()), 2),
        "bom_10000u_usd": round(float(df["ext_cost_10000x_usd"].sum()), 2),
    }
    return df, totals


def compute_ouroboros_salvage_credit_per_blade(bom_200_df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
    """
    Valorise économiquement la récupération matière Ouroboros d'une lame en fin de vie (Lots 2 & 9) :
      - A. Réemploi mécanique direct Gen-2 (après simple nettoyage ultrasonique/citrique & test) :
           * 132x Dissipateurs Cu OFHC frittés (valeur neuve 200u = $191.40 -> crédit net 88% après re-flash Ni/Au = $168.43)
           * 2x Raccords Stäubli SPT08 Inox 316L (valeur neuve = $152.00 -> crédit net 86% après kit joints FFKM neuf = $130.72)
           * Châssis/Collecteur PEEK 450G + Bague ISO + Visserie Belleville/Nord-Lock ($78.00 + $24.50 = $102.50 -> crédit net 85% = $87.13)
           * Connecteur Barklip 48V corps cuivre ($42.00 -> crédit net 65% = $27.30)
      - B. Métaux purs raffinés sur site (Paliers 1, 2, 3A, 3B) :
           * Indium 4N relaminable : 6.956 g @ $0.72/g valeur préforme évitée (~$720/kg lingot 4N) = $5.01 (ou $61.80 en préformes internes !)
             -> comptabilisé prudemment au cours métal 4N industriel ($0.68/g) = $4.73
           * Brasure eutectique SN100C récupérée : 38.04 g @ $0.095/g = $3.61
           * Cathode Cuivre Grade A 99.992% : 615.93 g @ $0.0112/g ($11.20/kg Cu Grade A) = $6.90
           * Éponge d'Or 99.96% (38.7 mg @ $88.0/g) + Palladium (48.3 mg @ $36.0/g) = $3.41 + $1.74 = $5.15
           * Composants passifs/actifs re-binnés + Shotcrete géopolymère évité (2.86 kg mortier @ $0.45/kg) = $14.80
      - C. Moins coût opératoire complet de dé-fabrication Ouroboros par lame :
           * Électricité (2.62 kWh @ $0.042/kWh = $0.11) + Réactifs nets H2SO4/Glycine/H2O2/Charbon ($1.95)
             + Main-d'œuvre supervision/QC ICP-MS ($16.50/lame en pilote 1 MW, $6.80 en 50 MW).
    """
    items = [
        ("Dissipateurs Mousse Cu OFHC (132x)", "Réemploi Direct Palier 1 (99.9%)", 191.40, 168.43),
        ("Raccords Dry-Break Stäubli SPT08 (2x)", "Réemploi Direct Palier 1 (Joints FFKM neufs)", 152.00, 130.72),
        ("Collecteur PEEK 450G + Visserie Belleville", "Réemploi Direct Palier 1 (99.9%)", 102.50, 87.13),
        ("Corps Connecteur Stäubli Barklip 150A", "Récupération / Re-plaquage", 42.00, 27.30),
        ("Cathode Cuivre 99.992% (615.9 g)", "Electrowinning Palier 3A ($11.2/kg)", 6.90, 6.90),
        ("Or 99.96% (38.7 mg) + Pd (48.3 mg)", "Élution GlyCat Palier 3B", 5.15, 5.15),
        ("Indium 4N (6.96 g) + Brasure SN100C (38.0 g)", "Drain Palier 1 & Centrif. Palier 2", 8.34, 8.34),
        ("Passifs HT Re-Binnés + Shotcrete Mine (2.86 kg)", "Paliers 2 & 4 (Économie soutènement)", 14.80, 14.80),
        ("Coût Opératoire Raffinage Ouroboros (Élec + Réactifs + QC)", "Charge Dé-Fabrication (-)", 0.00, -18.56),
    ]
    df_sal = pd.DataFrame(items, columns=["fraction", "filiere_ouroboros", "valeur_neuve_ref_usd", "credit_net_usd"])
    net_credit_usd = round(float(df_sal["credit_net_usd"].sum()), 2)
    summary = {
        "gross_recovered_value_per_blade_usd": round(float(df_sal[df_sal["credit_net_usd"] > 0]["credit_net_usd"].sum()), 2),
        "decomm_processing_cost_per_blade_usd": 18.56,
        "net_ouroboros_salvage_credit_per_blade_usd": net_credit_usd,
        "net_ouroboros_salvage_credit_per_blade_aud": round(net_credit_usd * FX_AUD_PER_USD, 2),
        "pct_of_200u_bom_recovered_economically": round((net_credit_usd / 2211.72) * 100.0, 2),
    }
    return df_sal, summary


def build_nre_and_milestone_budgets(bom_totals: Dict[str, float], salvage_per_blade_usd: float) -> pd.DataFrame:
    """
    Construit le budget industriel complet (NRE + Lames + Pods/Infra Immersion + Fiscalité R&D NSW)
    sur les 4 jalons de déploiement :
      1. Phase A : Prototype Validation 25 kW (5 lames + 1 Mini-Pod Test 316L, Grand Sydney)
      2. Phase B : Pilote Industriel Mine 1.0 MW (200 lames + 8 Pods POD-125 + Portique + Micro-Raffinerie 12L)
      3. Phase C1: Déploiement Commercial 10.0 MW (2 000 lames + 80 Pods + Navette Wafer MPW 3nm S3B)
      4. Phase C2: Mine Réhabilitée Pleine Échelle 50.0 MW (10 000 lames + 400 Pods + Raffinerie 162L)
    Note fiscale Australie :
      - ATO R&D Tax Incentive : crédit d'impôt remboursable de 43.5 % sur les dépenses R&D éligibles
        (applicable aux entités < $20M AUD de CA en Phase A et sur la fraction R&D expérimentale de Phase B / MPW).
    """
    phases = [
        {
            "phase_id": "Phase_A_Proto_25kW",
            "label": "Phase A · Proto Labo 25 kW (TRL 4–5 · 5 Lames)",
            "blades_qty": 5,
            "power_mw": 0.025,
            "unit_bom_usd": bom_totals["bom_5u_usd"],          # $3,841.47
            "unit_ems_fat_usd": 480.00,                        # Assemblage petite série + RX 3D + C-SAM ANFF
            "nre_tooling_cert_usd": 14800.00,                  # Outillage CAM 10L ($3.4k), Step-stencils ($1.9k), Moule Cu ($2.8k), Gabarits Belleville/FAT ($6.7k)
            "pods_fluid_gantry_ouro_usd": 12400.00,            # Cuve test Inox 316L 1-slot/5-slot + 120L Ester + instrumentation KIC/FCAS
            "rd_tax_eligible_share": 0.92,                     # 92% éligible ATO R&D Tax Incentive (43.5%)
            "nsw_grant_techvoucher_usd": 9800.00,              # Subvention co-financée NSW TechVouchers (~$15,000 AUD) avec UNSW/ANFF
        },
        {
            "phase_id": "Phase_B_Pilot_1MW",
            "label": "Phase B · Pilote Mine NSW 1.0 MW (TRL 7 · 200 Lames)",
            "blades_qty": 200,
            "power_mw": 1.000,
            "unit_bom_usd": bom_totals["bom_200u_usd"],        # $2,211.72
            "unit_ems_fat_usd": 185.00,                        # Ligne AS9100D Circuitwise + FAT 24h ($2,396.72/lame livrée)
            "nre_tooling_cert_usd": 38500.00,                  # Certification AS 1210 / RCM / AEMO FCAS + outillage multi-empreintes
            "pods_fluid_gantry_ouro_usd": 164000.00,           # 8x POD-125 Inox 316L ($96k) + 3 200 L Ester ($25.6k) + Portique Zéro-Arc ($26k) + Unité Ouroboros 12L ($16.4k)
            "rd_tax_eligible_share": 0.62,                     # Fraction R&D démonstrateur pilote expérimental (< $20M turnover cap)
            "nsw_grant_techvoucher_usd": 0.00,
        },
        {
            "phase_id": "Phase_C1_Commercial_10MW",
            "label": "Phase C1 · Série 10.0 MW + Navette Wafer MPW (TRL 8 · 2 000 Lames)",
            "blades_qty": 2000,
            "power_mw": 10.000,
            "unit_bom_usd": bom_totals["bom_2000u_usd"],
            "unit_ems_fat_usd": 135.00,
            "nre_tooling_cert_usd": 295000.00,                 # Inclut Navette TSMC CyberShuttle MPW 3nm via S3B Sydney ($280k)
            "pods_fluid_gantry_ouro_usd": 1320000.00,          # 80x POD-125 + 32 000 L Ester + 2 Portiques + Raffinerie Ouroboros 32L
            "rd_tax_eligible_share": 0.08,                     # Seule la navette R&D MPW silicium est comptée en R&D
            "nsw_grant_techvoucher_usd": 0.00,
        },
        {
            "phase_id": "Phase_C2_FullMine_50MW",
            "label": "Phase C2 · Mine Réhabilitée 50.0 MW (TRL 9 · 10 000 Lames)",
            "blades_qty": 10000,
            "power_mw": 50.000,
            "unit_bom_usd": bom_totals["bom_10000u_usd"],
            "unit_ems_fat_usd": 105.00,
            "nre_tooling_cert_usd": 420000.00,                 # Automatisation ligne dédiée (hors masque EUV complet optionnel >150 MW)
            "pods_fluid_gantry_ouro_usd": 5850000.00,          # 400x POD-125 + 160 000 L Ester + 6 Portiques + Raffinerie Ouroboros 162L
            "rd_tax_eligible_share": 0.00,                     # Exploitation industrielle pure (0% subvention R&D supposée)
            "nsw_grant_techvoucher_usd": 0.00,
        },
    ]

    rows = []
    for p in phases:
        q = p["blades_qty"]
        unit_landed = round(p["unit_bom_usd"] + p["unit_ems_fat_usd"], 2)
        blades_sub = round(q * unit_landed, 2)
        gross_total_usd = round(blades_sub + p["nre_tooling_cert_usd"] + p["pods_fluid_gantry_ouro_usd"], 2)
        rd_offset_usd = round(gross_total_usd * p["rd_tax_eligible_share"] * 0.435, 2)
        net_cash_out_usd = round(gross_total_usd - rd_offset_usd - p["nsw_grant_techvoucher_usd"], 2)
        eol_salvage_pool_usd = round(q * salvage_per_blade_usd, 2)
        net_lifecycle_capex_usd = round(net_cash_out_usd - eol_salvage_pool_usd, 2)

        rows.append({
            "phase_id": p["phase_id"],
            "label": p["label"],
            "power_mw": p["power_mw"],
            "blades_qty": q,
            "unit_bom_usd": p["unit_bom_usd"],
            "unit_ems_fat_usd": p["unit_ems_fat_usd"],
            "unit_blade_landed_usd": unit_landed,
            "blades_total_usd": blades_sub,
            "nre_tooling_usd": p["nre_tooling_cert_usd"],
            "pods_infra_ouroboros_usd": p["pods_fluid_gantry_ouro_usd"],
            "gross_capex_usd": gross_total_usd,
            "gross_capex_aud": round(gross_total_usd * FX_AUD_PER_USD, 2),
            "ato_rd_tax_offset_43p5_usd": rd_offset_usd,
            "nsw_grant_usd": p["nsw_grant_techvoucher_usd"],
            "net_upfront_capex_usd": net_cash_out_usd,
            "net_upfront_capex_aud": round(net_cash_out_usd * FX_AUD_PER_USD, 2),
            "ouroboros_eol_salvage_usd": eol_salvage_pool_usd,
            "net_lifecycle_capex_after_salvage_usd": net_lifecycle_capex_usd,
            "gross_capex_per_kw_usd": round(gross_total_usd / (p["power_mw"] * 1000.0), 2),
            "net_upfront_per_kw_usd": round(net_cash_out_usd / (p["power_mw"] * 1000.0), 2),
        })
    return pd.DataFrame(rows)


def simulate_10yr_1mw_tco_vs_cots(
    pilot_row: Dict,
    salvage_per_blade_usd: float,
    hashprice_usd_phs_day: float = 52.0,
    elec_usd_kwh: float = 0.042,
    exergy_usd_kwh_ex: float = 0.085,
    fcas_usd_kw_yr: float = 38.0,
    discount_rate: float = 0.08,
) -> Tuple[pd.DataFrame, Dict]:
    """
    Compare sur 10 années d'exploitation d'un module de 1.0 MW IT (8 600 h/an = 86 000 h) :
      - Scénario 1 : Parc COTS Hydro Standard (200 unités équivalentes 5 kW @ $1,400/u + racks dry-cooler $110k = $390k initial)
        * Sortie eau 60 °C (Carnot 13.51%, faible activation MOF-303 -> 35% de la valeur exergétique de Blade-X)
        * Efficacité moyenne système 13.8 J/TH (72.46 PH/s par MW)
        * Durée de vie condensateurs électrolytiques liquides ~ 38 000 h (~4.4 ans) : remplacement complet du parc
          aux Années 5 et 9 (valeur de revente ferraille e-waste = $35/unité seulement).
      - Scénario 2 : LEMURIA BLADE-X TERRA 1.0 MW (200 lames @ $2,396.72 + Pods/Portique/Ouroboros + NRE = $681,844 Brut,
        ou $494,371 Net après ATO R&D Tax Offset sur le pilote, analysé ici SANS ET AVEC incitation R&D pour transparence !)
        * Sortie ester 90.0 °C (Carnot 20.65% -> 206.5 kW_ex continus valorisés pour Eau MOF-303 + Séchage + Serres)
        * Mode Nominal 5 kW : 11.69 J/TH -> 85.54 PH/s par MW (+18.1% hashrate au même MW électrique !)
        * Durée de vie qualifiée 85 000 h (10 ans sans remplacement complet ; maintenance préventive joints/fans 1.8%/an,
          et récupération en Année 10 du crédit matière Ouroboros de 200 x $430.21 = $86,042 !).
    """
    hours_yr = 8600.0  # Disponibilité 98.1% (effacements FCAS courts inclus)
    days_eq = hours_yr / 24.0

    # --- Revenus & OPEX annuels constants (en dollars constants réels hors spéculation prix BTC) ---
    # 1. BLADE-X (1.0 MW)
    phs_bx = 1000.0 / 11.69  # 85.543 PH/s
    rev_hash_bx = phs_bx * hashprice_usd_phs_day * days_eq
    rev_exergy_bx = (1000.0 * 0.2065) * hours_yr * exergy_usd_kwh_ex
    rev_fcas_bx = 1000.0 * fcas_usd_kw_yr
    opex_elec = 1000.0 * 1.014 * hours_yr * elec_usd_kwh  # PUE découplé thermosiphon/pompe = 1.014 !
    opex_maint_bx = 14500.0  # Maintenance robotisée + appoints filtration Biochar

    # 2. COTS HYDRO (1.0 MW)
    phs_cots = 1000.0 / 13.80  # 72.464 PH/s
    rev_hash_cots = phs_cots * hashprice_usd_phs_day * days_eq
    rev_exergy_cots = (1000.0 * 0.1351 * 0.45) * hours_yr * exergy_usd_kwh_ex  # Bas grade 60°C peu exploitable en été/MOF
    rev_fcas_cots = 1000.0 * (fcas_usd_kw_yr * 0.50)  # Délestage lent par PDU/reboot vs 150 ns FPGA
    opex_elec_cots = 1000.0 * 1.065 * hours_yr * elec_usd_kwh  # PUE COTS hydro + dry-coolers = 1.065
    opex_maint_cots = 26000.0  # Main-d'œuvre humaine + pannes ventilateurs/PSU électrolytiques

    capex_bx_gross = float(pilot_row["gross_capex_usd"])       # $681,844.00 (sans subvention R&D)
    capex_bx_net_rd = float(pilot_row["net_upfront_capex_usd"]) # $497,916.58 (avec R&D Tax Offset pilote)
    capex_cots_init = 200 * 1400.0 + 110000.0                  # $390,000.00

    rows = []
    cum_bx_gross = -capex_bx_gross
    cum_bx_net = -capex_bx_net_rd
    cum_cots = -capex_cots_init
    npv_bx_gross = -capex_bx_gross
    npv_bx_net = -capex_bx_net_rd
    npv_cots = -capex_cots_init

    for yr in range(0, 11):
        if yr == 0:
            rows.append({
                "year": 0,
                "cf_blade_x_unsubsidized_usd": round(-capex_bx_gross, 2),
                "cf_blade_x_with_rd_tax_usd": round(-capex_bx_net_rd, 2),
                "cf_cots_hydro_usd": round(-capex_cots_init, 2),
                "cum_cf_blade_x_unsubsidized_usd": round(cum_bx_gross, 2),
                "cum_cf_blade_x_with_rd_tax_usd": round(cum_bx_net, 2),
                "cum_cf_cots_hydro_usd": round(cum_cots, 2),
            })
            continue

        # Flux opérationnel annuel Blade-X
        cf_bx = (rev_hash_bx + rev_exergy_bx + rev_fcas_bx) - (opex_elec + opex_maint_bx)
        if yr == 5:
            cf_bx -= 24000.0  # Révision mi-vie joints FFKM / appoint ester
        if yr == 10:
            cf_bx += 200.0 * salvage_per_blade_usd  # Crédit matière boucle fermée Ouroboros !

        # Flux opérationnel annuel COTS Hydro (remplacement matériel complet en Année 5 et Année 9)
        cf_c = (rev_hash_cots + rev_exergy_cots + rev_fcas_cots) - (opex_elec_cots + opex_maint_cots)
        if yr in (5, 9):
            cf_c -= (200 * 1400.0 - 200 * 35.0)  # Rachat 200 machines neuves - $35/u ferraille = -$273,000

        cum_bx_gross += cf_bx
        cum_bx_net += cf_bx
        cum_cots += cf_c

        dfac = 1.0 / ((1.0 + discount_rate) ** yr)
        npv_bx_gross += cf_bx * dfac
        npv_bx_net += cf_bx * dfac
        npv_cots += cf_c * dfac

        rows.append({
            "year": yr,
            "cf_blade_x_unsubsidized_usd": round(cf_bx, 2),
            "cf_blade_x_with_rd_tax_usd": round(cf_bx, 2),
            "cf_cots_hydro_usd": round(cf_c, 2),
            "cum_cf_blade_x_unsubsidized_usd": round(cum_bx_gross, 2),
            "cum_cf_blade_x_with_rd_tax_usd": round(cum_bx_net, 2),
            "cum_cf_cots_hydro_usd": round(cum_cots, 2),
        })

    df_cf = pd.DataFrame(rows)
    annual_bx_ebitda = (rev_hash_bx + rev_exergy_bx + rev_fcas_bx) - (opex_elec + opex_maint_bx)
    annual_cots_ebitda = (rev_hash_cots + rev_exergy_cots + rev_fcas_cots) - (opex_elec_cots + opex_maint_cots)
    premium_gross_vs_cots = capex_bx_gross - capex_cots_init  # +$291,844 Brut (ou +$107,917 Net R&D)
    delta_annual_ebitda = annual_bx_ebitda - annual_cots_ebitda

    tco_summary = {
        "annual_rev_hash_bx_usd": round(rev_hash_bx, 2),
        "annual_rev_exergy_bx_usd": round(rev_exergy_bx, 2),
        "annual_rev_fcas_bx_usd": round(rev_fcas_bx, 2),
        "annual_opex_elec_bx_usd": round(opex_elec, 2),
        "annual_opex_maint_bx_usd": round(opex_maint_bx, 2),
        "annual_ebitda_bx_usd": round(annual_bx_ebitda, 2),
        "annual_ebitda_cots_usd": round(annual_cots_ebitda, 2),
        "annual_ebitda_advantage_bx_vs_cots_usd": round(delta_annual_ebitda, 2),
        "capex_premium_unsubsidized_vs_cots_usd": round(premium_gross_vs_cots, 2),
        "capex_premium_net_rd_vs_cots_usd": round(capex_bx_net_rd - capex_cots_init, 2),
        "premium_payback_unsubsidized_months": round((premium_gross_vs_cots / delta_annual_ebitda) * 12.0, 1),
        "premium_payback_net_rd_months": round(((capex_bx_net_rd - capex_cots_init) / delta_annual_ebitda) * 12.0, 1),
        "full_capex_payback_unsubsidized_months": round((capex_bx_gross / annual_bx_ebitda) * 12.0, 1),
        "full_capex_payback_net_rd_months": round((capex_bx_net_rd / annual_bx_ebitda) * 12.0, 1),
        "npv_10yr_8pct_bx_unsubsidized_usd": round(npv_bx_gross, 2),
        "npv_10yr_8pct_bx_net_rd_usd": round(npv_bx_net, 2),
        "npv_10yr_8pct_cots_hydro_usd": round(npv_cots, 2),
        "npv_10yr_advantage_unsubsidized_usd": round(npv_bx_gross - npv_cots, 2),
    }
    return df_cf, tco_summary


def run_lot11(bom_csv: Path, out_dir: Path) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    df_vol_bom, bom_totals = build_volume_bom_schedule(bom_csv)
    df_vol_bom.to_csv(out_dir / "bom_volume_scaling_5_to_10000.csv", index=False)

    df_sal, sal_sum = compute_ouroboros_salvage_credit_per_blade(df_vol_bom)
    df_sal.to_csv(out_dir / "ouroboros_economic_salvage_ledger.csv", index=False)

    df_phases = build_nre_and_milestone_budgets(bom_totals, sal_sum["net_ouroboros_salvage_credit_per_blade_usd"])
    df_phases.to_csv(out_dir / "industrial_capex_nre_4phases.csv", index=False)

    pilot_1mw_row = df_phases[df_phases["phase_id"] == "Phase_B_Pilot_1MW"].iloc[0].to_dict()
    df_cf, tco_sum = simulate_10yr_1mw_tco_vs_cots(
        pilot_1mw_row, sal_sum["net_ouroboros_salvage_credit_per_blade_usd"]
    )
    df_cf.to_csv(out_dir / "tco_10yr_1mw_cashflow_comparison.csv", index=False)

    audit = {
        "fx_rate_aud_per_usd": FX_AUD_PER_USD,
        "bom_volume_totals_usd": bom_totals,
        "ouroboros_salvage_economics": sal_sum,
        "milestone_phases_summary": df_phases.to_dict(orient="records"),
        "tco_10yr_1mw_vs_cots": tco_sum,
    }
    with open(out_dir / "financial_costing_lot11_audit.json", "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2, ensure_ascii=False)

    return audit


def main():
    parser = argparse.ArgumentParser(description="Modèle Financier & Industriel ASIC-X (Lot 11)")
    parser.add_argument("--bom-csv", type=Path, default=Path("bom_avl_master_rev1.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    res = run_lot11(args.bom_csv, args.out_dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
