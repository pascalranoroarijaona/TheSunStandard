#!/usr/bin/env python3
"""
nakamoto_real_data.py
Vérification numérique sur données réelles Bitcoin + modèle concret KMS M_n(ℂ)
+ borne thermodynamique de Landauer (Ξ_tech)
+ transition spectrale empirique (Arbre b_1=0 -> GOE -> GUE sur le 2-cœur).

Emplacement conseillé : scripts/nakamoto_real_data.py
Dépendances : pip install numpy scipy requests matplotlib certifi
"""

import argparse
import hashlib
import os
import sys
import time

# --- Correctif SSL Anaconda Windows (à placer AVANT import requests) ---
def _resolve_ca_bundle() -> str | bool:
    candidates = [
        os.environ.get("REQUESTS_CA_BUNDLE"),
        os.environ.get("SSL_CERT_FILE"),
    ]
    try:
        import certifi
        candidates.append(certifi.where())
    except Exception:
        pass
    candidates.append(os.path.join(sys.prefix, "Library", "ssl", "cacert.pem"))
    candidates.append(r"C:\Users\Pascal\anaconda3\Library\ssl\cacert.pem")

    for p in candidates:
        if p and os.path.isfile(p):
            os.environ["REQUESTS_CA_BUNDLE"] = p
            os.environ["SSL_CERT_FILE"] = p
            os.environ["CURL_CA_BUNDLE"] = p
            return p
    return True

CA_BUNDLE = _resolve_ca_bundle()
# -----------------------------------------------------------------------

import requests
import numpy as np
from scipy import stats
from scipy.linalg import expm
from scipy.sparse.csgraph import minimum_spanning_tree, connected_components
import matplotlib.pyplot as plt


def fetch_recent_bitcoin_blocks(n_blocks: int = 300) -> np.ndarray:
    """Récupère les timestamps réels des n derniers blocs via mempool.space."""
    timestamps = []
    url = "https://mempool.space/api/blocks"
    while len(timestamps) < n_blocks:
        resp = requests.get(url, timeout=15, verify=CA_BUNDLE)
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        for blk in batch:
            timestamps.append(blk["timestamp"])
        lowest_height = batch[-1]["height"]
        url = f"https://mempool.space/api/blocks/{lowest_height - 1}"
    timestamps = sorted(set(timestamps))[-n_blocks:]
    return np.array(timestamps, dtype=float)


def analyze_interblock_times(timestamps: np.ndarray, k_conf: int = 6):
    """Compare empiriquement Δt (Poisson/Exponentielle) et ∑_k Δt (Erlang-k)."""
    dt = np.diff(timestamps)
    dt_pos = dt[dt > 0]
    mean_dt = np.mean(dt_pos)
    rate_lambda = 1.0 / mean_dt

    ks_exp = stats.kstest(dt_pos, "expon", args=(0, mean_dt))
    n_groups = len(dt_pos) // k_conf
    erlang_samples = dt_pos[: n_groups * k_conf].reshape(n_groups, k_conf).sum(axis=1)
    ks_erlang = stats.kstest(erlang_samples, "gamma", args=(k_conf, 0, mean_dt))

    print("=== 1. CHRONOMÉTRIE BITCOIN RÉELLE (mempool.space) ===")
    print(f"Nombre d'intervalles analysés : {len(dt_pos)}")
    print(f"Intervalle moyen observé      : {mean_dt:.2f} s  (cible nominale = 600.00 s)")
    print(f"Test KS Exponentielle (k=1)   : D = {ks_exp.statistic:.4f}, p-value = {ks_exp.pvalue:.4f}")
    print(f"Test KS Erlang-{k_conf} (k={k_conf})         : D = {ks_erlang.statistic:.4f}, p-value = {ks_erlang.pvalue:.4f}")
    print(f"Écart-type / moyenne (k=1)    : {np.std(dt_pos)/mean_dt:.3f} (théorique Poisson = 1.000)")
    print(f"Écart-type / moyenne (k={k_conf})    : {np.std(erlang_samples)/np.mean(erlang_samples):.3f} "
          f"(théorique Erlang-{k_conf} = {1/np.sqrt(k_conf):.3f})\n")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    x1 = np.linspace(0, np.percentile(dt_pos, 99), 200)
    axes[0].hist(dt_pos, bins=30, density=True, alpha=0.55, color="#ff2e93", label="Données réelles Δt")
    axes[0].plot(x1, stats.expon.pdf(x1, scale=mean_dt), "k--", lw=2, label=f"Exponentielle (λ={rate_lambda:.4f}/s)")
    axes[0].set_title("Arrivée d'un bloc (k=1) : Poisson / Exponentielle")
    axes[0].set_xlabel("Temps inter-bloc (s)")
    axes[0].set_ylabel("Densité")
    axes[0].legend()

    xk = np.linspace(0, np.max(erlang_samples) * 1.1, 200)
    axes[1].hist(erlang_samples, bins=18, density=True, alpha=0.55, color="#00b4d8", label=f"Sommes réelles de {k_conf} blocs")
    axes[1].plot(xk, stats.gamma.pdf(xk, a=k_conf, scale=mean_dt), "k--", lw=2, label=f"Erlang-{k_conf} théorique")
    axes[1].set_title(f"Finalité à {k_conf} confirmations : Loi d'Erlang-{k_conf}")
    axes[1].set_xlabel(f"Durée pour {k_conf} blocs (s)")
    axes[1].legend()

    plt.tight_layout()
    plt.savefig("bitcoin_poisson_vs_erlang.png", dpi=150)
    plt.close(fig)


