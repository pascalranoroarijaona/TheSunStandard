#!/usr/bin/env python3
"""
lightning_spectrometry.py
Pipeline automatisé de spectrométrie GUE sur le graphe public du Lightning Network :
  1. Récupération auto (avec cache JSON local) via endpoints publics compatibles
  2. Élagage itératif du 2-cœur + plus grande composante connexe (LCC)
  3. Construction du Laplacien magnétique normalisé L_mag = I - D^(-1/2) A^(theta) D^(-1/2)
  4. Ablation (Arbre b_1=0 / GOE theta=0 / GUE) + test de sensibilité de la phase
  5. Export JSON + figure PNG

Usage :
  python scripts/lightning_spectrometry.py --strict-live
  python scripts/lightning_spectrometry.py --from-cache
"""

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path


def _resolve_ca_bundle():
    candidates = [
        os.environ.get("REQUESTS_CA_BUNDLE"),
        os.environ.get("SSL_CERT_FILE"),
    ]
    try:
        import certifi
        candidates.append(certifi.where())
    except Exception:
        pass
    candidates.extend([
        os.path.join(sys.prefix, "Library", "ssl", "cacert.pem"),
        r"C:\Users\Pascal\anaconda3\Library\ssl\cacert.pem",
    ])
    for p in candidates:
        if p and os.path.isfile(p):
            os.environ["REQUESTS_CA_BUNDLE"] = p
            os.environ["SSL_CERT_FILE"] = p
            return p
    return True


CA_BUNDLE = _resolve_ca_bundle()

import numpy as np
import requests
import scipy.linalg as la
from scipy.sparse.csgraph import connected_components, minimum_spanning_tree
import matplotlib.pyplot as plt


PUBLIC_ENDPOINTS = [
    "https://mempool.space/api/v1/lightning/channels",
    "https://mempool.space/api/v1/lightning/channels/txids",
]


def fetch_lightning_channels(
    cache_path: Path,
    from_cache: bool = False,
    strict_live: bool = False,
    max_channels: int = 25000,
) -> list[dict]:
    """Récupère les canaux publics LN ou recharge le dernier cache local."""
    if from_cache:
        if not cache_path.exists():
            raise FileNotFoundError(f"Cache introuvable : {cache_path}")
        payload = json.loads(cache_path.read_text(encoding="utf-8"))
        return payload.get("channels", payload)

    headers = {"User-Agent": "TheSunStandard-LightningRMT/1.0"}
    last_err = None

    for url in PUBLIC_ENDPOINTS:
        try:
            resp = requests.get(url, headers=headers, timeout=25, verify=CA_BUNDLE)
            resp.raise_for_status()
            data = resp.json()
            channels = data if isinstance(data, list) else data.get("channels", [])
            if not channels:
                continue
            channels = channels[:max_channels]
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(
                json.dumps({"fetched_at": int(time.time()), "source": url, "channels": channels}),
                encoding="utf-8",
            )
            print(f"[LIVE] {len(channels)} canaux récupérés depuis {url} (cachés dans {cache_path})")
            return channels
        except Exception as exc:
            last_err = exc
            print(f"[WARN] Endpoint indisponible ({url}) : {exc}")

    if cache_path.exists() and not strict_live:
        payload = json.loads(cache_path.read_text(encoding="utf-8"))
        channels = payload.get("channels", payload)
        print(f"[CACHE] Repli sur {cache_path} ({len(channels)} canaux)")
        return channels

    if strict_live:
        raise RuntimeError(f"Impossible de récupérer des canaux LN en direct : {last_err}")

    print("[SYNTH] Aucun flux/cache disponible : génération d'un graphe LN synthétique de secours.")
    rng = np.random.default_rng(42)
    n_nodes, n_edges = 2500, 18000
    synth = []
    for i in range(n_edges):
        u = f"node_{int(rng.integers(0, n_nodes))}"
        v = f"node_{int(rng.integers(0, n_nodes))}"
        if u == v:
            continue
        cap = int(rng.lognormal(12.0, 1.8))
        fee_a = float(rng.uniform(0.0, 2500.0))
        fee_b = float(rng.uniform(0.0, 2500.0))
        synth.append({
            "short_id": f"{850000 + i}x1x0",
            "node_left": {"public_key": u, "base_fee_mtokens": fee_a, "fee_rate_milli_msat": 500},
            "node_right": {"public_key": v, "base_fee_mtokens": fee_b, "fee_rate_milli_msat": 1200},
            "capacity": cap,
        })
    return synth


