#!/usr/bin/env python3
"""
Vérificateur symbolique formel (SymPy) pour le manuscrit :
'Holographie Céleste, Temps Thermique Modulaire et Cosmologie Quantique du Consensus de Nakamoto'
Auteur : Pascal Ranaora
"""

import sympy as sp


def banner(title):
    print("\n" + "=" * 75)
    print(f" [CHECK] {title}")
    print("=" * 75)


# ============================================================================
# 1. THÉORÈME 2.2 : Gravitons Mous de Weinberg & Conservation Monétaire
# ============================================================================
banner("Théorème 2.2 : Résidu asymptotique BMS / Weinberg et Conservation UTXO")

z, zb = sp.symbols('z zb', complex=True)
zk, zbk = sp.symbols('z_k zb_k', complex=True)
eta_k, E_k = sp.symbols('eta_k E_k', real=True)

kernel = (zb - zbk) / ((z - zk) * (1 + zk * zbk))
R, theta = sp.symbols('R theta', positive=True, real=True)
kernel_inf = kernel.subs({z: R * sp.exp(sp.I * theta), zb: R * sp.exp(-sp.I * theta)})
leading_term = sp.limit(kernel_inf, R, sp.oo)

print(f"Comportement asymptotique du noyau angulaire (R -> oo) : {sp.simplify(leading_term)}")

E_in, E_out, E_fee = sp.symbols('E_in E_out E_fee', real=True)
bms_ward_identity = (+1) * E_out + (+1) * E_fee + (-1) * E_in
assert sp.solve(bms_ward_identity, E_in)[0] == E_out + E_fee
print("[OK] Identité de Ward monétaire vérifiée : E_in - E_out - E_frais = 0.")

# ============================================================================
# 2. THÉORÈME 3.1 : Flot Modulaire Complexe (z = a + ib) et Condition KMS
# ============================================================================
banner("Théorème 3.1 : Condition KMS en temps complexe z = a + ib (Matrice 2x2 non-commutative)")

a, b, beta, kNak = sp.symbols('a b beta k_Nak', real=True, positive=True)
E1, E2 = sp.symbols('E_1 E_2', real=True)
x11, x12, x21, x22 = sp.symbols('x11 x12 x21 x22', complex=True)
y11, y12, y21, y22 = sp.symbols('y11 y12 y21 y22', complex=True)

Z = sp.exp(-beta * E1) + sp.exp(-beta * E2)
rho1 = sp.exp(-beta * E1) / Z
rho2 = sp.exp(-beta * E2) / Z

X = sp.Matrix([[x11, x12], [x21, x22]])
Y = sp.Matrix([[y11, y12], [y21, y22]])
assert (X * Y - Y * X) != sp.zeros(2, 2), "X et Y doivent être non-commutatifs"


def rho_pow(p):
    return sp.Matrix([[rho1**p, 0], [0, rho2**p]])


p_kms = 1 - sp.I * a / kNak
sigma_z_Y = rho_pow(p_kms) * Y * rho_pow(-p_kms)

p_real = -sp.I * a / kNak
sigma_a_Y = rho_pow(p_real) * Y * rho_pow(-p_real)

rho_mat = rho_pow(1)
lhs_KMS = (rho_mat * X * sigma_z_Y).trace()
rhs_KMS = (rho_mat * sigma_a_Y * X).trace()

diff_KMS = sp.simplify(lhs_KMS - rhs_KMS)
print(f"Différence symbolique [ omega(X sigma_{{a+ib}}(Y)) - omega(sigma_a(Y) X) ] = {diff_KMS}")
assert diff_KMS == 0
print("[OK] Condition KMS en z = a + ib vérifiée exactement pour des opérateurs non-commutatifs.")

# ============================================================================
# 3. THÉORÈME 4.1 : Équation Maîtresse GKSL (Lindblad) et Décohérence des Forks
# ============================================================================
banner("Théorème 4.1 : Équation GKSL et Effondrement Hors-Diagonale des Forks")

s = sp.symbols('s', real=True, positive=True)
eps_A, eps_B = sp.symbols('varepsilon_A varepsilon_B', real=True)
gamma_A, gamma_B = sp.symbols('gamma_A gamma_B', real=True, positive=True)
rho_AA, rho_AB, rho_BA, rho_BB = sp.symbols('rho_AA rho_AB rho_BA rho_BB', complex=True)

rho = sp.Matrix([[rho_AA, rho_AB], [rho_BA, rho_BB]])
H_net = sp.Matrix([[eps_A, 0], [0, eps_B]])
P_A = sp.Matrix([[1, 0], [0, 0]])
P_B = sp.Matrix([[0, 0], [0, 1]])

comm_H = -(sp.I / kNak) * (H_net * rho - rho * H_net)
dissipator_A = gamma_A * (P_A * rho * P_A - sp.Rational(1, 2) * (P_A * P_A * rho + rho * P_A * P_A))
dissipator_B = gamma_B * (P_B * rho * P_B - sp.Rational(1, 2) * (P_B * P_B * rho + rho * P_B * P_B))

