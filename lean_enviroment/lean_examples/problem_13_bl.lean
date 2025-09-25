import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem jordan_curve_area_problem (P Q F : ℝ^2) (curve : Set (ℝ^2)) (solution : ℝ)
(h_pqf : F = ![4,0] ∧ Q = ![25/4, P 1] ∧ dist P F / dist P Q = 4/5)
(h_curve : curve = {P}) : solution = 0 := by sorry

end
