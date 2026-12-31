#!/usr/bin/env python3
"""
tests/test_celestial_twin.py
Suite de tests unitaires pytest couvrant les invariants algébriques, numériques et
topologiques du modèle Jumeau Numérique Céleste (cas nominaux + cas limites).

Exécution : pytest -q tests/test_celestial_twin.py
"""

import math
import numpy as np
import pytest


# ---------------------------------------------------------------------------
# Fonctions pures de référence (auto-contenues pour audit unitaire sans réseau)
# ---------------------------------------------------------------------------
def celestial_shadow(d: float, delta: complex) -> complex:
    """Ombre conforme S_d(Delta) = d - Delta sur le plan complexe a + ib."""
    return complex(d, 0.0) - delta


def bms_eigenvalue(ell: int) -> int:
    """Valeur propre (l - 1) * l * (l + 1) * (l + 2) sur S^2."""
    if ell < 0:
        raise ValueError("Harmonic degree ell must be >= 0")
    return (ell - 1) * ell * (ell + 1) * (ell + 2)


def htlc_transition(cap_a: int, cap_b: int, amount: int, fee: int, reserve: int = 1000):
    """Machine à états HTLC entière avec préconditions strictes de solvabilité."""
    if any(x < 0 for x in (cap_a, cap_b, amount, fee, reserve)):
        raise ValueError("Channel balances, amount, fee, and reserve must be non-negative")
    if amount == 0:
        raise ValueError("HTLC amount must be strictly positive")
    if cap_a < amount + fee + reserve:
        raise ValueError("Insufficient outbound liquidity above channel reserve")
    total = cap_a + cap_b
    locked = (cap_a - amount - fee, cap_b, amount + fee)
    settled = (cap_a - amount - fee, cap_b + amount, fee)
    refunded = (cap_a, cap_b, 0)
    assert sum(locked) == total
    assert sum(settled) == total
    assert sum(refunded) == total
    return {"total": total, "locked": locked, "settled": settled, "refunded": refunded}


def normalized_magnetic_laplacian(weights: np.ndarray, phases: np.ndarray) -> np.ndarray:
    """
    Construit L^(theta) = I_active - D^{-1/2} A^(theta) D^{-1/2} en protégeant
    explicitement les sommets isolés (degré 0 -> pas de division par zéro).
    """
    if weights.shape != phases.shape or weights.ndim != 2 or weights.shape[0] != weights.shape[1]:
        raise ValueError("weights and phases must be matching square matrices")
    if np.any(weights < 0):
        raise ValueError("Edge weights must be non-negative")
    # Symétrisation stricte des poids et antisymétrisation des phases
    w_sym = 0.5 * (weights + weights.T)
    np.fill_diagonal(w_sym, 0.0)
    th_anti = 0.5 * (phases - phases.T)

    deg = np.sum(w_sym, axis=1)
    inv_sqrt_deg = np.zeros_like(deg, dtype=float)
    active = deg > 0.0
    inv_sqrt_deg[active] = 1.0 / np.sqrt(deg[active])

    a_mag = w_sym * np.exp(1j * th_anti)
    norm_adj = (inv_sqrt_deg[:, None] * a_mag) * inv_sqrt_deg[None, :]
    eye_active = np.diag(active.astype(float)).astype(complex)
    lap = eye_active - norm_adj
    return 0.5 * (lap + lap.conj().T)


def gap_ratio_r_tilde(evals: np.ndarray, eps: float = 1e-11) -> float:
    """Calcule <r_tilde> en gérant les spectres dégénérés ou trop courts sans ZeroDivisionError."""
    ev = np.sort(np.real(np.asarray(evals, dtype=float)))
    spacings = np.diff(ev)
    spacings = spacings[spacings > eps]
    if spacings.size < 2:
        return float("nan")
    s1, s2 = spacings[:-1], spacings[1:]
    denom = np.maximum(s1, s2)
    return float(np.mean(np.minimum(s1, s2) / denom))


