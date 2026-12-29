#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
PROJET HAIL MARY — PIPELINE D'EXPLORATION AUTOMATISÉE GNoME (DeepMind) & MP-API
================================================================================
Dossier cible : experiments/hailmary_materials/
Criblage haut débit (554 054 cristaux GNoME PBE + recalculs méta-GGA r2SCAN)
pour les 5 sous-systèmes critiques de la Soucoupe Cristalline & au Thorium :

  1. Z4_RAD_HARD_COMPUTE    : Semi-conducteurs large gap durcis aux radiations
                              (référence HailMary : 4H-SiC / GaN, bain 150-350 °C)
  2. Z8_UHTC_MHD_RIM        : Céramiques ultra-réfractaires d'aérocapture MHD
                              (référence HailMary : ZrB2-SiC / W-ZrC)
  3. Z6_OPTICAL_5D_SAPPHIRE : Cristaux optiques anisotropes pour mémoire 5D & dômes
                              (référence HailMary : Quartz SiO2 5D / Saphir Al2O3)
  4. Z6_PIEZO_LAMB_SKIN     : Treillis piézoélectriques non-centrosymétriques
                              (référence HailMary : AlN / Quartz P3_121)
  5. Z2_MSR_SHADOW_SHIELD   : Réfractaires borés/carbures pour bouclier d'ombre MSR
                              (référence HailMary : B4C + 7LiH + W / SiC-FLiBe)

