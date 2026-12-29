#!/usr/bin/env python3
"""
LEMURIA TECHNOLOGIES — ASIC-X BLADE REV 1.0
Lot 2 : Simulateur Cinétique, Métallurgique & Chimique "Design-for-Bioleaching" (DfB)
======================================================================================
Modélisation quantitative des 4 paliers séquentiels de dé-fabrication Ouroboros pour
une lame LEMURIA BLADE-X TERRA (220 x 480 x 2.40 mm, 10 couches Isola P95, 132 dies) :

  - Palier 0 (80 °C)  : Égouttage gravitaire + rinçage solvant fermé de l'ester polyol (3.8 cSt)
  - Palier 1 (165 °C) : Refusion capillaire sous N2 des 132 feuilles TIM d'Indium pur 99.99 %
                        (Tf = 156.6 °C) + dépose mécanique intacte des dissipateurs Cu OFHC poreux
  - Palier 2 (235 °C) : Dépopulement centrifuge de l'eutectique sans plomb ni argent SN100C
                        (Sn-0.7Cu-0.05Ni+Ge, Tf = 227.0 °C) -> récupération intacte des 132 dies
                        nus 3 nm, des 32 FETs GaN EPC2053, du FPGA et des condensateurs X8R/Ta
  - Palier 3A (65 °C) : Biolixiviation acide thermophile (Sulfolobus metallicus, pH 1.7, Fe3+/Fe2+)
                        du cuivre PCB 10 couches broyé (< 800 µm) avec modèle d'inhibition
                        halogénée (Haldane/exponentiel sur [Br-]/[Cl-]) et loi de cœur rétrécissant
                        (Shrinking-Core / Monod-Arrhenius, Ea = 54.5 kJ/mol)
  - Palier 3B (55 °C) : Lixiviation alcaline douce sans cyanure (procédé GlyCat : Glycine 0.5 M +
                        H2O2 / O2 dissous, pH 10.5, catalysée par traces Cu2+) de la finition
                        ENEPIG (Or immersion + Palladium chimique)
  - Palier 4 (25 °C)  : Valorisation minérale de la fraction non-métallique (fibre E-glass +
                        résine P95 sans halogène lavée) en béton projeté géopolymère (Shotcrete)

Usage :
  python3 ouroboros_kinetics_sim.py --out-dir .
"""

from __future__ import annotations
import argparse
import json
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# =============================================================================
# 1. INVENTAIRE MASSIQUE EXACT D'UNE LAME LEMURIA BLADE-X REV 1.0 (EN GRAMMES)
# =============================================================================

