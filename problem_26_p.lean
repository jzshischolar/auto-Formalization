import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure Sphere where
  center : ℝ^3
  radius : ℝ

-->>declare_mathematical_system
structure MySystem where
  sphere1 : Sphere
  sphere2 : Sphere
  sol_intersection_circle_radius : ℝ

-->>declare_auxiliary_functions_or_predicates
def sphere_intersection_circle_radius (s1 s2 : Sphere) : ℝ :=
  let d := dist s1.center s2.center
  let r1 := s1.radius
  let r2 := s2.radius
  Real.sqrt (r1^2 - ((d^2 + r1^2 - r2^2) / (2 * d))^2)

-->>declare_constraints
def sphere1_constraint (sys:MySystem) : Prop :=
  sys.sphere1.center = ![3, -5, 7] ∧ sys.sphere1.radius = 5 * Real.sqrt 5

def sphere2_constraint (sys:MySystem) : Prop :=
  sys.sphere2.center = ![0, 1, 1] ∧ sys.sphere2.radius = 2 * Real.sqrt 17

def intersection_constraint (sys:MySystem) : Prop :=
  let d := dist sys.sphere1.center sys.sphere2.center
  let r1 := sys.sphere1.radius
  let r2 := sys.sphere2.radius
  |r1 - r2| < d ∧ d < r1 + r2

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_intersection_circle_radius = sphere_intersection_circle_radius sys.sphere1 sys.sphere2

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
  sphere1_constraint sys ∧
  sphere2_constraint sys ∧
  intersection_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_intersection_circle_radius

end
