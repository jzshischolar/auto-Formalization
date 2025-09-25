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
  plane_P : ℝ → ℝ → ℝ^3
  line_L : ℝ → ℝ^3
  sol_intersection : ℝ^3

-->>declare_auxiliary_functions_or_predicates
def plane_equation (v : ℝ^3) (t s : ℝ) (dir1 dir2 : ℝ^3) : ℝ^3 :=
  v + t • dir1 + s • dir2

def line_equation (w : ℝ^3) (u : ℝ) (dir : ℝ^3) : ℝ^3 :=
  w + u • dir

-->>declare_constraints
def plane_P_constraint (sys : MySystem) : Prop :=
  sys.plane_P = λ t s => plane_equation ![1, 6, 7] t s ![2, -1, -1] ![2, -3, -5]

def line_L_constraint (sys : MySystem) : Prop :=
  sys.line_L = λ u => line_equation ![7, 4, 1] u ![3, 0, -1]

def solution_constraint (sys : MySystem) : Prop :=
  ∃ t s u : ℝ, sys.plane_P t s = sys.line_L u ∧ sys.sol_intersection = sys.line_L u

-->>declare_the_problem_statement
def problem_statement (solution : ℝ^3) : Prop :=
  ∀ sys : MySystem,
    plane_P_constraint sys ∧
    line_L_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_intersection
end
