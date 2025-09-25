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
  series_term : ℕ → ℝ
  sum_of_series : ℝ
  proof_goal : Prop

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def series_term_expression_constraint (sys:MySystem) : Prop :=
  sys.series_term = λ k : ℕ => ((k - 3) / (k * (k^2 - 1)) : ℝ)

def proof_goal_constraint (sys:MySystem) : Prop :=
  sys.proof_goal = (sys.sum_of_series = ∑' (k : { n:ℕ // n ≥ 2}), sys.series_term k)

-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀ sys : MySystem,
    series_term_expression_constraint sys ∧
    proof_goal_constraint sys →
    sys.proof_goal
end
