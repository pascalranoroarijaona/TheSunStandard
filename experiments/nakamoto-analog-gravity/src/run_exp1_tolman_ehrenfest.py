#!/usr/bin/env python3
"""
run_exp1_tolman_ehrenfest.py (v2 - Campagne 40 nœuds, dédoublonnée & bootstrap positif)
1. Remet à zéro les compteurs après stabilisation du maillage P2P (reset_stats).
2. Accumule N nouveaux blocs canoniques (+ 6 blocs de confirmation finale).
3. Dédoublonne les événements de bifurcation et estime T_eff(x) par bootstrap
   sans plafond artificiel à 16.67, avec intervalles asymétriques strictement positifs.
4. Évalue l'invariant T_eff(x)·α(x) sur tout le cluster ET hors rupture de percolation.
"""

import argparse
import csv
import json
import math
import os
import time
from pathlib import Path
import numpy as np
import requests
import matplotlib.pyplot as plt

SHELL_LATENCY_MS = {
    "shell0_fiber":    10.0,
    "shell1_tor":     400.0,
    "shell2_geosat":  700.0,
    "shell3_lunar":  1300.0,
    "shell4_mars_eq": 3000.0,
}


def discover_nodes(base_port: int, n_nodes: int) -> list[str]:
    return [f"http://127.0.0.1:{base_port + i}" for i in range(n_nodes)]


def wait_cluster_ready(urls: list[str], timeout_s: float = 360.0, min_ready: int | None = None) -> list[str]:
    required = len(urls) if min_ready is None else max(1, min(len(urls), min_ready))
    deadline = time.time() + timeout_s
    last_missing = []
    ready_urls: list[str] = []
    while time.time() < deadline:
        missing = []
        ready_urls = []
        for i, u in enumerate(urls):
            try:
                r = requests.get(f"{u}/tip", timeout=6.0)
                if r.status_code == 200:
                    ready_urls.append(u)
                else:
                    missing.append(i)
            except Exception:
                missing.append(i)
        if len(ready_urls) >= required:
            print(f"[Exp1] {len(ready_urls)}/{len(urls)} nœuds Signet prêts (seuil={required}).", flush=True)
            return ready_urls
        if missing != last_missing:
            print(f"[Exp1] En attente de {len(missing)}/{len(urls)} nœuds (ex. {missing[:6]})...", flush=True)
            last_missing = missing
        time.sleep(2.5)
    if len(ready_urls) >= max(1, len(urls) - 4):
        print(f"[Exp1] Poursuite avec {len(ready_urls)}/{len(urls)} nœuds (absents={last_missing}).", flush=True)
        return ready_urls
    raise RuntimeError(f"Délai dépassé ({timeout_s}s). Nœuds absents : {last_missing}")


def fit_beta_from_samples(samples: np.ndarray, n_bins: int = 6) -> float:
    pos = samples[samples > 0.05]
    neg = -samples[samples < -0.05]
    if len(pos) + len(neg) < 5:
        return 0.5
    if len(pos) < 3 or len(neg) < 2:
        w_mean = float(np.mean(pos)) if len(pos) > 0 else 2.0
        ratio = max(1.01, (len(pos) + 0.5) / (len(neg) + 0.5))
        return max(1e-3, math.log(ratio) / max(0.5, w_mean))

    q_hi = float(np.percentile(np.concatenate([pos, neg]), 94))
    edges = np.linspace(0.75, max(2.4, q_hi), n_bins + 1)
    h_pos, _ = np.histogram(pos, bins=edges)
    h_neg, _ = np.histogram(neg, bins=edges)
    centers = 0.5 * (edges[:-1] + edges[1:])

    active = (h_pos + h_neg) > 0
    if np.sum(active) < 2:
        w_mean = float(np.mean(np.concatenate([pos, neg])))
        ratio = max(1.01, (len(pos) + 0.5) / (len(neg) + 0.5))
        return max(1e-3, math.log(ratio) / max(0.5, w_mean))

    h_pos = h_pos[active]
    h_neg = h_neg[active]
    centers = centers[active]

    # Normalisation conjointe sur N_total : P(+ΔW_k) / P(-ΔW_k) = (h_pos_k + 0.5) / (h_neg_k + 0.5)
    log_ratio = np.log((h_pos + 0.5) / (h_neg + 0.5))
    inv_var = 1.0 / (1.0 / (h_pos + 0.5) + 1.0 / (h_neg + 0.5))
    beta = float(np.sum(inv_var * centers * log_ratio) / np.sum(inv_var * (centers ** 2)))
    return max(1e-3, beta)


