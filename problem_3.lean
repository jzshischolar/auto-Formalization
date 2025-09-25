import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
--No auxiliary types needed for this problem.

-->>declare_mathematical_system
structure MySystem where
  f : ℝ → ℝ
  sol_sum_value : ℝ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def function_expression_constraint (sys : MySystem) : Prop :=
  sys.f = λ x => (3 * x - 2) / (x - 2)

def solution_constraint (sys : MySystem) : Prop :=
  (sys.f (-2)) + (sys.f (-1)) + (sys.f (0)) = sys.sol_sum_value

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀(sys : MySystem),
    function_expression_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_sum_value
end
