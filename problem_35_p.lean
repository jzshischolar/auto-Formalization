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
  set_of_valid_z : Set ℂ
  sol_number_valid_z : ℕ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def modulus_one_constraint (sys:MySystem) : Prop :=
  ∀ z ∈ sys.set_of_valid_z, norm z = 1

def is_real_constraint (sys:MySystem) : Prop :=
  ∀ z ∈ sys.set_of_valid_z, (z^(720) - z^(120)).im = 0

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_number_valid_z = Nat.card sys.set_of_valid_z

-->>declare_the_problem_statement
def problem_statement (solution:ℕ) : Prop :=
  ∀ sys : MySystem,
    modulus_one_constraint sys ∧
    is_real_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_number_valid_z

end
