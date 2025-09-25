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
  curve : Set (ℝ^2)
  sol_conic_type : String

-->>declare_auxiliary_functions_or_predicates
def is_circle (curve : Set (ℝ^2)) : Prop :=
  ∃ a b r, ∀ point : ℝ^2,let (x,y) := (point 0,point 1);  point ∈ curve ↔ (x - a)^2 + (y - b)^2 = r^2

def is_parabola (curve : Set (ℝ^2)) : Prop :=
  ∃ a b c, ∀ point : ℝ^2,let (x,y) := (point 0,point 1); point ∈ curve ↔ y = a*x^2 + b*x + c ∨ x = a*y^2 + b*y + c

def is_ellipse (curve : Set (ℝ^2)) : Prop :=
  ∃ h k A B, ∀ point : ℝ^2,let (x,y) := (point 0,point 1); point ∈ curve ↔ A*(x - h)^2 + B*(y - k)^2 = 1 ∧ A > 0 ∧ B > 0 ∧ A ≠ B

def is_hyperbola (curve : Set (ℝ^2)) : Prop :=
  ∃ h k A B, ∀ point : ℝ^2,let (x,y) := (point 0,point 1);point ∈ curve ↔ A*(x - h)^2 - B*(y - k)^2 = 1 ∨ -A*(x - h)^2 + B*(y - k)^2 = 1

-->>declare_constraints
def curve_constraint (sys:MySystem) : Prop :=
  ∀ point : ℝ^2,
    let (x,y) := (point 0,point 1)
    point ∈ sys.curve ↔ (x^2 - 4*y^2 = -8*(y - 1)^2 + 2*x)

def solution_constraint (sys:MySystem) : Prop :=
  if is_circle sys.curve then sys.sol_conic_type = "C"
  else if is_parabola sys.curve then sys.sol_conic_type = "P"
  else if is_ellipse sys.curve then sys.sol_conic_type = "E"
  else if is_hyperbola sys.curve then sys.sol_conic_type = "H"
  else sys.sol_conic_type = "N"

-->>declare_the_problem_statement
def problem_statement (solution : String) : Prop :=
  ∀ (sys:MySystem),
    curve_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_conic_type
end