def verify_landauer_bound(asic_j_per_th: float = 15.0, temp_kelvin: float = 310.15):
    """Compare un ASIC Bitcoin moderne (15 J/TH) à k_B * T * ln(2) à 37 °C."""
    k_B = 1.380649e-23
    e_landauer = k_B * temp_kelvin * np.log(2.0)
    bits_erased_per_hash_est = 1.0e4
    e_per_hash_actual = asic_j_per_th * 1e-12
    e_per_bit_actual = e_per_hash_actual / bits_erased_per_hash_est
    xi_tech = e_per_bit_actual / e_landauer

    print("=== 2. BORNE DE LANDAUER & DISSIPATION Ξ_tech (37 °C) ===")
    print(f"E_Landauer (k_B T ln 2)        : {e_landauer:.3e} J/bit")
    print(f"Efficacité ASIC prise          : {asic_j_per_th:.1f} J/TH ({e_per_hash_actual:.2e} J/hash)")
    print(f"Énergie estimée par bit effacé : {e_per_bit_actual:.2e} J/bit")
    print(f"Facteur Ξ_tech = E / E_Landauer: {xi_tech:.2e}\n")


def verify_concrete_kms_model(n: int = 4, beta: float = 1.3, a_time: float = 0.7):
    """Vérifie KMS complet et la symétrie critique 1/2 sur un Hamiltonien non diagonal M_4(ℂ)."""
    rng = np.random.default_rng(42)
    M = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    H = 0.5 * (M + M.conj().T)
    X = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    Y = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))

    unnorm_rho = expm(-beta * H)
    rho = unnorm_rho / np.trace(unnorm_rho)

    omega = lambda A: np.trace(rho @ A)
    sigma = lambda z, A: expm(1j * z * H) @ A @ expm(-1j * z * H)

    err_kms = abs(omega(X @ sigma(a_time + 1j * beta, Y)) - omega(sigma(a_time, Y) @ X))
    err_mid = abs(omega(X @ sigma(0.5j * beta, Y)) - omega(Y @ sigma(0.5j * beta, X)))

    print("=== 3. MODÈLE CONCRET KMS SUR M_4(ℂ) ===")
    print(f"Tr(ρ) = {np.trace(rho):.12f}")
    print(f"Erreur KMS            = {err_kms:.3e}")
    print(f"Erreur ligne critique = {err_mid:.3e}\n")
    assert err_kms < 1e-12 and err_mid < 1e-12


def _synthetic_2core_edges(n_nodes: int = 240, n_tx: int = 900, seed: int = 2026) -> dict:
    """Repli déterministe reproduisant un graphe multi-entrées/sorties avec feuilles et boucles."""
    rng = np.random.default_rng(seed)
    edges = {}
    for k in range(n_tx):
        u = f"bc1q_synth_{int(rng.pareto(1.5) * 40) % n_nodes}"
        v = f"bc1q_synth_{int(rng.pareto(1.5) * 40 + rng.integers(1, n_nodes)) % n_nodes}"
        if u == v:
            continue
        if u > v:
            u, v = v, u
        val = int(rng.lognormal(10.0, 2.0))
        tx_int = int(hashlib.sha256(f"synth_tx_{k}_{u}_{v}".encode()).hexdigest()[:16], 16)
        rec = edges.setdefault((u, v), [0, 0])
        rec[0] += val
        rec[1] ^= tx_int
    return edges


