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
  (a b : ℝ)
  f : ℝ → ℝ
  sol_sum_a_b : ℝ

-->>declare_auxiliary_functions_or_predicates
def continuous_at_point (x₀ : ℝ) (f : ℝ → ℝ) : Prop :=
  ∀ ε > 0, ∃ δ > 0, ∀ x, |x - x₀| < δ → |f x - f x₀| < ε

-->>declare_constraints
def function_expression_constraint (sys:MySystem) : Prop :=
  sys.f = λ x =>
    if x > 2 then sys.a * x + 3
    else if -2 ≤ x ∧ x ≤ 2 then x - 5
    else 2 * x - sys.b

def global_continuous_constraint (sys:MySystem) : Prop :=
  ∀ x₀ : ℝ, continuous_at_point x₀ sys.f

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_sum_a_b = sys.a + sys.b

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
    function_expression_constraint sys ∧
    global_continuous_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_sum_a_b
end
