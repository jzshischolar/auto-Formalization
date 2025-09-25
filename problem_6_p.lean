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
  a_n : ℕ → ℝ
  a_1331 : ℝ
  proof_goal : Prop

-->>declare_auxiliary_functions_or_predicates
def recurrence_relation (a : ℕ → ℝ) : Prop :=
  ∀ n ≥ 3, a n = 2 * a (n - 1) - 2 * a (n - 2) + a (n - 3)

-->>declare_constraints
def sequence_expression_constraint (sys:MySystem) : Prop :=
  recurrence_relation sys.a_n

def given_values_constraint (sys:MySystem) : Prop :=
  sys.a_n 20 = 1 ∧
  sys.a_n 25 = 10 ∧
  sys.a_n 30 = 100

def proof_goal_constraint (sys:MySystem) : Prop :=
  sys.proof_goal = (sys.a_1331 = sys.a_n 1331)


-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀ sys : MySystem,
    sequence_expression_constraint sys ∧
    given_values_constraint sys ∧
    proof_goal_constraint sys →
    sys.proof_goal
end
