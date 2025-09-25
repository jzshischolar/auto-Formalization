import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem cookie_eating_order_problem (solution : ℕ) :
  solution = Nat.card {orders : List (Fin 2) | 
    let cookies := List.replicate 3 0 ++ List.replicate 4 1;
    orders ∈ (List.permutations cookies).eraseDups ∧ 
    (orders[0]? ≠ some 1) ∧ 
    (orders[6]? ≠ some 1)} := by sorry

end
