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
  f : (ℝ×ℝ×ℝ) → ℝ
  f_domain : Set (ℝ×ℝ×ℝ)
  sol_f_range : Set ℝ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def f_definition_constraint (sys:MySystem) : Prop :=
  sys.f = λ (x,y,z) => x*y*z

def domain_constraint (sys:MySystem) : Prop :=
  sys.f_domain = { (x,y,z) : ℝ×ℝ×ℝ | x + y + z = 7 ∧ x ≥ 0 ∧ y ≥ 0 ∧ z ≥ 0}

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_f_range = Set.image sys.f sys.f_domain

-->>declare_the_problem_statement
def problem_statement (solution: Set ℝ) : Prop :=
  ∀ sys : MySystem,
    f_definition_constraint sys ∧
    domain_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_f_range
end
