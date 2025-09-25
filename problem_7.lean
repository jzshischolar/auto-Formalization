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
  z : ℂ
  w : ℂ
  sol_norm_w : ℝ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def z_expression_constraint (sys:MySystem) : Prop :=
  sys.z = 1 + Complex.I

def w_z_relationship_constraint (sys:MySystem) : Prop :=
  sys.w = (3 * sys.z + 1) / (5 * sys.z + 7)

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_norm_w = norm sys.w

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
    z_expression_constraint sys ∧
    w_z_relationship_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_norm_w
end
