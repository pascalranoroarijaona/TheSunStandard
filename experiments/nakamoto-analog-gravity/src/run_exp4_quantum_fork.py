#!/usr/bin/env python3
"""
run_exp4_quantum_fork.py
Expérience 4 : Modèle jouet quantique à 9 qubits (matrice densité exacte 512×512)
du consensus de Nakamoto :
- 4A. Quantum Switch d'ordre causal indéfini (|B₁ ≺ B₂⟩ + |B₂ ≺ B₁⟩)/√2 sous amortissement
      de phase GKSL γ : visibilité interférentielle V(γ) vs borne causale classique.
- 4B. Contrainte intemporelle de Page–Wootters (Ĥ_mineurs - Ĥ_chaîne)|Ψ⟩ = 0 :
      émergence du temps relationnel P(hauteur=k | horloge=t) et violation sous décohérence.
- 4C. Darwinisme quantique : redondance de l'information mutuelle I(S : F_m) / H_S
      sur M = 6 qubits vérificateurs P2P (émergence d'un consensus classique objectif).
"""

import argparse
import csv
import json
import math
import os
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


def partial_trace_keep(rho_mat: np.ndarray, n_total: int, keep_qubits: list[int]) -> np.ndarray:
    keep = sorted(keep_qubits)
    trace_out = [q for q in range(n_total) if q not in keep]
    perm = keep + trace_out + [q + n_total for q in keep] + [q + n_total for q in trace_out]
    tens = rho_mat.reshape([2] * (2 * n_total)).transpose(perm)
    d_keep = 1 << len(keep)
    d_tr = 1 << len(trace_out)
    tens = tens.reshape(d_keep, d_tr, d_keep, d_tr)
    return np.einsum("aibi->ab", tens)


def von_neumann_entropy(rho_sub: np.ndarray) -> float:
    evals = np.linalg.eigvalsh(0.5 * (rho_sub + rho_sub.conj().T))
    evals = evals[evals > 1e-12]
    return float(-np.sum(evals * np.log2(evals)))


def apply_gate(rho_m: np.ndarray, n_total: int, targets: list[int], u_gate: np.ndarray) -> np.ndarray:
    k = len(targets)
    rest = [q for q in range(n_total) if q not in targets]
    perm = list(targets) + rest + [q + n_total for q in targets] + [q + n_total for q in rest]
    inv_perm = np.argsort(perm)
    d_t = 1 << k
    d_r = 1 << (n_total - k)
    arr = rho_m.reshape([2] * (2 * n_total)).transpose(perm).reshape(d_t, d_r, d_t, d_r)
    arr = np.einsum("ab,bcde,fd->acfe", u_gate, arr, u_gate.conj())
    return arr.reshape([2] * (2 * n_total)).transpose(inv_perm).reshape(1 << n_total, 1 << n_total)


def apply_dephasing(rho_m: np.ndarray, n_total: int, target: int, gamma: float) -> np.ndarray:
    g = min(1.0, max(0.0, float(gamma)))
    k0 = np.array([[1.0, 0.0], [0.0, math.sqrt(1.0 - g)]], dtype=np.complex128)
    k1 = np.array([[0.0, 0.0], [0.0, math.sqrt(g)]], dtype=np.complex128)
    return apply_gate(rho_m, n_total, [target], k0) + apply_gate(rho_m, n_total, [target], k1)


