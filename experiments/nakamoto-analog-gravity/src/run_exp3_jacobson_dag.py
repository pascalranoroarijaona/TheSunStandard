#!/usr/bin/env python3
"""
run_exp3_jacobson_dag.py
Expérience 3 : Ensemble causal BlockDAG, dimension de Myrheim–Meyer d_MM,
courbure scalaire discrète de Benincasa–Dowker R_BD et équation d'état de Jacobson δQ = T·δS.

Protocole en 3 époques sur le cluster Signet 40 nœuds :
- Époque I   (Équilibre)  : flux PoW uniforme λ₀ sur toutes les coquilles.
- Époque II  (Impulsion)  : injection d'un flux exergétique localisé δQ (×2.8 λ₀ sur
                            les coquilles intermédiaires/externes) en 4 sous-fenêtres.
- Époque III (Relaxation) : retour au flux uniforme λ₀ (analogue verrouillage DAA).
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

D_GRID = np.linspace(1.0, 6.0, 1001)
F_GRID = np.array([
    (math.gamma(float(d) + 1.0) * math.gamma(0.5 * float(d))) / (2.0 * math.gamma(1.5 * float(d)))
    for d in D_GRID
])


def invert_myrheim_meyer(ordering_fraction: float) -> float:
    r = min(1.0, max(float(F_GRID[-1]), float(ordering_fraction)))
    return float(np.interp(r, F_GRID[::-1], D_GRID[::-1]))


def discover_nodes(base_port: int, n_nodes: int) -> list[str]:
    return [f"http://127.0.0.1:{base_port + i}" for i in range(n_nodes)]


def wait_cluster_ready(urls: list[str], timeout_s: float = 360.0) -> list[str]:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        ready = []
        for u in urls:
            try:
                if requests.get(f"{u}/tip", timeout=6.0).status_code == 200:
                    ready.append(u)
            except Exception:
                pass
        if len(ready) >= max(1, len(urls) - 3):
            print(f"[Exp3] {len(ready)}/{len(urls)} nœuds prêts pour l'acquisition BlockDAG.", flush=True)
            return ready
        time.sleep(2.5)
    raise RuntimeError("Délai dépassé en attendant le cluster Expérience 3.")


def get_cluster_max_height(urls: list[str]) -> int:
    heights = []
    for u in urls[:10]:
        try:
            r = requests.get(f"{u}/tip", timeout=6.0).json()
            heights.append(int(r["height"]))
        except Exception:
            pass
    return max(heights) if heights else 0


def wait_for_height(urls: list[str], target_h: int, label: str):
    t0 = time.time()
    while True:
        h = get_cluster_max_height(urls)
        print(f"  [{label}] Hauteur : {h}/{target_h} ({(time.time()-t0)/60.0:.1f} min)", end="\r", flush=True)
        if h >= target_h:
            print("", flush=True)
            return h
        time.sleep(4.0)


def estimate_local_temperature(fork_samples: list[float]) -> float:
    arr = np.asarray(fork_samples, dtype=float)
    pos = arr[arr > 0.05]
    neg = -arr[arr < -0.05]
    w_mean = float(np.mean(pos)) if len(pos) > 0 else 2.0
    p_plus = (len(pos) + 1.0) / (len(pos) + len(neg) + 2.0)
    p_minus = (len(neg) + 1.0) / (len(pos) + len(neg) + 2.0)
    beta = max(0.02, math.log(max(1.02, p_plus / p_minus)) / max(0.5, w_mean))
    return 1.0 / beta


def build_causal_matrix(blocks: list[dict]) -> tuple[list[dict], np.ndarray, np.ndarray]:
    """
    Trie topologiquement les blocs par (ts_ns, height, hash) et construit la fermeture
    transitive C[i, j] = True ssi block_i ≺ block_j dans le cône causal Lamport/BlockDAG.
    Retourne (ordered_blocks, C, M) où M[i, j] = |I(i, j)| = nombre d'éléments k avec i ≺ k ≺ j.
    """
    ordered = sorted(blocks, key=lambda b: (int(b.get("ts_ns", 0)), int(b.get("height", 0)), b["hash"]))
    idx_by_hash = {b["hash"]: i for i, b in enumerate(ordered)}
    n = len(ordered)
    adj = np.zeros((n, n), dtype=bool)

    for j, blk in enumerate(ordered):
        parents = list(blk.get("causal_parents", []))
        prev_h = blk.get("prev_hash", "")
        if prev_h and prev_h not in parents:
            parents.append(prev_h)
        for ph in parents:
            i = idx_by_hash.get(ph)
            if i is not None and i < j:
                adj[i, j] = True

    reach = adj.copy()
    for i in range(n - 1, -1, -1):
        children = np.where(adj[i])[0]
        for c in children:
            reach[i] |= reach[c]

    c_int = reach.astype(np.int32)
    m_mat = c_int @ c_int
    return ordered, reach, m_mat


def window_causal_observables(
    ordered: list[dict],
    reach: np.ndarray,
    m_mat: np.ndarray,
    h_lo: int,
    h_hi: int,
    eps_bd: float = 0.28,
) -> dict:
    sel = [i for i, b in enumerate(ordered) if h_lo <= int(b.get("height", 0)) < h_hi]
    if len(sel) < 8:
        return {"n_events": len(sel), "d_mm": 1.0, "r_bd": 0.0, "exergy_work": 0.0, "antichain_ratio": 0.0}

    sub_c = reach[np.ix_(sel, sel)]
    n_sub = len(sel)

    # Fraction d'ordre de Myrheim–Meyer sur les intervalles d'Alexandrov riches (|I(x,y)| >= 6)
    d_estimates = []
    for a_local in range(n_sub):
        for b_local in range(a_local + 6, n_sub):
            if not sub_c[a_local, b_local]:
                continue
            interior = [
                k_local for k_local in range(a_local + 1, b_local)
                if sub_c[a_local, k_local] and sub_c[k_local, b_local]
            ]
            if len(interior) >= 6:
                int_c = sub_c[np.ix_(interior, interior)]
                pairs = len(interior) * (len(interior) - 1) / 2.0
                ord_frac = float(np.sum(int_c)) / max(1.0, pairs)
                d_estimates.append(invert_myrheim_meyer(ord_frac))

    if not d_estimates:
        total_pairs = n_sub * (n_sub - 1) / 2.0
        ord_frac = float(np.sum(sub_c)) / max(1.0, total_pairs)
        d_mm = invert_myrheim_meyer(ord_frac)
    else:
        d_mm = float(np.median(d_estimates))

    # Densité causale effective ρ (blocs par unité de hauteur canonique)
    dh = max(1.0, float(h_hi - h_lo))
    rho = float(n_sub) / dh
    antichain_ratio = max(0.0, (float(n_sub) - dh) / max(1.0, float(n_sub)))

    # Courbure scalaire 2D adoucie de Benincasa–Dowker
    r_vals = []
    for idx_global in sel:
        past_idx = [p for p in sel if p < idx_global and reach[p, idx_global]]
        if len(past_idx) < 4:
            continue
        k_arr = m_mat[past_idx, idx_global].astype(float)
        f2 = ((1.0 - eps_bd) ** k_arr) * (
            1.0 - 2.0 * eps_bd * k_arr + 0.5 * (eps_bd ** 2) * k_arr * (k_arr - 1.0)
        )
        r_j = 4.0 * rho * (eps_bd ** 2) * (0.5 / eps_bd - float(np.sum(f2)))
        r_vals.append(r_j)

    r_bd = float(np.mean(r_vals)) if r_vals else 0.0
    exergy_work = float(sum(float(ordered[i].get("work", 2.0)) for i in sel))
    return {
        "n_events": n_sub,
        "d_mm": d_mm,
        "r_bd": r_bd,
        "exergy_work": exergy_work,
        "antichain_ratio": antichain_ratio,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nodes", type=int, default=40)
    ap.add_argument("--base-port", type=int, default=19100)
    ap.add_argument("--baseline-blocks", type=int, default=200)
    ap.add_argument("--pulse-blocks", type=int, default=220)
    ap.add_argument("--relax-blocks", type=int, default=160)
    ap.add_argument("--pulse-mult", type=float, default=2.8)
    ap.add_argument("--tau0", type=float, default=10.0)
    args = ap.parse_args()

    os.makedirs("results", exist_ok=True)
    urls = discover_nodes(args.base_port, args.nodes)
    ready_urls = wait_cluster_ready(urls)

    base_lambda = 1.0 / (args.nodes * args.tau0)
    node_meta = {}
    for u in ready_urls:
        try:
            tip = requests.get(f"{u}/tip", timeout=6.0).json()
            node_meta[u] = tip.get("shell_id", "shell0_fiber")
            requests.post(
                f"{u}/control",
                json={"mining_lambda": base_lambda, "mining_enabled": True, "reset_stats": True},
                timeout=6.0,
            )
        except Exception:
            pass

    h0 = get_cluster_max_height(ready_urls)
    h1_target = h0 + args.baseline_blocks
    print(f"[Exp3] Époque I — Équilibre uniforme (h={h0} -> {h1_target})...", flush=True)
    h1 = wait_for_height(ready_urls, h1_target, "Époque I · Équilibre")

    # Époque II : Impulsion exergétique δQ sur shell2_geosat, shell3_lunar et shell4_mars_eq
    perturbed_shells = {"shell2_geosat", "shell3_lunar", "shell4_mars_eq"}
    print(f"[Exp3] Époque II — Injection de flux exergétique δQ (×{args.pulse_mult} sur {perturbed_shells})...", flush=True)
    for u, sh in node_meta.items():
        if sh in perturbed_shells:
            try:
                requests.post(f"{u}/control", json={"mining_lambda": base_lambda * args.pulse_mult}, timeout=6.0)
            except Exception:
                pass

    h2_target = h1 + args.pulse_blocks
    h2 = wait_for_height(ready_urls, h2_target, "Époque II · Impulsion δQ")

    # Époque III : Relaxation vers λ₀
    print("[Exp3] Époque III — Relaxation post-impulsion (retour à λ₀)...", flush=True)
    for u in node_meta:
        try:
            requests.post(f"{u}/control", json={"mining_lambda": base_lambda}, timeout=6.0)
        except Exception:
            pass

    h3_target = h2 + args.relax_blocks
    h3 = wait_for_height(ready_urls, h3_target, "Époque III · Relaxation")

    print("[Exp3] Extraction et fusion globale du BlockDAG sur les 40 nœuds...", flush=True)
    global_dag: dict[str, dict] = {}
    all_fork_events: dict[str, float] = {}
    for u in urls:
        try:
            snap = requests.get(f"{u}/metrics", timeout=25.0).json()
            for blk in snap.get("dag_blocks", []) + snap.get("mined_blocks", []):
                bh = blk["hash"]
                if bh not in global_dag or len(blk.get("causal_parents", [])) > len(global_dag[bh].get("causal_parents", [])):
                    global_dag[bh] = blk
            for ev in snap.get("fork_events", []):
                all_fork_events[ev["event_key"]] = float(ev["delta_w"])
        except Exception as e:
            print(f"  [WARN] /metrics ignoré sur {u}: {e}", flush=True)

    t_kms = estimate_local_temperature(list(all_fork_events.values()))
    ordered, reach, m_mat = build_causal_matrix(list(global_dag.values()))

    # Découpage en sous-fenêtres de ~45 blocs pour tracer la dynamique et la loi de Jacobson
    step_h = max(30, (h3 - h0) // 12)
    windows = []
    curr = h0 + 2
    while curr + step_h <= h3:
        nxt = curr + step_h
        mid = 0.5 * (curr + nxt)
        if mid < h1:
            epoch = "I_baseline"
        elif mid < h2:
            epoch = "II_pulse"
        else:
            epoch = "III_relax"
        obs = window_causal_observables(ordered, reach, m_mat, curr, nxt)
        windows.append({
            "h_start": curr,
            "h_end": nxt,
            "epoch": epoch,
            **obs,
        })
        curr = nxt

    base_wins = [w for w in windows if w["epoch"] == "I_baseline"] or windows[:2]
    r_bd_0 = float(np.mean([w["r_bd"] for w in base_wins]))
    q_0 = float(np.mean([w["exergy_work"] for w in base_wins]))
    d_mm_0 = float(np.mean([w["d_mm"] for w in base_wins]))

    rows = []
    for w in windows:
        dq = w["exergy_work"] - q_0
        ds_clause = dq / max(0.1, t_kms)
        dr_bd = w["r_bd"] - r_bd_0
        rows.append({
            "h_start": w["h_start"],
            "h_end": w["h_end"],
            "epoch": w["epoch"],
            "dag_events": w["n_events"],
            "antichain_fork_ratio": round(w["antichain_ratio"], 4),
            "d_myrheim_meyer": round(w["d_mm"], 4),
            "R_benincasa_dowker": round(w["r_bd"], 4),
            "delta_R_BD": round(dr_bd, 4),
            "exergy_work_Q": round(w["exergy_work"], 4),
            "delta_Q_over_T": round(ds_clause, 4),
        })

    x_ds = np.array([r["delta_Q_over_T"] for r in rows], dtype=float)
    y_dr = np.array([r["delta_R_BD"] for r in rows], dtype=float)
    if np.std(x_ds) > 1e-8 and np.std(y_dr) > 1e-8:
        slope, intercept = np.polyfit(x_ds, y_dr, 1)
        corr = float(np.corrcoef(x_ds, y_dr)[0, 1])
        r2 = corr ** 2
    else:
        slope, intercept, corr, r2 = 0.0, 0.0, 0.0, 0.0

    rng = np.random.default_rng(2026)
    null_r2 = []
    for _ in range(2000):
        perm_y = rng.permutation(y_dr)
        if np.std(x_ds) > 1e-8 and np.std(perm_y) > 1e-8:
            c_n = float(np.corrcoef(x_ds, perm_y)[0, 1])
            null_r2.append(c_n ** 2)
        else:
            null_r2.append(0.0)
    p_jacobson = float(np.mean(np.asarray(null_r2) >= r2))

    summary = {
        "nodes": args.nodes,
        "total_dag_blocks": len(ordered),
        "canonical_span": [h0, h3],
        "T_kms_eff": round(t_kms, 4),
        "baseline_d_MM": round(d_mm_0, 4),
        "baseline_R_BD": round(r_bd_0, 4),
        "jacobson_chi_slope": round(float(slope), 4),
        "jacobson_r2": round(r2, 4),
        "jacobson_perm_p_value": round(p_jacobson, 4),
        "windows": rows,
    }

    Path("results/exp3_jacobson_dag.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    if rows:
        with open("results/exp3_jacobson_dag.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    mids = [0.5 * (r["h_start"] + r["h_end"]) for r in rows]
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.5))

    axes[0].plot(mids, [r["d_myrheim_meyer"] for r in rows], "o-", color="#0284c7", lw=2.2)
    axes[0].axvspan(h1, h2, color="#f59e0b", alpha=0.16, label="Impulsion δQ")
    axes[0].set_xlabel("Hauteur de bloc Signet")
    axes[0].set_ylabel(r"Dimension de Myrheim–Meyer $d_{\mathrm{MM}}$")
    axes[0].set_title("3A. Ouverture dimensionnelle du BlockDAG")
    axes[0].grid(alpha=0.25)
    axes[0].legend()

    axes[1].plot(mids, [r["R_benincasa_dowker"] for r in rows], "s-", color="#db2777", lw=2.2)
    axes[1].axvspan(h1, h2, color="#f59e0b", alpha=0.16, label="Impulsion δQ")
    axes[1].axhline(r_bd_0, color="k", ls="--", lw=1.2, label="Base R_BD")
    axes[1].set_xlabel("Hauteur de bloc Signet")
    axes[1].set_ylabel(r"Courbure de Benincasa–Dowker $R_{\mathrm{BD}}$")
    axes[1].set_title("3B. Réponse géométrique & relaxation")
    axes[1].grid(alpha=0.25)
    axes[1].legend()

    axes[2].scatter(x_ds, y_dr, c="#7c3aed", s=55, zorder=3, label="Fenêtres causales")
    x_line = np.linspace(float(np.min(x_ds)), float(np.max(x_ds)), 50)
    axes[2].plot(
        x_line, slope * x_line + intercept, "--", color="#10b981", lw=2.0,
        label=f"Pente χ={slope:.3f} (R²={r2:.2f}, p={p_jacobson:.3f})"
    )
    axes[2].set_xlabel(r"Flux d'entropie de Clausius $\delta Q / T_{\mathrm{eff}}$")
    axes[2].set_ylabel(r"Perturbation de courbure $\Delta R_{\mathrm{BD}}$")
    axes[2].set_title("3C. Équation d'état analogue de Jacobson")
    axes[2].grid(alpha=0.25)
    axes[2].legend()

    plt.tight_layout()
    plt.savefig("results/exp3_jacobson_dag.png", dpi=160)
    plt.close(fig)

    print("\n=== RÉSULTATS EXPÉRIENCE 3 (BLOCKDAG & JACOBSON) ===", flush=True)
    print(f"  Blocs totaux dans le DAG : {len(ordered)} | T_eff = {t_kms:.3f}", flush=True)
    print(f"  d_MM base = {d_mm_0:.3f} | Pente Jacobson χ = {slope:.4f} (R²={r2:.3f}, p={p_jacobson:.3f})", flush=True)


if __name__ == "__main__":
    main()