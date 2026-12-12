#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Protocole T7 — Optimalité Cybernétique de la Fenêtre W = 2016 Blocs sous Choc (-50 % Hashrate)
==============================================================================================
Compare 9 fenêtres de renormalisation DAA (de W = 12 blocs / 2h à W = 20160 blocs / 140j)
face à une chute brutale de 50 % du taux de hachage au bloc 3 000 sur 25 000 blocs.
Mesure le compromis variance post-stabilisation vs temps de relaxation d'horizon.
"""

import numpy as np
import matplotlib.pyplot as plt

TARGET_BLOCK_TIME = 600.0
TOTAL_BLOCKS = 25000
SHOCK_BLOCK = 3000
INITIAL_HASHRATE = 1.0
SHOCK_HASHRATE = 0.5
MC_ITERATIONS = 50

WINDOWS = [
    ("W=12 (2h)",      12,    "#ef4444", "HYPER-NERVEUX"),
    ("W=72 (12h)",     72,    "#ec4899", "TRÈS INSTABLE"),
    ("W=144 (1 j)",    144,   "#06b6d4", "BRUITÉ"),
    ("W=504 (3.5 j)",  504,   "#22c55e", "RAPIDE"),
    ("W=1008 (7 j)",   1008,  "#3b82f6", "INTERMÉDIAIRE"),
    ("W=2016 (14 j)",  2016,  "#f97316", "CHOIX DE SATOSHI (Optimal)"),
    ("W=4032 (28 j)",  4032,  "#a16207", "LENT"),
    ("W=10080 (70 j)", 10080, "#9333ea", "TROP LENT"),
    ("W=20160 (140 j)",20160, "#64748b", "INERTIE TOTALE"),
]


def simulate_network(rng: np.random.Generator, window_size: int):
    difficulty = 1.0
    difficulties = np.empty(TOTAL_BLOCKS, dtype=float)
    block_times = np.empty(TOTAL_BLOCKS, dtype=float)
    hashrates = np.full(TOTAL_BLOCKS, INITIAL_HASHRATE)
    hashrates[SHOCK_BLOCK:] = SHOCK_HASHRATE

    acc_time = 0.0
    for i in range(TOTAL_BLOCKS):
        expected_time = TARGET_BLOCK_TIME * difficulty / hashrates[i]
        bt = rng.exponential(expected_time)
        block_times[i] = bt
        acc_time += bt
        if (i + 1) % window_size == 0:
            adj = (window_size * TARGET_BLOCK_TIME) / acc_time
            difficulty *= max(0.25, min(4.0, adj))
            acc_time = 0.0
        difficulties[i] = difficulty
    return difficulties, block_times


def evaluate_all_windows(seed: int = 42):
    rng = np.random.default_rng(seed)
    results = []
    for short_lbl, w_size, color, status in WINDOWS:
        vars_mc, lag_days_mc = [], []
        for _ in range(MC_ITERATIONS):
            diffs, bts = simulate_network(rng, w_size)
            vars_mc.append(np.var(diffs[22000:]))
            # Temps physique écoulé entre le choc (bloc 3000) et le premier recalibrage post-choc
            blocks_to_retarget = w_size - (SHOCK_BLOCK % w_size)
            lag_sec = np.sum(bts[SHOCK_BLOCK:SHOCK_BLOCK + blocks_to_retarget])
            lag_days_mc.append(lag_sec / 86400.0)
        results.append({
            "label": short_lbl,
            "w": w_size,
            "color": color,
            "status": status,
            "var": float(np.mean(vars_mc)),
            "lag_days": float(np.mean(lag_days_mc)),
        })
    return results


if __name__ == "__main__":
    res = evaluate_all_windows(seed=42)
    print("=== TEST T7 : COMPROMIS VARIANCE / INERTIE SUR 9 FENÊTRES DAA (-50 % HASHRATE) ===")
    for idx, r in enumerate(res, 1):
        print(f"[{idx}] {r['label']:<17} : Variance = {r['var']:.6f} | Latence choc = {r['lag_days']:6.2f} j -> {r['status']}")
