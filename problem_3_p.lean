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
  sum_value : ℝ
  proof_goal : Prop

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def function_expression_constraint (sys : MySystem) : Prop :=
  sys.f = λ x => (3 * x - 2) / (x - 2)

def sum_value_constraint (sys : MySystem) : Prop :=
  sys.sum_value = (sys.f (-2)) + (sys.f (-1)) + (sys.f (0))

def proof_goal_constraint (sys : MySystem) : Prop :=
  sys.proof_goal = ((sys.f (-2)) + (sys.f (-1)) + (sys.f (0)) = 14/3)

-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀(sys : MySystem),
    function_expression_constraint sys ∧
    sum_value_constraint sys ∧
    proof_goal_constraint sys →
    sys.proof_goal
end
