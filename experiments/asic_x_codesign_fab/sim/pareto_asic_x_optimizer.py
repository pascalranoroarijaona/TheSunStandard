#!/usr/bin/env python3
"""
LEMURIA TECHNOLOGIES — ASIC-X BLADE REV 1.0
Lot 1 : Solveur de Co-Design Tri-Objectif sous Contraintes Couplées
===================================================================
Optimisation simultanée de la lame d'immersion 5.0 kW (10 couches, 132 dies) selon :
  1. Contrainte dure C1 (Priorité #1) : Design-for-Bioleaching (DfB) & Boucle Fermée Ouroboros
     - 0 ppm halogènes ajoutés (< 900 ppm Br/Cl IEC 61249-2-21)
     - 0 g d'époxy moulé non clivable / 0 underfill permanent / 0 condensateur liquide
     - Séparation stricte des points de fusion :
       T_op_max < T_creep_TIM < T_melt_TIM1 < T_stage1 < T_melt_Solder < T_stage2
  2. Levier O2 (Priorité #2) : Rendement Exergétique de Carnot (Eau MOF-303, Séchage, Serres)
     & Facteur de Compacité Radiative Spatiale (Stefan-Boltzmann ~ T_rad^-4, Hail Mary L5-L6)
  3. Levier O3 (Priorité #3) : Rendement Financier Brut du Calcul SHA-256 ($/MW/jour & J/TH)
     tenant compte de la physique sous-seuil CMOS 3nm GAA (courant de fuite exponentiel I_leak(Tj),
     pertes Buck GaN 16 phases, pertes ohmiques cuivre 4 oz et amortissement CAPEX sur L10).

Usage :
  python3 pareto_asic_x_optimizer.py --out-dir .
"""

from __future__ import annotations
import argparse
import json
import math
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# =============================================================================
# 1. BASE DE DONNÉES D'ARCHITECTURE MATÉRIELLE (CANDIDATS CO-DESIGN)
# =============================================================================

@dataclass(frozen=True)
class ArchitectureCandidate:
    arch_id: str
    label: str
    semiconductor_node: str       # "3nm_Si_GAA_Packaged", "3nm_Si_GAA_BareDie", "4H_SiC_RadHard"
    pcb_laminate: str             # "FR4_Brominated_Tg150", "Isola_P95_HalogenFree_Tg210", "AlN_SiC_Ceramic"
    cu_power_weight_oz: int       # 2 or 4 oz internal power planes (L4-L7)
    surface_finish: str           # "HASL_SnPb", "ENIG", "ENEPIG_NiPdAu"
    solder_alloy: str             # "SAC305_217C", "SN100C_SnCuNi_227C", "Au80Sn20_280C"
    tim_interface: str            # "Silicone_Paste", "Pure_Indium_100um_156.6C", "Sintered_Ag_Porous"
    heatsink_type: str            # "Al_Extruded", "OFHC_Porous_Sintered_Cu"
    underfill_policy: str         # "Permanent_Epoxy", "Cleavable_Corner_Lock_None"
    cap_technology: str           # "Wet_Electrolytic_105C", "X8R_150C_Polymer_Ta", "C0G_Ceramic_200C"
    halogen_br_cl_ppm: float      # Total Br + Cl ppm
    non_cleavable_epoxy_g: float  # Mold compound + permanent epoxy mass per blade (g)
    tim_melt_or_limit_c: float    # Phase-change / creep ceiling for TIM (°C)
    solder_melt_c: float          # Liquidus/eutectic melting point of primary solder (°C)
    theta_jc_kw: float            # Junction-to-case/heatsink thermal resistance per die (K/W)
    h_conv_wm2k: float            # Convective coefficient in polyol ester / fluid (W/m2.K)
    fin_area_per_die_m2: float    # Wetted porous/fin area per die (m2)
    blade_capex_usd: float        # Unit manufacturing cost at 200-blade pilot scale (USD)
    expected_life_kh: float       # L10 reliability lifetime at rated bath temperature (khours)
    ouroboros_cu_recovery_pct: float
    ouroboros_tim_recovery_pct: float
    ouroboros_precious_recovery_pct: float


