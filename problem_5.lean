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
  f : Polynomial ℝ
  d : Polynomial ℝ
  sol_r : Polynomial ℝ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def f_constraint (sys:MySystem) : Prop :=
  sys.f = Polynomial.X^10 + 5*Polynomial.X^9 - 8*Polynomial.X^8 + 7*Polynomial.X^7 - Polynomial.X^6 - 12*Polynomial.X^5 + 4*Polynomial.X^4 - 8*Polynomial.X^3 + 12*Polynomial.X^2 - 5*Polynomial.X - 5

def d_constraint (sys:MySystem) : Prop :=
  sys.d = Polynomial.X^2 - 1

def solution_constraint (sys:MySystem) : Prop :=
  ∃ q : Polynomial ℝ, sys.f = q * sys.d + sys.sol_r ∧ sys.sol_r.degree < sys.d.degree


-->>declare_the_problem_statement
def problem_statement (solution : Polynomial ℝ) : Prop :=
  ∀ sys : MySystem,
    f_constraint sys ∧
    d_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_r
end
