import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure VoteDistribution where
  n : ℕ
  v_i : Fin 27 → ℕ

-->>declare_mathematical_system
structure MySystem where
  valid_vote_distributions : Set VoteDistribution
  sol_min_n : ℕ

-->>declare_auxiliary_functions_or_predicates
def vote_summation_condition (n:ℕ)(v_i : Fin 27 → ℕ) : Prop :=
  ∑ i, v_i i = n

def percentage_condition (n:ℕ)(v_i : Fin 27 → ℕ) : Prop :=
  ∀ i : Fin 27,(v_i i : ℝ) / n * 100 < (v_i i : ℝ) - 1

-->>declare_constraints
def valid_vote_distributions_constraint (sys : MySystem) : Prop :=
  ∀ vote_distribution ∈ sys.valid_vote_distributions,
    let {n,v_i} := vote_distribution
    vote_summation_condition n v_i ∧  percentage_condition n v_i

def solution_constraint (sys : MySystem) : Prop :=
  ∀ vote_distribution ∈ sys.valid_vote_distributions, sys.sol_min_n ≤ vote_distribution.n ∧
  ∃ vote_distribution ∈ sys.valid_vote_distributions, sys.sol_min_n = vote_distribution.n

-->>declare_the_problem_statement
def problem_statement (solution : ℕ) : Prop :=
  ∀ sys : MySystem,
    valid_vote_distributions_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_min_n
end
