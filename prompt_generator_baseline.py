import pandas as pd


def constrcut_baseline_examples_prompt(lean4_code):
    constrcut_baseline_examples_prompt_str = f"""
# Translate the given Lean4 declaration into the following form, without using any of the provided declarations, and it must be completely rewritten. Your transformation should be  semantically consistent with the original lean4, do not make further calculation or derivation, a simple transformation is enough.:
```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem <name> <parameters and conditions> (solution:<type of solution>) : <conclusion> := by sorry

end
```

## lean4 you have to transform:
{lean4_code}




## Example 1:
```lean4
import Mathlib
-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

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
```

transform to:
```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem piecewise_linear_continuity_problem (a b : ℝ) (f : ℝ → ℝ) (solution : ℝ)
(h_expr : f = λ x => if x > 2 then a * x + 3 else if -2 ≤ x ∧ x ≤ 2 then x - 5 else 2 * x - b)
(h_cont : ∀ x₀ : ℝ, ∀ ε > 0, ∃ δ > 0, ∀ x, |x - x₀| < δ → |f x - f x₀| < ε) : solution = a + b := by sorry

end
```

## Example 2:
```lean4
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
-->>declare_auxiliary_types
--No auxiliary types needed for this problem.

-->>declare_mathematical_system
structure MySystem where
  equation : ℝ → Prop
  sol_integer_solutions_count : ℕ

-->>declare_auxiliary_functions_or_predicates
--No auxiliary functions or predicates needed for this problem.

-->>declare_constraints
def equation_expression_constraint (sys:MySystem) : Prop :=
  sys.equation = λ x => (x - 2)^(25 - x^2) = 1

def solution_constraint (sys:MySystem) : Prop :=
  sys.sol_integer_solutions_count = Nat.card {{ x:ℤ | sys.equation x}}

-->>declare_the_problem_statement
def problem_statement (solution : ℕ) : Prop :=
  ∀ sys:MySystem,
    equation_expression_constraint sys ∧
    solution_constraint sys →
    solution = sys.sol_integer_solutions_count
end
```



transform to :
```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem integer_solutions_count_problem (solution : ℕ)
(h_eq : ∀ x : ℝ, (x - 2)^(25 - x^2) = 1) : solution = Nat.card {{x : ℝ | (x - 2)^(25 - x^2) = 1}} := by sorry

end
```

## Your response should be like:
```lean4
<lean4 code here>
```
"""
    return constrcut_baseline_examples_prompt_str

def baseline_with_backtranslation_prompt(original_problem,lean4_code,back_translation):
    ### citing ATLAS
    baseline_prompt_1_str = f"""
You will receive a natural language math problem statement, along with its formal statement
in LEAN 4 and, in some cases, a description of mathematical terms. Please evaluate whether
the formal LEAN statement appropriately translates the natural language statement based on
the following criteria. They are considered different if any of the criteria are not satisfied.
1. Key Elements: The fundamental mathematical components, including variables,
constants, operations, domain, and codomain are correctly represented in LEAN code.
2. Mathematical Accuracy: The mathematical relationships and expressions should be
interpreted consistently during translation.
3. Structural Fidelity: The translation aligns closely with the original problem, maintaining
its structure and purpose.
4. Comprehensiveness: All conditions, constraints, and objectives stated in the natural
language statement are mathematically included in the LEAN translation.
When doing evaluation, break down each problem statement into components, match the
components, and evaluate their equivalence. Think step-by-step and explain all of your
reasonings. Your answer should be in the following format:
Thought: [Your Answer]
Judgement: [Your Answer, one of Appropriate, Inappropriate]

Natural language math problem statement:
{original_problem}

Formal statement in LEAN 4
{lean4_code}

Natural language description of LEAN 4:
{back_translation}

"""
    return baseline_prompt_1_str

