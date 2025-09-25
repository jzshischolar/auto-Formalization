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
  (P Q F : ℝ^2)
  curve : Set (ℝ^2)
  sol_area : ℝ≥0∞

-->>declare_auxiliary_functions_or_predicates
def magic_method_get_interior_points (curve : Set (ℝ^2)) : Set (ℝ^2) := sorry
--This magic method can return the set of interior points of the given curve by the Jordan curve theorem.

def is_projection (P Q : ℝ^2) : Prop := Q = ![25/4, P 1]

def satisfies_ratio (P Q F: ℝ^2) : Prop := dist (P, F) / dist (P, Q) = 4/5

-->>declare_constraints
def P_Q_F_constraint (sys:MySystem) : Prop := sys.F = ![4,0] ∧ is_projection sys.P sys.Q ∧ satisfies_ratio sys.P sys.Q sys.F

def curve_constraint (sys:MySystem) : Prop := sys.curve = {point_p | point_p = sys.P}

def solution_constraint (sys:MySystem) : Prop :=
  let curve_interior_points : Set (ℝ^2) := magic_method_get_interior_points sys.curve
  MeasureTheory.MeasureSpace.volume curve_interior_points = sys.sol_area

-->>declare_the_problem_statement
def problem_statement (solution:ℝ≥0∞) : Prop :=
  ∀ sys : MySystem,
    P_Q_F_constraint sys ∧
    curve_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_area
end
