#!/usr/bin/env python3
"""
nakamoto_real_data.py
Vérification numérique sur données réelles Bitcoin + modèle concret KMS M_n(ℂ)
+ borne thermodynamique de Landauer (Ξ_tech).

Dépendances : pip install numpy scipy requests matplotlib
"""

import requests
import numpy as np
from scipy import stats
from scipy.linalg import expm
import matplotlib.pyplot as plt


# =============================================================================
# 1. DONNÉES RÉELLES BITCOIN : POISSON (k=1) vs ERLANG-k (k=6 confirmations)
# =============================================================================

def fetch_recent_bitcoin_blocks(n_blocks: int = 300) -> np.ndarray:
    """
    Récupère les timestamps réels des n derniers blocs via l'API publique mempool.space.
    (Retourne un tableau trié chronologiquement en secondes Unix.)
    """
    timestamps = []
    url = "https://mempool.space/api/blocks"
    while len(timestamps) < n_blocks:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        for blk in batch:
            timestamps.append(blk["timestamp"])
        # Pagination : repartir juste avant la hauteur la plus basse du lot
        lowest_height = batch[-1]["height"]
        url = f"https://mempool.space/api/blocks/{lowest_height - 1}"
    timestamps = sorted(set(timestamps))[-n_blocks:]
    return np.array(timestamps, dtype=float)


def analyze_interblock_times(timestamps: np.ndarray, k_conf: int = 6):
    """Compare empiriquement Δt (Poisson/Exponentielle) et ∑_k Δt (Erlang-k)."""
    dt = np.diff(timestamps)
    # Filtrer les horodatages anormaux <= 0 (le protocole autorise une légère dérive d'horloge)
    dt_pos = dt[dt > 0]
    mean_dt = np.mean(dt_pos)
    rate_lambda = 1.0 / mean_dt

    # Test KS : Δt ~ Exponentielle(scale = mean_dt)
    ks_exp = stats.kstest(dt_pos, "expon", args=(0, mean_dt))

    # Sommes disjointes de k_conf blocs consécutifs ~ Erlang-k (Gamma(shape=k, scale=mean_dt))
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

    # Graphique comparatif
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
    print("-> Graphique enregistré : bitcoin_poisson_vs_erlang.png\n")


# =============================================================================
# 2. BORNE DE LANDAUER RÉELLE & FACTEUR Ξ_tech
# =============================================================================

def verify_landauer_bound(asic_j_per_th: float = 15.0, temp_kelvin: float = 310.15):
    """
    Compare l'énergie réelle d'un ASIC Bitcoin moderne (ex: 15 J / TH = 15e-12 J/hash)
    à la borne de Landauer k_B * T * ln(2) pour un bit irréversiblement effacé.
    Température de référence : 310.15 K (37 °C).
    """
    k_B = 1.380649e-23  # J/K (constante exacte SI)
    e_landauer = k_B * temp_kelvin * np.log(2.0)  # J / bit

    # Un double SHA-256 exécute 2 * 64 rondes; ordre de grandeur ~10^4 bits irréversibles/hash
    bits_erased_per_hash_est = 1.0e4
    e_per_hash_actual = asic_j_per_th * 1e-12  # J / hash
    e_per_bit_actual = e_per_hash_actual / bits_erased_per_hash_est
    xi_tech = e_per_bit_actual / e_landauer

    print("=== 2. BORNE DE LANDAUER & DISSIPATION Ξ_tech (37 °C) ===")
    print(f"E_Landauer (k_B T ln 2)        : {e_landauer:.3e} J/bit")
    print(f"Efficacité ASIC prise          : {asic_j_per_th:.1f} J/TH ({e_per_hash_actual:.2e} J/hash)")
    print(f"Énergie estimée par bit effacé : {e_per_bit_actual:.2e} J/bit")
    print(f"Facteur Ξ_tech = E / E_Landauer: {xi_tech:.2e} (>> 1, marge vers la limite réversible 2140)\n")


# =============================================================================
# 3. MODÈLE CONCRET NON TRIVIAL KMS SUR M_4(ℂ)
# =============================================================================

def verify_concrete_kms_model(n: int = 4, beta: float = 1.3, a_time: float = 0.7):
    """
    Construit un vrai Hamiltonien hermitien non diagonal H ∈ M_4(ℂ),
    l'état thermique ρ = exp(-βH)/Z, et vérifie numériquement :
      (a) ω(X * σ_{a + iβ}(Y)) = ω(σ_a(Y) * X)   [Condition KMS complète]
      (b) ω(X * σ_{iβ/2}(Y))   = ω(Y * σ_{iβ/2}(X)) [Symétrie sur la droite critique 1/2]
    """
    rng = np.random.default_rng(42)
    # Matrice hermitienne aléatoire H = (M + M†)/2
    M = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    H = 0.5 * (M + M.conj().T)

    # Observables arbitraires X, Y non commutatives
    X = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
    Y = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))

    # État thermique ρ = exp(-β H) / Tr(exp(-β H))
    unnorm_rho = expm(-beta * H)
    Z = np.trace(unnorm_rho)
    rho = unnorm_rho / Z

    def omega(A):
        return np.trace(rho @ A)

    def sigma(z, A):
        # σ_z(A) = e^{i z H} A e^{-i z H}
        return expm(1j * z * H) @ A @ expm(-1j * z * H)

    # (a) Vérification KMS : ω(X σ_{a + iβ}(Y)) vs ω(σ_a(Y) X)
    # Note : selon la convention de signe, exp(-β H) = exp(i (iβ) H)
    lhs_kms = omega(X @ sigma(a_time + 1j * beta, Y))
    rhs_kms = omega(sigma(a_time, Y) @ X)
    err_kms = abs(lhs_kms - rhs_kms)

    # (b) Symétrie sur la droite critique b = β/2 : ω(X σ_{iβ/2}(Y)) = ω(Y σ_{iβ/2}(X))
    lhs_mid = omega(X @ sigma(0.5j * beta, Y))
    rhs_mid = omega(Y @ sigma(0.5j * beta, X))
    err_mid = abs(lhs_mid - rhs_mid)

    print("=== 3. MODÈLE CONCRET KMS SUR M_4(ℂ) ===")
    print(f"Tr(ρ) = {np.trace(rho):.12f}  (normalisation exacte = 1)")
    print(f"Erreur KMS |ω(X σ_{{a+iβ}}(Y)) - ω(σ_a(Y) X)| = {err_kms:.3e}")
    print(f"Erreur ligne critique 1/2                     = {err_mid:.3e}")
    assert err_kms < 1e-12 and err_mid < 1e-12, "Échec de vérification numérique KMS !"
    print("✓ Identité KMS complète et symétrie critique 1/2 vérifiées à précision machine (< 1e-12).\n")


if __name__ == "__main__":
    verify_landauer_bound(asic_j_per_th=15.0, temp_kelvin=310.15)
    verify_concrete_kms_model(n=4, beta=1.3, a_time=0.7)
    try:
        ts = fetch_recent_bitcoin_blocks(n_blocks=300)
        analyze_interblock_times(ts, k_conf=6)
    except Exception as e:
        print(f"API mempool.space inaccessible ({e}). Utilisation d'un échantillon simulé de secours.")
        rng = np.random.default_rng(7)
        fake_dt = rng.exponential(scale=582.0, size=299)
        fake_ts = np.concatenate([[0.0], np.cumsum(fake_dt)])
        analyze_interblock_times(fake_ts, k_conf=6)