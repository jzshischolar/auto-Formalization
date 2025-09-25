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
  a : ℝ^3
  b : ℝ^3
  c : ℝ^3
  θ : ℝ
  sol_expression : ℝ

-->>declare_auxiliary_functions_or_predicates
def volume_of_tetrahedron (a b c : ℝ^3) : ℝ :=
  |(Matrix.det ![![a 1, b 1, c 1], ![a 2, b 2, c 2], ![a 3, b 3, c 3]])| / 6

-->>declare_constraints
def unit_vectors_constraint (sys: MySystem) : Prop :=
  ‖sys.a‖ = 1 ∧ ‖sys.b‖ = 1 ∧ ‖sys.c‖ = 1

def angle_constraint (sys: MySystem) : Prop :=
  angle sys.a sys.b = sys.θ ∧
  angle sys.a sys.c = sys.θ ∧
  angle sys.b sys.c = sys.θ ∧
  0 < sys.θ ∧ sys.θ < π/2

def volume_constraint (sys: MySystem) : Prop :=
  volume_of_tetrahedron sys.a sys.b sys.c = 1 / Real.sqrt 360

def solution_constraint (sys: MySystem) : Prop :=
  sys.sol_expression = 3 * (Real.cos sys.θ)^2 - 2 * (Real.cos sys.θ)^3

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
    unit_vectors_constraint sys ∧
    angle_constraint sys ∧
    volume_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_expression

end