@dataclass(frozen=True)
class BladeMassInventory:
    # Dimensions géométriques PCB : 220 mm x 480 mm = 1056 cm2 (surface nette hors découpes ~ 1018 cm2)
    pcb_area_cm2: float = 1018.0
    num_dies: int = 132
    die_area_cm2: float = 0.64          # 8.0 mm x 8.0 mm bare-die 3nm SHA-256
    indium_thickness_cm: float = 0.010  # 100 µm preform (rho_In = 7.31 g/cm3)

    # Masses calculées à partir des densités physiques réelles :
    # - Cuivre PCB 10 couches : épaisseur cumulée Cu = 910 µm (2x2oz + 2x2oz + 2x1oz + 4x4oz)
    #   Facteur de remplissage cuivre moyen pondéré (plans massifs 84%, signaux 38%) = 0.745
    #   M_cu_pcb = 1018 cm2 * 0.091 cm * 0.745 * 8.96 g/cm3 = 618.4 g
    cu_pcb_traces_planes_g: float = 618.4

    # - Dissipateurs amovibles en mousse de cuivre OFHC fritté (132 sites + collecteur) :
    #   Démontés mécaniquement au Palier 1 (réemployables sans refonte ni lixiviation !)
    cu_ofhc_porous_heatsinks_g: float = 1140.0

    # - Stratifié diélectrique Isola P95 (épaisseur résine + verre E-glass ~ 1490 µm, rho ~ 1.92 g/cm3)
    #   M_laminate = 1018 * 0.149 * 1.92 = 291.2 g (dont ~62% fibre E-glass SiO2/Al2O3 = 180.5 g, résine = 110.7 g)
    e_glass_silica_fiber_g: float = 180.5
    p95_halogen_free_resin_g: float = 110.7

    # - Feuilles TIM d'Indium pur 99.99 % (132 preforms de 8.5 x 8.5 mm x 100 µm) :
    #   V_In = 132 * 0.7225 cm2 * 0.010 cm = 0.9537 cm3 -> M_In = 0.9537 * 7.31 = 6.97 g
    indium_tim_9999_g: float = 6.97

    # - Brasure eutectique sans plomb ni argent SN100C (Sn-0.7Cu-0.05Ni+Ge, Tf = 227 °C) :
    sn100c_solder_g: float = 38.50

    # - Finition ENEPIG (IPC-4556) sur surfaces exposées (~340 cm2 recto/verso pads BGA + puissance) :
    #   Ni-P (5.0 µm, rho=8.1) = 1.38 g | Pd (0.12 µm, rho=12.02) = 0.049 g | Au (0.06 µm, rho=19.32) = 0.039 g
    nickel_enepig_g: float = 1.380
    palladium_enepig_g: float = 0.049
    gold_enepig_g: float = 0.039

    # - Composants actifs & passifs récupérés au Palier 2 (235 °C centrifuge) :
    silicon_3nm_dies_g: float = 15.80       # 132 bare dies (775 µm wafer aminci à 550 µm)
    gan_fets_fpga_ic_g: float = 14.20       # 32x EPC2053 WLCSP + CertusPro-NX + shunts domaines
    x8r_tantalum_caps_inductors_g: float = 162.0  # Passifs haute température 150 °C
    peek_316l_hardware_g: float = 410.0     # Glissières PEEK, visserie A4 freinée, SPT08, œillet ISO

    # - Film résiduel d'ester polyol avant Palier 0 (après 90 s d'égouttage à 90 °C, 3.8 cSt) :
    residual_polyol_ester_film_g: float = 14.50


# =============================================================================
# 2. MODÈLES CINÉTIQUES DES PALIERS THERMIQUES & HYDROMÉTALLURGIQUES
# =============================================================================

def simulate_stage1_indium_drain(temps_c: np.ndarray, dwell_min: float = 12.0) -> pd.DataFrame:
    """
    Palier 1 : Fusion et drainage capillaire assisté sous N2 (< 30 ppm O2) + vapeur d'acide
    formique trace (HCOOH) à T > Tf_Indium (156.6 °C), bien en dessous de Tf_SN100C (227.0 °C).
    """
    t_f_in = 156.6
    t_f_sn = 227.0
    rows = []
    for t_c in temps_c:
        if t_c < t_f_in:
            in_yield = 0.0
            sn_cross_contam = 0.0
        else:
            # Viscosité de l'indium liquide chute au-dessus de 156.6 °C (~1.75 mPa.s @ 165 °C)
            superheat = t_c - t_f_in
            k_drain = 0.42 * (1.0 - math.exp(-superheat / 3.2))
            in_yield = min(99.85, 99.85 * (1.0 - math.exp(-k_drain * dwell_min)))
            # Contamination croisée par ramollissement/dissolution précoce Sn si T approche 215-227 °C
            sn_cross_contam = 100.0 / (1.0 + math.exp(-(t_c - 221.0) / 2.2))
        rows.append({
            "temp_c": round(float(t_c), 1),
            "indium_recovery_pct": round(in_yield, 2),
            "sn100c_premature_melt_pct": round(sn_cross_contam, 3),
            "net_purity_in_pct": round(max(0.0, 99.99 - 0.35 * sn_cross_contam), 3) if in_yield > 0 else 0.0,
        })
    return pd.DataFrame(rows)