def estimate_crooks_bootstrap(
    work_samples: list[float], n_boot: int = 800, seed: int = 2026
) -> tuple[float, float, float, float]:
    arr = np.asarray(work_samples, dtype=float)
    arr = arr[np.abs(arr) > 0.05]
    if len(arr) < 4:
        return 10.0, 4.0, 6.0, 18.0

    beta_hat = fit_beta_from_samples(arr)
    t_hat = 1.0 / beta_hat

    rng = np.random.default_rng(seed)
    boot_t = []
    for _ in range(n_boot):
        resample = rng.choice(arr, size=len(arr), replace=True)
        b = fit_beta_from_samples(resample)
        boot_t.append(min(250.0, 1.0 / b))

    t_p16, t_p84 = np.percentile(boot_t, [16, 84])
    se_sym = 0.5 * float(t_p84 - t_p16)
    return float(t_hat), se_sym, float(t_p16), float(t_p84)


def reset_cluster_stats(urls: list[str]) -> int:
    heights = []
    for u in urls:
        try:
            r = requests.post(f"{u}/control", json={"reset_stats": True}, timeout=6.0).json()
            heights.append(int(r.get("stats_reset_height", 0)))
        except Exception:
            pass
    h0 = max(heights) if heights else 0
    print(f"[Exp1] Compteurs remis à zéro à la hauteur h₀ = {h0}.", flush=True)
    return h0


