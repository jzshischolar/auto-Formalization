import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
inductive GameState
  | aliceTurn
  | bobTurn
  | aliceWins
  | bobWins

inductive CoinOutcome
  | heads
  | tails

structure CoinProb where
  pHeads : ℝ
  pTails : ℝ

-->>declare_mathematical_system
structure MySystem where
  coin_prob : CoinProb
  initial_state : GameState
  current_state : GameState
  state_transition : GameState → CoinOutcome → GameState
  alice_win_prob_finite : GameState → ℕ → ℝ
  sol_alice_win_prob : ℝ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def fair_coin_constraint (sys:MySystem) : Prop := sys.coin_prob = { pHeads := 0.5, pTails := 0.5 }

def state_transition_constraint (sys:MySystem) : Prop :=
  sys.state_transition =
    λ (s:GameState) (c:CoinOutcome) =>
      match s, c with
      | .aliceTurn, .heads => .aliceWins
      | .aliceTurn, .tails => .bobTurn
      | .bobTurn,   .tails => .bobWins
      | .bobTurn,   .heads => .aliceTurn
      | s, _ => s

def initial_state_constraint (sys:MySystem) : Prop := sys.initial_state = GameState.aliceTurn

def alice_win_prob_finite_recursive_expression_constraint (sys:MySystem) : Prop :=
  sys.alice_win_prob_finite =
    λ (s:GameState)(n:ℕ) =>
      match n with
      | 0 => 0
      | n'+1 =>
        match s with
        | .aliceWins => 1
        | .bobWins   => 0
        | .aliceTurn =>
          sys.coin_prob.pHeads * 1 + sys.coin_prob.pTails * sys.alice_win_prob_finite (sys.state_transition s .tails) n'
        | .bobTurn =>
          sys.coin_prob.pTails * 0 + sys.coin_prob.pHeads * sys.alice_win_prob_finite (sys.state_transition s .heads) n'

def solution_constraint (sys:MySystem) : Prop :=
  Filter.Tendsto (λ n ↦ sys.alice_win_prob_finite sys.initial_state n) Filter.atTop (𝓝 sys.sol_alice_win_prob)

-->>declare_the_problem_statement
def problem_statement (solution:ℝ) : Prop :=
  ∀ sys : MySystem,
  fair_coin_constraint sys ∧
  state_transition_constraint sys ∧
  initial_state_constraint sys ∧
  alice_win_prob_finite_recursive_expression_constraint sys ∧
  solution_constraint sys →
  solution = sys.sol_alice_win_prob
end