CANDIDATES: List[ArchitectureCandidate] = [
    ArchitectureCandidate(
        arch_id="A0_COTS_HYDRO",
        label="Baseline COTS Hydro (FR-4 Bromé + BGA Moulé + SAC305)",
        semiconductor_node="3nm_Si_GAA_Packaged",
        pcb_laminate="FR4_Brominated_Tg150",
        cu_power_weight_oz=2,
        surface_finish="ENIG",
        solder_alloy="SAC305_217C",
        tim_interface="Silicone_Paste",
        heatsink_type="Al_Extruded",
        underfill_policy="Permanent_Epoxy",
        cap_technology="Wet_Electrolytic_105C",
        halogen_br_cl_ppm=48000.0,       # ~4.8% TBBPA brominated flame retardant -> kills Sulfolobus
        non_cleavable_epoxy_g=340.0,     # Overmolded BGA packages + permanent underfill
        tim_melt_or_limit_c=125.0,
        solder_melt_c=217.0,
        theta_jc_kw=0.240,               # Mold compound + silicone grease bottleneck
        h_conv_wm2k=1850.0,
        fin_area_per_die_m2=0.0028,
        blade_capex_usd=1400.0,
        expected_life_kh=38.0,           # Wet electrolytic dry-out above 65-70°C
        ouroboros_cu_recovery_pct=32.0,  # Requires smelting; toxic to gentle bioleaching
        ouroboros_tim_recovery_pct=0.0,
        ouroboros_precious_recovery_pct=40.0,
    ),
    ArchitectureCandidate(
        arch_id="A1_HF_EPOXY_BGA",
        label="Intermédiaire Sans Halogène (Isola P95 + BGA Moulé + Pâte Silicone)",
        semiconductor_node="3nm_Si_GAA_Packaged",
        pcb_laminate="Isola_P95_HalogenFree_Tg210",
        cu_power_weight_oz=2,
        surface_finish="ENEPIG_NiPdAu",
        solder_alloy="SN100C_SnCuNi_227C",
        tim_interface="Silicone_Paste",
        heatsink_type="Al_Extruded",
        underfill_policy="Permanent_Epoxy",
        cap_technology="X8R_150C_Polymer_Ta",
        halogen_br_cl_ppm=420.0,
        non_cleavable_epoxy_g=260.0,     # Still blocked by BGA epoxy mold compound & underfill
        tim_melt_or_limit_c=130.0,
        solder_melt_c=227.0,
        theta_jc_kw=0.210,
        h_conv_wm2k=2200.0,
        fin_area_per_die_m2=0.0030,
        blade_capex_usd=1820.0,
        expected_life_kh=60.0,
        ouroboros_cu_recovery_pct=88.0,
        ouroboros_tim_recovery_pct=0.0,
        ouroboros_precious_recovery_pct=78.0,
    ),
    ArchitectureCandidate(
        arch_id="A2_LEMURIA_BLADE_X_TERRA",
        label="LEMURIA BLADE-X TERRA (Bare-Die 3nm + Isola P95 10L 4oz + Indium 100µm + SN100C)",
        semiconductor_node="3nm_Si_GAA_BareDie",
        pcb_laminate="Isola_P95_HalogenFree_Tg210",
        cu_power_weight_oz=4,
        surface_finish="ENEPIG_NiPdAu",
        solder_alloy="SN100C_SnCuNi_227C",
        tim_interface="Pure_Indium_100um_156.6C",
        heatsink_type="OFHC_Porous_Sintered_Cu",
        underfill_policy="Cleavable_Corner_Lock_None",
        cap_technology="X8R_150C_Polymer_Ta",
        halogen_br_cl_ppm=310.0,         # Strictly < 900 ppm IEC 61249-2-21
        non_cleavable_epoxy_g=0.0,       # Bare-die flip-chip + mechanical Belleville clamp
        tim_melt_or_limit_c=156.6,       # Pure Indium melting point (creep safe ceiling <= 125°C)
        solder_melt_c=227.0,             # Eutectic Sn-0.7Cu-0.05Ni+Ge (70.4 K separation from Indium!)
        theta_jc_kw=0.035,               # Direct bare-silicon to 100 µm wetted pure Indium
        h_conv_wm2k=4200.0,              # Porous OFHC copper foam in low-viscosity 90°C polyol ester
        fin_area_per_die_m2=0.0042,
        blade_capex_usd=2350.0,
        expected_life_kh=85.0,
        ouroboros_cu_recovery_pct=99.6,  # 48h Sulfolobus metallicus @ 65°C
        ouroboros_tim_recovery_pct=99.8, # Stage 1 liquid Indium drain @ 165°C
        ouroboros_precious_recovery_pct=98.9, # Alkaline GlyCat glycine leaching @ 55°C
    ),
    ArchitectureCandidate(
        arch_id="A3_LEMURIA_BLADE_X_ORBITAL",
        label="LEMURIA BLADE-X ORBITAL (Wide-Gap 4H-SiC/GNoME + Substrat Céramique/P95-HT + AuSn)",
        semiconductor_node="4H_SiC_RadHard",
        pcb_laminate="AlN_SiC_Ceramic",
        cu_power_weight_oz=4,
        surface_finish="ENEPIG_NiPdAu",
        solder_alloy="Au80Sn20_280C",
        tim_interface="Sintered_Ag_Porous",
        heatsink_type="OFHC_Porous_Sintered_Cu",
        underfill_policy="Cleavable_Corner_Lock_None",
        cap_technology="C0G_Ceramic_200C",
        halogen_br_cl_ppm=0.0,
        non_cleavable_epoxy_g=0.0,
        tim_melt_or_limit_c=350.0,
        solder_melt_c=280.0,
        theta_jc_kw=0.028,
        h_conv_wm2k=4600.0,
        fin_area_per_die_m2=0.0045,
        blade_capex_usd=6400.0,
        expected_life_kh=110.0,
        ouroboros_cu_recovery_pct=99.7,
        ouroboros_tim_recovery_pct=99.2,
        ouroboros_precious_recovery_pct=99.4,
    ),
]


