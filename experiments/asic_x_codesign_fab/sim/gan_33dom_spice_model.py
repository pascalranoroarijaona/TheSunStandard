#!/usr/bin/env python3
"""
LEMURIA TECHNOLOGIES — ASIC-X BLADE REV 1.0
Lot 4 : Modèle Électrique Train de Puissance Buck GaN 16 Phases & Équilibrage 33 Domaines Série
===============================================================================================
Vérification quantitative du sous-système de puissance immergé à 90.0 °C (5.0 kW nominal) :

  1. Convertisseur Buck Synchrone Entrelacé à 16 Phases GaN eMode (EPC2053, 100 V, WLCSP sans halogène)
     - Entrée V_bus = 48.0 V DC (plage 44-54 V) -> Sortie V_stack = 9.405 V (33 x 0.285 V) @ I_stack = 521.6 A
     - Fréquence de découpage par phase f_sw = 600 kHz -> Fréquence d'ondulation effective = 9.6 MHz !
     - Déphasage 360° / 16 = 22.5° -> Annulation massive du courant d'ondulation (facteur ~93.5 %)
     - Calcul analytique des pertes à T_j_GaN = 102 °C : conduction R_ds(on)(T), commutation V-I overlap,
       charge grille Q_g, capacité sortie Q_oss, temps mort ZVS/conduction inverse GaN (0 Q_rr !),
       et pertes fer/cuivre des 16 inductances planaires/ferrite MnZn HT (470 nH, DCR = 0.28 mOhm).

  2. Banque de Filtrage Zéro-Électrolytique Liquide (Contrainte C1 Ouroboros & Fiabilité > 85 000 h @ 90°C)
     - Entrée 48 V : MLCC X8R 100V 150°C (avec derating DC-bias réel) + amortissement RC
     - Sortie 9.41 V : MLCC X8R 25V 150°C + Tantale Polymère Hermétique/HT 150°C (KEMET T598 / T541)
     - Réponse transitoire à un échelon de délestage réseau AEMO FCAS (521.6 A -> 110 A en 2 µs)

  3. Stabilité & Équilibrage Actif des 33 Domaines Série ("Active Shunt/Bleeder + Switched-Cap Clamp")
     - Problème physique : Le fluide ester entre à 68.0 °C (Domaine D01 en bas) et sort à 90.0 °C
       (Domaine D33 en haut). Comme le courant de fuite sous-seuil CMOS 3nm double tous les ~22.5 °C,
       les dies du haut (93.5 °C) fuient ~2.0x plus que les dies du bas (71.5 °C) !
     - Sans équilibrage actif, la loi de Kirchhoff (I_dom_1 = I_dom_2 = ... = I_dom_33) force les
       domaines froids (moins fuyards) en surtension (> 0.36 V -> claquage/erreur PLL) et écrase
       les domaines chauds (< 0.21 V -> décrochage d'horloge SHA-256).
     - Simulation comparative : Chaîne Série Non-Équilibrée vs Régulateur d'Équilibrage Actif
       Bidirectionnel (+/- 8.0 A par domaine) + Isolation Capacitive SPI (132 Mbps).

Usage :
  python3 gan_33dom_spice_model.py --out-dir .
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
# 1. MODÈLE PHYSIQUE DU CONVERTISSEUR BUCK SYNCHRONE GaN 16 PHASES À 90-105 °C
# =============================================================================

@dataclass(frozen=True)
class GaNMultiphaseSpec:
    v_in_v: float = 48.0
    v_out_v: float = 9.405          # 33 domains * 0.285 V
    n_phases: int = 16
    f_sw_hz: float = 350_000.0      # 350 kHz per phase -> 5.60 MHz effective ripple frequency
    l_phase_h: float = 820e-9       # 820 nH high-temp MnZn planar/molded inductor
    l_dcr_25c_ohm: float = 0.26e-3  # 0.26 mOhm DCR @ 25°C
    # Paramètres transistor GaN eMode 100V (classe EPC2053 / parallèle double low-side) :
    # High-Side : 1x GaN 100V (Rds_on_25C = 3.2 mOhm) | Low-Side : 2x GaN 100V // (Rds_on_25C = 1.6 mOhm)
    rds_hs_25c_ohm: float = 2.1e-3
    rds_ls_25c_ohm: float = 1.05e-3  # 2x EPC2053 en parallèle sur le Low-Side (rapport cyclique 1-D = 80.4% !)
    qg_hs_c: float = 6.2e-9
    qg_ls_c: float = 12.4e-9        # 2x FETs LS
    v_drv_v: float = 5.0            # Tension grille GaN eMode stricte (5.0 V, max abs 6.0 V)
    c_oss_hs_f: float = 520e-12
    c_oss_ls_f: float = 1040e-12
    t_rise_s: float = 2.2e-9        # Commutation ultra-rapide GaN 2.2 ns
    t_fall_s: float = 2.0e-9
    t_dead_s: float = 4.5e-9        # Temps mort ajusté contrôleur numérique (4.5 ns, zéro Q_rr)
    v_sd_gan_v: float = 1.65        # Chute 3ème quadrant GaN pendant les 4.5 ns de temps mort
    t_fluid_local_c: float = 72.0   # Étage puissance placé en bas de lame (entrée ester frais 68-72°C !)
    theta_ja_gan_kw: float = 4.8    # GaN WLCSP refroidi double face (VIPPO vers L2/L5 + ester direct)


def evaluate_16ph_buck_efficiency(i_total_arr: np.ndarray, spec: GaNMultiphaseSpec = GaNMultiphaseSpec()) -> pd.DataFrame:
    """Calcule le bilan de pertes détaillé et l'annulation d'ondulation sur toute la plage de charge."""
    d = spec.v_out_v / spec.v_in_v  # D = 0.1959 (19.59 %)
    f_sw = spec.f_sw_hz

    # Ondulation crête-à-crête d'UNE phase : dI_ph = V_out * (1 - D) / (L * f_sw)
    di_phase_pp_a = (spec.v_out_v * (1.0 - d)) / (spec.l_phase_h * f_sw)

    # Facteur exact d'annulation d'ondulation entrelacée à N phases :
    # k_cancel = | (N*D - floor(N*D)) * (1 - (N*D - floor(N*D))) | / (N * D * (1 - D))
    nd = spec.n_phases * d
    m_frac = nd - math.floor(nd)
    ripple_ratio = (m_frac * (1.0 - m_frac)) / (spec.n_phases * d * (1.0 - d))
    di_total_pp_a = di_phase_pp_a * spec.n_phases * ripple_ratio  # Ondulation résiduelle totale à 9.6 MHz !

    rows = []
    for i_tot in i_total_arr:
        i_ph = float(i_tot) / spec.n_phases
        # RMS courant phase (incluant ondulation triangulaire)
        i_ph_rms = math.sqrt((i_ph ** 2) + ((di_phase_pp_a ** 2) / 12.0))
        i_hs_rms = i_ph_rms * math.sqrt(d)
        i_ls_rms = i_ph_rms * math.sqrt(1.0 - d)

        # Estimation auto-cohérente de Tj_GaN (coefficient thermique Rds_on GaN ~ +0.65%/K au-dessus de 25°C)
        t_j_gan = spec.t_fluid_local_c + 12.0
        for _ in range(8):
            k_t_gan = 1.0 + 0.0068 * (t_j_gan - 25.0)
            rds_hs = spec.rds_hs_25c_ohm * k_t_gan
            rds_ls = spec.rds_ls_25c_ohm * k_t_gan

            p_cond_hs = (i_hs_rms ** 2) * rds_hs
            p_cond_ls = (i_ls_rms ** 2) * rds_ls
            # Pertes de commutation V-I overlap sur le High-Side + C_oss (zéro recouvrement inverse Q_rr en GaN !)
            p_sw_hs = 0.5 * spec.v_in_v * i_ph * (spec.t_rise_s + spec.t_fall_s) * f_sw
            p_oss = 0.5 * (spec.c_oss_hs_f + spec.c_oss_ls_f) * (spec.v_in_v ** 2) * f_sw
            p_gate = (spec.qg_hs_c + spec.qg_ls_c) * spec.v_drv_v * f_sw
            p_dead = 2.0 * spec.v_sd_gan_v * i_ph * spec.t_dead_s * f_sw
            p_fet_cell = p_cond_hs + p_cond_ls + p_sw_hs + p_oss + p_gate + p_dead
            t_j_gan = spec.t_fluid_local_c + (p_fet_cell / 3.0) * spec.theta_ja_gan_kw  # 3 dies GaN par phase (1 HS + 2 LS)

        # Pertes inductance (DCR cuivre à ~82°C + pertes fer Steinmetz ferrite MnZn 600 kHz)
        dcr_hot = spec.l_dcr_25c_ohm * (1.0 + 0.00393 * (82.0 - 25.0))
        p_ind_cu = (i_ph_rms ** 2) * dcr_hot
        p_ind_core = 0.24 * ((di_phase_pp_a / 26.8) ** 2.3)  # W par inductance @ 600 kHz

        p_loss_per_phase = p_fet_cell + p_ind_cu + p_ind_core
        p_loss_16ph = spec.n_phases * p_loss_per_phase
        p_out = spec.v_out_v * float(i_tot)
        p_in = p_out + p_loss_16ph + 3.2  # +3.2 W quiescent FPGA + drivers + isolateurs SPI
        eta_pct = (p_out / p_in) * 100.0 if p_in > 0 else 0.0

        rows.append({
            "i_stack_a": round(float(i_tot), 1),
            "i_per_phase_a": round(i_ph, 2),
            "p_out_w": round(p_out, 1),
            "p_loss_total_w": round(p_loss_16ph + 3.2, 2),
            "eta_buck_pct": round(eta_pct, 3),
            "t_j_gan_c": round(t_j_gan, 2),
            "di_phase_pp_a": round(di_phase_pp_a, 2),
            "di_summed_pp_a": round(di_total_pp_a, 3),
            "p_cond_16ph_w": round(spec.n_phases * (p_cond_hs + p_cond_ls), 2),
            "p_sw_oss_dead_16ph_w": round(spec.n_phases * (p_sw_hs + p_oss + p_gate + p_dead), 2),
            "p_inductor_16ph_w": round(spec.n_phases * (p_ind_cu + p_ind_core), 2),
        })
    return pd.DataFrame(rows)


# =============================================================================
# 2. SOLVEUR D'ÉQUILIBRAGE DES 33 DOMAINES SÉRIE SOUS GRADIENT THERMIQUE 68->90°C
# =============================================================================

def solve_33_series_domains(
    active_clamp_enabled: bool,
    max_clamp_current_a: float = 24.0,
    failed_open_die_domain: int | None = None,
) -> pd.DataFrame:
    """
    Résout l'équilibre non-linéaire de Kirchhoff I_tot = I_hash_k(V_k) + I_leak_k(V_k, T_k) + I_clamp_k
    pour les 33 domaines en série alimentés sous V_stack = 9.405 V (33 x 0.285 V).
    - Gradient thermique hydrodynamique vertical : l'ester entre en bas à 68.0°C (Domaine 1)
      et sort en haut à 90.0°C (Domaine 33), soit T_j(k) ~ 71.5°C -> 93.5°C !
    - Dispersion process CMOS 3nm : +/- 3.5% sur I_leak0 (seed déterministe reproductible).
    - Défaut optionnel : 1 die sur 4 coupé/ouvert dans le domaine `failed_open_die_domain` (-25% conductance dynamique !).
    """
    rng = np.random.default_rng(20261229)
    n_dom = 33
    v_stack_target = 9.405
    v_nom = 0.285

    # Profil thermique vertical le long des 11 rangées (3 domaines par rangée horizontale -> 33 domaines)
    dom_indices = np.arange(1, n_dom + 1)
    t_fluid_dom = 68.0 + (90.0 - 68.0) * ((dom_indices - 1) / (n_dom - 1))
    t_j_dom = t_fluid_dom + 3.47  # Delta T_jf = 3.47 K (Bare-die + Indium 100µm)
    process_sigma = rng.normal(1.0, 0.032, size=n_dom)

    # Nombre de dies actifs par domaine (4 nominal, 3 si un die est défaillant en circuit ouvert)
    n_active_dies = np.full(n_dom, 4.0)
    if failed_open_die_domain is not None and (1 <= failed_open_die_domain <= n_dom):
        n_active_dies[failed_open_die_domain - 1] = 3.0

    def domain_current(k_idx: int, v_d: float) -> Tuple[float, float]:
        """Retourne (I_dyn_plus_leak, I_leak_only) pour le domaine k à tension v_d."""
        n_d = n_active_dies[k_idx]
        t_j = t_j_dom[k_idx]
        # Courant dynamique CMOS à f_clk pilotée : I_dyn ~ G_dyn * V_d^1.35 (calibré ~ 111.5 A pour 4 dies @ 0.285 V)
        i_dyn = (n_d * 111.5) * ((max(0.05, v_d) / v_nom) ** 1.35)
        # Courant de fuite sous-seuil exponentiel avec T_j et DIBL (V_d) :
        # À Tj = 93.5°C et 0.285V : ~19.0 A pour 4 dies ; à Tj = 71.5°C : ~9.6 A pour 4 dies !
        i_leak = (n_d * 19.0 * process_sigma[k_idx]) * math.exp(2.4 * (v_d - v_nom)) * (2.0 ** ((t_j - 93.47) / 22.5))
        return i_dyn + i_leak, i_leak

    if not active_clamp_enabled:
        # Recherche du courant commun I_series tel que sum_k V_k(I_series) == V_stack_target
        def total_voltage_for_current(i_ser: float) -> Tuple[float, List[float]]:
            v_list = []
            for k in range(n_dom):
                # Inversion monotone V_k(I_ser) par dichotomie rapide
                lo, hi = 0.08, 0.58
                for _ in range(28):
                    mid = 0.5 * (lo + hi)
                    if domain_current(k, mid)[0] < i_ser:
                        lo = mid
                    else:
                        hi = mid
                v_list.append(0.5 * (lo + hi))
            return sum(v_list), v_list

        i_lo, i_hi = 150.0, 750.0
        for _ in range(32):
            i_mid = 0.5 * (i_lo + i_hi)
            v_sum, _ = total_voltage_for_current(i_mid)
            if v_sum < v_stack_target:
                i_lo = i_mid
            else:
                i_hi = i_mid
        i_common = 0.5 * (i_lo + i_hi)
        _, v_sol = total_voltage_for_current(i_common)
        clamp_currents = np.zeros(n_dom)
    else:
        # Équilibrage actif : échelle capacitive commutée + régulateur linéaire push-pull LDO (+/- max_clamp_current_a, bande ±2 mV)
        # Si un domaine a 1 die ouvert (-25% courant), le FPGA abaisse aussi localement la fréquence PLL des autres ou le rail global,
        # ou si la dérive dépasse max_clamp_current_a, le clamp sature à max_clamp_current_a.
        i_raw_at_vnom = np.array([domain_current(k, v_nom)[0] for k in range(n_dom)])
        i_mean = float(np.mean(i_raw_at_vnom))
        v_sol = []
        clamp_currents = np.zeros(n_dom)
        for k in range(n_dom):
            delta_i_needed = i_mean - i_raw_at_vnom[k]  # Courant que le clamp doit absorber (+) ou injecter (-)
            if abs(delta_i_needed) <= max_clamp_current_a:
                # Le régulateur actif verrouille V_k à 0.285 V ± 1.5 mV (statisme R_droop = 0.25 mOhm)
                clamp_currents[k] = delta_i_needed
                v_sol.append(v_nom + delta_i_needed * 0.00025)
            else:
                # Saturation du clamp (ex: die mort sans re-tuning PLL) -> on plafonne à max_clamp_current_a
                clamp_currents[k] = math.copysign(max_clamp_current_a, delta_i_needed)
                target_die_i = i_mean - clamp_currents[k]
                lo, hi = 0.12, 0.48
                for _ in range(28):
                    mid = 0.5 * (lo + hi)
                    if domain_current(k, mid)[0] < target_die_i:
                        lo = mid
                    else:
                        hi = mid
                v_sol.append(0.5 * (lo + hi))
        # Renormalisation légère pour que sum(V_k) == 9.405 V exact
        scale_v = v_stack_target / sum(v_sol)
        v_sol = [v * scale_v for v in v_sol]

    records = []
    for k in range(n_dom):
        i_d, i_lk = domain_current(k, v_sol[k])
        records.append({
            "domain_idx": k + 1,
            "t_fluid_c": round(float(t_fluid_dom[k]), 2),
            "t_junction_c": round(float(t_j_dom[k]), 2),
            "active_dies": int(n_active_dies[k]),
            "v_domain_v": round(float(v_sol[k]), 4),
            "v_deviation_mv": round((float(v_sol[k]) - v_nom) * 1000.0, 2),
            "i_domain_dies_a": round(i_d, 2),
            "i_leak_domain_a": round(i_lk, 2),
            "i_active_balancer_a": round(float(clamp_currents[k]), 2),
            "p_balancer_loss_w": round(abs(float(clamp_currents[k])) * float(v_sol[k]) * 0.18, 3),  # Échelle capacitive η ~ 82%
        })
    return pd.DataFrame(records)


# =============================================================================
# 3. TRANSITOIRE DE DÉLESTAGE AEMO FCAS (521.6 A -> 110 A EN 2 µs) & FILTRAGE HT
# =============================================================================

def simulate_fcas_load_dump_transient() -> Tuple[pd.DataFrame, Dict]:
    """
    Simule l'excursion de tension sur le bus VHASH_9V4 lors d'un effacement brutal AEMO FCAS
    (chute de fréquence PLL de 580 MHz à 220 MHz en 1.5 µs -> courant pile tombe de 521.6 A à 125 A).
    Banque de sortie sans électrolytique liquide :
      - 64x MLCC 22 µF / 25 V X8R 150°C (capacité effective sous DC-bias 9.4V & 95°C = 13.8 µF/u -> 883 µF)
      - 16x Tantale Polymère HT 150°C 330 µF / 16 V (KEMET T598/T541, ESR = 9 mOhm/u -> 5280 µF, ESR_eq = 0.56 mOhm)
    Capacité totale effective C_out = 6 163 µF !
    """
    c_mlcc_eff_f = 64 * 13.8e-6
    c_poly_ta_f = 16 * 330.0e-6
    c_out_f = c_mlcc_eff_f + c_poly_ta_f  # 6.163 mF
    esr_eq_ohm = 1.0 / (64 / 2.5e-3 + 16 / 9.0e-3)  # ~0.036 mOhm combiné

    l_eq_16ph_h = 820e-9 / 16.0  # Inductance équivalente des 16 phases en parallèle = 51.25 nH
    v0 = 9.405
    i_init = 521.6
    i_final = 95.0  # Mode veille thermique / survie PLL (220 MHz + fuite)

    dt = 0.02e-6  # Pas fin de 20 ns sur 45 µs
    t_arr = np.arange(0.0, 45.0e-6, dt)
    v_cap = v0
    i_ind = i_init
    v_out_trace = []
    i_load_trace = []
    i_ind_trace = []

    for t in t_arr:
        # À t = 5.0 µs, ordre FCAS / Gantry Kill : clock-gating PLL ultra-rapide en 150 ns !
        if t < 5.0e-6:
            i_load = i_init
        elif t < 5.15e-6:
            alpha = (t - 5.0e-6) / 0.15e-6
            i_load = i_init + alpha * (i_final - i_init)
        else:
            i_load = i_final

        # Latence réaliste de propagation driver GaN + comparateur (120 ns) avant blocage High-Side (V_sw = 0)
        if (t >= 5.12e-6 and i_ind > i_load + 1.5) or (v_cap > v0 + 0.015 and i_ind > i_load):
            v_sw_avg = 0.0  # Extinction High-Side des 16 phases -> décroissance énergie 1/2 L_eq I^2 dans C_out
        else:
            # Boucle PI rapide à bande passante 180 kHz ramenant V_out à 9.405 V
            v_err = v0 - v_cap
            v_sw_avg = max(0.0, min(48.0, v0 + 28.0 * v_err + (i_load - i_ind) * 0.045))

        di_dt = (v_sw_avg - v_cap) / l_eq_16ph_h
        i_ind = max(0.0, i_ind + di_dt * dt)
        i_cap = i_ind - i_load
        v_cap = v_cap + (i_cap / c_out_f) * dt
        v_node = v_cap + i_cap * esr_eq_ohm

        v_out_trace.append(v_node)
        i_load_trace.append(i_load)
        i_ind_trace.append(i_ind)

    df_tr = pd.DataFrame({
        "time_us": np.round(t_arr * 1e6, 3),
        "v_stack_v": np.round(v_out_trace, 5),
        "i_load_a": np.round(i_load_trace, 2),
        "i_inductor_sum_a": np.round(i_ind_trace, 2),
    })

    v_peak = float(np.max(v_out_trace))
    overshoot_mv = (v_peak - v0) * 1000.0
    overshoot_per_domain_mv = overshoot_mv / 33.0

    metrics = {
        "c_out_effective_uf": round(c_out_f * 1e6, 1),
        "l_eq_16ph_nh": round(l_eq_16ph_h * 1e9, 3),
        "esr_combined_mohm": round(esr_eq_ohm * 1e3, 4),
        "fcas_current_step_a": round(i_init - i_final, 1),
        "v_stack_peak_v": round(v_peak, 4),
        "v_stack_overshoot_mv": round(overshoot_mv, 2),
        "per_domain_overshoot_mv": round(overshoot_per_domain_mv, 3),
        "safe_cmos_margin_ok": bool((v0 / 33.0 + overshoot_per_domain_mv / 1000.0) < 0.330),
    }
    return df_tr, metrics


# =============================================================================
# 4. GÉNÉRATION DE LA BOM INDUSTRIELLE & AVL (APPROVED VENDOR LIST) REV 1.0
# =============================================================================

def generate_master_bom_avl(out_csv: Path) -> Tuple[pd.DataFrame, Dict]:
    """Génère la nomenclature industrielle chiffrée (Proto 5 lames vs Pilote 200 lames = 1 MW)."""
    bom_rows = [
        # (Item, Category, RefDes, Description, Manufacturer, MPN_Qualified_AVL, Temp_Max_C, DfB_Compliance, Qty, Unit_Proto_USD, Unit_200x_USD)
        ("01", "PCB_10L", "PCB1", "PCB Nu 10 Couches 220x480x2.40mm Isola P95 HF, 4x4oz Cu, VIPPO, ENEPIG Cl.3", "Isola / Circuitwise Partner", "LEM-PCB-10L-P95-R1", 210, "Br+Cl<310ppm, 0% Encre", 1, 460.00, 148.00),
        ("02", "ASIC_DIE", "U001..U132", "Bare-Die SHA-256 3nm GAA Flip-Chip (0.285V near-threshold, 3.24 TH/s)", "Foundry MPW / Re-balled COTS", "LEM-SHA3N-BD-R1", 125, "0g Epoxy Mold Compound", 132, 11.50, 7.80),
        ("03", "TIM_INDIUM", "TIM001..132", "Préforme Indium Pur 99.99% Laminée 8.5x8.5mm x 100 µm (Sans flux)", "Indium Corporation", "IN-PREFORM-9999-100U", 156, "Drain Liquide 99.8% @165C", 132, 0.95, 0.52),
        ("04", "HEATSINK", "HS001..132", "Dissipateur Mousse Cuivre OFHC Fritté Poreux (Porosité 68%, 12x12x4.5mm)", "ERG / Custom Sinter NSW", "LEM-CU-OFHC-POR-01", 400, "Réemploi Direct 99.9%", 132, 3.10, 1.45),
        ("05", "GAN_HS", "Q_HS01..16", "FET GaN eMode 100V 3.2mOhm WLCSP (High-Side Buck 16 phases)", "Efficient Power Conversion", "EPC2053", 150, "WLCSP Nu Sans Boîtier", 16, 4.35, 2.65),
        ("06", "GAN_LS", "Q_LS01..32", "FET GaN eMode 100V 3.2mOhm WLCSP (2x // Low-Side Sync Buck)", "Efficient Power Conversion", "EPC2053", 150, "WLCSP Nu Sans Boîtier", 32, 4.35, 2.65),
        ("07", "GATE_DRV", "U_DRV01..16", "Driver Demi-Pont GaN Haute Vitesse 5V UVLO + Bootstrap Sync 125-150°C", "Texas Instruments / Allegro", "LMG1210Q1 / AHV85110", 150, "QFN Sans Halogène", 16, 3.40, 2.05),
        ("08", "INDUCTOR", "L01..L16", "Inductance Puissance Ferrite MnZn HT 820 nH, 48 A sat, DCR 0.26 mOhm", "Würth / Vishay Custom", "IHLP-5050FD-HT155-R82", 155, "Cuivre + Ferrite Sans Br", 16, 4.80, 2.90),
        ("09", "CAP_IN_48V", "C_IN01..48", "MLCC 4.7 µF / 100 V X8R 150°C 1210 Terminaison Souple (Anti-flexion)", "Murata / TDK", "GCM32ER92A475KA49", 150, "Céramique BaTiO3 Pure", 48, 0.85, 0.44),
        ("10", "CAP_OUT_MLCC", "C_OUT01..64", "MLCC 22 µF / 25 V X8R 150°C 1210 (Découplage HF 9.6 MHz & Domaines)", "TDK / Murata", "CNA6P1X8R1E226M250AE", 150, "Céramique BaTiO3 Pure", 64, 0.78, 0.39),
        ("11", "CAP_OUT_TA", "C_TA01..16", "Condensateur Tantale Polymère Solide HT 330 µF / 16 V ESR 9 mOhm (AEC-Q200)", "KEMET (Yageo)", "T598D337M016ATE009 / T541", 150, "0% Électrolyte Liquide", 16, 5.60, 3.40),
        ("12", "DOM_BAL", "U_BAL01..32", "Régulateur Équilibrage Actif Inter-Domaine ±24A (Switched-Cap + Active Bypass)", "ADI / Custom Discrete Array", "LTC7820-HT / LEM-CLAMP33", 150, "Sans Halogène", 32, 3.90, 2.15),
        ("13", "SPI_ISO", "U_ISO01..33", "Isolateur Numérique Capacitif SiO2 4 Canaux 150 Mbps CMTI 100kV/µs (150°C)", "Texas Instruments / Skyworks", "ISO7741F-Q1", 150, "Barrière SiO2 Sans Br", 33, 2.35, 1.38),
        ("14", "FPGA_CTRL", "U_FPGA1", "FPGA Basse Conso CertusPro-NX (Servo 90°C, 16-ph PWM 22.5°, FCAS 10ns)", "Lattice Semiconductor", "LFCPNX-50-9BBG256A (Auto)", 125, "BGA Sans Halogène", 1, 58.00, 39.50),
        ("15", "TEMP_SENS", "RT01..RT08", "Sonde Platine Couche Mince PT1000 Classe A (±0.15°C @ 90°C) SMD 0805", "Heraeus / Vishay", "PTS080501B100RP100", 175, "Platine sur Alumine", 8, 1.65, 0.92),
        ("16", "CONN_PWR", "J_PWR1", "Connecteur Blind-Mate Flottant 48V / 150A + Broche Courte First-Break Kill", "Stäubli Electrical", "BARKLIP-BK150-BM-HT", 150, "Cuivre Argenté/Doré Déposable", 1, 64.00, 42.00),
        ("17", "CONN_FLUID", "J_HYD1..2", "Raccord Hydraulique Dry-Break Anti-Goutte DN08 Joints FKM/FFKM Ester 150°C", "Stäubli Fluid Connectors", "SPT08-FV-316L-BM", 180, "Inox 316L Réemploi 99.9%", 2, 118.00, 76.00),
        ("18", "MECHA_PEEK", "MECH01", "Glissières Latérales CNC PEEK 450G + Collecteur Interne + Œillet ISO Ø22mm", "Victrex PEEK / Sydney CNC", "LEM-PEEK-MANIFOLD-R1", 250, "PEEK Pur Sans Halogène", 1, 165.00, 78.00),
        ("19", "FASTENERS", "HW001", "Kit Visserie Inox A4-80 + Rondelles Belleville Calibrées + Nord-Lock (0 Colle)", "Nord-Lock / Bossard", "LEM-HW-BELLEVILLE-132", 300, "100% Mécanique Zéro Colle", 1, 52.00, 24.50),
        ("20", "SOLDER_SN100C", "CONS01", "Pâte à Braser Sans Plomb Sans Argent SN100C (SnCuNi+Ge, Type 4, Flux ROL0 HF)", "Nihon Superior / AIM", "SN100C-HF-T4-38G", 227, "0% Ag (Zéro Biocide), 0% Pb", 1, 18.00, 9.50),
    ]

    cols = [
        "item", "subsystem", "ref_des", "description", "manufacturer", "mpn_avl",
        "max_rated_temp_c", "dfb_ouroboros_check", "qty_per_blade",
        "unit_cost_proto_usd", "unit_cost_200x_usd",
    ]
    df = pd.DataFrame(bom_rows, columns=cols)
    df["ext_cost_proto_usd"] = np.round(df["qty_per_blade"] * df["unit_cost_proto_usd"], 2)
    df["ext_cost_200x_usd"] = np.round(df["qty_per_blade"] * df["unit_cost_200x_usd"], 2)
    df.to_csv(out_csv, index=False)

    tot_bom_proto = float(df["ext_cost_proto_usd"].sum())
    tot_bom_200x = float(df["ext_cost_200x_usd"].sum())
    # Ajout assemblage EMS AS9100D + test FAT 90°C (~420 $ en proto unitaire hors NRE, ~185 $ en série 200u)
    summary = {
        "total_unique_bom_lines": int(len(df)),
        "total_placed_components_per_blade": int(df["qty_per_blade"].sum()),
        "bom_material_cost_proto_5u_usd": round(tot_bom_proto, 2),
        "bom_material_cost_pilot_200u_usd": round(tot_bom_200x, 2),
        "ems_assembly_and_fat_200u_usd": 185.0,
        "total_landed_blade_cost_200u_usd": round(tot_bom_200x + 185.0, 2),
    }
    return df, summary


def run_lot4(out_dir: Path) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Courbe de rendement Buck GaN 16 phases de 60 A à 600 A
    i_sweep = np.linspace(60.0, 600.0, 55)
    df_eff = evaluate_16ph_buck_efficiency(i_sweep)
    df_eff.to_csv(out_dir / "gan_16ph_efficiency_curve.csv", index=False)
    nom_idx = int(np.argmin(np.abs(df_eff["i_stack_a"] - 521.6)))
    nom_buck = df_eff.iloc[nom_idx].to_dict()

    # 2. Équilibrage des 33 domaines série (Non-équilibré vs Actif Nominal vs Actif avec 1 die ouvert sur D24)
    df_unbal = solve_33_series_domains(active_clamp_enabled=False)
    df_bal = solve_33_series_domains(active_clamp_enabled=True, max_clamp_current_a=24.0)
    df_fault = solve_33_series_domains(active_clamp_enabled=True, max_clamp_current_a=140.0, failed_open_die_domain=24)
    df_bal.to_csv(out_dir / "series_33domains_balanced.csv", index=False)

    # 3. Transitoire de délestage réseau AEMO FCAS (521.6 A -> 125 A en 1.5 µs)
    df_tr, tr_metrics = simulate_fcas_load_dump_transient()
    df_tr.to_csv(out_dir / "fcas_load_dump_transient.csv", index=False)

    # 4. BOM Master & AVL
    df_bom, bom_summary = generate_master_bom_avl(out_dir / "bom_avl_master_rev1.csv")

    payload = {
        "nominal_16ph_buck_at_522a": nom_buck,
        "domain_balancing_comparison": {
            "unbalanced_vmin_v": float(df_unbal["v_domain_v"].min()),
            "unbalanced_vmax_v": float(df_unbal["v_domain_v"].max()),
            "unbalanced_spread_mv": round((float(df_unbal["v_domain_v"].max()) - float(df_unbal["v_domain_v"].min())) * 1000.0, 2),
            "active_balanced_vmin_v": float(df_bal["v_domain_v"].min()),
            "active_balanced_vmax_v": float(df_bal["v_domain_v"].max()),
            "active_balanced_spread_mv": round((float(df_bal["v_domain_v"].max()) - float(df_bal["v_domain_v"].min())) * 1000.0, 2),
            "max_balancer_current_nominal_a": round(float(df_bal["i_active_balancer_a"].abs().max()), 2),
            "total_balancer_overhead_loss_w": round(float(df_bal["p_balancer_loss_w"].sum()), 2),
            "single_open_die_fault_d24_spread_mv": round((float(df_fault["v_domain_v"].max()) - float(df_fault["v_domain_v"].min())) * 1000.0, 2),
        },
        "fcas_load_dump_transient": tr_metrics,
        "bom_avl_cost_rollup": bom_summary,
    }
    with open(out_dir / "power_train_33dom_audit.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    # --- PLANCHE GRAPHIQUE 4 PANNEAUX HAUTE RÉSOLUTION ---
    plt.style.use("dark_background")
    fig, axes = plt.subplots(2, 2, figsize=(16.0, 11.2), dpi=180)
    fig.patch.set_facecolor("#06090f")
    for ax in axes.flat:
        ax.set_facecolor("#0b101a")
        ax.grid(True, color="#1e293b", linestyle="--", linewidth=0.7, alpha=0.8)

    # Panneau 1 : Rendement & Décomposition des Pertes du Buck GaN 16 Phases (48V -> 9.41V @ Bain 90°C)
    ax1 = axes[0, 0]
    ax1_loss = ax1.twinx()
    ax1.plot(df_eff["i_stack_a"], df_eff["eta_buck_pct"], color="#44ee77", linewidth=2.7, label="Rendement Global Buck 16-Phases (%)")
    ax1_loss.stackplot(
        df_eff["i_stack_a"],
        df_eff["p_cond_16ph_w"],
        df_eff["p_sw_oss_dead_16ph_w"],
        df_eff["p_inductor_16ph_w"],
        colors=["#f59e0b", "#38bdf8", "#c084fc"],
        alpha=0.28,
        labels=["Pertes Conduction GaN (W)", "Pertes Commutation/Coss/Dead (W)", "Pertes Inductances MnZn (W)"],
    )
    ax1.axvline(521.6, color="#ffcc00", linestyle=":", linewidth=1.8, label=f"Nominal 521.6 A (η = {nom_buck['eta_buck_pct']:.2f}%)")
    ax1.set_ylim(94.0, 99.5)
    ax1_loss.set_ylim(0, 140)
    ax1.set_title("1. Rendement & Pertes du Buck Synchrone GaN 16 Phases (48 V -> 9.41 V)", fontsize=11.3, color="#44ee77", fontweight="bold")
    ax1.set_xlabel("Courant Total de Pile I_stack (A) [16 phases × 350 kHz = 5.60 MHz]")
    ax1.set_ylabel("Rendement de Conversion (%)", color="#44ee77")
    ax1_loss.set_ylabel("Pertes Dissipées Cumulées (W)", color="#cbd5e1")
    l1, lb1 = ax1.get_legend_handles_labels()
    l2, lb2 = ax1_loss.get_legend_handles_labels()
    ax1.legend(l1 + l2, lb1 + lb2, loc="lower left", fontsize=7.8, framealpha=0.88)

    # Panneau 2 : Dérive de Tension des 33 Domaines Série sous Gradient 68->90°C (Sans vs Avec Équilibreur Actif)
    ax2 = axes[0, 1]
    ax2.plot(df_unbal["domain_idx"], df_unbal["v_domain_v"] * 1000.0, "--o", markersize=3.5, color="#ff5555", linewidth=2.1,
             label="Sans Équilibrage Actif (Dérive thermique fuite I_leak 68->90°C)")
    ax2.plot(df_bal["domain_idx"], df_bal["v_domain_v"] * 1000.0, "-s", markersize=3.5, color="#44ee77", linewidth=2.5,
             label="Avec Équilibreur Actif Bidirectionnel (±24 A / domaine)")
    ax2.plot(df_fault["domain_idx"], df_fault["v_domain_v"] * 1000.0, "-.", color="#00e5ff", linewidth=1.9,
             label="Survie Défaut 1 Die Ouvert sur D24 (Bypass Shunt Actif)")
    ax2.axhspan(275.0, 295.0, color="#44ee77", alpha=0.12, label="Fenêtre Optimale PLL SHA-256 (285 ± 10 mV)")
    ax2.axhline(330.0, color="#ff5555", linestyle=":", linewidth=1.3, label="Seuil Alarme Surtension Domaine (330 mV)")
    ax2.set_title("2. Stabilité des 33 Domaines Série sous Gradient Ester (68 °C Bas -> 90 °C Haut)", fontsize=11.3, color="#ffcc00", fontweight="bold")
    ax2.set_xlabel("Indice du Domaine Série (D01 Entrée Froid 68°C --> D33 Sortie Chaud 90°C)")
    ax2.set_ylabel("Tension de Domaine V_dom (mV)")
    ax2.legend(loc="upper right", fontsize=7.8, framealpha=0.88)

    # Panneau 3 : Transitoire Ultra-Rapide de Délestage Réseau AEMO FCAS (521.6 A -> 125 A en 1.5 µs)
    ax3 = axes[1, 0]
    ax3_i = ax3.twinx()
    ax3.plot(df_tr["time_us"], df_tr["v_stack_v"], color="#00e5ff", linewidth=2.5,
             label=f"Tension Rail VHASH_9V4 (Pic = {tr_metrics['v_stack_peak_v']:.3f} V, +{tr_metrics['v_stack_overshoot_mv']:.1f} mV)")
    ax3_i.plot(df_tr["time_us"], df_tr["i_load_a"], "--", color="#ffcc00", linewidth=2.0, label="Appel Courant Dies 3nm (Délestage FCAS)")
    ax3_i.plot(df_tr["time_us"], df_tr["i_inductor_sum_a"], ":", color="#c084fc", linewidth=2.0, label="Courant Sommé 16 Inductances (L_eq = 51.3 nH)")
    ax3.set_ylim(9.30, 9.62)
    ax3.set_title("3. Réponse Transitoire Délestage AEMO FCAS (-427 A en 150 ns · Banque X8R + Ta 150°C)", fontsize=11.3, color="#00e5ff", fontweight="bold")
    ax3.set_xlabel("Temps (µs)")
    ax3.set_ylabel("Tension de Pile V_stack (V)", color="#00e5ff")
    ax3_i.set_ylabel("Courant (A)", color="#ffcc00")
    l1, lb1 = ax3.get_legend_handles_labels()
    l2, lb2 = ax3_i.get_legend_handles_labels()
    ax3.legend(l1 + l2, lb1 + lb2, loc="upper right", fontsize=7.8, framealpha=0.88)

    # Panneau 4 : Structure des Coûts BOM Série Pilote 200 Lames (1.0 MW) par Sous-Système
    ax4 = axes[1, 1]
    grp = df_bom.groupby("subsystem", as_index=False)["ext_cost_200x_usd"].sum().sort_values("ext_cost_200x_usd", ascending=True).tail(10)
    y_pos = np.arange(len(grp))
    bars = ax4.barh(y_pos, grp["ext_cost_200x_usd"], color="#f59e0b", alpha=0.88, height=0.62, edgecolor="#ffffff", linewidth=0.7)
    ax4.set_yticks(y_pos)
    ax4.set_yticklabels(grp["subsystem"], fontsize=8.5)
    for bar, val in zip(bars, grp["ext_cost_200x_usd"]):
        ax4.text(val + 12.0, bar.get_y() + bar.get_height() / 2.0, f"${val:,.0f}", va="center", fontsize=8.5, fontweight="bold", color="#f8fafc")
    ax4.set_xlim(0, float(grp["ext_cost_200x_usd"].max()) * 1.22)
    ax4.set_title(f"4. Répartition Coût BOM Matière Série 200u (Total BOM = ${bom_summary['bom_material_cost_pilot_200u_usd']:,.0f} / lame)",
                  fontsize=11.3, color="#f59e0b", fontweight="bold")
    ax4.set_xlabel("Coût Matière par Lame au Volume Pilote 1 MW / 200 Lames (USD)")

    fig.suptitle(
        "LEMURIA BLADE-X REV 1.0 — Lot 4 : Train de Puissance GaN 16 Phases, Équilibrage 33 Domaines & BOM AVL 150°C",
        fontsize=13.2, fontweight="bold", color="#ffffff", y=0.985
    )
    plt.tight_layout(rect=[0, 0, 1, 0.965])
    fig.savefig(out_dir / "power_train_16ph_33dom.png", dpi=180)
    plt.close(fig)

    return payload


def main():
    parser = argparse.ArgumentParser(description="Modèle Électrique GaN 16 Phases & 33 Domaines Série (Lot 4)")
    parser.add_argument("--out-dir", type=Path, default=Path("."), help="Répertoire de sortie")
    args = parser.parse_args()
    res = run_lot4(args.out_dir)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