Usage rapide (réutilise automatiquement ./gnome_cache s'il est déjà téléchargé) :
    python3 hailmary_gnome_screener.py

Options avancées :
    python3 hailmary_gnome_screener.py --top-k 15
    MP_API_KEY="votre_cle" python3 hailmary_gnome_screener.py --with-mp-baselines
================================================================================
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd

# URLs publiques officielles du bucket Google Cloud DeepMind GNoME
GNOME_SUMMARY_URL = (
    "https://storage.googleapis.com/gdm_materials_discovery/"
    "gnome_data/stable_materials_summary.csv"
)
GNOME_R2SCAN_URL = (
    "https://storage.googleapis.com/gdm_materials_discovery/"
    "gnome_data/stable_materials_r2scan.csv"
)

# ==============================================================================
# 1. TABLES CRISTALLOGRAPHIQUES & ÉLÉMENTAIRES
# ==============================================================================

# 92 groupes d'espace centrosymétriques (groupes de Laue avec centre d'inversion -1).
# Tout cristal appartenant à ces groupes a un tenseur piézoélectrique nul (d_ijk = 0).
CENTROSYMMETRIC_SPACEGROUPS: Set[int] = {
    2,
    10, 11, 12, 13, 14, 15,
    47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62,
    63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74,
    83, 84, 85, 86, 87, 88,
    123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136,
    137, 138, 139, 140, 141, 142,
    147, 148,
    162, 163, 164, 165, 166, 167,
    175, 176,
    191, 192, 193, 194,
    200, 201, 202, 203, 204, 205, 206,
    221, 222, 223, 224, 225, 226, 227, 228, 229, 230,
}

# 8 groupes d'espace du groupe ponctuel cubique 432 (O) : non-centrosymétriques,
# mais le tenseur piézoélectrique d_ijk s'y annule identiquement par symétrie.
CUBIC_432_NON_PIEZO_SPACEGROUPS: Set[int] = {207, 208, 209, 210, 211, 212, 213, 214}

# Les 130 groupes d'espace autorisant la piézoélectricité (20 classes cristallines)
PIEZO_ACTIVE_SPACEGROUPS: Set[int] = (
    set(range(1, 231)) - CENTROSYMMETRIC_SPACEGROUPS - CUBIC_432_NON_PIEZO_SPACEGROUPS
)

# Éléments radioactifs, très toxiques ou volatils exclus des composants structurels/optiques
EXCLUDED_HAZARD_ELEMENTS: Set[str] = {
    "Tc", "Po", "At", "Rn", "Fr", "Ra", "Ac", "Pa", "U", "Np", "Pu", "Am", "Cm",
    "Hg", "Tl", "Cd", "Pb", "As", "Cl", "Br", "I", "Ne", "Ar", "Kr", "Xe", "Cs", "Rb",
}

# Sous-ensembles chimiques par fonction dans la Soucoupe Hail Mary
RAD_HARD_COVALENT_POOL: Set[str] = {
    "B", "C", "N", "Al", "Si", "P", "Ga", "Ge", "Sc", "Y", "Ti", "Zr", "Mg", "Be", "O",
}
UHTC_REFRACTORY_METALS: Set[str] = {"Zr", "Hf", "Ta", "Nb", "Ti", "W", "Mo", "V", "Cr"}
UHTC_LIGHT_LIGANDS: Set[str] = {"B", "C", "N", "Si"}

OPTICAL_5D_CATIONS: Set[str] = {
    "Si", "Al", "Mg", "Y", "Zr", "Hf", "Sc", "Be", "Li", "Nb", "Ta", "Ga", "Ge", "La", "Lu", "B", "P",
}
OPTICAL_5D_ANIONS: Set[str] = {"O", "N", "F"}

MSR_NEUTRON_ELEMENTS: Set[str] = {"B", "Li"}
MSR_STRUCTURAL_POOL: Set[str] = {
    "B", "C", "Si", "N", "W", "Mo", "Ta", "Zr", "Hf", "Cr", "Ni", "Ti", "Y", "Li",
}


def is_finite_num(val: Any) -> bool:
    """Retourne True uniquement si val est un nombre réel fini (ni NaN, ni +/-inf)."""
    if val is None:
        return False
    try:
        return math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def safe_round(val: Any, ndigits: int = 4) -> Optional[float]:
    """Arrondit proprement un flottant ou retourne None si NaN/Inf (garantit un JSON strict)."""
    if not is_finite_num(val):
        return None
    return round(float(val), ndigits)


def spacegroup_to_crystal_system(sg_num: Any) -> str:
    """Déduit le système cristallin exact à partir du numéro de groupe d'espace (1-230)."""
    if not is_finite_num(sg_num):
        return "unknown"
    sg = int(round(float(sg_num)))
    if 1 <= sg <= 2:
        return "triclinic"
    if 3 <= sg <= 15:
        return "monoclinic"
    if 16 <= sg <= 74:
        return "orthorhombic"
    if 75 <= sg <= 142:
        return "tetragonal"
    if 143 <= sg <= 167:
        return "trigonal"
    if 168 <= sg <= 194:
        return "hexagonal"
    if 195 <= sg <= 230:
        return "cubic"
    return "unknown"


# ==============================================================================
# 2. TÉLÉCHARGEMENT AVEC CACHE, SHA-256 & NORMALISATION ROBUSTE (SANS +/-INF)
# ==============================================================================

def sha256_of_file(path: Path) -> str:
    """Calcule l'empreinte SHA-256 d'un fichier local pour traçabilité scientifique."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_with_progress(url: str, dest: Path) -> Path:
    """Télécharge un fichier public GNoME avec barre de progression et cache local."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1_000_000:
        mb = dest.stat().st_size / (1024 * 1024)
        print(f"[CACHE] Fichier déjà présent : {dest} ({mb:.1f} Mo)")
        return dest

    print(f"[DOWNLOAD] Téléchargement depuis Google DeepMind Cloud Bucket :\n  -> {url}")
    tmp_dest = dest.with_suffix(".part")

    def _hook(block_num: int, block_size: int, total_size: int) -> None:
        downloaded = block_num * block_size
        if total_size > 0:
            pct = min(100.0, downloaded * 100.0 / total_size)
            mb_done = downloaded / (1024 * 1024)
            mb_tot = total_size / (1024 * 1024)
            sys.stdout.write(f"\r  Progression : {pct:5.1f}% ({mb_done:6.1f} / {mb_tot:6.1f} Mo)")
            sys.stdout.flush()

    urllib.request.urlretrieve(url, tmp_dest, reporthook=_hook)
    print()
    tmp_dest.replace(dest)
    return dest


FORMULA_TOKEN_RE = re.compile(r"([A-Z][a-z]?)(\d*(?:\.\d+)?)")


def parse_formula_elements(formula: str) -> Dict[str, float]:
    """Extrait la stœchiométrie élémentaire d'une formule réduite (ex: 'ZrB2SiC')."""
    if not isinstance(formula, str) or not formula.strip():
        return {}
    counts: Dict[str, float] = {}
    for elem, num_str in FORMULA_TOKEN_RE.findall(formula):
        amt = float(num_str) if num_str else 1.0
        counts[elem] = counts.get(elem, 0.0) + amt
    return counts


def resolve_column(df: pd.DataFrame, candidates: List[str], required: bool = False) -> Optional[str]:
    """Trouve le nom réel d'une colonne dans le CSV GNoME indépendamment de la casse/espaces."""
    norm_map = {re.sub(r"[^a-z0-9]", "", col.lower()): col for col in df.columns}
    for cand in candidates:
        key = re.sub(r"[^a-z0-9]", "", cand.lower())
        if key in norm_map:
            return norm_map[key]
    if required:
        raise KeyError(
            f"Impossible de trouver l'une des colonnes {candidates} parmi : {list(df.columns)}"
        )
    return None


def clean_numeric_series(series: pd.Series) -> pd.Series:
    """Convertit en float et remplace systématiquement +inf / -inf (sentinelles GNoME) par NaN."""
    s = pd.to_numeric(series, errors="coerce")
    return s.replace([np.inf, -np.inf], np.nan)


def load_and_normalize_gnome(
    cache_dir: Path, use_r2scan: bool = True, limit_rows: Optional[int] = None
) -> Tuple[pd.DataFrame, Dict[str, str]]:
    """Charge stable_materials_summary.csv (+ jointure r2SCAN) et nettoie les valeurs +/-inf."""
    summary_csv = download_with_progress(GNOME_SUMMARY_URL, cache_dir / "stable_materials_summary.csv")
    checksums: Dict[str, str] = {"stable_materials_summary_sha256": sha256_of_file(summary_csv)}

    print("[LOAD] Lecture de stable_materials_summary.csv en mémoire...")
    t0 = time.time()
    df = pd.read_csv(summary_csv, nrows=limit_rows, low_memory=False)
    print(f"  -> {len(df):,} cristaux chargés en {time.time() - t0:.1f} s.")

    col_id = resolve_column(df, ["MaterialId", "material_id", "id", "Unnamed: 0"], required=True)
    col_formula = resolve_column(
        df, ["Reduced Formula", "Composition", "Formula", "pretty_formula"], required=True
    )
    col_edecomp = resolve_column(
        df,
        [
            "Decomposition Energy Per Atom",
            "Decomposition Energy Per Atom All",
            "Decomposition Energy Per Atom MP",
            "e_above_hull",
        ],
        required=False,
    )
    col_eform = resolve_column(
        df,
        ["Formation Energy Per Atom", "formation_energy_per_atom", "Corrected Energy Per Atom"],
        required=False,
    )
    col_bg = resolve_column(df, ["Bandgap", "Band Gap", "band_gap"], required=False)
    col_sg_num = resolve_column(
        df, ["Space Group Number", "spacegroup_num", "sg_number"], required=False
    )
    col_sg_sym = resolve_column(
        df, ["Space Group", "spacegroup_symbol", "symmetry"], required=False
    )
    col_pg = resolve_column(df, ["Point Group", "point_group"], required=False)
    col_cs = resolve_column(df, ["Crystal System", "crystal_system"], required=False)
    col_density = resolve_column(df, ["Density", "density"], required=False)
    col_volume = resolve_column(df, ["Volume", "volume"], required=False)
    col_nsites = resolve_column(
        df, ["NSites", "nsites", "Num Sites", "Number of Sites"], required=False
    )

    # Comptage diagnostique des valeurs +/-inf dans Bandgap (présentes dans le CSV brut GNoME)
    if col_bg:
        raw_bg = pd.to_numeric(df[col_bg], errors="coerce")
        n_inf_bg = int(np.isinf(raw_bg).sum())
        if n_inf_bg > 0:
            print(f"  -> [CLEAN] {n_inf_bg:,} valeurs 'inf' dans '{col_bg}' converties proprement en NaN.")

    out = pd.DataFrame()
    out["material_id"] = df[col_id].astype(str)
    out["formula"] = df[col_formula].astype(str)
    out["e_decomp_pbe"] = clean_numeric_series(df[col_edecomp]) if col_edecomp else 0.0
    out["e_form_pbe"] = clean_numeric_series(df[col_eform]) if col_eform else np.nan
    out["bandgap_pbe"] = clean_numeric_series(df[col_bg]) if col_bg else np.nan
    out["sg_number"] = clean_numeric_series(df[col_sg_num]) if col_sg_num else np.nan
    out["sg_symbol"] = df[col_sg_sym].fillna("").astype(str) if col_sg_sym else ""
    out["point_group"] = df[col_pg].fillna("").astype(str) if col_pg else ""
    out["density"] = clean_numeric_series(df[col_density]) if col_density else np.nan
    out["volume"] = clean_numeric_series(df[col_volume]) if col_volume else np.nan
    out["nsites"] = clean_numeric_series(df[col_nsites]) if col_nsites else np.nan

    if col_cs:
        out["crystal_system"] = df[col_cs].fillna("unknown").astype(str).str.lower()
    else:
        out["crystal_system"] = out["sg_number"].apply(spacegroup_to_crystal_system)

    # Jointure optionnelle avec les recalculs méta-GGA r2SCAN
    out["e_decomp_r2scan"] = np.nan
    out["r2scan_confirmed"] = False
    if use_r2scan:
        try:
            r2_csv = download_with_progress(GNOME_R2SCAN_URL, cache_dir / "stable_materials_r2scan.csv")
            checksums["stable_materials_r2scan_sha256"] = sha256_of_file(r2_csv)
            df_r2 = pd.read_csv(r2_csv, low_memory=False)
            r2_id = resolve_column(df_r2, ["MaterialId", "material_id", "id", "Unnamed: 0"], required=True)
            r2_ed = resolve_column(
                df_r2,
                [
                    "Decomposition Energy Per Atom",
                    "Decomposition Energy Per Atom All",
                    "Decomposition Energy",
                ],
                required=False,
            )
            if r2_ed:
                r2_clean = clean_numeric_series(df_r2[r2_ed])
                r2_map = dict(zip(df_r2[r2_id].astype(str), r2_clean))
                out["e_decomp_r2scan"] = out["material_id"].map(r2_map)
                out["r2scan_confirmed"] = out["e_decomp_r2scan"].notna() & (out["e_decomp_r2scan"] <= 0.005)
                n_conf = int(out["r2scan_confirmed"].sum())
                print(f"[r2SCAN] {n_conf:,} cristaux doublement confirmés stables en PBE + r2SCAN.")
        except Exception as exc:
            print(f"[WARN] Recalculs r2SCAN ignorés ({exc}). Poursuite sur PBE seul.")

    return out, checksums


# ==============================================================================
# 3. DESCRIPTEURS PHYSIQUES DÉRIVÉS POUR LA SOUCOUPE CRISTALLINE (L5 & L6)
# ==============================================================================

ATOMIC_Z_A: Dict[str, Tuple[int, float]] = {
    "H": (1, 1.008), "Li": (3, 6.94), "Be": (4, 9.012), "B": (5, 10.81),
    "C": (6, 12.011), "N": (7, 14.007), "O": (8, 15.999), "F": (9, 18.998),
    "Mg": (12, 24.305), "Al": (13, 26.982), "Si": (14, 28.085), "P": (15, 30.974),
    "S": (16, 32.06), "Sc": (21, 44.956), "Ti": (22, 47.867), "V": (23, 50.942),
    "Cr": (24, 51.996), "Ni": (28, 58.693), "Ga": (31, 69.723), "Ge": (32, 72.630),
    "Y": (39, 88.906), "Zr": (40, 91.224), "Nb": (41, 92.906), "Mo": (42, 95.95),
    "La": (57, 138.91), "Lu": (71, 174.97), "Hf": (72, 178.49), "Ta": (73, 180.95),
    "W": (74, 183.84),
}


def estimate_exp_bandgap_ev(bg_pbe: Any) -> float:
    """
    Proxy empirique corrigeant la sous-estimation (~35-40%) du gap électronique en DFT-PBE.
    Calibré sur 4H-SiC (PBE ~2.2 eV -> Exp 3.26 eV) et Al2O3 (PBE ~5.85 eV -> Exp 8.8 eV).
    """
    if not is_finite_num(bg_pbe):
        return 0.0
    val = float(bg_pbe)
    if val <= 0.0 or val > 20.0:
        return 0.0
    return round(val * 1.42 + 0.12, 2)


def estimate_max_bath_temp_c(bg_exp_ev: Any, e_form: Any) -> int:
    """
    Ordre de grandeur de la température maximale de bain/opération électronique (en °C)
    avant emballement intrinsèque, borné à 380 °C (plage L5 : 150-350 °C, pointes 400 °C).
    Protégé contre toute valeur NaN ou +/-inf.
    """
    if not is_finite_num(bg_exp_ev):
        return 0
    bg = float(bg_exp_ev)
    if bg <= 0.5:
        return 0
    ef = float(e_form) if is_finite_num(e_form) else -1.0
    cohesion_bonus = min(120.0, max(0.0, -ef * 35.0))
    t_max = 85.0 + (bg - 1.12) * 82.0 + min(45.0, cohesion_bonus * 0.4)
    if not math.isfinite(t_max):
        return 0
    t_clamped = max(65.0, min(380.0, t_max))
    return int(round(t_clamped))


def radiator_area_saving_pct_vs_silicon(t_bath_c: int, t_ref_si_c: int = 55) -> float:
    """
    Réduction théorique de surface de radiateur spatial selon Stefan-Boltzmann :
    A_rad(T) / A_rad(T_Si) = (T_Si_K / T_K)^4 (Équation Échelon L5 de HailMary.html).
    """
    if not is_finite_num(t_bath_c) or t_bath_c <= t_ref_si_c:
        return 0.0
    t_ref_k = t_ref_si_c + 273.15
    t_k = float(t_bath_c) + 273.15
    ratio = (t_ref_k / t_k) ** 4
    return round((1.0 - ratio) * 100.0, 1)


def mean_atomic_mass(comp: Dict[str, float]) -> float:
    """Masse atomique moyenne par atome (proxy inverse de vitesse des phonons / conductivité κ)."""
    tot_n = sum(comp.values())
    if tot_n <= 0:
        return 999.0
    tot_m = sum(n * ATOMIC_Z_A.get(el, (50, 110.0))[1] for el, n in comp.items())
    return tot_m / tot_n


# ==============================================================================
# 4. CRIBLAGE MULTIPHYSIQUE DES 5 MISSIONS HAIL MARY
# ==============================================================================

def screen_hailmary_missions(
    df: pd.DataFrame, top_k: int = 12
) -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, int]]:
    """Filtre et classe les cristaux GNoME pour chaque zone de la Soucoupe."""
    print("[SCREEN] Analyse stœchiométrique et symétrique des cristaux GNoME...")

    # Pré-filtrage de stabilité sur l'enveloppe convexe PBE
    stable_mask = df["e_decomp_pbe"].notna() & (df["e_decomp_pbe"] <= 0.005)
    sub = df[stable_mask].copy()

    parsed_comps = [parse_formula_elements(f) for f in sub["formula"]]
    elem_sets = [set(c.keys()) for c in parsed_comps]
    sub["comp_dict"] = parsed_comps
    sub["elem_set"] = elem_sets
    sub["nelements"] = [len(s) for s in elem_sets]

    # Exclusion des éléments radioactifs/toxiques/halogènes et des densités aberrantes
    safe_mask = [len(s) >= 2 and s.isdisjoint(EXCLUDED_HAZARD_ELEMENTS) for s in elem_sets]
    sub = sub[safe_mask].copy()
    sub = sub[sub["e_form_pbe"].isna() | sub["e_form_pbe"].between(-12.0, 0.5)].copy()
    print(f"  -> {len(sub):,} cristaux multi-éléments stables et non-toxiques retenus.")

    sub["is_piezo_sg"] = sub["sg_number"].apply(
        lambda x: int(round(float(x))) in PIEZO_ACTIVE_SPACEGROUPS if is_finite_num(x) else False
    )
    sub["is_anisotropic_optic"] = sub["crystal_system"].isin(
        ["trigonal", "hexagonal", "tetragonal", "orthorhombic"]
    )
    sub["mean_mass"] = [mean_atomic_mass(c) for c in sub["comp_dict"]]
    sub["bg_exp_est"] = sub["bandgap_pbe"].apply(estimate_exp_bandgap_ev)

    missions: Dict[str, List[Dict[str, Any]]] = {}
    pool_counts: Dict[str, int] = {"total_safe_stable_pool": int(len(sub))}

    # 1. Z4_RAD_HARD_COMPUTE (Puces immergées haute T° type 4H-SiC / GaN)
    m1 = sub[
        sub["elem_set"].apply(
            lambda s: s.issubset(RAD_HARD_COVALENT_POOL) and bool(s & {"C", "N", "B", "Si"})
        )
        & sub["bandgap_pbe"].between(1.9, 4.6)
        & sub["nelements"].between(2, 4)
        & (sub["mean_mass"] <= 42.0)
    ].copy()
    m1["score"] = (
        -m1["e_decomp_pbe"].fillna(0.0).clip(-1.0, 0.01) * 40.0
        - m1["e_form_pbe"].fillna(-1.0).clip(-6.0, 0.0) * 12.0
        + m1["r2scan_confirmed"].astype(float) * 15.0
        + (45.0 - m1["mean_mass"]) * 0.45
    )
    pool_counts["Z4_RAD_HARD_COMPUTE"] = int(len(m1))
    missions["Z4_RAD_HARD_COMPUTE"] = format_top_candidates(m1, top_k, role="Z4_RAD_HARD_COMPUTE")

    # 2. Z8_UHTC_MHD_RIM (Céramiques ultra-réfractaires d'aérocapture MHD)
    m2 = sub[
        sub["elem_set"].apply(
            lambda s: s.issubset(UHTC_REFRACTORY_METALS | UHTC_LIGHT_LIGANDS)
            and bool(s & UHTC_REFRACTORY_METALS)
            and bool(s & {"B", "C", "N"})
        )
        & (sub["e_form_pbe"].fillna(0.0) <= -0.55)
        & sub["nelements"].between(2, 4)
    ].copy()
    m2["score"] = (
        -m2["e_form_pbe"].fillna(-0.5).clip(-6.0, 0.0) * 25.0
        - m2["e_decomp_pbe"].fillna(0.0).clip(-1.0, 0.01) * 50.0
        + m2["r2scan_confirmed"].astype(float) * 15.0
        + m2["density"].fillna(6.0).clip(lower=2.0, upper=16.0) * 0.8
    )
    pool_counts["Z8_UHTC_MHD_RIM"] = int(len(m2))
    missions["Z8_UHTC_MHD_RIM"] = format_top_candidates(m2, top_k, role="Z8_UHTC_MHD_RIM")

    # 3. Z6_OPTICAL_5D_SAPPHIRE (Cristaux biréfringents 5D & dômes Saphir — borne sup 15 eV anti-sentinelle)
    m3 = sub[
        sub["elem_set"].apply(
            lambda s: s.issubset(OPTICAL_5D_CATIONS | OPTICAL_5D_ANIONS)
            and bool(s & OPTICAL_5D_CATIONS)
            and bool(s & {"O", "N"})
        )
        & sub["bandgap_pbe"].between(3.8, 12.5)
        & sub["is_anisotropic_optic"]
        & sub["nelements"].between(2, 4)
    ].copy()
    m3["score"] = (
        m3["bandgap_pbe"].clip(lower=3.8, upper=8.5) * 6.0
        - m3["e_form_pbe"].fillna(-1.5).clip(-6.0, 0.0) * 14.0
        + m3["r2scan_confirmed"].astype(float) * 15.0
        - m3["e_decomp_pbe"].fillna(0.0).clip(-1.0, 0.01) * 40.0
    )
    pool_counts["Z6_OPTICAL_5D_SAPPHIRE"] = int(len(m3))
    missions["Z6_OPTICAL_5D_SAPPHIRE"] = format_top_candidates(
        m3, top_k, role="Z6_OPTICAL_5D_SAPPHIRE"
    )

    # 4. Z6_PIEZO_LAMB_SKIN (Peau piézoélectrique amortissante & capteurs Lamb — borne sup 12.5 eV)
    m4 = sub[
        sub["is_piezo_sg"]
        & sub["bandgap_pbe"].between(2.2, 12.5)
        & sub["elem_set"].apply(
            lambda s: s.issubset(OPTICAL_5D_CATIONS | {"O", "N", "C", "S"})
            and bool(s & {"O", "N"})
        )
        & sub["nelements"].between(2, 4)
        & (sub["mean_mass"] <= 55.0)
    ].copy()
    m4["score"] = (
        -m4["e_form_pbe"].fillna(-1.0).clip(-6.0, 0.0) * 14.0
        + m4["bandgap_pbe"].clip(lower=2.2, upper=7.0) * 4.0
        + m4["r2scan_confirmed"].astype(float) * 15.0
        + (55.0 - m4["mean_mass"]) * 0.3
    )
    pool_counts["Z6_PIEZO_LAMB_SKIN"] = int(len(m4))
    missions["Z6_PIEZO_LAMB_SKIN"] = format_top_candidates(m4, top_k, role="Z6_PIEZO_LAMB_SKIN")

    # 5. Z2_MSR_SHADOW_SHIELD (Bouclier d'ombre B/Li + réfractaires Thorium)
    m5 = sub[
        sub["elem_set"].apply(
            lambda s: s.issubset(MSR_STRUCTURAL_POOL)
            and bool(s & MSR_NEUTRON_ELEMENTS)
            and bool(s & {"C", "Si", "N", "W", "Mo", "Ta", "Zr", "Hf", "Ti", "Cr"})
        )
        & (sub["e_form_pbe"].fillna(0.0) <= -0.35)
        & sub["nelements"].between(2, 4)
    ].copy()

    def _boron_lithium_fraction(comp: Dict[str, float]) -> float:
        tot = sum(comp.values())
        return (comp.get("B", 0.0) + comp.get("Li", 0.0)) / tot if tot > 0 else 0.0

    m5["b_li_frac"] = [_boron_lithium_fraction(c) for c in m5["comp_dict"]]
    m5["score"] = (
        m5["b_li_frac"] * 45.0
        - m5["e_form_pbe"].fillna(-0.4).clip(-6.0, 0.0) * 18.0
        + m5["r2scan_confirmed"].astype(float) * 15.0
        - m5["e_decomp_pbe"].fillna(0.0).clip(-1.0, 0.01) * 40.0
    )
    pool_counts["Z2_MSR_SHADOW_SHIELD"] = int(len(m5))
    missions["Z2_MSR_SHADOW_SHIELD"] = format_top_candidates(m5, top_k, role="Z2_MSR_SHADOW_SHIELD")

    return missions, pool_counts


