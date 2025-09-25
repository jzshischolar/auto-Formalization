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
  initial_people : ℕ
  spread_factor : ℕ
  cycles : ℕ
  sol_total_people : ℕ

-->>declare_auxiliary_functions_or_predicates
def spread_sequence (initial spread : ℕ) (n : ℕ) : ℕ :=
  initial * (spread ^ n - 1) / (spread - 1)

-->>declare_constraints
def initial_condition_constraint (sys : MySystem) : Prop :=
  sys.initial_people = 3

def spread_factor_constraint (sys : MySystem) : Prop :=
  sys.spread_factor = 3

def cycles_constraint (sys : MySystem) : Prop :=
  sys.cycles = 5

def solution_constraint (sys : MySystem) : Prop :=
  sys.sol_total_people = spread_sequence sys.initial_people sys.spread_factor sys.cycles

-->>declare_the_problem_statement
def problem_statement (solution : ℕ) : Prop :=
  ∀ sys : MySystem,
  initial_condition_constraint sys ∧
  spread_factor_constraint sys ∧
  cycles_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_total_people

end
