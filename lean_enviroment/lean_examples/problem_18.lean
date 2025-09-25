import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure MyCircle where
  r : ℝ
  c : ℝ^2

structure MyRectangle where
  A : ℝ^2
  B : ℝ^2
  C : ℝ^2
  D : ℝ^2

-->>declare_mathematical_system
structure MySystem where
  unit_circle : MyCircle
  valid_rectangles : Set MyRectangle
  sol_largest_area : ℝ

-->>declare_auxiliary_functions_or_predicates
def rectangle_area (r : MyRectangle) : ℝ :=
  let AB := r.A - r.B
  let BC := r.B - r.C
  ‖AB‖*‖BC‖

def is_rectangle (r:MyRectangle): Prop :=
  let AB := r.A - r.B
  let BC := r.B - r.C
  let CD := r.C - r.D
  let DA := r.D - r.A
  [angle AB BC, angle BC CD, angle CD DA, angle DA AB].all (fun θ => θ = π / 2) ∧
  dist r.A r.B = dist r.C r.D ∧ dist r.B r.C = dist r.D r.A

def inscribed (r:MyRectangle) (circle:MyCircle) : Prop :=
  ∀ vertice ∈ [r.A,r.B,r.C,r.D] , (dist vertice circle.c = circle.r)

-->>declare_constraints
def unit_circle_constraint (sys:MySystem) : Prop :=
  sys.unit_circle.r = 1 ∧
  sys.unit_circle.c = ![0,0]

def rectangle_constraint (sys:MySystem) : Prop :=
  ∀ rec ∈ sys.valid_rectangles,
    is_rectangle rec ∧ inscribed rec sys.unit_circle

def solution_constraint (sys:MySystem) : Prop :=
  IsGreatest (Set.image rectangle_area sys.valid_rectangles) sys.sol_largest_area

-->>declare_the_problem_statement
def problem_statement (solution:ℝ) : Prop :=
  ∀ sys : MySystem,
  unit_circle_constraint sys ∧
  rectangle_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_largest_area
end