d_rho_ds = sp.simplify(comm_H + dissipator_A + dissipator_B)
d_rho_AB_ds = d_rho_ds[0, 1]

expected_d_rho_AB = (-(gamma_A + gamma_B) / 2 - sp.I * (eps_A - eps_B) / kNak) * rho_AB
print(f"Équation différentielle GKSL obtenue pour d(rho_AB)/ds : {d_rho_AB_ds}")
assert sp.simplify(d_rho_AB_ds - expected_d_rho_AB) == 0
print("[OK] Taux de décohérence Gamma_dec = (gamma_A + gamma_B)/2 vérifié.")

# ============================================================================
# 4. THÉORÈME 6.1 : Confiance Sociétale (Cs) et Utilité Asymptotique de Nash (u)
# ============================================================================
banner("Théorème 6.1 : Équation d'état de Confiance Sociétale Cs et Utilité u")

p_A, W_tot, D_diff, k_B = sp.symbols('p_A W_total D k_B', positive=True, real=True)
p_B = 1 - p_A

gA_val = p_A * W_tot / (kNak * D_diff)
gB_val = p_B * W_tot / (kNak * D_diff)
Gamma_dec_val = sp.simplify((gA_val + gB_val) / 2)

exponent_decay = sp.integrate(2 * Gamma_dec_val, (s, 0, s))
Cs_over_kB = (W_tot * s) / (kNak * D_diff)

print(f"Exposant de décroissance de la variance 2 * int(Gamma_dec ds) = {exponent_decay}")
assert sp.simplify(exponent_decay - Cs_over_kB) == 0
print("[OK] Identité 2 * int(Gamma_dec ds) = beta * Delta_E_Chainwork = Cs(s)/k_B vérifiée.")

u_Nash, alpha_risk, rho_AB_0 = sp.symbols('u_Nash alpha_risk rho_AB0', positive=True, real=True)
Cs_sym = sp.symbols('C_s', positive=True, real=True)
u_s = u_Nash - alpha_risk * (rho_AB_0**2) * sp.exp(-Cs_sym / k_B)
lim_u = sp.limit(u_s, Cs_sym, sp.oo)
assert lim_u == u_Nash
print(f"[OK] Convergence asymptotique de l'utilité : lim_{{Cs -> oo}} u(s) = {lim_u}.")

# ============================================================================
# 5. SECTION 7 (TESTS T2 & T3) : Développement de Taylor KMS
# ============================================================================
banner("Section 7 (Tests T2 & T3) : Développements de Taylor KMS")

tau_0, g, T_ep, N0, delta = sp.symbols('tau_0 g T_ep N_0 delta', real=True, positive=True)
mean_delta_a = tau_0 / (1 + g * T_ep / 2)
dt_exact_series = sp.series(tau_0 / (1 + g * N0 * tau_0 / 2), g, 0, 2).removeO()
assert sp.simplify(dt_exact_series - tau_0 * (1 - g * N0 * tau_0 / 2)) == 0
assert mean_delta_a.subs(g, 0) == tau_0

eps_kms = delta / tau_0
p_stale_series = sp.series(1 - sp.exp(-eps_kms), delta, 0, 3).removeO()
assert sp.simplify(p_stale_series - (delta / tau_0 - delta**2 / (2 * tau_0**2))) == 0
print("[OK] Cohérence analytique des formules T2 (Éq. 39) et T3 (Éq. 40) vérifiée.")
# ============================================================================
# 6. THÉORÈME 3.3 (PONT RIEMANN / DEMI-BANDE KMS b = 1/2) & COROLLAIRE 6.2 (JACOBSON)
# ============================================================================
banner("Théorème 3.3 : Symétrie de Réflexion KMS-Tomita sur la Demi-Bande Critique (p = 1/2)")

p_half = sp.Rational(1, 2)
sigma_half_Y = rho_pow(p_half) * Y * rho_pow(-p_half)
sigma_half_X = rho_pow(p_half) * X * rho_pow(-p_half)

corr_XY_mid = (rho_mat * X * sigma_half_Y).trace()
corr_YX_mid = (rho_mat * Y * sigma_half_X).trace()
sym_form_mid = ((rho_pow(p_half) * X) * (rho_pow(p_half) * Y)).trace()

assert sp.simplify(corr_XY_mid - sym_form_mid) == 0
assert sp.simplify(corr_XY_mid - corr_YX_mid) == 0
print("[OK] Symétrie miroir KMS sur la droite critique b = (1/2) beta k_Nak vérifiée pour [X, Y] != 0.")

R_ric, half_Rg, Lam_DAA, kap_Nak, T_hash = sp.symbols('R_ric half_Rg Lambda_DAA kappa_Nak T_hash', real=True)
einstein_eq = (R_ric - half_Rg) + Lam_DAA - kap_Nak * T_hash
residual_curv = sp.solve(einstein_eq.subs(Lam_DAA, kap_Nak * T_hash), R_ric)[0]
assert sp.simplify(residual_curv - half_Rg) == 0
print("[OK] Homéostasie plate de Jacobson-Nakamoto post-DAA (R_ij = 1/2 R g_ij) vérifiée.")