# =============================================================================
# 2. MODÈLES PHYSIQUES COUPLÉS (CIRCULARITÉ, EXERGIE CARNOT, SHA-256 CMOS/SiC)
# =============================================================================

@dataclass
class EconomicEnvironment:
    blade_power_limit_w: float = 5000.0   # 5.0 kW nominal per blade (200 blades = 1.0 MW)
    num_domains: int = 33                 # 33 series voltage domains
    dies_per_domain: int = 4              # 4 parallel dies per domain = 132 dies
    t_sink_c: float = 15.0                # Cold sink / mine aquifer temperature (°C)
    delta_t_fluid_c: float = 22.0         # Fluid temperature rise across blade (T_out - T_in)
    hashprice_usd_per_phs_day: float = 52.0  # Gross mining revenue ($ / PH/s / day)
    elec_cost_usd_per_kwh: float = 0.042     # Stranded VRE / behind-the-meter solar-hydro ($/kWh)
    exergy_value_usd_per_kwh_ex: float = 0.085 # Value of pure exergy (MOF-303 water + biomass drying + greenhouse)
    fcas_grid_bonus_usd_per_kw_yr: float = 38.0 # AEMO FCAS fast frequency response availability bonus


def compute_dfb_circularity_score(c: ArchitectureCandidate, t_out_c: float) -> Tuple[float, bool, str]:
    """
    Évalue la Contrainte C1 (Design-for-Bioleaching & Boucle Fermée Ouroboros).
    Retourne (score_sur_100, est_admissible_C1, raison).
    """
    # 1. Vérification stricte sans halogène (seuil IEC 61249-2-21 : < 900 ppm Br+Cl)
    if c.halogen_br_cl_ppm > 900.0:
        return 18.0, False, "REJET C1: Brome/Chlore > 900 ppm (inhibe Sulfolobus metallicus)"

    # 2. Vérification absence d'époxy moulé / underfill permanent non clivable
    if c.non_cleavable_epoxy_g > 5.0:
        return 48.0, False, "REJET C1: Boîtier époxy moulé / underfill permanent bloque la biolixiviation directe"

    # 3. Hiérarchie thermique stricte des paliers de fusion (marge anti-fluage Indium : T_op <= 0.80 * T_melt_C)
    if c.tim_interface.startswith("Pure_Indium"):
        # Indium fond à 156.6°C (429.75 K). En immersion continue 80 000 h sous pression Belleville,
        # la température de jonction/interface doit rester <= 118°C pour éviter le fluage plastique (T/T_m < 0.91 K/K)
        if t_out_c > 112.0:
            return 55.0, False, f"REJET C1/MÉCA: Bain {t_out_c:.1f}°C trop proche du fluage/fusion Indium (156.6°C)"
        if (c.solder_melt_c - c.tim_melt_or_limit_c) < 45.0:
            return 60.0, False, "REJET C1: Écart fusion Brasure - TIM < 45 K (mélange In/Sn lors du démantèlement)"

    # Score pondéré des taux de récupération en boucle fermée
    score = (
        0.45 * c.ouroboros_cu_recovery_pct
        + 0.30 * c.ouroboros_tim_recovery_pct
        + 0.25 * c.ouroboros_precious_recovery_pct
    )
    return round(score, 2), True, "VALIDE C1: Boucle Ouroboros 4 paliers qualifiée"