def simulate_stage3a_sulfolobus_bioleaching(
    hours: np.ndarray,
    temp_c: float,
    bromine_ppm: float,
    silver_ppm_in_solder: float = 0.0,
    particle_d80_um: float = 650.0,
) -> np.ndarray:
    """
    Palier 3A : Cinétique de biolixiviation du cuivre PCB par l'archée thermoacidophile
    Sulfolobus metallicus (optimum 65-68 °C, pH 1.7, régénération Fe2+ -> Fe3+).
    Combine :
      1. Loi d'Arrhenius avec dénaturation enzymatique thermique au-delà de 73 °C (Ratkowsky/CTMI)
      2. Inhibition non-compétitive par les bromures/halogénures relargués (K_i_Br ~ 850 ppm)
         et par les ions Ag+ (si SAC305 à 3.0 % Ag était utilisé au lieu de SN100C à 0 % Ag !)
      3. Modèle à cœur rétrécissant contrôlé par réaction/diffusion (1 - (1 - X)^(1/3) = k_eff * t)
    """
    r_gas = 8.314
    ea = 54500.0  # J/mol (régénération biologique Fe3+ + oxydation Cu0 -> Cu2+)
    t_k = temp_c + 273.15
    t_ref_k = 303.15  # 30.0 °C (référence mésophile A. ferrooxidans)

    # Accélération d'Arrhenius par rapport à 30 °C
    arrhenius = math.exp((ea / r_gas) * (1.0 / t_ref_k - 1.0 / t_k))

    # Fenêtre biologique de viabilité cellulaire Sulfolobus (chute brutale au-dessus de 72 °C)
    if temp_c <= 68.0:
        thermal_viability = 1.0
    elif temp_c >= 78.0:
        thermal_viability = 0.02
    else:
        thermal_viability = math.exp(-0.38 * ((temp_c - 68.0) ** 1.8))

    # Inhibition toxique par le Brome/Chlore lixiviable (FR-4 TBBPA vs Isola P95)
    # Note : les 310 ppm de trace liée dans Isola P95 ont une fraction extractible < 15 ppm
    extractable_br = max(0.0, (bromine_ppm - 350.0) * 0.12)
    f_inhib_halogen = 1.0 / (1.0 + (extractable_br / 95.0) ** 1.35)

    # Inhibition bactéricide par l'Argent Ag+ (justification clé de SN100C 0% Ag vs SAC305 3% Ag !)
    f_inhib_ag = 1.0 / (1.0 + (silver_ppm_in_solder / 120.0) ** 1.5)

    # Effet granulométrique (surface spécifique inversement proportionnelle à D80)
    f_size = 650.0 / max(150.0, particle_d80_um)

    # Constante cinétique effective (calibrée sur ~59.8% à 30°C en 48h et ~99.6% à 65°C en 48h)
    k_base_30c = 0.0054  # h^-1 en équivalent shrinking-core
    k_eff = k_base_30c * arrhenius * thermal_viability * f_inhib_halogen * f_inhib_ag * f_size

    # Solution Shrinking-Core : 1 - (1 - X)^(1/3) = k_eff * t  =>  X(t) = 1 - max(0, 1 - k_eff * t)^3
    # Plafonnée à 99.65 % (cuivre résiduel encapsulé sub-micronique)
    x_cu = np.array([
        min(0.9965, 1.0 - (max(0.0, 1.0 - k_eff * float(h)) ** 3))
        for h in hours
    ])
    return np.round(x_cu * 100.0, 3)


def simulate_stage3b_glycat_precious(hours: np.ndarray, temp_c: float = 55.0, ph: float = 10.5) -> Dict[str, np.ndarray]:
    """
    Palier 3B : Lixiviation alcaline sélective à la glycine (NH2CH2COOH 0.5 M + 1% H2O2, pH 10.5)
    sur le résidu lavé post-biolixiviation (Au + Pd exposés de la finition ENEPIG).
    4 Au + 8 NH2CH2COO- + O2 + 2 H2O -> 4 [Au(NH2CH2COO)2]- + 4 OH-
    """
    t_factor = math.exp((38000.0 / 8.314) * (1.0 / 298.15 - 1.0 / (temp_c + 273.15)))
    ph_opt = math.exp(-0.45 * ((ph - 10.5) ** 2))
    k_au = 0.088 * t_factor * ph_opt  # h^-1 (couche Au ultra-fine 0.06 µm dissoute en < 18-24 h)
    k_pd = 0.064 * t_factor * ph_opt  # h^-1 (couche Pd 0.12 µm)

    au_pct = np.round(np.minimum(99.2, (1.0 - np.exp(-k_au * hours)) * 100.0), 2)
    pd_pct = np.round(np.minimum(98.6, (1.0 - np.exp(-k_pd * hours)) * 100.0), 2)
    return {"au_recovery_pct": au_pct, "pd_recovery_pct": pd_pct}