def _extract_node_key(entry, fallback: str) -> str:
    if isinstance(entry, dict):
        return str(entry.get("public_key") or entry.get("pubkey") or fallback)
    return str(entry or fallback)


def _safe_float(val, default: float = 0.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


def build_two_core_matrices(channels: list[dict], alpha_fee: float = 0.75):
    """Construit le 2-cœur (LCC) et les matrices (W, theta_fee, theta_sha)."""
    parsed = []
    adj = {}

    for idx, ch in enumerate(channels):
        left = ch.get("node_left") or ch.get("node1_pub") or f"u_{idx}"
        right = ch.get("node_right") or ch.get("node2_pub") or f"v_{idx}"
        u = _extract_node_key(left, f"u_{idx}")
        v = _extract_node_key(right, f"v_{idx}")
        if u == v:
            continue
        if u > v:
            u, v = v, u
            left, right = right, left

        cap = max(1.0, _safe_float(ch.get("capacity") or ch.get("value"), 1000.0))
        cid = str(ch.get("short_id") or ch.get("id") or f"{u}:{v}:{idx}")

        fee_u = _safe_float(left.get("base_fee_mtokens") if isinstance(left, dict) else 0.0) + (
            _safe_float(left.get("fee_rate_milli_msat") if isinstance(left, dict) else 0.0)
        )
        fee_v = _safe_float(right.get("base_fee_mtokens") if isinstance(right, dict) else 0.0) + (
            _safe_float(right.get("fee_rate_milli_msat") if isinstance(right, dict) else 0.0)
        )
        denom = fee_u + fee_v + 1e-6
        theta_fee = alpha_fee * np.arctan((fee_u - fee_v) / denom)

        digest = hashlib.sha256(cid.encode("utf-8")).digest()
        theta_sha = np.pi * ((int.from_bytes(digest[:8], "big") / float(2**64)) - 0.5)

        parsed.append((u, v, np.log1p(cap), theta_fee, theta_sha))
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)

    # Élagage itératif du 2-cœur
    while True:
        leaves = [n for n, nbrs in adj.items() if len(nbrs) < 2]
        if not leaves:
            break
        for n in leaves:
            for nb in list(adj[n]):
                adj[nb].discard(n)
            del adj[n]

    core_nodes = sorted(adj.keys())
    if len(core_nodes) < 20:
        raise ValueError(f"2-cœur trop petit ({len(core_nodes)} nœuds).")

    node_to_idx = {n: i for i, n in enumerate(core_nodes)}
    n_core = len(core_nodes)
    W_raw = np.zeros((n_core, n_core), dtype=float)
    Th_fee_raw = np.zeros((n_core, n_core), dtype=float)
    Th_sha_raw = np.zeros((n_core, n_core), dtype=float)

    for u, v, w_val, th_f, th_s in parsed:
        if u in node_to_idx and v in node_to_idx:
            i, j = node_to_idx[u], node_to_idx[v]
            W_raw[i, j] = W_raw[j, i] = max(W_raw[i, j], w_val)
            Th_fee_raw[i, j], Th_fee_raw[j, i] = th_f, -th_f
            Th_sha_raw[i, j], Th_sha_raw[j, i] = th_s, -th_s

    _, labels = connected_components(W_raw > 0, directed=False)
    lcc_label = int(np.argmax(np.bincount(labels)))
    keep = np.where(labels == lcc_label)[0]

    W = W_raw[np.ix_(keep, keep)]
    Th_fee = Th_fee_raw[np.ix_(keep, keep)]
    Th_sha = Th_sha_raw[np.ix_(keep, keep)]
    n_lcc = len(keep)
    e_lcc = int(np.sum(W > 0) // 2)
    b1 = e_lcc - n_lcc + 1
    return W, Th_fee, Th_sha, n_lcc, e_lcc, b1


def bulk_mean_r_tilde(W: np.ndarray, Theta: np.ndarray) -> float:
    n = W.shape[0]
    deg = np.sum(W, axis=1)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(deg), 0.0)
    A = W * np.exp(1j * Theta)
    L = np.eye(n, dtype=complex) - (inv_sqrt[:, None] * A * inv_sqrt[None, :])
    L = 0.5 * (L + L.conj().T)

    evals = np.sort(np.real(la.eigvalsh(L)))
    bulk = evals[int(0.15 * n) : int(0.85 * n)] if n >= 80 else evals
    spacings = np.diff(bulk)
    spacings = spacings[spacings > 1e-9]
    if len(spacings) < 3:
        return float("nan")
    ratios = np.minimum(spacings[:-1], spacings[1:]) / np.maximum(spacings[:-1], spacings[1:])
    return float(np.mean(ratios))


