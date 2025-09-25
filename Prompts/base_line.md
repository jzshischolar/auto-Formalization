Please translate the following mathematical problem into lean4 by completing the template provided. Do not try to solve the problem, your task is formalization. Do not make any derivation or comutation as that would be inconsistent with the original problem.

Problem:
An equiangular octagon has four sides of length $1$ and four sides of length $\frac{\sqrt{2}}{2}$, arranged so that no two consecutive sides have the same length. What is the area of the octagon?


Lean4 tamplate to complete:
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem <name> <parameters> (solution:<type of solution>) : <conclusion> := by sorry

end