import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure Square where
  A : ℝ^2
  B : ℝ^2
  C : ℝ^2
  D : ℝ^2

-->>declare_mathematical_system
structure MySystem where
  square : Square
  circle1 : Set (ℝ^2)
  circle2 : Set (ℝ^2)
  sol_sum_abcd : ℝ

-->>declare_auxiliary_functions_or_predicates
def is_square (s : Square) : Prop :=
  let AB := s.B - s.A
  let BC := s.C - s.B
  let CD := s.D - s.C
  let DA := s.A - s.D
  [angle AB BC, angle BC CD, angle CD DA, angle DA AB].all (fun θ => θ = π / 2) ∧
  dist s.A s.B = dist s.B s.C ∧ dist s.B s.C = dist s.C s.D ∧ dist s.C s.D = dist s.D s.A

def is_circle (c : Set (ℝ^2)) (center : ℝ^2) (radius : ℝ) : Prop :=
  ∀ p : ℝ^2, p ∈ c ↔ dist p center = radius

-->>declare_constraints
def suqare_constraint (sys : MySystem) : Prop := is_square sys.square

def circle1_constraint (sys : MySystem) : Prop :=
  is_circle sys.circle1 ![0, 0] 1

def circle2_constraint (sys : MySystem) : Prop :=
  is_circle sys.circle2 ![0, 0] 2

def tangent_with_circle1_constraint (sys : MySystem) : Prop :=
  let CD := sys.square.D - sys.square.C
  ![0, 1] ∈ sys.circle1 ∧
  angle CD (![0, 1] - ![0, 0]) = π / 2 ∧
  ![0, 1] ∈ Set.image (fun t => sys.square.C + t • CD) (Set.Icc 0 1)

def AB_on_circle_2_constraint (sys:MySystem) : Prop :=
  sys.square.A ∈ sys.circle2 ∧ sys.square.B ∈ sys.circle2

def solution_constraint (sys : MySystem) : Prop :=
  ∃ a b c d : ℕ,
    let side_length := dist sys.square.A sys.square.B
    side_length = (a * sqrt b - c) / d ∧
    (∀ p : ℕ, p.Prime → ¬ p^2 ∣ b) ∧
    Nat.Coprime a c ∧ Nat.Coprime a d ∧ Nat.Coprime c d ∧
    sys.sol_sum_abcd = a + b + c + d

-->>declare_the_problem_statement
def problem_statement (solution : ℝ) : Prop :=
  ∀ sys : MySystem,
    suqare_constraint sys ∧
    circle1_constraint sys ∧
    circle2_constraint sys ∧
    tangent_with_circle1_constraint sys ∧
    AB_on_circle_2_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_sum_abcd
end