def inverse_participation_ratio(eigvecs: np.ndarray) -> np.ndarray:
    """Calcule IPR_k = sum_u |psi_u^(k)|^4 pour chaque vecteur propre colonne."""
    norms = np.linalg.norm(eigvecs, axis=0, keepdims=True)
    if np.any(norms == 0):
        raise ValueError("Zero eigenvector encountered")
    psi = eigvecs / norms
    return np.sum(np.abs(psi) ** 4, axis=0)


# ---------------------------------------------------------------------------
# 1. TESTS D'OMBRE CONFORME SUR LA SÉRIE PRINCIPALE (a + ib)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("d,lam", [(1.0, 0.0), (1.0, 14.134725), (2.0, 0.0), (2.0, -7.35), (2.0, 42.1)])
def test_shadow_involution_and_principal_series(d: float, lam: float):
    delta = complex(0.5 * d, lam)  # a + ib avec a = d/2, b = lam
    shadowed = celestial_shadow(d, delta)
    # Sur l'axe critique Re(Delta) = d/2, l'ombre conjugue exactement a + ib -> a - ib
    assert shadowed == pytest.approx( delta.conjugate(), abs=1e-15 )
    # L'involution S_d(S_d(Delta)) restitue Delta à précision machine
    assert celestial_shadow(d, shadowed) == pytest.approx( delta, abs=1e-15 )


# ---------------------------------------------------------------------------
# 2. TESTS DU SPECTRE MULTIPOLAIRE BMS (ANNULATION l=0,1 & MONOTONIE l>=2)
# ---------------------------------------------------------------------------
def test_bms_multipole_spectrum_and_negative_guard():
    assert bms_eigenvalue(0) == 0
    assert bms_eigenvalue(1) == 0
    assert bms_eigenvalue(2) == 24
    assert bms_eigenvalue(3) == 120
    assert bms_eigenvalue(4) == 360
    assert bms_eigenvalue(5) == 840
    # Monotonie stricte pour tous les modes de mémoire actifs l >= 2
    vals = [bms_eigenvalue(k) for k in range(2, 25)]
    assert all(vals[i] < vals[i + 1] for i in range(len(vals) - 1))
    with pytest.raises(ValueError):
        bms_eigenvalue(-1)


# ---------------------------------------------------------------------------
# 3. TESTS HTLC : CONSERVATION ENTIÈRE & REJET DES ÉTATS INSOLVABLES
# ---------------------------------------------------------------------------
def test_htlc_integer_conservation_and_solvency_guards():
    res = htlc_transition(cap_a=1_000_000, cap_b=800_000, amount=120_000, fee=450, reserve=10_000)
    assert res["total"] == 1_800_000
    assert res["settled"] == (879_550, 920_000, 450)
    assert res["refunded"] == (1_000_000, 800_000, 0)

    # Contre-exemple 2 : tentative de dépense au-delà de la réserve -> rejet obligatoire
    with pytest.raises(ValueError, match="Insufficient outbound liquidity"):
        htlc_transition(cap_a=100_000, cap_b=50_000, amount=95_000, fee=500, reserve=10_000)

    # Montant nul ou frais négatifs interdits
    with pytest.raises(ValueError):
        htlc_transition(cap_a=100_000, cap_b=50_000, amount=0, fee=100)
    with pytest.raises(ValueError):
        htlc_transition(cap_a=100_000, cap_b=50_000, amount=1_000, fee=-5)


# ---------------------------------------------------------------------------
# 4. TESTS DE ROBUSTESSE FLOTTANTE IEEE-754 (MARKOV & RECOLLEMENT MARS)
# ---------------------------------------------------------------------------
def test_ieee754_extreme_scale_cancellation_limits():
    # À échelle modérée, le rejet de mode commun (a + xi) - (s + xi) est très précis
    s, a, xi = 3.2, 5.7, 4.1
    assert ((a + xi) - (s + xi)) == pytest.approx(a - s, abs=1e-14)

    # Documentation de la dérive catastrophique IEEE-754 si xi >> |a - s| (ex: xi = 1e16) :
    # justifie l'emploi d'entiers 64-bit (satoshis/msats) en comptabilité protocolaire !
    s_sats, a_sats, xi_sats = 320_000, 570_000, 10**18
    assert (a_sats + xi_sats) - (s_sats + xi_sats) == a_sats - s_sats  # Exact en int Python

    # Recollement carrollien Terre-Mars exact
    e_earth, e_mars, flux = 144_000, 120_000, 17_500
    assert (e_earth - flux) + (e_mars + flux) == e_earth + e_mars