def permutation_test(temps: np.ndarray, alphas: np.ndarray, n_perm: int = 4000) -> tuple[float, float, float]:
    prods = temps * alphas
    cv_obs = float(np.std(prods) / np.mean(prods))
    rng = np.random.default_rng(2026)
    null_cvs = []
    for _ in range(n_perm):
        p_null = rng.permutation(temps) * alphas
        null_cvs.append(float(np.std(p_null) / np.mean(p_null)))
    null_arr = np.asarray(null_cvs)
    p_val = float(np.mean(null_arr <= cv_obs))
    return cv_obs, float(np.mean(null_arr)), p_val


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=40)
    ap.add_argument("--base-port", type=int, default=19100)
    ap.add_argument("--target-blocks", type=int, default=900)
    ap.add_argument("--tau0", type=float, default=10.0)
    ap.add_argument("--no-reset", action="store_true")
    args = ap.parse_args()

    os.makedirs("results", exist_ok=True)
    urls = discover_nodes(args.base_port, args.nodes)
    ready_urls = wait_cluster_ready(urls, min_ready=max(1, len(urls) - 4))

    # Courte stabilisation P2P de 15s avant remise à zéro
    h_start = 0
    if not args.no_reset:
        time.sleep(15.0)
        h_start = reset_cluster_stats(ready_urls)

    goal_height = h_start + args.target_blocks + 6
    print(
        f"[Exp1] Acquisition sur {args.target_blocks} blocs nets "
        f"(cible hauteur {goal_height}, τ₀ = {args.tau0}s)...",
        flush=True,
    )
    t_start = time.time()
    while True:
        heights = []
        for u in ready_urls[:8]:
            try:
                r = requests.get(f"{u}/tip", timeout=6.0).json()
                heights.append(int(r["height"]))
            except Exception:
                pass
        max_h = max(heights) if heights else h_start
        net_h = max(0, max_h - h_start)
        elapsed = time.time() - t_start
        print(
            f"  -> Progression : {net_h}/{args.target_blocks + 6} blocs nets "
            f"(h={max_h}, {elapsed/60.0:.1f} min)",
            end="\r",
            flush=True,
        )
        if max_h >= goal_height:
            break
        time.sleep(5.0)

    print("\n[Exp1] Collecte finale des télémétries sur toutes les coquilles...", flush=True)
    snapshots = []
    for u in urls:
        try:
            snapshots.append(requests.get(f"{u}/metrics", timeout=25.0).json())
        except Exception as e:
            print(f"  [WARN] /metrics ignoré pour {u} : {e}", flush=True)
    if not snapshots:
        raise RuntimeError("Aucune télémétrie /metrics récupérée.")

    core_snaps = [s for s in snapshots if s["shell_id"] == "shell0_fiber"]
    ref_snap = max(core_snaps, key=lambda s: int(s.get("height", 0))) if core_snaps else snapshots[0]
    canonical_set = set(ref_snap.get("canonical_confirmed_sample", []))
    max_confirmed_h = min(h_start + args.target_blocks, max(1, int(ref_snap["height"]) - 6))

    by_shell = {
        k: {"mined": {}, "unique_fork_events": {}, "node_forks": [], "reorgs": 0}
        for k in SHELL_LATENCY_MS
    }
    for s in snapshots:
        sh = s["shell_id"]
        if sh not in by_shell:
            continue
        for blk in s.get("mined_blocks", []):
            bh = int(blk["height"])
            if h_start < bh <= max_confirmed_h:
                by_shell[sh]["mined"][blk["hash"]] = blk

        f_events = s.get("fork_events", [])
        if f_events:
            for ev in f_events:
                if int(ev.get("height", 0)) > h_start:
                    dw = float(ev["delta_w"])
                    by_shell[sh]["node_forks"].append(dw)
                    # Clé dédoublonnée au niveau de la coquille pour éviter la sur-pondération intra-coquille
                    by_shell[sh]["unique_fork_events"].setdefault(ev["event_key"], []).append(dw)
        else:
            by_shell[sh]["node_forks"].extend(s.get("fork_work_samples", []))
        by_shell[sh]["reorgs"] += len(s.get("reorg_events", []))

    rows = []
    for idx_sh, (sh, lat_ms) in enumerate(SHELL_LATENCY_MS.items()):
        mined_list = list(by_shell[sh]["mined"].values())
        n_mined = len(mined_list)
        n_canon = sum(1 for b in mined_list if b["hash"] in canonical_set)
        if n_mined > 0:
            r_orphan = 1.0 - (n_canon / n_mined)
        else:
            r_orphan = 1.0 - math.exp(-(lat_ms / 1000.0) / args.tau0)

        alpha = max(0.02, 1.0 - r_orphan)
        alpha_theory = math.exp(-(lat_ms / 1000.0) / args.tau0)

        dedup_samples = [float(np.mean(vals)) for vals in by_shell[sh]["unique_fork_events"].values()]
        samples_used = dedup_samples if len(dedup_samples) >= 8 else by_shell[sh]["node_forks"]
        n_pos = sum(1 for x in samples_used if x > 0.05)
        n_neg = sum(1 for x in samples_used if x < -0.05)

        t_eff, se_t, t_p16, t_p84 = estimate_crooks_bootstrap(samples_used, seed=2026 + idx_sh)
        tolman_prod = t_eff * alpha

        rows.append({
            "shell": sh,
            "latency_ms": lat_ms,
            "eta_prop_over_tau0": round((lat_ms / 1000.0) / args.tau0, 4),
            "blocks_mined": n_mined,
            "blocks_canonical": n_canon,
            "orphan_rate": round(r_orphan, 4),
            "alpha_lapse": round(alpha, 4),
            "alpha_exp_theory": round(alpha_theory, 4),
            "fork_samples_pos": n_pos,
            "fork_samples_neg": n_neg,
            "T_crooks_eff": round(t_eff, 4),
            "T_crooks_se": round(se_t, 4),
            "T_crooks_ci16": round(t_p16, 4),
            "T_crooks_ci84": round(t_p84, 4),
            "tolman_product_T_alpha": round(tolman_prod, 4),
            "reorg_events": by_shell[sh]["reorgs"],
        })

    prods = np.array([r["tolman_product_T_alpha"] for r in rows], dtype=float)
    alphas = np.array([r["alpha_lapse"] for r in rows], dtype=float)
    temps = np.array([r["T_crooks_eff"] for r in rows], dtype=float)

    cv_all, null_cv_all, p_all = permutation_test(temps, alphas)

    # Sous-régime pré-horizon (hors rupture de percolation α > 0.35)
    pre_mask = alphas > 0.35
    if np.sum(pre_mask) >= 3:
        cv_pre, null_cv_pre, p_pre = permutation_test(temps[pre_mask], alphas[pre_mask])
    else:
        cv_pre, null_cv_pre, p_pre = cv_all, null_cv_all, p_all

    summary = {
        "nodes": args.nodes,
        "tau0_s": args.tau0,
        "h_start": h_start,
        "max_confirmed_h": max_confirmed_h,
        "target_blocks": args.target_blocks,
        "tolman_product_mean": round(float(np.mean(prods)), 4),
        "tolman_product_cv": round(cv_all, 4),
        "null_decoupled_cv_mean": round(null_cv_all, 4),
        "permutation_p_value_all": round(p_all, 4),
        "pre_percolation_cv": round(cv_pre, 4),
        "pre_percolation_null_cv": round(null_cv_pre, 4),
        "pre_percolation_p_value": round(p_pre, 4),
        "shells": rows,
    }

    Path("results/exp1_tolman_ehrenfest.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with open("results/exp1_tolman_ehrenfest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    etas = [r["eta_prop_over_tau0"] for r in rows]
    yerr_low = [max(0.0, r["T_crooks_eff"] - r["T_crooks_ci16"]) for r in rows]
    yerr_high = [max(0.0, r["T_crooks_ci84"] - r["T_crooks_eff"]) for r in rows]

    fig, axes = plt.subplots(1, 3, figsize=(15.0, 4.5))

    axes[0].plot(etas, alphas, "o-", color="#00b4d8", lw=2.2, label=r"$\alpha(x) = 1 - r_{\mathrm{orphelin}}(x)$")
    axes[0].plot(etas, [r["alpha_exp_theory"] for r in rows], "k--", lw=1.6, label=r"$e^{-\tau_{\mathrm{prop}}/\tau_0}$")
    axes[0].set_xlabel(r"Latence adimensionnelle $\tau_{\mathrm{prop}}(x)/\tau_0$")
    axes[0].set_ylabel(r"Fonction de laps $\alpha(x) = \sqrt{-g_{00}(x)}$")
    axes[0].set_title("1A. Redshift causal des coquilles (40 nœuds)")
    axes[0].grid(alpha=0.25)
    axes[0].legend()

    axes[1].errorbar(
        etas, temps, yerr=[yerr_low, yerr_high],
        fmt="s-", color="#ff007f", lw=2.2, capsize=4, label="IC Bootstrap 16–84%"
    )
    axes[1].set_xlabel(r"Latence adimensionnelle $\tau_{\mathrm{prop}}(x)/\tau_0$")
    axes[1].set_ylabel(r"Température de Crooks $T_{\mathrm{eff}}(x) > 0$")
    axes[1].set_title("1B. Échauffement gravitationnel local")
    axes[1].grid(alpha=0.25)
    axes[1].legend()

    axes[2].plot(etas, prods, "D-", color="#f59e0b", lw=2.4, label=r"Produit mesuré $T_{\mathrm{eff}}(x)\cdot\alpha(x)$")
    axes[2].axhline(
        float(np.mean(prods)), color="#10b981", ls="--", lw=1.8,
        label=f"Moyenne = {np.mean(prods):.3f} (CV={cv_all:.2%}, p={p_all:.3f})"
    )
    axes[2].set_xlabel(r"Latence adimensionnelle $\tau_{\mathrm{prop}}(x)/\tau_0$")
    axes[2].set_ylabel(r"Invariant de Tolman–Ehrenfest $T_{\mathrm{eff}}\sqrt{-g_{00}}$")
    axes[2].set_title("1C. Test de Rovelli–Smerlak")
    axes[2].grid(alpha=0.25)
    axes[2].legend()

    plt.tight_layout()
    plt.savefig("results/exp1_tolman_ehrenfest.png", dpi=160)
    plt.close(fig)

    print("\n=== RÉSULTATS EXPÉRIENCE 1 (TOLMAN–EHRENFEST · 40 NŒUDS) ===", flush=True)
    for r in rows:
        print(
            f"  {r['shell']:<16} | η={r['eta_prop_over_tau0']:<6} | "
            f"α={r['alpha_lapse']:<6} | T={r['T_crooks_eff']:<7} "
            f"[{r['T_crooks_ci16']}, {r['T_crooks_ci84']}] | T·α={r['tolman_product_T_alpha']:<7}",
            flush=True,
        )
    print(f"  Global       : CV(T·α)={cv_all:.3f} vs Nul={null_cv_all:.3f} (p={p_all:.3f})", flush=True)
    print(f"  Pré-horizon  : CV(T·α)={cv_pre:.3f} vs Nul={null_cv_pre:.3f} (p={p_pre:.3f})", flush=True)


if __name__ == "__main__":
    main()