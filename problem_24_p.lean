import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
-- No auxiliary types needed for this problem

-->>declare_mathematical_system
structure MySystem where
  R : 𝕄[2,2]
  sol_det_R : ℝ

-->>declare_auxiliary_functions_or_predicates
def is_reflection_over_vector (M : 𝕄[2,2]) (v : ℝ^2) : Prop :=
  ∀ x : ℝ^2, M *ᵥ x = x - (2 * (⟪x, v⟫ / ⟪v, v⟫)) • v

-->>declare_constraints
def reflection_matrix_constraint (sys: MySystem) : Prop :=
  is_reflection_over_vector sys.R ![1, 5]

def solution_constraint (sys: MySystem) : Prop :=
  sys.sol_det_R = det sys.R

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
    reflection_matrix_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_det_R

end
