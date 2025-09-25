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
  possible_n : Set ℕ
  equation : ℕ → (ℝ → Prop)
  sol_probability : ℚ

-->>declare_auxiliary_functions_or_predicates
def has_no_real_solutions (eq : ℝ → Prop) : Prop :=
  ¬∃ x : ℝ, eq x

def quadratic_equation (n : ℕ) : ℝ → Prop :=
  λ x => x * (x + 5) = -n

-->>declare_constraints
def n_range_constraint (sys : MySystem) : Prop :=
  sys.possible_n = {n : ℕ | 1 ≤ n ∧ n ≤ 10}

def equation_constraint (sys : MySystem) : Prop :=
  ∀ n, sys.equation n = quadratic_equation n

def solution_constraint (sys : MySystem) : Prop :=
  let count := Nat.card {n ∈ sys.possible_n | has_no_real_solutions (sys.equation n)}
  let total := Nat.card sys.possible_n
  sys.sol_probability = count / total

-->>declare_the_problem_statement
def problem_statement (solution : ℚ) : Prop :=
  ∀ sys : MySystem,
    n_range_constraint sys ∧
    equation_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_probability

end