def evaluate_operating_point(
    c: ArchitectureCandidate,
    v_dd: float,
    t_out_c: float,
    env: EconomicEnvironment = EconomicEnvironment(),
) -> Dict[str, float | str | bool]:
    """
    Modèle multiphysique couplé Électro-Thermo-Exergétique & Financier d'une lame de 5.0 kW.
    """
    n_dies = env.num_domains * env.dies_per_domain  # 132 dies
    t_sink_k = env.t_sink_c + 273.15
    t_out_k = t_out_c + 273.15
    t_in_c = t_out_c - env.delta_t_fluid_c

    # --- A. Résistance thermique Jonction-Fluide par die ---
    theta_ja = c.theta_jc_kw + 1.0 / (c.h_conv_wm2k * c.fin_area_per_die_m2)

    # --- B. Modèle Microélectronique SHA-256 (3nm CMOS GAA vs 4H-SiC Rad-Hard) ---
    if "3nm_Si" in c.semiconductor_node:
        # Loi d'échelle CMOS near-threshold (calibrée sur 0.285 V -> ~11.5 J/TH @ Tj=93.5°C)
        v_th = 0.195  # Tension de seuil effective (V)
        if v_dd <= v_th + 0.03:
            f_ghz = 0.05
        else:
            # Loi alpha-power de Sakurai (alpha ~ 1.35 en GAA 3nm)
            f_ghz = 0.58 * ((v_dd - v_th) / (0.285 - v_th)) ** 1.35
        # Capacité effective commutée par Terahash : E_dyn (J/TH) = C_eff_per_TH * V_dd^2
        # À V_dd = 0.285 V, E_dyn = 9.80 J/TH => C_eff = 9.80 / 0.285^2 = 120.65
        c_eff = 120.65
        e_dyn_j_th = c_eff * (v_dd ** 2)
        # Hashrate brut par die à f_ghz (3.30 TH/s @ 0.58 GHz -> 435.6 TH/s pour 132 dies)
        ths_per_die = 3.30 * (f_ghz / 0.58)
        p_dyn_die_w = ths_per_die * e_dyn_j_th

        # Convergence auto-cohérente de T_j avec le courant de fuite sous-seuil exponentiel I_leak(Tj, Vdd)
        t_j_c = t_out_c + 3.5
        thermal_runaway = False
        for _ in range(18):
            # Doublement du courant de fuite tous les ~22.5°C en CMOS 3nm + effet DIBL avec V_dd
            dibl_factor = math.exp(2.4 * (v_dd - 0.285))
            p_leak_die_w = 2.55 * dibl_factor * (2.0 ** ((t_j_c - 68.5) / 22.5))
            t_j_new = t_out_c + (p_dyn_die_w + p_leak_die_w) * theta_ja
            if t_j_new > 185.0:
                thermal_runaway = True
                t_j_c = 185.0
                break
            if abs(t_j_new - t_j_c) < 1e-3:
                t_j_c = t_j_new
                break
            t_j_c = 0.6 * t_j_new + 0.4 * t_j_c
    else:
        # 4H-SiC / Wide-Bandgap Spatial (E_g = 3.26 eV) : fuite quasi nulle jusqu'à 250°C, mais V_dd plus haut
        # Ici v_dd est mis à l'échelle (ex: 0.28 -> 0.84 V effectif logique WBG)
        v_eff = v_dd * 2.8
        f_ghz = 0.42 * ((v_eff - 0.45) / (0.80 - 0.45)) ** 1.30
        ths_per_die = 2.35 * max(0.1, f_ghz / 0.42)
        e_dyn_j_th = 16.8 * ((v_eff / 0.80) ** 2)
        p_dyn_die_w = ths_per_die * e_dyn_j_th
        p_leak_die_w = 0.18 * (2.0 ** ((t_out_c - 100.0) / 55.0))
        t_j_c = t_out_c + (p_dyn_die_w + p_leak_die_w) * theta_ja
        thermal_runaway = t_j_c > 320.0

    p_die_total_w = p_dyn_die_w + p_leak_die_w
    p_stack_raw_w = p_die_total_w * n_dies

    # Mise à l'échelle (throttling / nombre de cœurs actifs) si P_blade dépasse l'enveloppe 5.0 kW
    # Pertes train de puissance : Buck GaN 16 phases + plans cuivre (4 oz vs 2 oz)
    v_stack = env.num_domains * (v_dd if "3nm_Si" in c.semiconductor_node else v_dd * 2.8)
    i_stack_est = p_stack_raw_w / max(1.0, v_stack)
    r_pcb_mohm = 0.055 if c.cu_power_weight_oz == 4 else 0.115  # mOhm équivalent escalier 4oz vs 2oz
    r_pcb_ohm = (r_pcb_mohm * 1e-3) * (1.0 + 0.00393 * (t_out_c - 25.0))
    eta_buck = 0.988 - 0.00012 * max(0.0, t_out_c - 65.0)

    p_cu_loss_w = (i_stack_est ** 2) * r_pcb_ohm
    p_in_raw_w = (p_stack_raw_w + p_cu_loss_w) / eta_buck

    # Normalisation à l'enveloppe exacte de 5.0 kW par lame (ajustement de fréquence/domaine en production)
    scale_5kw = min(1.0, env.blade_power_limit_w / max(1.0, p_in_raw_w))
    p_in_w = p_in_raw_w * scale_5kw
    total_ths = (ths_per_die * n_dies) * scale_5kw
    j_per_th_wall = p_in_w / max(1e-3, total_ths)

    # --- C. Levier O2 : Exergie de Carnot Terrestre & Gain Radiatif Spatial ---
    eta_carnot = max(0.0, 1.0 - (t_sink_k / t_out_k))
    exergy_kw = (p_in_w / 1000.0) * eta_carnot

    # Production d'eau MOF-303 (si T_out >= 65°C, cinétique sigmoïde de désorption entre 60°C et 95°C)
    # Enthalpie désorption MOF-303 = 2.89 MJ/kg, allocation 18% de la chaleur lame, efficacité boucle ~70%
    mof_activation = 1.0 / (1.0 + math.exp(-(t_out_c - 68.0) / 5.5))
    q_mof_mj_day = (p_in_w / 1000.0) * 0.18 * 0.70 * 86.4 * mof_activation
    water_l_per_mw_day = (q_mof_mj_day / 2.89) * (1000.0 / max(0.1, p_in_w / 1000.0))

    # Facteur de réduction de surface de radiateur spatial vs silicium standard à 55°C (328.15 K)
    space_rad_saving_pct = (1.0 - ((328.15 / t_out_k) ** 4)) * 100.0

    # --- D. Levier O3 : Rendement Financier Brut & Net Consolidé ($/MW/jour) ---
    scale_to_1mw = 1000.0 / max(0.1, p_in_w / 1000.0)  # ~200 lames pour 1 MW
    phs_per_mw = (total_ths * scale_to_1mw) / 1000.0
    gross_hash_rev_mw_day = phs_per_mw * env.hashprice_usd_per_phs_day
    elec_cost_mw_day = 1000.0 * 24.0 * env.elec_cost_usd_per_kwh
    exergy_rev_mw_day = (exergy_kw * scale_to_1mw) * 24.0 * env.exergy_value_usd_per_kwh_ex
    fcas_rev_mw_day = (1000.0 * env.fcas_grid_bonus_usd_per_kw_yr) / 365.25

    # Amortissement CAPEX tenant compte de la durée de vie thermique (dégradation accélérée des électrolytiques)
    if c.cap_technology == "Wet_Electrolytic_105C":
        # Loi d'Arrhenius des condensateurs liquides : durée de vie divisée par 2 tous les 10°C au-dessus de 65°C
        eff_life_h = (c.expected_life_kh * 1000.0) * (0.5 ** max(0.0, (t_out_c - 65.0) / 10.0))
    else:
        eff_life_h = (c.expected_life_kh * 1000.0) * (0.5 ** max(0.0, (t_out_c - 125.0) / 18.0))

    # Crédit matière Ouroboros en fin de vie (~380 USD de Cu OFHC, Indium, Au/Pd récupérés sur Blade-X)
    dfb_score, dfb_ok, dfb_msg = compute_dfb_circularity_score(c, t_out_c)
    eol_salvage_usd = (dfb_score / 100.0) * 390.0 if dfb_ok else 35.0
    capex_amort_mw_day = ((c.blade_capex_usd - eol_salvage_usd) * scale_to_1mw) / max(30.0, eff_life_h / 24.0)

    net_mining_only_mw_day = gross_hash_rev_mw_day - elec_cost_mw_day - capex_amort_mw_day
    net_symbiotic_total_mw_day = net_mining_only_mw_day + exergy_rev_mw_day + fcas_rev_mw_day

    # Contrainte dure silicium CMOS : Tj <= 110°C continu pour fiabilité 80 000 h (320°C pour 4H-SiC)
    tj_limit = 110.0 if "3nm_Si" in c.semiconductor_node else 260.0
    therm_ok = (not thermal_runaway) and (t_j_c <= tj_limit)

    return {
        "arch_id": c.arch_id,
        "label": c.label,
        "v_dd_v": round(v_dd, 3),
        "t_in_c": round(t_in_c, 1),
        "t_out_c": round(t_out_c, 1),
        "t_j_c": round(t_j_c, 2),
        "delta_t_jf_k": round(t_j_c - t_out_c, 2),
        "f_clk_ghz": round(f_ghz, 3),
        "blade_ths": round(total_ths, 1),
        "j_per_th": round(j_per_th_wall, 2),
        "leak_share_pct": round((p_leak_die_w / max(1e-6, p_die_total_w)) * 100.0, 1),
        "i_stack_a": round(i_stack_est * scale_5kw, 1),
        "eta_carnot_pct": round(eta_carnot * 100.0, 2),
        "exergy_kw_per_mw": round(exergy_kw * scale_to_1mw, 1),
        "mof_water_l_mw_day": round(water_l_per_mw_day, 0),
        "space_rad_saving_pct": round(space_rad_saving_pct, 1),
        "dfb_score": dfb_score,
        "c1_dfb_feasible": dfb_ok,
        "therm_feasible": therm_ok,
        "fully_feasible": bool(dfb_ok and therm_ok),
        "status_note": dfb_msg if not dfb_ok else ("OK" if therm_ok else f"REJET Tj>{tj_limit}°C"),
        "gross_hash_usd_mw_day": round(gross_hash_rev_mw_day, 2),
        "exergy_usd_mw_day": round(exergy_rev_mw_day, 2),
        "capex_amort_usd_mw_day": round(capex_amort_mw_day, 2),
        "net_mining_only_usd_mw_day": round(net_mining_only_mw_day, 2),
        "net_symbiotic_usd_mw_day": round(net_symbiotic_total_mw_day, 2),
    }


