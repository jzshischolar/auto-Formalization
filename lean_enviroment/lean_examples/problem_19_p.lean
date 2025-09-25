import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
--No auxiliary types needed for this problem

-->>declare_mathematical_system
structure MySystem (V : Type) [NormedAddCommGroup V] [InnerProductSpace ℝ V] where
  a : V
  b : V
  sol_dot_product_values : Set ℝ


-->>declare_auxiliary_functions_or_predicates
def projection (u v : V) : V := (⟪u, v⟫ / ⟪u, u⟫) • u

-->>declare_constraints
def projection_constraint (sys: MySystem V) : Prop :=
  ∀ v : V, v = projection sys.a v + projection sys.b v

def solution_constraint (sys: MySystem V) : Prop :=
  sys.sol_dot_product_values = {x : ℝ | ∃ a b : V, a = sys.a ∧ b = sys.b ∧ ⟪a, b⟫ = x ∧ projection_constraint sys}

-->>declare_the_problem_statement
def problem_statement (solution : Set ℝ) : Prop :=
  ∀ sys : MySystem V,
  projection_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_dot_product_values
end
