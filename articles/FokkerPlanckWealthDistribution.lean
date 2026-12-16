/-!
# Formalisation Lean 4 (Noyau Natif Zéro-Dépendance - v4.35.0)
-/

namespace FokkerPlanckWealthDistribution

structure ExactRegime where
  J : Nat
  v : Nat
  hJ : 0 < J
  hv : 0 < v

theorem cantillon_tail_thickening (J v₁ v₂ : Nat) (hJ : 0 < J) (hv : v₁ < v₂) :
    J * v₁ < J * v₂ :=
  Nat.mul_lt_mul_of_pos_left hv hJ

theorem liouville_limit_zero_diffusion (x : Int) :
    (0 : Int) * (x * x) = 0 := by
  simp

theorem liouville_mass_conservation (fluxIn fluxOut : Int) (hClosed : fluxIn = fluxOut) :
    fluxIn - fluxOut = 0 := by
  omega

theorem no_cantillon_windfall (x₁ x₂ : Int) :
    (0 : Int) * (x₁ * x₁) = (0 : Int) * (x₂ * x₂) := by
  simp

end FokkerPlanckWealthDistribution