def format_top_candidates(df_sub: pd.DataFrame, top_k: int, role: str) -> List[Dict[str, Any]]:
    """Déduplique par formule réduite et formate les meilleurs cristaux (JSON 100% conforme RFC 8259)."""
    if df_sub.empty:
        return []
    clean_sub = df_sub[np.isfinite(df_sub["score"])].copy()
    ranked = (
        clean_sub.sort_values("score", ascending=False)
        .drop_duplicates(subset=["formula"], keep="first")
        .head(top_k)
    )
    records: List[Dict[str, Any]] = []
    for _, row in ranked.iterrows():
        bg_pbe = safe_round(row["bandgap_pbe"], 3)
        bg_exp = safe_round(row["bg_exp_est"], 2) or 0.0
        is_rad_compute = role == "Z4_RAD_HARD_COMPUTE"
        t_bath = estimate_max_bath_temp_c(bg_exp, row["e_form_pbe"]) if is_rad_compute else None
        rad_save = radiator_area_saving_pct_vs_silicon(t_bath) if (is_rad_compute and t_bath) else None

        records.append({
            "role": role,
            "material_id": str(row["material_id"]),
            "formula": str(row["formula"]),
            "crystal_system": str(row["crystal_system"]),
            "spacegroup_symbol": str(row["sg_symbol"]) if str(row["sg_symbol"]) != "nan" else "",
            "spacegroup_number": int(round(float(row["sg_number"]))) if is_finite_num(row["sg_number"]) else None,
            "point_group": str(row.get("point_group", "")) if str(row.get("point_group", "")) != "nan" else "",
            "is_piezo_active_symmetry": bool(row["is_piezo_sg"]),
            "e_decomp_pbe_ev": safe_round(row["e_decomp_pbe"], 4),
            "e_decomp_r2scan_ev": safe_round(row["e_decomp_r2scan"], 4),
            "r2scan_confirmed": bool(row["r2scan_confirmed"]),
            "e_form_pbe_ev": safe_round(row["e_form_pbe"], 4),
            "bandgap_pbe_ev": bg_pbe,
            "bandgap_exp_est_ev": bg_exp,
            "density_g_cm3": safe_round(row["density"], 2),
            "mean_atomic_mass_amu": safe_round(row["mean_mass"], 2),
            "est_max_bath_temp_c": t_bath,
            "est_radiator_area_saving_pct": rad_save,
            "hailmary_score": safe_round(row["score"], 2),
        })
    return records