def baseline_without_backtranslation_prompt(original_problem,lean4_code):
    baseline_prompt_1_str = f"""
You will receive a natural language math problem statement, along with its formal statement
in LEAN 4 and, in some cases, a description of mathematical terms. Please evaluate whether
the formal LEAN statement appropriately translates the natural language statement based on
the following criteria. They are considered different if any of the criteria are not satisfied.
1. Key Elements: The fundamental mathematical components, including variables,
constants, operations, domain, and codomain are correctly represented in LEAN code.
2. Mathematical Accuracy: The mathematical relationships and expressions should be
interpreted consistently during translation.
3. Structural Fidelity: The translation aligns closely with the original problem, maintaining
its structure and purpose.
4. Comprehensiveness: All conditions, constraints, and objectives stated in the natural
language statement are mathematically included in the LEAN translation.
When doing evaluation, break down each problem statement into components, match the
components, and evaluate their equivalence. 
Think step-by-step and explain all of your reasonings.

Natural language math problem statement:
{original_problem}

Formal statement in LEAN 4
{lean4_code}
Your answer should be like:
<some analyase here>

Judgement and recommendation:
```json
{{
    "consistent_or_not" : "<yes or no>",
    "reasons" : "<if inconsistent, leave your reasons here>",
    "recommendations" : "<if inconsistent, leave your recommendations here>"
}}
```
"""
    return baseline_prompt_1_str

def baseline_NL_2_lean4_prompt(row,path,lean_path,reduce_or_not=False):
    problem = row["problem"]
    baseline_NL_2_lean4_prompt_str = f"""
Please translate the following mathematical problem into lean4 by completing the template provided. Do not try to solve the problem, your task is formalization. Do not make any derivation or comutation as that would be inconsistent with the original problem. Enclose your lean4 code in a ```lean4``` section.

Problem:
{problem}


Lean4 tamplate to complete:
```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem <name> <parameters> (solution:<type of solution>) : <conclusion> := by sorry

end
```
"""
    problem_type_list = row['problem_type']

    df_examples = pd.read_json(path.format(file_name = "examples.json"), orient='records', lines=False)

    if reduce_or_not ==False:
        example_combinations = [[4,28,29,30,31]+[0,1,13]+[17], # "Probability and Statistics Problem"|"Combinatorics Problem"|"Word Problem"
                                [11,12,15,18]+[0,1,13], # "Plane Coordinate System Problem"|"Plane Geometry Problem"|"Analytic Geometry Problem"
                                [16,22,26,37]+[0,1,13], # "Spatial Geometric Object Position Relationship Problem"|"Spatial Geometric Solid Property Calculation Problem"|"空间坐标系与代数Analysis Problem"
                                [21,23,24]+[0,1,2,3,13], # "Matrix Problem"
                                [7,9,10,35]+[0,1,2,3,13], # "Complex Number Problem"
                                [4,27]+[0,1,2,3,13,31]+[17], # "Set Problem"|"Number Theory Problem"
                                [5,9,14,27]+[0,1,2,3,13], # "Equation Solving Problem"|"Inequality Proof Problem"|"Equation with Parameter Discussion Problem"|"Function Problem"|"Analysis Problem"
                                [6,8,21]+[0,1,2,3,13], # "Sequence and Series Problem"
                                [19,20,25]+[0,1,2,3,13], # "Vector Problem"
                                [32,33,34,36]+[0,1,13]] # "Arithmetic Problem"
    else:
        example_combinations = [[30,31], # "Probability and Statistics Problem"|"Combinatorics Problem"|"Word Problem"
                                [15,18], # "Plane Coordinate System Problem"|"Plane Geometry Problem"|"Analytic Geometry Problem"
                                [26,37], # "Spatial Geometric Object Position Relationship Problem"|"Spatial Geometric Solid Property Calculation Problem"|"空间坐标系与代数Analysis Problem"
                                [23,24], # "Matrix Problem"
                                [10,35], # "Complex Number Problem"
                                [4,27], # "Set Problem"|"Number Theory Problem"
                                [14,27], # "Equation Solving Problem"|"Inequality Proof Problem"|"Equation with Parameter Discussion Problem"|"Function Problem"|"Analysis Problem"
                                [8,21], # "Sequence and Series Problem"
                                [20,25], # "Vector Problem"
                                [32,33,34,36]] # "Arithmetic Problem"
    examples_set = set()

    for problem_type in problem_type_list:
        match problem_type:
            case "Probability and Statistics Problem"|"Combinatorics Problem"|"Word Problem":
                examples_set = examples_set.union(set(example_combinations[0]))
            case "Plane Coordinate System Problem"|"Plane Geometry Problem"|"Analytic Geometry Problem":
                examples_set = examples_set.union(set(example_combinations[1]))
            case "Spatial Geometric Object Position Relationship Problem"|"Spatial Geometric Solid Property Calculation Problem"|"空间坐标系与代数Analysis Problem":
                examples_set = examples_set.union(set(example_combinations[2]))
            case "Matrix Problem":
                examples_set = examples_set.union(set(example_combinations[3]))
            case "Complex Number Problem":
                examples_set = examples_set.union(set(example_combinations[4]))
            case "Set Problem"|"Number Theory Problem":
                examples_set = examples_set.union(set(example_combinations[5]))
            case "Equation Solving Problem"|"Inequality Proof Problem"|"Equation with Parameter Discussion Problem"|"Function Problem"|"Analysis Problem":
                examples_set = examples_set.union(set(example_combinations[6]))
            case "Sequence and Series Problem":
                examples_set = examples_set.union(set(example_combinations[7]))
            case "Vector Problem":
                examples_set = examples_set.union(set(example_combinations[8]))
            case "Arithmetic Problem":
                examples_set = examples_set.union(set(example_combinations[9]))
            case _ :
                print("没有匹配")

    example_template = """
### Example {example_id}:

Problem for example {example_id}:
{exp_problem_str}

Response for example {example_id}:
```lean4
{exp_lean4}
```

"""
    
    prompt_content = baseline_NL_2_lean4_prompt_str

    example_str = ""
    i = 1
    for example_idx in examples_set:
        with open(lean_path+f"/Test/problem_{example_idx}_bl.lean", "r", encoding="utf-8") as file:
            lean_content = file.read()
        example_str += example_template.format(example_id=i,exp_problem_str=df_examples.iloc[example_idx]["problem"],exp_lean4=lean_content)
        i += 1
    
    return prompt_content + example_str

