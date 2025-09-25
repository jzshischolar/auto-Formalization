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
  curve : Set (ℝ^3)
  sol_min_distance : ℝ

-->>declare_auxiliary_functions_or_predicates
def point_on_curve (p : ℝ^3) (curve : Set (ℝ^3)) : Prop := p ∈ curve

def distance_to_origin (p : ℝ^3) : ℝ := dist p 0

-->>declare_constraints
def curve_definition_constraint (sys : MySystem) : Prop :=
  sys.curve = { p : ℝ^3 | p 1 * p 2 * (p 3)^2 = 2 }

def solution_constraint (sys : MySystem) : Prop :=
  IsLeast { d | ∃ p ∈ sys.curve, distance_to_origin p = d } sys.sol_min_distance

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
  curve_definition_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_min_distance
end