# ==============================================================================
# 5. ENRICHISSEMENT OPTIONNEL VIA MATERIALS PROJECT API (MPRester)
# ==============================================================================

HAILMARY_REFERENCE_MP_IDS = [
    "mp-11714",  # 4H-SiC (référence calcul immergé rad-hard L5)
    "mp-804",    # GaN wurtzite
    "mp-1143",   # alpha-Al2O3 Saphir (dômes & hublots L5)
    "mp-7000",   # alpha-SiO2 Quartz P3_121 (mémoire 5D & piézo)
    "mp-661",    # AlN wurtzite (treillis piézo Lamb L5)
    "mp-1472",   # ZrB2 (bord d'attaque hypersonique UHTC L6)
    "mp-160",    # B4C (bouclier d'ombre neutronique MSR L6)
]


def fetch_materials_project_baselines(api_key: str) -> List[Dict[str, Any]]:
    """Récupère les modules élastiques DFT (K_VRH, G_VRH) et gaps des matériaux étalons de HailMary."""
    try:
        from mp_api.client import MPRester
    except ImportError:
        print("[INFO] Paquet 'mp-api' non installé (pip install mp-api). Étape MP ignorée.")
        return []

    print("[MP-API] Connexion à Materials Project pour récupérer les étalons HailMary...")
    baselines: List[Dict[str, Any]] = []
    with MPRester(api_key) as mpr:
        docs = mpr.materials.summary.search(
            material_ids=HAILMARY_REFERENCE_MP_IDS,
            fields=[
                "material_id", "formula_pretty", "symmetry", "band_gap",
                "formation_energy_per_atom", "energy_above_hull", "density",
                "k_vrh", "g_vrh", "universal_anisotropy",
            ],
        )
        for d in docs:
            sym = getattr(d, "symmetry", None)
            baselines.append({
                "material_id": str(d.material_id),
                "formula": str(d.formula_pretty),
                "crystal_system": str(getattr(sym, "crystal_system", "")).lower() if sym else "",
                "spacegroup_symbol": str(getattr(sym, "symbol", "")) if sym else "",
                "spacegroup_number": int(getattr(sym, "number", 0)) if sym else None,
                "bandgap_mp_ev": safe_round(d.band_gap, 3),
                "e_form_ev": safe_round(d.formation_energy_per_atom, 4),
                "e_above_hull_ev": safe_round(d.energy_above_hull, 4),
                "density_g_cm3": safe_round(d.density, 2),
                "bulk_modulus_k_vrh_gpa": safe_round(getattr(d, "k_vrh", None), 1),
                "shear_modulus_g_vrh_gpa": safe_round(getattr(d, "g_vrh", None), 1),
            })
    print(f"  -> {len(baselines)} étalons Materials Project récupérés avec constantes élastiques.")
    return baselines


