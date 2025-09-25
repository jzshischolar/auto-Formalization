import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
inductive Cookie where
  | chocolate_cookie
  | sugar_cookie
  deriving DecidableEq

-->>declare_mathematical_system
structure MySystem where
  init_cookie_list : List Cookie
  set_of_legal_eating_orders : Set (List Cookie)
  sol_number_of_legal_eating_orders : ℕ

-->>declare_auxiliary_functions_or_predicates
def eating_order_is_legal (eating_order: List Cookie) : Prop :=
  eating_order[0]? ≠ Cookie.sugar_cookie ∧
  eating_order[6]? ≠ Cookie.sugar_cookie

-->>declare_constraints
def init_cookie_list_constraint (sys:MySystem) : Prop :=
  sys.init_cookie_list = List.replicate 3 Cookie.chocolate_cookie ++ List.replicate 4 Cookie.sugar_cookie

def set_of_legal_eating_orders_constraint (sys:MySystem) : Prop :=
  let A := (List.permutations sys.init_cookie_list).eraseDups
  sys.set_of_legal_eating_orders = {orders ∈ A | eating_order_is_legal orders}

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_number_of_legal_eating_orders = Nat.card sys.set_of_legal_eating_orders

-->>declare_the_problem_statement
def problem_statement (solution:ℕ) : Prop :=
  ∀ sys : MySystem,
    init_cookie_list_constraint sys ∧
    set_of_legal_eating_orders_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_number_of_legal_eating_orders

end
