/-
Copyright (c) 2026 Pascal Ranoroarijaona. Released under Apache 2.0 license.
Axioms: Standard Lean/Mathlib foundational axioms only (propext, Classical.choice, Quot.sound).
-/
import Mathlib.Basic.Complex.Basic
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Algebra.BigOperators.Field

-- Note dimensionnelle : `xiTech = E_actual / (k_B T ln 2)` mesure le ratio énergétique de Landauer
-- par bit effacé (~5.05 × 10⁵ à 37 °C pour 15 J/TH), distinct du ratio d'action quantique
-- de Margolus–Levitin `Xi_action = k_Nak / h_planck` utilisé dans NakamotoCosmology.lean.

/-!
# NakamotoAnalysis.lean — Modèle concret (Mathlib) & Borne de Landauer
Complète le noyau zéro-dépendance `NakamotoCosmology.lean`.
-/

namespace NakamotoAnalysis

open Matrix

/-- 1. Borne thermodynamique de Landauer (en Joules par bit effacé) :
    E_min = k_B * T * ln 2. -/
noncomputable def landauerMinEnergy (kB T : ℝ) : ℝ :=
  kB * T * Real.log 2

/-- Facteur sans dimension de dissipation technologique Ξ_tech = E_actuel / E_Landauer. -/
noncomputable def xiTech (E_actual kB T : ℝ) : ℝ :=
  E_actual / landauerMinEnergy kB T

/-- Théorème (Borne de Landauer) :
    Si kB > 0, T > 0 et l'énergie réelle par effacement respecte E_actual ≥ k_B * T * ln 2,
    alors Ξ_tech ≥ 1. -/
theorem xiTech_ge_one {E_actual kB T : ℝ}
    (hkB : 0 < kB) (hT : 0 < T)
    (h_landauer : landauerMinEnergy kB T ≤ E_actual) :
    1 ≤ xiTech E_actual kB T := by
  have hlog : 0 < Real.log 2 := Real.log_pos (by norm_num)
  have hden : 0 < landauerMinEnergy kB T := mul_pos (mul_pos hkB hT) hlog
  unfold xiTech
  exact (one_le_div hden).2 h_landauer

/-- 2. Instance concrète d'un état thermique KMS sur M_n(ℂ)
    Pour un Hamiltonien diagonal H(i) = E_i et une température inverse β > 0,
    ρ(β) = exp(-β H) / Z, où Z = ∑_i exp(-β E_i). -/
noncomputable def partitionFunction {n : ℕ} (β : ℝ) (E : Fin n → ℝ) : ℝ :=
  ∑ i : Fin n, Real.exp (-β * E i)

lemma partitionFunction_pos {n : ℕ} (hn : 0 < n) (β : ℝ) (E : Fin n → ℝ) :
    0 < partitionFunction β E := by
  unfold partitionFunction
  have : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  exact Finset.sum_pos (fun i _ => Real.exp_pos _) Finset.univ_nonempty

/-- Matrice densité diagonale normalisée ρ_β = diag(exp(-β E_i) / Z). -/
noncomputable def thermalState {n : ℕ} (β : ℝ) (E : Fin n → ℝ) :
    Matrix (Fin n) (Fin n) ℂ :=
  Matrix.diagonal (fun i => ((Real.exp (-β * E i) / partitionFunction β E : ℝ) : ℂ))

/-- Preuve de normalisation : Tr(ρ_β) = 1 (modèle non trivial concret). -/
theorem trace_thermalState_eq_one {n : ℕ} (hn : 0 < n) (β : ℝ) (E : Fin n → ℝ) :
    Matrix.trace (thermalState β E) = 1 := by
  have hZ : partitionFunction β E ≠ 0 := ne_of_gt (partitionFunction_pos hn β E)
  have hreal : ∑ i : Fin n, Real.exp (-β * E i) / partitionFunction β E = 1 := by
    rw [← Finset.sum_div]
    exact div_self hZ
  have hcast : ((∑ i : Fin n, Real.exp (-β * E i) / partitionFunction β E : ℝ) : ℂ) = 1 := by
    exact_mod_cast hreal
  simpa [thermalState, Matrix.trace, Matrix.diagonal_apply_eq] using hcast

/-- Évolution modulaire σ_z(Y) = diag(exp(i z E_i)) * Y * diag(exp(-i z E_i)). -/
noncomputable def modularFlowMat {n : ℕ} (E : Fin n → ℝ) (z : ℂ)
    (Y : Matrix (Fin n) (Fin n) ℂ) : Matrix (Fin n) (Fin n) ℂ :=
  fun i j => Complex.exp (Complex.I * z * (E i - E j)) * Y i j

/-- État thermique ω(X) = Tr(ρ_β * X). -/
noncomputable def omegaMat {n : ℕ} (β : ℝ) (E : Fin n → ℝ)
    (X : Matrix (Fin n) (Fin n) ℂ) : ℂ :=
  Matrix.trace (thermalState β E * X)

end NakamotoAnalysis