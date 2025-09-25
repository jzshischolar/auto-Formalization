import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem largest_inscribed_rectangle_area (solution : ℝ) :
    (∀ (A B C D : ℝ^2),
        (A - B = D - C) →
        (⟪(A - B), (C - B)⟫ = 0) →
        (∀ v, v = A ∨ v = B ∨ v = C ∨ v = D → norm v = 1) →
        abs ((A - B) 1 * (B - C) 2 - (A - B) 2 * (B - C) 1) ≤ solution) ∧
    (∃ (A B C D : ℝ^2),
        (A - B = D - C) ∧
        (⟪(A - B), (C - B)⟫ = 0) ∧
        (∀ v, v = A ∨ v = B ∨ v = C ∨ v = D → norm v = 1) ∧
        abs ((A - B) 1 * (B - C) 2 - (A - B) 2 * (B - C) 1) = solution) := by sorry

end