def main():
    parser = argparse.ArgumentParser(description="Spectrométrie GUE automatisée sur Lightning Network")
    parser.add_argument("--cache", type=Path, default=Path("data/lightning_channels_latest.json"))
    parser.add_argument("--report", type=Path, default=Path("data/lightning_rmt_report.json"))
    parser.add_argument("--from-cache", action="store_true", help="Utilise uniquement le cache JSON local")
    parser.add_argument("--strict-live", action="store_true", help="Échoue si l'API live est indisponible")
    parser.add_argument("--alpha-fee", type=float, default=0.75, help="Facteur de phase sur l'asymétrie de frais")
    args = parser.parse_args()

    channels = fetch_lightning_channels(
        cache_path=args.cache,
        from_cache=args.from_cache,
        strict_live=args.strict_live,
    )
    W, Th_fee, Th_sha, n_lcc, e_lcc, b1 = build_two_core_matrices(channels, alpha_fee=args.alpha_fee)

    mst = minimum_spanning_tree(W).toarray()
    W_tree = mst + mst.T
    Th_tree = np.where(W_tree > 0, Th_sha, 0.0)

    r_tree = bulk_mean_r_tilde(W_tree, Th_tree)
    r_goe = bulk_mean_r_tilde(W, np.zeros_like(W))
    r_fee = bulk_mean_r_tilde(W, Th_fee)
    r_sha = bulk_mean_r_tilde(W, Th_sha)

    summary = {
        "n_lcc": n_lcc,
        "e_lcc": e_lcc,
        "b1": b1,
        "alpha_fee": args.alpha_fee,
        "r_tree_b1_0": r_tree,
        "r_mesh_goe_theta_0": r_goe,
        "r_mesh_fee_phase": r_fee,
        "r_mesh_sha256_phase": r_sha,
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\n2-Cœur LCC : N={n_lcc}, E={e_lcc}, b₁={b1}")
    print(f" - Arbre (b₁=0) + SHA-256 : <r̃> = {r_tree:.4f} (réf. Poisson ≈ 0.3863)")
    print(f" - Maillage, θ = 0        : <r̃> = {r_goe:.4f} (réf. GOE     ≈ 0.5307)")
    print(f" - Maillage, phase frais    : <r̃> = {r_fee:.4f} (cible GUE  ≈ 0.6000)")
    print(f" - Maillage, phase SHA-256  : <r̃> = {r_sha:.4f} (cible GUE  ≈ 0.6000)")

    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    labels = ["Arbre\n(b₁=0)", "Maillage\n(θ=0 · GOE)", "Maillage\n(Frais LN)", "Maillage\n(SHA-256)"]
    vals = [r_tree, r_goe, r_fee, r_sha]
    ax.bar(labels, vals, color=["#94a3b8", "#00e5ff", "#ffcc00", "#ff2e93"], alpha=0.9)
    ax.axhline(0.3863, color="#cbd5e1", ls=":", lw=1.2, label="Poisson (0.386)")
    ax.axhline(0.5307, color="#00e5ff", ls="--", lw=1.2, label="GOE (0.531)")
    ax.axhline(0.5996, color="#ffcc00", ls="-", lw=1.4, label="GUE (0.600)")
    ax.set_ylim(0, 0.78)
    ax.set_ylabel("Ratio moyen <r̃>")
    ax.set_title(f"Spectrométrie Lightning (N={n_lcc}, b₁={b1})")
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig("lightning_2core_rmt_ladder.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()