# =============================================================================
# 3. BILAN MASSIQUE ET ÉNERGÉTIQUE COMPLET EN BOUCLE FERMÉE (PAR LAME)
# =============================================================================

def compute_blade_closed_loop_ledger(inv: BladeMassInventory = BladeMassInventory()) -> Tuple[pd.DataFrame, Dict]:
    """Calcule la comptabilité matière au centigramme près à travers les 4 paliers Ouroboros."""
    items = [
        ("Ester Polyol (Film résiduel)", "Palier 0 : Égouttage 80°C + Filtration Biochar", inv.residual_polyol_ester_film_g, 0.992, "Réinjecté cuve POD-125"),
        ("Cuivre OFHC Poreux (132 Dissipateurs)", "Palier 1 : Dépose mécanique à 165°C", inv.cu_ofhc_porous_heatsinks_g, 0.999, "Réemploi direct Gen-2 après décapage citrique"),
        ("Indium Pur 99.99% (132 TIM 100µm)", "Palier 1 : Refusion capillaire N2 165°C", inv.indium_tim_9999_g, 0.998, "Relaminé en feuilles TIM 100µm"),
        ("Glissières PEEK + Inox 316L/A4 + SPT08", "Palier 1 : Démontage mécanique sans colle", inv.peek_316l_hardware_g, 0.999, "Réemploi direct châssis Blade-X"),
        ("Brasure Eutectique SN100C (0% Pb, 0% Ag)", "Palier 2 : Tambour centrifuge N2 235°C", inv.sn100c_solder_g, 0.988, "Refondue en pâte SMT Type 4"),
        ("132x Bare-Die Silicium 3nm SHA-256", "Palier 2 : Tri optique post-centrifugation", inv.silicon_3nm_dies_g, 0.995, "Re-binning secondaire ou raffinage Si"),
        ("Puces GaN EPC2053 + FPGA + Régulateurs", "Palier 2 : Dépopulement intact 235°C", inv.gan_fets_fpga_ic_g, 0.985, "Test & réemploi secondaire / filière métaux"),
        ("Condensateurs X8R / Tantale 150°C", "Palier 2 : Dépopulement intact 235°C", inv.x8r_tantalum_caps_inductors_g, 0.990, "Récupération Ta / BaTiO3 / Cu"),
        ("Cuivre PCB 10 Couches (4x 4oz + 6L)", "Palier 3A : Biolixiviation Sulfolobus 65°C (48h)", inv.cu_pcb_traces_planes_g, 0.996, "Électrodéposition cathode Cu 99.99%"),
        ("Nickel Chimique ENEPIG (Ni-P)", "Palier 3A : Co-lixiviation acide + précipitation", inv.nickel_enepig_g, 0.975, "Sulfate de nickel industriel"),
        ("Or Immersion ENEPIG (Au)", "Palier 3B : Lixiviation alcaline GlyCat 55°C (24h)", inv.gold_enepig_g, 0.992, "Adsorption charbon actif -> Or 99.95%"),
        ("Palladium Chimique ENEPIG (Pd)", "Palier 3B : Lixiviation alcaline GlyCat 55°C (24h)", inv.palladium_enepig_g, 0.986, "Précipitation sélective Pd"),
        ("Fibre de Verre E-Glass (Silice/Alumine)", "Palier 4 : Broyat lavé -> Béton Géopolymère", inv.e_glass_silica_fiber_g, 0.995, "Renfort Shotcrete galeries minières (-25m)"),
        ("Résine Isola P95 Sans Halogène (Inerte)", "Palier 4 : Charge organique inerte encapsulée", inv.p95_halogen_free_resin_g, 0.965, "Charge inerte Shotcrete / Pyrolyse propre"),
    ]

    records = []
    for mat, stage, m_in, rate, dest in items:
        m_rec = m_in * rate
        m_loss = m_in - m_rec
        records.append({
            "fraction_materielle": mat,
            "palier_ouroboros": stage,
            "masse_initiale_g": round(m_in, 3),
            "taux_recuperation_pct": round(rate * 100.0, 2),
            "masse_valorisee_g": round(m_rec, 3),
            "perte_residuelle_g": round(m_loss, 3),
            "exutoire_boucle_fermee": dest,
        })

    df = pd.DataFrame(records)
    tot_in = float(df["masse_initiale_g"].sum())
    tot_rec = float(df["masse_valorisee_g"].sum())

    # Sous-total métaux stratégiques seuls (Cu OFHC + Cu PCB + In + Sn + Ni + Au + Pd)
    metal_mask = df["fraction_materielle"].str.contains("Cuivre|Indium|Brasure|Nickel|Or |Palladium")
    metals_in = float(df.loc[metal_mask, "masse_initiale_g"].sum())
    metals_rec = float(df.loc[metal_mask, "masse_valorisee_g"].sum())

    # Bilan énergétique du recyclage d'une lame (chauffée majoritairement par la chaleur fatale à 90°C des lames actives !)
    # Seuls les Paliers 1 (165°C), 2 (235°C), le broyage mécanique et l'électrodéposition Cu (2.1 kWh/kg_Cu) consomment de l'électricité.
    e_elec_ew_cu_kwh = (inv.cu_pcb_traces_planes_g / 1000.0) * 2.05
    e_elec_ovens_shred_kwh = 0.42 + 0.58 + 0.35  # Étuvage N2 165°C + Centrifuge 235°C + Broyeur/Pompes aération
    e_thermal_waste_heat_kwh = 3.80              # Chaleur à 65°C & 55°C fournie gratuitement par le bain ester à 90°C !

    summary = {
        "blade_total_mass_g": round(tot_in, 2),
        "blade_recovered_valorized_mass_g": round(tot_rec, 2),
        "overall_circularity_yield_pct": round((tot_rec / tot_in) * 100.0, 2),
        "strategic_metals_input_g": round(metals_in, 2),
        "strategic_metals_recovered_g": round(metals_rec, 2),
        "strategic_metals_recovery_pct": round((metals_rec / metals_in) * 100.0, 2),
        "direct_reuse_without_chemistry_g": round(
            inv.cu_ofhc_porous_heatsinks_g + inv.peek_316l_hardware_g + inv.indium_tim_9999_g * 0.998, 2
        ),
        "electrical_energy_per_blade_recycled_kwh": round(e_elec_ew_cu_kwh + e_elec_ovens_shred_kwh, 2),
        "free_90c_waste_heat_used_per_blade_kwh_th": e_thermal_waste_heat_kwh,
        "smelter_co2_avoided_vs_pyrometallurgy_kg": 14.8,
    }
    return df, summary