def run_quantum_switch_sweep(gammas: np.ndarray) -> list[dict]:
    """
    2 qubits : q0 = contrôle d'ordre causal, q1 = registre d'état UTXO cible.
    Deux transitions non commutatives U_B1 = exp(-i π/3 X), U_B2 = exp(-i π/3 Z).
    """
    x_mat = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    z_mat = np.array([[1, 0], [0, -1]], dtype=np.complex128)
    i2 = np.eye(2, dtype=np.complex128)
    phi = math.pi / 3.0
    u_b1 = math.cos(phi) * i2 - 1j * math.sin(phi) * x_mat
    u_b2 = math.cos(phi) * i2 - 1j * math.sin(phi) * z_mat

    # Opérateur Quantum Switch : |0⟩⟨0| ⊗ (U_B2 U_B1) + |1⟩⟨1| ⊗ (U_B1 U_B2)
    u_12 = u_b2 @ u_b1
    u_21 = u_b1 @ u_b2
    u_switch = np.zeros((4, 4), dtype=np.complex128)
    u_switch[0:2, 0:2] = u_12
    u_switch[2:4, 2:4] = u_21

    had = np.array([[1, 1], [1, -1]], dtype=np.complex128) / math.sqrt(2.0)
    psi0 = np.array([1, 0, 1, 0], dtype=np.complex128) / math.sqrt(2.0)  # |+⟩_ord ⊗ |0⟩_ledger
    rho0 = np.outer(psi0, psi0.conj())

    out = []
    for g in gammas:
        rho = apply_gate(rho0, 2, [0, 1], u_switch)
        rho = apply_dephasing(rho, 2, 0, float(g))
        rho = apply_gate(rho, 2, [0], had)
        rho_ctrl = partial_trace_keep(rho, 2, [0])
        p_plus = float(rho_ctrl[0, 0].real)
        p_minus = float(rho_ctrl[1, 1].real)
        # Visibilité cohérente du commutateur par rapport au mélange causalement séparable (γ=1)
        vis = abs(p_plus - p_minus)
        coherence_l1 = 2.0 * float(abs(partial_trace_keep(apply_dephasing(rho0, 2, 0, float(g)), 2, [0])[0, 1]))
        out.append({
            "gamma": round(float(g), 4),
            "p_ctrl_plus": round(p_plus, 4),
            "p_ctrl_minus": round(p_minus, 4),
            "switch_visibility": round(vis, 4),
            "causal_coherence_l1": round(coherence_l1, 4),
        })
    return out


def run_page_wootters_model(gammas: np.ndarray) -> tuple[list[dict], list[dict]]:
    """
    État stationnaire intemporel à 4 niveaux d'horloge (2 qubits horloge + 2 qubits hauteur chaîne) :
    |Ψ_PW⟩ = (1/2) ∑_{t=0..3} |t⟩_C ⊗ |h=t⟩_M satisfaisant (Ĥ_M - Ĥ_C)|Ψ_PW⟩ = 0.
    """
    d_lvl = 4
    omega = 1.0
    # Base de Fourier pour générateur de translation temporelle Ĥ = ∑ k ω |E_k⟩⟨E_k|
    dft = np.fft.fft(np.eye(d_lvl, dtype=np.complex128)) / math.sqrt(d_lvl)
    h_op = dft.conj().T @ np.diag(omega * np.arange(d_lvl, dtype=float)) @ dft
    i4 = np.eye(d_lvl, dtype=np.complex128)
    j_constraint = np.kron(i4, h_op) - np.kron(h_op, i4)
    j2_op = j_constraint.conj().T @ j_constraint

    psi_pw = np.zeros(16, dtype=np.complex128)
    for t in range(d_lvl):
        psi_pw[t * d_lvl + t] = 0.5
    rho_pw = np.outer(psi_pw, psi_pw.conj())

    cond_probs = []
    for t in range(d_lvl):
        proj_t = np.zeros((d_lvl, d_lvl), dtype=np.complex128)
        proj_t[t, t] = 1.0
        full_proj = np.kron(proj_t, i4)
        p_t = float(np.trace(full_proj @ rho_pw).real)
        row = {"clock_tick": t}
        for h in range(d_lvl):
            proj_th = np.zeros((16, 16), dtype=np.complex128)
            proj_th[t * d_lvl + h, t * d_lvl + h] = 1.0
            row[f"P_height_{h}"] = round(float(np.trace(proj_th @ rho_pw).real) / max(1e-12, p_t), 4)
        cond_probs.append(row)

    pw_stability = []
    for g in gammas:
        # Déphasage sur les 2 qubits d'horloge (q0, q1 dans l'espace 4-qubits = dim 16)
        rho_g = apply_dephasing(rho_pw, 4, 0, float(g))
        rho_g = apply_dephasing(rho_g, 4, 1, float(g))
        viol = float(np.trace(j2_op @ rho_g).real)
        pw_stability.append({
            "gamma": round(float(g), 4),
            "pw_constraint_variance": round(max(0.0, viol), 5),
        })
    return cond_probs, pw_stability


