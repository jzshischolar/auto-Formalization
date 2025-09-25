import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
structure Line where
  is_horizontal : Bool
  position : ℝ

structure Rectangle where
  left : ℝ
  right : ℝ
  bottom : ℝ
  top : ℝ

structure ConfigPair where
  lines : Finset Line
  basic_rectangles : Finset Rectangle

-->>declare_mathematical_system
structure MySystem where
  paper_width : ℝ
  paper_height : ℝ
  total_line_length : ℝ
  all_valid_configurations : Set ConfigPair
  sol_max_basic_rectangles : ℕ

-->>declare_auxiliary_functions_or_predicates
def line_length (l : Line) (width height : ℝ) : ℝ :=
  if l.is_horizontal then width else height

def is_basic_rectangle (r : Rectangle) (lines : Set Line) : Prop :=
  -- Condition (i): All four sides are segments of drawn lines
  (∃ hl : Line, hl ∈ lines ∧ hl.is_horizontal ∧ hl.position = r.bottom) ∧
  (∃ hl : Line, hl ∈ lines ∧ hl.is_horizontal ∧ hl.position = r.top) ∧
  (∃ vl : Line, vl ∈ lines ∧ ¬vl.is_horizontal ∧ vl.position = r.left) ∧
  (∃ vl : Line, vl ∈ lines ∧ ¬vl.is_horizontal ∧ vl.position = r.right) ∧
  -- Condition (ii): No lines inside the rectangle
  ∀ l ∈ lines, ¬(l.is_horizontal ∧ r.bottom < l.position ∧ l.position < r.top) ∧
               ¬(¬l.is_horizontal ∧ r.left < l.position ∧ l.position < r.right)

-->>declare_constraints
def paper_dimensions_constraint (sys : MySystem) : Prop :=
  sys.paper_width = 4 ∧ sys.paper_height = 5

def lines_constraint (sys : MySystem) : Prop :=
  ∀ config ∈ sys.all_valid_configurations,
    ∀ l ∈ config.lines,
    (l.is_horizontal → 0 ≤ l.position ∧ l.position ≤ sys.paper_height) ∧
    (¬l.is_horizontal → 0 ≤ l.position ∧ l.position ≤ sys.paper_width)

def total_length_constraint (sys : MySystem) : Prop :=
  ∀ config ∈ sys.all_valid_configurations,
    sys.total_line_length = ∑ l ∈ config.lines, line_length l sys.paper_width sys.paper_height ∧
    sys.total_line_length = 2007

def basic_rectangles_constraint (sys : MySystem) : Prop :=
  ∀ config ∈ sys.all_valid_configurations,
    ∀ r ∈ config.basic_rectangles, is_basic_rectangle r config.lines

def solution_constraint (sys : MySystem) : Prop :=
  let all_possible_number_rectangles := {number_basic_rectangle | ∃ config ∈ sys.all_valid_configurations, number_basic_rectangle = Nat.card config.basic_rectangles}
  IsGreatest all_possible_number_rectangles sys.sol_max_basic_rectangles

-->>declare_the_problem_statement
def problem_statement (solution : ℕ) : Prop :=
  ∀ sys : MySystem,
  paper_dimensions_constraint sys ∧
  lines_constraint sys ∧
  total_length_constraint sys ∧
  basic_rectangles_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_max_basic_rectangles
end
