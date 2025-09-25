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
  equation : ℝ → Prop
  proof_goal : Prop

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def equation_expression_constraint (sys:MySystem) : Prop :=
  sys.equation = λ x => (x - 2)^(25 - x^2) = 1

def proof_goal_constraint (sys:MySystem) : Prop :=
  sys.proof_goal = (Nat.card { x:ℤ | sys.equation x} = 4)

-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀ sys:MySystem,
    equation_expression_constraint sys ∧
    proof_goal_constraint sys →
    sys.proof_goal
end
