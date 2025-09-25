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
  P : 𝕄[3,3]
  sol_P : 𝕄[3,3]

-->>declare_auxiliary_functions_or_predicates
def is_projection_onto_y_axis (P : 𝕄[3,3]) : Prop :=
  ∀ (v : ℝ^3), P.mulVec v = ![0, v 1, 0]

-->>declare_constraints
def projection_constraint (sys:MySystem) : Prop :=
  is_projection_onto_y_axis sys.P

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_P = sys.P

-->>declare_the_problem_statement
def problem_statement (solution : 𝕄[3,3]) : Prop :=
  ∀ sys : MySystem,
    projection_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_P

end