def extract_pareto_front(df: pd.DataFrame, cols_max: List[str]) -> pd.DataFrame:
    """Extrait le front de Pareto non-dominé sur les colonnes à maximiser."""
    vals = df[cols_max].to_numpy()
    n = len(df)
    is_pareto = np.ones(n, dtype=bool)
    for i in range(n):
        if not is_pareto[i]:
            continue
        # j domine i si vals[j] >= vals[i] partout et > sur au moins un axe
        dominated = np.all(vals >= vals[i], axis=1) & np.any(vals > vals[i], axis=1)
        if np.any(dominated):
            is_pareto[i] = False
    out = df[is_pareto].copy()
    return out.sort_values(by=cols_max[0]).reset_index(drop=True)


def run_full_sweep(out_dir: Path) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    v_grid = np.linspace(0.245, 0.355, 23)
    t_grid = np.linspace(55.0, 175.0, 49)

    for cand in CANDIDATES:
        for t_out in t_grid:
            for v_dd in v_grid:
                rows.append(evaluate_operating_point(cand, float(v_dd), float(t_out)))

    df = pd.DataFrame(rows)
    feasible = df[df["fully_feasible"]].copy()

    # Front de Pareto bi-objectif (Exergie Carnot O2 vs Cash-flow Net Symbiotique / Hashrate O3) sous C1 valide
    pareto_terra = extract_pareto_front(
        feasible[feasible["arch_id"] == "A2_LEMURIA_BLADE_X_TERRA"],
        ["eta_carnot_pct", "net_symbiotic_usd_mw_day"],
    )
    pareto_all_c1 = extract_pareto_front(
        feasible,
        ["eta_carnot_pct", "net_symbiotic_usd_mw_day"],
    )

    # Optimum économique symbiotique terrestre (A2)
    best_terra = (
        feasible[feasible["arch_id"] == "A2_LEMURIA_BLADE_X_TERRA"]
        .sort_values("net_symbiotic_usd_mw_day", ascending=False)
        .iloc[0]
        .to_dict()
    )
    # Référence à 90.0°C exact (cible nominale MOF-303 & Ouroboros)
    terra_90c = (
        feasible[(feasible["arch_id"] == "A2_LEMURIA_BLADE_X_TERRA") & (feasible["t_out_c"] == 90.0)]
        .sort_values("net_symbiotic_usd_mw_day", ascending=False)
        .iloc[0]
        .to_dict()
    )
    # Optimum spatial (A3) pour réduction radiateur >= 60% (T_out >= 145°C)
    orbital_opt = (
        feasible[(feasible["arch_id"] == "A3_LEMURIA_BLADE_X_ORBITAL") & (feasible["t_out_c"] >= 145.0)]
        .sort_values("net_symbiotic_usd_mw_day", ascending=False)
        .iloc[0]
        .to_dict()
    )
    # Meilleur point COTS (qui échoue à C1 mais sert d'étalon minier pur à 60°C)
    cots_60c = (
        df[(df["arch_id"] == "A0_COTS_HYDRO") & (df["t_out_c"] == 60.0)]
        .sort_values("net_mining_only_usd_mw_day", ascending=False)
        .iloc[0]
        .to_dict()
    )

    # Sauvegarde CSV & JSON
    pareto_csv = out_dir / "asic_x_pareto_front.csv"
    pareto_all_c1.to_csv(pareto_csv, index=False)

    summary_payload = {
        "total_states_evaluated": int(len(df)),
        "c1_and_thermally_feasible_states": int(len(feasible)),
        "pareto_optimal_points_count": int(len(pareto_all_c1)),
        "cots_60c_baseline_rejected_c1": cots_60c,
        "blade_x_terra_global_optimum": best_terra,
        "blade_x_terra_nominal_90c_lock": terra_90c,
        "blade_x_orbital_145c_plus_lock": orbital_opt,
    }
    json_path = out_dir / "asic_x_codesign_decision.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary_payload, f, indent=2, ensure_ascii=False)

    # --- GÉNÉRATION DE LA PLANCHE GRAPHIQUE HAUTE RÉSOLUTION (4 PANNEAUX) ---
    plt.style.use("dark_background")
    fig, axes = plt.subplots(2, 2, figsize=(15.5, 10.8), dpi=180)
    fig.patch.set_facecolor("#06090f")
    for ax in axes.flat:
        ax.set_facecolor("#0b101a")
        ax.grid(True, color="#1e293b", linestyle="--", linewidth=0.7, alpha=0.8)

    # Panneau 1 : Front de Pareto Exergie Carnot (%) vs Cash-Flow Symbiotique Net ($/MW/j)
    ax1 = axes[0, 0]
    cots_sub = df[(df["arch_id"] == "A0_COTS_HYDRO") & (df["t_j_c"] <= 110.0)]
    terra_sub = feasible[feasible["arch_id"] == "A2_LEMURIA_BLADE_X_TERRA"]
    orb_sub = feasible[feasible["arch_id"] == "A3_LEMURIA_BLADE_X_ORBITAL"]

    ax1.scatter(cots_sub["eta_carnot_pct"], cots_sub["net_symbiotic_usd_mw_day"],
                s=16, c="#64748b", alpha=0.45, label="COTS FR-4 Hydro (Rejeté C1 : Brome/Époxy)")
    ax1.scatter(terra_sub["eta_carnot_pct"], terra_sub["net_symbiotic_usd_mw_day"],
                s=20, c="#44ee77", alpha=0.40, label="BLADE-X TERRA (Admissible C1 Ouroboros)")
    ax1.scatter(orb_sub["eta_carnot_pct"], orb_sub["net_symbiotic_usd_mw_day"],
                s=20, c="#e040fb", alpha=0.40, label="BLADE-X ORBITAL 4H-SiC (Admissible C1)")
    ax1.plot(pareto_terra["eta_carnot_pct"], pareto_terra["net_symbiotic_usd_mw_day"],
             color="#ffcc00", linewidth=2.4, label="Front de Pareto BLADE-X TERRA")
    ax1.scatter([terra_90c["eta_carnot_pct"]], [terra_90c["net_symbiotic_usd_mw_day"]],
                s=150, c="#ffcc00", edgecolors="#ffffff", zorder=6,
                label=f"Verrou Nominal 90°C ({terra_90c['eta_carnot_pct']}% Carnot, {terra_90c['j_per_th']} J/TH)")
    ax1.set_title("1. Front de Pareto : Exergie de Carnot (O2) vs Rendement Net (O3)", fontsize=11.5, color="#ffcc00", fontweight="bold")
    ax1.set_xlabel("Rendement Exergétique de Carnot η_C (%) [Puits froid 15°C]")
    ax1.set_ylabel("Cash-Flow Net Symbiotique ($ / MW / jour)")
    ax1.legend(loc="lower left", fontsize=8.2, framealpha=0.85)

    # Panneau 2 : Compromis Température Bain T_out vs Efficacité SHA-256 (J/TH) & Fuite CMOS
    ax2 = axes[0, 1]
    t_curve_terra = (
        df[(df["arch_id"] == "A2_LEMURIA_BLADE_X_TERRA") & (np.isclose(df["v_dd_v"], 0.285))]
        .sort_values("t_out_c")
    )
    t_curve_cots = (
        df[(df["arch_id"] == "A0_COTS_HYDRO") & (np.isclose(df["v_dd_v"], 0.285))]
        .sort_values("t_out_c")
    )
    t_curve_orb = (
        df[(df["arch_id"] == "A3_LEMURIA_BLADE_X_ORBITAL") & (np.isclose(df["v_dd_v"], 0.285))]
        .sort_values("t_out_c")
    )
    ax2.plot(t_curve_cots["t_out_c"], t_curve_cots["j_per_th"], "--", color="#94a3b8", linewidth=2.0,
             label="COTS BGA Moulé + Pâte Silicone (θ_jc = 0.24 K/W)")
    ax2.plot(t_curve_terra["t_out_c"], t_curve_terra["j_per_th"], "-", color="#44ee77", linewidth=2.5,
             label="BLADE-X Bare-Die + Indium 100µm (θ_jc = 0.035 K/W)")
    ax2.plot(t_curve_orb["t_out_c"], t_curve_orb["j_per_th"], "-", color="#e040fb", linewidth=2.2,
             label="BLADE-X ORBITAL 4H-SiC (Grand Gap 3.26 eV)")
    ax2.axvline(90.0, color="#ffcc00", linestyle=":", linewidth=1.8, label="Point Nominal Terra (90.0 °C)")
    ax2.axvline(112.0, color="#ff5555", linestyle="--", linewidth=1.4, label="Plafond Anti-Fluage Indium (112 °C)")
    ax2.set_ylim(9.5, 34.0)
    ax2.set_title("2. Mur de Fuite Sous-Seuil CMOS : J/TH vs Température de Sortie Ester", fontsize=11.5, color="#44ee77", fontweight="bold")
    ax2.set_xlabel("Température de Sortie du Bain Ester T_out (°C)")
    ax2.set_ylabel("Consommation Spécifique SHA-256 à la Prise (J / TH)")
    ax2.legend(loc="upper left", fontsize=8.2, framealpha=0.85)

    # Panneau 3 : Co-bénéfices Physiques d'Exergie (Eau MOF-303 sur Terre & Masse Radiateur Spatial)
    ax3 = axes[1, 0]
    ax3_twin = ax3.twinx()
    ax3.plot(t_curve_terra["t_out_c"], t_curve_terra["mof_water_l_mw_day"], color="#00e5ff", linewidth=2.5,
             label="Eau Condensée MOF-303 (L / MW / jour)")
    ax3_twin.plot(t_curve_orb["t_out_c"], t_curve_orb["space_rad_saving_pct"], color="#f7931a", linewidth=2.4, linestyle="-.",
                  label="Réduction Surface Radiateur Spatial (%) [$\propto T^{-4}$]")
    ax3.axvline(90.0, color="#ffcc00", linestyle=":", linewidth=1.6)
    ax3.axvline(150.0, color="#e040fb", linestyle=":", linewidth=1.6)
    ax3.set_title("3. Valorisation Thermique : Eau MOF-303 (Terre) & Radiateurs (Mars/Espace)", fontsize=11.5, color="#00e5ff", fontweight="bold")
    ax3.set_xlabel("Température de Sortie Caloporteur T_out (°C)")
    ax3.set_ylabel("Production d'Eau Distillée MOF-303 (L/j/MW)", color="#00e5ff")
    ax3_twin.set_ylabel("Économie Surface Radiateur Spatial vs 55°C (%)", color="#f7931a")
    lines1, labels1 = ax3.get_legend_handles_labels()
    lines2, labels2 = ax3_twin.get_legend_handles_labels()
    ax3.legend(lines1 + lines2, labels1 + labels2, loc="lower right", fontsize=8.2, framealpha=0.85)

    # Panneau 4 : Échelle Thermique de Démantèlement Séquentiel Ouroboros (Contrainte C1)
    ax4 = axes[1, 1]
    stages = [
        ("1. Service Continu\nImmersion Ester", 90.0, "#44ee77"),
        ("2. Plafond Sécurité\nJonction Silicium Tj", 108.0, "#00e5ff"),
        ("3. Fusion TIM\nIndium Pur (Tf)", 156.6, "#38bdf8"),
        ("4. PALIER 1 OUROBOROS\nDrain Indium (99.8%)", 165.0, "#ffcc00"),
        ("5. Tg Stratifié\nIsola P95 Sans Halogène", 210.0, "#c084fc"),
        ("6. Fusion Brasure\nEutectique SN100C", 227.0, "#fb923c"),
        ("7. PALIER 2 OUROBOROS\nDépopulement Centrifuge", 235.0, "#ff5555"),
    ]
    y_pos = np.arange(len(stages))
    temps = [s[1] for s in stages]
    colors = [s[2] for s in stages]
    bars = ax4.barh(y_pos, temps, color=colors, alpha=0.86, height=0.58, edgecolor="#ffffff", linewidth=0.8)
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels([s[0] for s in stages], fontsize=8.6)
    ax4.set_xlim(0, 270)
    for bar, temp in zip(bars, temps):
        ax4.text(temp + 4.0, bar.get_y() + bar.get_height() / 2.0, f"{temp:.1f} °C",
                 va="center", ha="left", fontsize=9.0, fontweight="bold", color="#f8fafc")
    ax4.set_title("4. Hiérarchie Thermique Stricte du Démantèlement Ouroboros (C1)", fontsize=11.5, color="#c084fc", fontweight="bold")
    ax4.set_xlabel("Température Caractéristique (°C)")

    fig.suptitle(
        "LEMURIA BLADE-X REV 1.0 — Co-Design Tri-Objectif : Biolixiviation (C1) × Exergie Carnot (O2) × Rendement SHA-256 (O3)",
        fontsize=13.5, fontweight="bold", color="#ffffff", y=0.985
    )
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    chart_path = out_dir / "asic_x_tri_objective_pareto.png"
    fig.savefig(chart_path, dpi=180)
    plt.close(fig)

    return summary_payload


def main():
    parser = argparse.ArgumentParser(description="Solveur de Co-Design Tri-Objectif LEMURIA ASIC-X")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="Répertoire d'export des résultats")
    args = parser.parse_args()
    res = run_full_sweep(args.out_dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
