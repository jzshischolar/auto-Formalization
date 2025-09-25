import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
-- No auxiliary types needed for this problem.

-->>declare_mathematical_system
structure MySystem where
  f : Polynomial ℝ
  (r₁ r₂ r₃ : ℝ)
  g : Polynomial ℂ
  (a b c : ℂ)
  (s₁ s₂ s₃ : ℂ)
  z : ℂ
  real_part_sum_coeffs : ℝ
  sol_proposition : Prop

-->>declare_auxiliary_functions_or_predicates
def has_real_roots  (p : Polynomial ℝ) (roots : ℝ × ℝ × ℝ) : Prop :=
  let (r₁, r₂, r₃) := roots
  p = Polynomial.C (p.leadingCoeff) * (Polynomial.X - Polynomial.C r₁) * (Polynomial.X - Polynomial.C r₂) * (Polynomial.X - Polynomial.C r₃)

def has_complex_roots (p : Polynomial ℂ) (roots : ℂ × ℂ × ℂ) : Prop :=
  let (s₁, s₂, s₃) := roots
  p = Polynomial.C (p.leadingCoeff) * (Polynomial.X - Polynomial.C s₁) * (Polynomial.X - Polynomial.C s₂) * (Polynomial.X - Polynomial.C s₃)

-->>declare_constraints
def f_polynomial_constraint (sys:MySystem) : Prop :=
  sys.f = Polynomial.X^3 - 3 * Polynomial.X^2 - 4 * Polynomial.X + 4

def f_roots_constraint (sys:MySystem) : Prop :=
  has_real_roots  sys.f (sys.r₁, sys.r₂, sys.r₃)

def z_constraint (sys:MySystem) : Prop :=
  sys.z = (-1 + I * Real.sqrt 3) / 2

def s_definitions_constraint (sys:MySystem) : Prop :=
  sys.s₁ = sys.r₁ + sys.r₂ * sys.z + sys.r₃ * sys.z^2 ∧
  sys.s₂ = sys.r₁ * sys.z + sys.r₂ * sys.z^2 + sys.r₃ ∧
  sys.s₃ = sys.r₁ * sys.z^2 + sys.r₂ + sys.r₃ * sys.z

def g_polynomial_constraint (sys:MySystem) : Prop :=
  sys.g = Polynomial.X^3 + Polynomial.C (sys.a : ℂ) * Polynomial.X^2 + Polynomial.C (sys.b : ℂ) * Polynomial.X + Polynomial.C (sys.c : ℂ)

def g_roots_constraint (sys:MySystem) : Prop :=
  has_complex_roots sys.g (sys.s₁, sys.s₂, sys.s₃)

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_proposition = (sys.real_part_sum_coeffs = (sys.a + sys.b + sys.c).re)

-->>declare_the_problem_statement
def problem_statement : Prop :=
  ∀ sys : MySystem,
  f_polynomial_constraint sys ∧
  f_roots_constraint sys ∧
  z_constraint sys ∧
  s_definitions_constraint sys ∧
  g_polynomial_constraint sys ∧
  g_roots_constraint sys ∧
  solution_constraint sys →
  sys.sol_proposition
end
