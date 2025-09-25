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
  p : Polynomial ℝ
  sol_p_8 : ℝ

-->>declare_auxiliary_functions_or_predicates
def matches_values (p : ℝ[X]) : Prop :=
  ∀ n ∈ ({2, 3, 4, 5, 6, 7} : Finset ℕ), p.eval (n : ℝ) = n / (n^2 - 1)

-->>declare_constraints
def degree_constraint (sys:MySystem) : Prop :=
  sys.p.degree = 5

def values_constraint (sys:MySystem) : Prop :=
  matches_values sys.p

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_p_8 = sys.p.eval 8

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys:MySystem,
    degree_constraint sys ∧
    values_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_p_8
end
