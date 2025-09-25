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
  (u v : ℝ^2)
  sol_θ : ℝ

-->>declare_auxiliary_functions_or_predicates
def angle_between (w₁ w₂ : ℝ^2) (θ : ℝ) : Prop := Real.cos θ = ⟪w₁, w₂⟫ / (‖w₁‖ * ‖w₂‖)

-->>declare_constraints
def u_v_norm_constraint (sys:MySystem) : Prop :=
  ‖sys.u‖ = 2 ∧
  ‖sys.v‖ = 2

def u_v_dot_product_constraint (sys:MySystem) : Prop :=
  ⟪sys.u,sys.v⟫ = -1

def solution_constraint (sys:MySystem) : Prop :=
  angle_between (sys.u + sys.v) (2 • sys.u - sys.v) sys.sol_θ

-->>declare_the_problem_statement
def problem_statement (solution:ℝ) : Prop :=
  ∀ sys : MySystem,
    u_v_norm_constraint sys ∧
    u_v_dot_product_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_θ
end
