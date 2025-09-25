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
  red_balloons : ℕ
  white_balloons : ℕ
  green_balloons : ℕ
  chartreuse_balloons : ℕ
  total_balloons : ℕ
  friends_count : ℕ
  sol_balloons_per_friend : ℕ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def balloons_number_constraint (sys:MySystem) : Prop :=
  sys.red_balloons = 17 ∧ sys.white_balloons = 33 ∧ sys.green_balloons = 65 ∧ sys.chartreuse_balloons = 83

def total_balloons_constraint (sys:MySystem) : Prop :=
  sys.total_balloons = sys.red_balloons + sys.white_balloons + sys.green_balloons + sys.chartreuse_balloons

def solution_constraint (sys:MySystem) : Prop :=
  sys.total_balloons % sys.friends_count = sys.sol_balloons_per_friend ∧ sys.friends_count = 8

-->>declare_the_problem_statement
def problem_statement (solution:ℕ) : Prop :=
  ∀ sys : MySystem,
    balloons_number_constraint sys ∧
    total_balloons_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_balloons_per_friend

end
