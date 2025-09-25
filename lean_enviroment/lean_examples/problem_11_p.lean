import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure MyRectangle where
  A : ℝ^2
  B : ℝ^2
  C : ℝ^2
  D : ℝ^2

structure MyCircle where
  center : ℝ^2
  ridius : ℝ

-->>declare_mathematical_system
structure MySystem where
  a_rectangle : MyRectangle
  a_circle : MyCircle
  circle_parameters : ℝ × ℝ × ℝ
  sol_proposition : Prop

-->>declare_auxiliary_functions_or_predicates
def is_rectangle (r : MyRectangle) : Prop :=
  let AB := r.A - r.B
  let BC := r.B - r.C
  let CD := r.C - r.D
  let DA := r.D - r.A
  [angle AB BC, angle BC CD, angle CD DA, angle DA AB].all (fun θ => θ = π / 2) ∧
  dist r.A r.B = dist r.C r.D ∧ dist r.B r.C = dist r.D r.A

def point_on_circle (p:ℝ^2)(circle:MyCircle) : Prop :=
  dist p circle.center = circle.ridius

-->>declare_constraints
def rectangle_constraint (sys:MySystem) : Prop :=
  is_rectangle sys.a_rectangle ∧
  sys.a_rectangle.A = ![3,4] ∧
  sys.a_rectangle.C = ![7,10]

def vertices_on_circle_constraint (sys:MySystem) : Prop:=
  let ⟨A,B,C,D⟩ := sys.a_rectangle
  ∀ point ∈ ({A,B,C,D} : Set (ℝ^2)), point_on_circle point sys.a_circle

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_proposition = (
  let (p,(q,s)) := sys.circle_parameters
  ∀ point : ℝ^2, point_on_circle point sys.a_circle ↔ (point 0)^2 + (point 1)^2 - p*(point 0) - q*(point 1) + s = 0)

-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀ sys : MySystem,
  rectangle_constraint sys ∧
  vertices_on_circle_constraint sys ∧
  solution_constraint sys →
  sys.sol_proposition
end
