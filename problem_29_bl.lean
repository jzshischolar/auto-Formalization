import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem spread_sequence_problem (solution : ℕ)
(h_initial : 3 = 3)
(h_spread : 3 = 3)
(h_cycles : 5 = 5)
(h_solution : solution = 3 * (3 ^ 5 - 1) / (3 - 1)) : solution = 3 * (3 ^ 5 - 1) / (3 - 1) := by sorry

end