def run_lot2(out_dir: Path) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    hours = np.linspace(0.0, 72.0, 145)

    # 1. Comparaison cinétique Biolixiviation Cuivre (4 scénarios critiques)
    cu_blade_x_65c = simulate_stage3a_sulfolobus_bioleaching(hours, temp_c=65.0, bromine_ppm=310.0, silver_ppm_in_solder=0.0)
    cu_mesophile_30c = simulate_stage3a_sulfolobus_bioleaching(hours, temp_c=30.0, bromine_ppm=310.0, silver_ppm_in_solder=0.0)
    cu_sac305_ag_inhib = simulate_stage3a_sulfolobus_bioleaching(hours, temp_c=65.0, bromine_ppm=310.0, silver_ppm_in_solder=450.0)
    cu_fr4_brominated = simulate_stage3a_sulfolobus_bioleaching(hours, temp_c=65.0, bromine_ppm=48000.0, silver_ppm_in_solder=450.0)

    # 2. Sélectivité thermique Palier 1 Indium vs SN100C
    t_sweep = np.linspace(140.0, 240.0, 201)
    df_stage1 = simulate_stage1_indium_drain(t_sweep, dwell_min=12.0)

    # 3. Cinétique GlyCat Or & Palladium (ENEPIG)
    gly = simulate_stage3b_glycat_precious(hours, temp_c=55.0, ph=10.5)

    # 4. Bilan massique complet
    df_mass, summary = compute_blade_closed_loop_ledger()
    df_mass.to_csv(out_dir / "ouroboros_blade_mass_balance.csv", index=False)

    kinetics_df = pd.DataFrame({
        "hours": hours,
        "cu_blade_x_65c_pct": cu_blade_x_65c,
        "cu_mesophile_30c_pct": cu_mesophile_30c,
        "cu_sac305_ag_poisoned_65c_pct": cu_sac305_ag_inhib,
        "cu_cots_fr4_tbbpa_65c_pct": cu_fr4_brominated,
        "au_glycat_55c_pct": gly["au_recovery_pct"],
        "pd_glycat_55c_pct": gly["pd_recovery_pct"],
    })
    kinetics_df.to_csv(out_dir / "ouroboros_leaching_kinetics.csv", index=False)

    idx_48h = int(np.argmin(np.abs(hours - 48.0)))
    idx_24h = int(np.argmin(np.abs(hours - 24.0)))
    summary["kinetics_checkpoints"] = {
        "cu_48h_blade_x_65c_pct": float(cu_blade_x_65c[idx_48h]),
        "cu_48h_mesophile_30c_pct": float(cu_mesophile_30c[idx_48h]),
        "cu_48h_sac305_ag_inhibited_pct": float(cu_sac305_ag_inhib[idx_48h]),
        "cu_48h_fr4_brominated_pct": float(cu_fr4_brominated[idx_48h]),
        "au_24h_glycat_55c_pct": float(gly["au_recovery_pct"][idx_24h]),
        "pd_24h_glycat_55c_pct": float(gly["pd_recovery_pct"][idx_24h]),
    }

    with open(out_dir / "ouroboros_dfb_audit.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)

    # --- PLANCHE GRAPHIQUE 4 PANNEAUX HAUTE RÉSOLUTION ---
    plt.style.use("dark_background")
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.8), dpi=180)
    fig.patch.set_facecolor("#06090f")
    for ax in axes.flat:
        ax.set_facecolor("#0b101a")
        ax.grid(True, color="#1e293b", linestyle="--", linewidth=0.7, alpha=0.8)

    # Panneau 1 : Cinétique Biolixiviation Cuivre (Preuve du Design-for-Bioleaching)
    ax1 = axes[0, 0]
    ax1.plot(hours, cu_blade_x_65c, color="#44ee77", linewidth=2.6,
             label="BLADE-X (Isola P95 + SN100C 0% Ag) @ 65°C Sulfolobus")
    ax1.plot(hours, cu_sac305_ag_inhib, color="#ffcc00", linewidth=2.0, linestyle="-.",
             label="Isola P95 mais Brasure SAC305 (3% Ag+ inhibiteur) @ 65°C")
    ax1.plot(hours, cu_mesophile_30c, color="#00e5ff", linewidth=2.0, linestyle="--",
             label="BLADE-X @ 30°C Mésophile (Sans cogénération 90°C)")
    ax1.plot(hours, cu_fr4_brominated, color="#ff5555", linewidth=2.2, linestyle=":",
             label="COTS FR-4 Bromé (48 000 ppm TBBPA + SAC305) @ 65°C")
    ax1.axvline(48.0, color="#ffffff", linestyle=":", linewidth=1.2, alpha=0.7)
    ax1.scatter([48.0], [cu_blade_x_65c[idx_48h]], s=110, c="#44ee77", edgecolors="#ffffff", zorder=6)
    ax1.set_title("1. Biolixiviation du Cuivre PCB (Palier 3A) : Preuve Chimique DfB", fontsize=11.5, color="#44ee77", fontweight="bold")
    ax1.set_xlabel("Temps de Séjour en Bioréacteur Agité (heures)")
    ax1.set_ylabel("Extraction du Cuivre PCB 10 Couches (%)")
    ax1.set_xlim(0, 72)
    ax1.set_ylim(0, 104)
    ax1.legend(loc="lower right", fontsize=8.0, framealpha=0.88)

    # Panneau 2 : Fenêtre de Sélectivité Thermique Palier 1 (Indium 156.6°C vs SN100C 227°C)
    ax2 = axes[0, 1]
    ax2.plot(df_stage1["temp_c"], df_stage1["indium_recovery_pct"], color="#38bdf8", linewidth=2.5,
             label="Récupération Indium Liquide Pur (%)")
    ax2.plot(df_stage1["temp_c"], df_stage1["sn100c_premature_melt_pct"], color="#ff5555", linewidth=2.2, linestyle="--",
             label="Contamination Croisée Étain SN100C (%)")
    ax2.axvspan(162.0, 175.0, color="#44ee77", alpha=0.16, label="Fenêtre Opératoire Palier 1 (165 ± 5 °C)")
    ax2.axvline(156.6, color="#38bdf8", linestyle=":", linewidth=1.4)
    ax2.axvline(227.0, color="#fb923c", linestyle=":", linewidth=1.4)
    ax2.set_title("2. Sélectivité Métallurgique Palier 1 : Séparation Indium / SN100C", fontsize=11.5, color="#38bdf8", fontweight="bold")
    ax2.set_xlabel("Température de l'Étuve Inerte N2 (°C)")
    ax2.set_ylabel("Fraction Fondue / Mobilisée (%)")
    ax2.legend(loc="center left", fontsize=8.2, framealpha=0.88)

    # Panneau 3 : Lixiviation Alcaline Douce GlyCat (Or & Palladium ENEPIG sans Cyanure)
    ax3 = axes[1, 0]
    ax3.plot(hours, gly["au_recovery_pct"], color="#ffcc00", linewidth=2.5,
             label="Or Immersion ENEPIG (0.06 µm) — Glycine 0.5 M @ 55°C, pH 10.5")
    ax3.plot(hours, gly["pd_recovery_pct"], color="#e040fb", linewidth=2.3, linestyle="--",
             label="Palladium Chimique ENEPIG (0.12 µm) — Glycine 0.5 M @ 55°C")
    ax3.axvline(24.0, color="#ffcc00", linestyle=":", linewidth=1.4, label="Cycle Nominal Palier 3B (24 h)")
    ax3.set_title("3. Raffinage Doux Sans Cyanure (Palier 3B GlyCat) : Au & Pd ENEPIG", fontsize=11.5, color="#ffcc00", fontweight="bold")
    ax3.set_xlabel("Temps de Lixiviation Alcaline (heures)")
    ax3.set_ylabel("Mise en Solution Sélective (%)")
    ax3.set_xlim(0, 48)
    ax3.set_ylim(0, 104)
    ax3.legend(loc="lower right", fontsize=8.2, framealpha=0.88)

    # Panneau 4 : Répartition Massique & Bouclage Matière d'une Lame (2.71 kg total)
    ax4 = axes[1, 1]
    top_df = df_mass.sort_values("masse_initiale_g", ascending=True).tail(9)
    y_idx = np.arange(len(top_df))
    ax4.barh(y_idx, top_df["masse_initiale_g"], color="#334155", height=0.62, label="Masse Entrante (g)")
    ax4.barh(y_idx, top_df["masse_valorisee_g"], color="#c084fc", height=0.62, alpha=0.9, label="Masse Bouclée Ouroboros (g)")
    ax4.set_yticks(y_idx)
    ax4.set_yticklabels([s[:34] for s in top_df["fraction_materielle"]], fontsize=8.2)
    for i, (_, r) in enumerate(top_df.iterrows()):
        ax4.text(r["masse_initiale_g"] + 18.0, i, f"{r['masse_valorisee_g']:.1f} g ({r['taux_recuperation_pct']:.1f}%)",
                 va="center", fontsize=8.2, color="#f8fafc", fontweight="bold")
    ax4.set_xlim(0, 1420)
    ax4.set_title(f"4. Bilan Matière par Lame ({summary['blade_total_mass_g']/1000:.2f} kg -> {summary['overall_circularity_yield_pct']}% Bouclé)",
                  fontsize=11.5, color="#c084fc", fontweight="bold")
    ax4.set_xlabel("Masse par Lame LEMURIA BLADE-X (grammes)")
    ax4.legend(loc="lower right", fontsize=8.2, framealpha=0.88)

    fig.suptitle(
        "LEMURIA BLADE-X REV 1.0 — Lot 2 : Co-Design Chimique & Métallurgique « Design-for-Bioleaching » (Ouroboros)",
        fontsize=13.2, fontweight="bold", color="#ffffff", y=0.985
    )
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(out_dir / "ouroboros_dfb_kinetics.png", dpi=180)
    plt.close(fig)

    return summary


def main():
    parser = argparse.ArgumentParser(description="Simulateur Chimique & Métallurgique Ouroboros DfB (Lot 2)")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="Dossier de sortie")
    args = parser.parse_args()
    res = run_lot2(args.out_dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