def run_quantum_darwinism(n_verifiers: int = 6) -> list[dict]:
    """
    9 qubits : q0 = ordre du fork, q1,q2 = registres PoW des mineurs A et B,
    q3..q8 = M = 6 vérificateurs P2P observant l'ordre des blocs sous 3 angles de couplage.
    """
    n_q = 3 + n_verifiers
    dim = 1 << n_q
    psi = np.zeros(dim, dtype=np.complex128)
    idx_a = (0 << (n_q - 1)) | (2 << (n_q - 3))
    idx_b = (1 << (n_q - 1)) | (1 << (n_q - 3))
    psi[idx_a] = 1.0 / math.sqrt(2.0)
    psi[idx_b] = 1.0 / math.sqrt(2.0)
    rho_init = np.outer(psi, psi.conj())

    regimes = [
        ("couplage_faible", 0.28 * (math.pi / 2.0), 0.10),
        ("couplage_intermediaire", 0.58 * (math.pi / 2.0), 0.10),
        ("consensus_fort", 0.88 * (math.pi / 2.0), 0.10),
    ]
    curves = []
    for label, theta, gamma_env in regimes:
        c, s = math.cos(theta / 2.0), math.sin(theta / 2.0)
        ry_pos = np.array([[c, -s], [s, c]], dtype=np.complex128)
        ry_neg = np.array([[c, s], [-s, c]], dtype=np.complex128)
        u_mon = np.zeros((4, 4), dtype=np.complex128)
        u_mon[0:2, 0:2] = ry_neg
        u_mon[2:4, 2:4] = ry_pos

        rho = rho_init.copy()
        for v in range(3, 3 + n_verifiers):
            rho = apply_gate(rho, n_q, [0, v], u_mon)
        rho = apply_dephasing(rho, n_q, 0, gamma_env)

        h_sys = max(1e-9, von_neumann_entropy(partial_trace_keep(rho, n_q, [0])))
        for m in range(1, n_verifiers + 1):
            frag = list(range(3, 3 + m))
            s_frag = von_neumann_entropy(partial_trace_keep(rho, n_q, frag))
            s_joint = von_neumann_entropy(partial_trace_keep(rho, n_q, [0] + frag))
            mi = s_sys_mi = (h_sys + s_frag - s_joint) / h_sys
            curves.append({
                "regime": label,
                "fragment_size_m": m,
                "I_over_HS": round(float(s_sys_mi), 4),
            })
    return curves


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifiers", type=int, default=6)
    ap.add_argument("--gamma-steps", type=int, default=25)
    args = ap.parse_args()

    os.makedirs("results", exist_ok=True)
    gammas = np.linspace(0.0, 1.0, args.gamma_steps)

    switch_rows = run_quantum_switch_sweep(gammas)
    pw_cond, pw_stab = run_page_wootters_model(gammas)
    darwin_rows = run_quantum_darwinism(n_verifiers=min(6, max(3, args.verifiers)))

    summary = {
        "hilbert_qubits": 3 + min(6, max(3, args.verifiers)),
        "switch_visibility_gamma0": switch_rows[0]["switch_visibility"],
        "switch_visibility_gamma1": switch_rows[-1]["switch_visibility"],
        "page_wootters_vacuum_variance": pw_stab[0]["pw_constraint_variance"],
        "page_wootters_decohered_variance": pw_stab[-1]["pw_constraint_variance"],
        "quantum_switch_sweep": switch_rows,
        "page_wootters_conditional": pw_cond,
        "page_wootters_stability": pw_stab,
        "quantum_darwinism": darwin_rows,
    }

    Path("results/exp4_quantum_fork.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    with open("results/exp4_quantum_fork.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(switch_rows[0].keys()))
        w.writeheader()
        w.writerows(switch_rows)

    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.5))

    axes[0].plot(
        [r["gamma"] for r in switch_rows],
        [r["switch_visibility"] for r in switch_rows],
        "o-", color="#8b5cf6", lw=2.2, label=r"Visibilité Quantum Switch $\mathcal{V}(\gamma)$"
    )
    axes[0].axhline(
        switch_rows[-1]["switch_visibility"], color="k", ls="--", lw=1.4,
        label="Limite classique séparable (γ=1)"
    )
    axes[0].set_xlabel(r"Taux d'amortissement de phase GKSL $\gamma$")
    axes[0].set_ylabel(r"Visibilité interférentielle $\mathcal{V}$")
    axes[0].set_title("4A. Superposition causale de forks")
    axes[0].grid(alpha=0.25)
    axes[0].legend()

    axes[1].plot(
        [r["gamma"] for r in pw_stab],
        [r["pw_constraint_variance"] for r in pw_stab],
        "s-", color="#ec4899", lw=2.2, label=r"$\langle (\hat{H}_M - \hat{H}_C)^2 \rangle$"
    )
    axes[1].set_xlabel(r"Décohérence de l'horloge PoW $\gamma$")
    axes[1].set_ylabel("Variance de la contrainte de Wheeler–DeWitt")
    axes[1].set_title("4B. Stabilité du temps de Page–Wootters")
    axes[1].grid(alpha=0.25)
    axes[1].legend()

    colors = {"couplage_faible": "#94a3b8", "couplage_intermediaire": "#0ea5e9", "consensus_fort": "#10b981"}
    for reg in ("couplage_faible", "couplage_intermediaire", "consensus_fort"):
        sub = [r for r in darwin_rows if r["regime"] == reg]
        axes[2].plot(
            [r["fragment_size_m"] for r in sub],
            [r["I_over_HS"] for r in sub],
            "D-", color=colors[reg], lw=2.2, label=reg.replace("_", " ")
        )
    axes[2].axhline(1.0, color="#f59e0b", ls="--", lw=1.5, label=r"Plateau objectif $I = H_{\mathcal{S}}$")
    axes[2].set_xlabel(r"Nombre de vérificateurs interrogés $m$")
    axes[2].set_ylabel(r"Information mutuelle normalisée $I(\mathcal{S}:\mathcal{F}_m)/H_{\mathcal{S}}$")
    axes[2].set_title("4C. Darwinisme quantique du consensus")
    axes[2].grid(alpha=0.25)
    axes[2].legend()

    plt.tight_layout()
    plt.savefig("results/exp4_quantum_fork.png", dpi=160)
    plt.close(fig)

    print("\n=== RÉSULTATS EXPÉRIENCE 4 (MODÈLE JOUET QUANTIQUE 9 QUBITS) ===", flush=True)
    print(
        f"  Visibilité Quantum Switch : V(0)={switch_rows[0]['switch_visibility']:.4f} "
        f"-> V(1)={switch_rows[-1]['switch_visibility']:.4f}",
        flush=True,
    )
    print(
        f"  Contrainte Page–Wootters  : Var(0)={pw_stab[0]['pw_constraint_variance']:.5f} "
        f"-> Var(1)={pw_stab[-1]['pw_constraint_variance']:.4f}",
        flush=True,
    )


if __name__ == "__main__":
    main()