# ==============================================================================
# 6. ORCHESTRATION & EXPORT WEB POUR HAILMARY.HTML
# ==============================================================================

def print_summary_table(missions: Dict[str, List[Dict[str, Any]]], pool_counts: Dict[str, int]) -> None:
    """Affiche un tableau récapitulatif clair dans le terminal."""
    print("\n" + "=" * 92)
    print("RÉSULTATS DU CRIBLAGE GNoME POUR LA SOUCOUPE CRISTALLINE & THORIUM (HAIL MARY L5-L6)")
    print("=" * 92)
    for role, items in missions.items():
        tot_role = pool_counts.get(role, len(items))
        print(f"\n▶ {role} (Top {len(items)} sur {tot_role:,} cristaux qualifiés)")
        print("-" * 92)
        print(
            f"{'ID GNoME':<14} {'Formule':<16} {'Système / SG':<20} "
            f"{'E_form':>8} {'Gap PBE/Exp':>13} {'Dens.':>6} {'r2SCAN':>6} {'Score':>7}"
        )
        print("-" * 92)
        for it in items[:8]:
            sg_str = f"{it['crystal_system'][:5]}/{it['spacegroup_symbol'] or it['spacegroup_number']}"
            ef_str = f"{it['e_form_pbe_ev']:.2f}" if it["e_form_pbe_ev"] is not None else "n/a"
            bg_str = (
                f"{it['bandgap_pbe_ev']:.2f}/{it['bandgap_exp_est_ev']:.2f}eV"
                if it["bandgap_pbe_ev"] is not None
                else "métal/0eV"
            )
            dens_str = f"{it['density_g_cm3']:.2f}" if it["density_g_cm3"] is not None else "n/a"
            r2_str = "OUI" if it["r2scan_confirmed"] else "-"
            extra = ""
            if it.get("est_radiator_area_saving_pct"):
                extra = f" [Bain~{it['est_max_bath_temp_c']}°C, Rad -{it['est_radiator_area_saving_pct']}%]"
            score_val = it["hailmary_score"] if it["hailmary_score"] is not None else 0.0
            print(
                f"{it['material_id']:<14} {it['formula']:<16} {sg_str:<20} "
                f"{ef_str:>8} {bg_str:>13} {dens_str:>6} {r2_str:>6} {score_val:>7.1f}{extra}"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Criblage GNoME pour HailMary.html (Soucoupe L5-L6)")
    parser.add_argument("--cache-dir", type=str, default="./gnome_cache", help="Dossier de cache local GNoME")
    parser.add_argument("--out-dir", type=str, default="./hailmary_gnome_out", help="Dossier d'export JSON/CSV")
    parser.add_argument("--top-k", type=int, default=12, help="Nombre de meilleurs cristaux par zone")
    parser.add_argument("--no-r2scan", action="store_true", help="Désactiver la double validation r2SCAN")
    parser.add_argument("--with-mp-baselines", action="store_true", help="Interroger Materials Project (MP_API_KEY)")
    parser.add_argument("--limit-rows", type=int, default=None, help="Limiter le nombre de lignes (test rapide)")
    args = parser.parse_args()

    cache_dir = Path(args.cache_dir)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    df, checksums = load_and_normalize_gnome(
        cache_dir=cache_dir,
        use_r2scan=not args.no_r2scan,
        limit_rows=args.limit_rows,
    )
    missions, pool_counts = screen_hailmary_missions(df, top_k=args.top_k)
    print_summary_table(missions, pool_counts)

    mp_key = os.environ.get("MP_API_KEY", "").strip()
    baselines: List[Dict[str, Any]] = []
    if args.with_mp_baselines and mp_key:
        baselines = fetch_materials_project_baselines(mp_key)
    elif args.with_mp_baselines and not mp_key:
        print("[WARN] --with-mp-baselines activé mais variable d'environnement MP_API_KEY absente.")

    payload = {
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_dataset": "Google DeepMind GNoME (stable_materials_summary + r2SCAN)",
        "dataset_sha256": checksums,
        "total_gnome_crystals_scanned": int(len(df)),
        "qualified_pool_counts": pool_counts,
        "r2scan_cross_checked": bool(not args.no_r2scan),
        "hailmary_reference_baselines": baselines,
        "missions": missions,
    }
    json_path = out_dir / "hailmary_gnome_results.json"
    # allow_nan=False garantit qu'aucun NaN ou Infinity illégal ne se glisse dans le JSON pour le navigateur !
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False, allow_nan=False)

    flat_rows = [item for items in missions.values() for item in items]
    csv_path = out_dir / "hailmary_gnome_shortlist.csv"
    pd.DataFrame(flat_rows).to_csv(csv_path, index=False)

    print("\n" + "=" * 92)
    print(f"[OK] Export Web JSON strict généré : {json_path.resolve()}")
    print(f"[OK] Export CSV généré             : {csv_path.resolve()}")
    print("-> Envoyez 'hailmary_gnome_results.json' (ou collez la sortie) pour l'intégrer à HailMary.html !")
    print("=" * 92)


if __name__ == "__main__":
    main()
