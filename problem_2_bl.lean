import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem polynomial_interpolation_problem (solution : ℝ)
(h_deg : ∃ p : ℝ[X], p.degree = 5)
(h_vals : ∀ p : ℝ[X], p.degree = 5 → ∀ n ∈ ({2, 3, 4, 5, 6, 7} : Finset ℕ), p.eval (n : ℝ) = n / (n^2 - 1)) :
solution = (Classical.choose h_deg).eval 8 := by sorry

end