def verify_empirical_gue_on_mempool_blocks(
    n_recent_blocks: int = 4,
    pages_per_block: int = 4,
    request_pause_s: float = 0.15,
    strict_live: bool = False,
):
    """
    Étape 4 : mesure par ablation l'escalier spectral (Arbre b_1=0 -> GOE -> GUE)
    sur le 2-cœur cyclique (b_1 >= 1) extrait de blocs Bitcoin réels via mempool.space.
    """
    edges = {}
    source_label = "mempool.space"
    try:
        blocks = requests.get("https://mempool.space/api/blocks", timeout=15, verify=CA_BUNDLE).json()[:n_recent_blocks]
        for blk in blocks:
            bhash = blk["id"]
            for p_idx in range(pages_per_block):
                start_idx = p_idx * 25
                r = requests.get(f"https://mempool.space/api/block/{bhash}/txs/{start_idx}", timeout=15, verify=CA_BUNDLE)
                if r.status_code != 200:
                    break
                txs = r.json()
                if not txs:
                    break
                for tx in txs:
                    tx_int = int(hashlib.sha256(tx["txid"].encode()).hexdigest()[:16], 16)
                    in_addrs = {
                        vin.get("prevout", {}).get("scriptpubkey_address")
                        for vin in tx.get("vin", [])
                        if vin.get("prevout") and vin["prevout"].get("scriptpubkey_address")
                    }
                    for vout in tx.get("vout", []):
                        out_addr = vout.get("scriptpubkey_address")
                        val = vout.get("value", 0)
                        if not out_addr or val <= 0:
                            continue
                        for in_addr in in_addrs:
                            if in_addr != out_addr:
                                u, v = (in_addr, out_addr) if in_addr < out_addr else (out_addr, in_addr)
                                rec = edges.setdefault((u, v), [0, 0])
                                rec[0] += val
                                rec[1] ^= tx_int
                if request_pause_s > 0:
                    time.sleep(request_pause_s)
    except Exception as e:
        if strict_live:
            raise RuntimeError(f"Échec mempool.space en mode --strict-live : {e}") from e
        print(f"=== 4. TRANSITION SPECTRALE : repli synthétique ({e}) ===")
        edges = _synthetic_2core_edges()
        source_label = "synthétique (repli)"

    adj = {}
    for u, v in edges:
        adj.setdefault(u, set()).add(v)
        adj.setdefault(v, set()).add(u)
    while True:
        leaves = [n for n, nbrs in adj.items() if len(nbrs) < 2]
        if not leaves:
            break
        for n in leaves:
            for nb in list(adj[n]):
                adj[nb].discard(n)
            del adj[n]

    nodes = sorted(adj.keys())
    if len(nodes) < 40:
        print(
            f"=== 4. TRANSITION SPECTRALE ({source_label}) : 2-cœur trop petit "
            f"(|V_2core|={len(nodes)}) ; augmentez --blocks ou pages_per_block. ==="
        )
        return

    idx = {n: i for i, n in enumerate(nodes)}
    N = len(nodes)
    W = np.zeros((N, N), dtype=float)
    Theta = np.zeros((N, N), dtype=float)
    for (u, v), (sats, h_int) in edges.items():
        if u in idx and v in idx:
            i, j = idx[u], idx[v]
            W[i, j] = W[j, i] = np.log1p(float(sats))
            ang = 2.0 * np.pi * ((h_int % (2**64)) / float(2**64))
            Theta[i, j], Theta[j, i] = ang, -ang

    _, labels = connected_components(W > 0, directed=False)
    keep = np.where(labels == np.argmax(np.bincount(labels)))[0]
    W, Theta = W[np.ix_(keep, keep)], Theta[np.ix_(keep, keep)]
    N = len(keep)
    E_count = int(np.sum(W > 0) // 2)
    b1 = E_count - N + 1

    mst = minimum_spanning_tree(W).toarray()
    W_tree = mst + mst.T
    Theta_tree = np.where(W_tree > 0, Theta, 0.0)

    def bulk_ratios(W_mat, Th_mat):
        deg = np.sum(W_mat, axis=1)
        isd = np.where(deg > 0, 1.0 / np.sqrt(deg), 0.0)
        A_mag = W_mat * np.exp(1j * Th_mat)
        L_norm = np.eye(len(deg), dtype=complex) - (isd[:, None] * A_mag * isd[None, :])
        L_norm = 0.5 * (L_norm + L_norm.conj().T)
        ev = np.sort(np.real(np.linalg.eigvalsh(L_norm)))
        n_ev = len(ev)
        bulk = ev[int(0.1 * n_ev):int(0.9 * n_ev)] if n_ev >= 60 else ev
        sp = np.diff(bulk)
        sp = sp[sp > 1e-9]
        if len(sp) < 2:
            sp_all = np.diff(ev)
            sp = sp_all[sp_all > 1e-9]
        if len(sp) < 2:
            return np.array([np.nan])
        return np.minimum(sp[:-1], sp[1:]) / np.maximum(sp[:-1], sp[1:])

    r_tree = bulk_ratios(W_tree, Theta_tree)
    r_goe  = bulk_ratios(W, np.zeros_like(Theta))
    r_gue  = bulk_ratios(W, Theta)

    print(f"=== 4. TRANSITION SPECTRALE ({source_label} · 2-cœur : N={N}, E={E_count}, b₁={b1}) ===")
    print(f"(A) Arbre couvrant (b₁=0) + SHA-256 : <r_tilde> = {np.mean(r_tree):.4f} (réf. Poisson = 0.3863)")
    print(f"(B) Maillage réel  (b₁>0), θ=0       : <r_tilde> = {np.mean(r_goe):.4f} (réf. GOE     = 0.5307)")
    print(f"(C) Maillage réel  (b₁>0) + SHA-256 : <r_tilde> = {np.mean(r_gue):.4f} (réf. GUE     = 0.5996)")

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    means = [np.mean(r_tree), np.mean(r_goe), np.mean(r_gue)]
    sems  = [
        np.std(r_tree) / np.sqrt(max(1, len(r_tree))),
        np.std(r_goe)  / np.sqrt(max(1, len(r_goe))),
        np.std(r_gue)  / np.sqrt(max(1, len(r_gue))),
    ]
    labels_bar = ["Arbre b₁=0\n+ SHA-256", "2-Cœur b₁>0\nθ = 0 (GOE)", "2-Cœur b₁>0\n+ SHA-256 (GUE)"]
    ax.bar(labels_bar, means, yerr=sems, capsize=5, color=["#94a3b8", "#00e5ff", "#ff2e93"], alpha=0.88)
    ax.axhline(0.3863, color="#cbd5e1", ls=":", lw=1.2, label="Poisson (0.386)")
    ax.axhline(0.5307, color="#00e5ff", ls="--", lw=1.2, label="GOE (0.531)")
    ax.axhline(0.5996, color="#ffcc00", ls="-", lw=1.4, label="GUE (0.600)")
    ax.set_ylabel("Ratio moyen <r̃>")
    ax.set_title(f"Transition Spectrale ({source_label} · N={N}, b₁={b1})")
    ax.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig("bitcoin_2core_rmt_ladder.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Audit numérique Nakamoto")
    parser.add_argument("--strict-live", action="store_true", help="Interdit le repli synthétique")
    parser.add_argument("--blocks", type=int, default=6, help="Nombre de blocs récents")
    args = parser.parse_args()

    print(f"CA_BUNDLE actif : {CA_BUNDLE}\n")
    verify_landauer_bound(asic_j_per_th=15.0, temp_kelvin=310.15)
    verify_concrete_kms_model(n=4, beta=1.3, a_time=0.7)
    try:
        ts = fetch_recent_bitcoin_blocks(n_blocks=300)
        analyze_interblock_times(ts, k_conf=6)
    except Exception as e:
        if args.strict_live:
            raise
        print(f"API mempool.space inaccessible ({e}). Utilisation d'un échantillon simulé.")
        rng = np.random.default_rng(7)
        fake_dt = rng.exponential(scale=582.0, size=299)
        fake_ts = np.concatenate([[0.0], np.cumsum(fake_dt)])
        analyze_interblock_times(fake_ts, k_conf=6)
    verify_empirical_gue_on_mempool_blocks(n_recent_blocks=args.blocks, strict_live=args.strict_live)