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
  min_n : ℕ
  proof_goal : Prop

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

def min_n_constraint (sys : MySystem) : Prop :=
  ∀ vote_distribution ∈ sys.valid_vote_distributions, sys.min_n ≤ vote_distribution.n ∧
  ∃ vote_distribution ∈ sys.valid_vote_distributions, sys.min_n = vote_distribution.n

def proof_goal_constraint (sys : MySystem) : Prop :=
  sys.proof_goal = (sys.min_n = 134)

-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀ sys : MySystem,
    valid_vote_distributions_constraint sys ∧
    min_n_constraint sys ∧
    proof_goal_constraint sys →
    sys.proof_goal
end
