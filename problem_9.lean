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
  (a b c : ℂ)
  p : Polynomial ℂ
  q : Polynomial ℂ
  sol_number_of_nonreal_root_q : ℕ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def p_expression_constraint (sys:MySystem) : Prop :=
  sys.p = X^3 + (C sys.a)*X^2 + (C sys.b)*X + (C sys.c)

def q_expression_constraint (sys:MySystem) : Prop :=
  sys.q = X^12 + (C sys.a)*X^8 + (C sys.b)*X^4 + (C sys.c)

def p_root_constraint (sys:MySystem) : Prop :=
  sys.p.eval (2009 + 9002 * Real.pi * Complex.I) = 0 ∧
  sys.p.eval 2009 = 0 ∧
  sys.p.eval 9002 = 0

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_number_of_nonreal_root_q = Nat.card {x:ℂ | sys.q.eval x = 0 ∧ x.im ≠ 0}

-->>declare_the_problem_statement
def problem_statement (solution:ℕ) : Prop :=
  ∀ sys : MySystem,
    p_expression_constraint sys ∧
    q_expression_constraint sys ∧
    p_root_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_number_of_nonreal_root_q
end
