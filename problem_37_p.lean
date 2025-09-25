import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "Matrix_"n"×"m => Matrix (Fin n) (Fin m) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure RegularOctagon where
  numberOfSides : ℕ
  circumcircleCenter : ℝ^3
  circumcircleRadius : ℝ
  normal_vector : ℝ^3
  rotationAngle : ℝ

structure OctagonalPrism where
  base : RegularOctagon
  height : ℝ

-->>declare_mathematical_system
structure MySystem where
  all_valid_OctagonalPrisms : Set OctagonalPrism
  sol_number_of_edges : ℕ

-->>declare_auxiliary_functions_or_predicates
def has_edges (p : OctagonalPrism) (number_of_edges : ℕ ) : Prop := sorry
--Magic method for declaring the number of edges in a OctagonalPrism.

-->>declare_constraints
def valid_OctagonalPrisms_constraint (sys:MySystem) : Prop :=
  sys.all_valid_OctagonalPrisms = {octagongal_prism : OctagonalPrism | octagongal_prism.base.numberOfSides = 8}

def solution_constraint (sys:MySystem) : Prop :=
  ∀ octagongal_prism ∈ sys.all_valid_OctagonalPrisms,
    has_edges octagongal_prism sys.sol_number_of_edges

-->>declare_the_problem_statement
def problem_statement (solution:ℕ) : Prop :=
  ∀ sys : MySystem,
    valid_OctagonalPrisms_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_number_of_edges

end
