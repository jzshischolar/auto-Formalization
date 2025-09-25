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
  scores : Fin 4 → ℕ
  first_three_ave_score : ℚ
  first_four_ave_score : ℚ
  sol_difference_ave_score : ℚ

-->>declare_auxiliary_functions_or_predicates
def average {n : ℕ}(s : Fin n → ℕ) : ℚ := (∑ i, s i) / n

-->>declare_constraints
def scores_constraint (sys:MySystem) : Prop :=
  sys.scores = ![87, 83, 88, 90]

def first_three_ave_score_constraint (sys:MySystem) : Prop :=
  sys.first_three_ave_score = average (Fin.init sys.scores)

def first_four_ave_score_constraint (sys:MySystem) : Prop :=
  sys.first_three_ave_score = average sys.scores

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_difference_ave_score = sys.first_four_ave_score - sys.first_three_ave_score

-->>declare_the_problem_statement
def problem_statement (solution:ℚ) : Prop :=
  ∀ sys : MySystem,
    scores_constraint sys ∧
    first_three_ave_score_constraint sys ∧
    first_four_ave_score_constraint sys ∧
    solution_constraint sys
    → solution = sys.sol_difference_ave_score
end