# ---------------------------------------------------------------------------
# 5. TESTS SUR GRAPHES DÉCONNECTÉS, SOMMETS ISOLÉS & SPECTRES DÉGÉNÉRÉS
# ---------------------------------------------------------------------------
def test_disconnected_and_zero_degree_graph_laplacian():
    # Graphe de 5 nœuds : un triangle (0,1,2) + deux sommets totalement isolés (3,4)
    w = np.zeros((5, 5), dtype=float)
    th = np.zeros((5, 5), dtype=float)
    w[0, 1] = w[1, 2] = w[2, 0] = 2.5
    th[0, 1], th[1, 2], th[2, 0] = 0.4, 0.3, -0.2

    lap = normalized_magnetic_laplacian(w, th)
    assert not np.isnan(lap).any() and not np.isinf(lap).any()
    # Hermiticité stricte L == L^dagger
    assert np.allclose(lap, lap.conj().T, atol=1e-15)
    # Les lignes/colonnes des sommets isolés 3 et 4 doivent être exactement nulles
    assert np.allclose(lap[3, :], 0.0) and np.allclose(lap[4, :], 0.0)

    # Spectre entièrement dégénéré -> gap_ratio_r_tilde renvoie NaN proprement sans crash
    assert math.isnan(gap_ratio_r_tilde(np.ones(10)))


# ---------------------------------------------------------------------------
# 6. INVARIANCE UNITAIRE DU SPECTRE SOUS JAUGE LOCALE : ARBRE VS TRIANGLE
# ---------------------------------------------------------------------------
def test_unitary_gauge_invariance_tree_vs_cyclic_triangle():
    rng = np.random.default_rng(2026)

    # Cas A : Étoile à 6 sommets (b1 = 0) -> le spectre avec phases est identique au spectre θ = 0 !
    w_star = np.zeros((6, 6))
    th_star = np.zeros((6, 6))
    for i in range(1, 6):
        w_star[0, i] = 1.0 + 0.2 * i
        th_star[0, i] = rng.uniform(-math.pi, math.pi)
    ev_star_mag = np.linalg.eigvalsh(normalized_magnetic_laplacian(w_star, th_star))
    ev_star_real = np.linalg.eigvalsh(normalized_magnetic_laplacian(w_star, np.zeros_like(th_star)))
    assert np.allclose(ev_star_mag, ev_star_real, atol=1e-13)

    # Cas B : Triangle cyclique (b1 = 1) avec flux Φ != 0 (mod pi) -> spectre distinct de θ = 0,
    # mais strictement invariant sous toute transformation de jauge locale χ_u !
    w_tri = np.array([[0.0, 1.4, 0.9], [1.4, 0.0, 1.7], [0.9, 1.7, 0.0]])
    th_tri = np.array([[0.0, 0.42, -0.19], [-0.42, 0.0, 0.31], [0.19, -0.31, 0.0]])
    chi = np.array([0.73, -1.41, 2.08])
    th_gauged = th_tri + (chi[:, None] - chi[None, :])

    lap_orig = normalized_magnetic_laplacian(w_tri, th_tri)
    lap_gauged = normalized_magnetic_laplacian(w_tri, th_gauged)
    lap_zero = normalized_magnetic_laplacian(w_tri, np.zeros_like(th_tri))

    ev_orig, vecs_orig = np.linalg.eigh(lap_orig)
    ev_gauged, vecs_gauged = np.linalg.eigh(lap_gauged)
    ev_zero = np.linalg.eigvalsh(lap_zero)

    # Invariance de jauge exacte du spectre et de l'IPR
    assert np.allclose(ev_orig, ev_gauged, atol=1e-13)
    assert np.allclose(inverse_participation_ratio(vecs_orig),
                       inverse_participation_ratio(vecs_gauged), atol=1e-12)
    # Obstruction topologique : Φ = 0.42 + 0.31 - 0.19 = 0.54 rad != 0 => spectre différent de θ=0
    assert not np.allclose(ev_orig, ev_zero, atol=1e-3)
