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
  M n :  Matrix (Fin n) (Fin n) ℝ
  D : ℕ → ℝ
  summand : ℕ → ℝ
  sol_sum : ℝ

-->>declare_auxiliary_functions_or_predicates
def M (n : ℕ) : Matrix (Fin n) (Fin n) ℝ:= fun i j =>
  if i = j then 10
  else if (i.val + 1 = j.val) ∨ (j.val + 1 = i.val) then 3
  else 0

-->>declare_constraints
def M_expression_constraint (sys:MySystem) : Prop :=
  sys.M = M

def D_expression_constraint (sys:MySystem) : Prop :=
  sys.D = λ n => det (sys.M n)

def summand_expression_constraint (sys:MySystem) : Prop :=
  sys.summand = λ (n:ℕ) => 1 / (8 * sys.D n + 1)

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_sum = ∑' (n : ℕ), sys.summand n

-->>declare_the_problem_statement
def problem_statement (solution:ℝ) : Prop :=
  ∀ sys : MySystem,
    M_expression_constraint sys ∧
    D_expression_constraint sys ∧
    summand_expression_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_sum
end