def semantic_inconsistency_rectification_prompt(reasons,recommendations):
    semantic_inconsistency_rectification_prompt_str = f"""
# Your lean4 code is not consistent with the original problem for the following reasons, and try to rectify your lean4 code according to the reasons and recommendations.

## Reasons:
{reasons}

## Recommendations:
{recommendations}

Lean4 tamplate to complete:
```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem <name> <parameters> (solution:<type of solution>) : <conclusion> := by sorry

end
```
"""
    return semantic_inconsistency_rectification_prompt_str



def syntax_error_rectification_baseline_prompt(err_msg_str):
    syntax_error_rectification_prompt_str = """
# Requirement: There appears to be some errors in your lean4 code. Please rectify the Lean4 code accordingly. 
Note: You only need to correct syntax errors, do not change any declaration's name, parameters, type, or semantic, otherwise the lean4 code will be inconsistent with the original problem.
Note:Try to implement the same logic using simpler syntax by yourself, rather than relying on Lean4 or Mathlib's built-in special features, to reduce the possibility of syntax errors or compilation errors.

## Errors:
@err_msg_str


## Your response must follow the following template:

```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

noncomputable section
theorem <name> <parameters> (solution:<type of solution>) : <conclusion> := by sorry

end
```

"""
    syntax_error_rectification_prompt_str = syntax_error_rectification_prompt_str\
        .replace('@err_msg_str',err_msg_str)
    return syntax_error_rectification_prompt_str