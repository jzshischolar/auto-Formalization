import json
import textwrap
import pandas as pd
from pathlib import Path
import re


def example_generator(stage):

    classification_example_for_1 = """
```json
{
"type":["Word Problem","Equation Solving Problem"],
}
```
"""

    classification_example_for_2 = """
```json
{
"type":["Function Problem"]
}
```
"""
    classification_example_for_3 = """
```json
{
"type":["Equation Solving Problem"],
}
```
"""
    match stage:
        case "classification":
            return (
                classification_example_for_1,
                classification_example_for_2,
                classification_example_for_3
            )
        case _:
            raise ValueError(f"Invalid stage{stage} provided. Please provide a valid stage.")

def classification_prompt(problem_info_str):
    classification_prompt_str = f"""
Please classify the given math problem according to the following classification criteria and clearly identify the mathematical objects involved in the problem, to facilitate subsequent formalization of the problem using Lean 4.

["Arithmetic Problem", "Set Problem", "Number Theory Problem", "Complex Number Problem", "Equation Solving Problem", "Inequality Proof Problem", "Equation with Parameter Discussion Problem", "Function Problem", "Analysis Problem", "Plane Coordinate System Problem", "Probability and Statistics Problem", "Combinatorics Problem", "Sequence and Series Problem", "Vector Problem", "Matrix Problem", "Plane Geometry Problem", "Spatial Geometric Object Position Relationship Problem", "Spatial Geometric Solid Property Calculation Problem", "Spatial Coordinate System and Algebraic Analysis Problem", "Analytic Geometry Problem", "Word Problem"]  

- Problems testing students' computational skills are classified as "Arithmetic Problem".  
- Problems testing students' understanding and operations on sets (intersection, union, difference, cardinality, etc.) are classified as "Set Problem".  
- Problems testing students' understanding and application of properties of integers and rational numbers are classified as "Number Theory Problem".  
- Problems testing students' understanding and application of complex number operations and geometric representations are classified as "Complex Number Problem".  
- Problems requiring students to find roots of equations or solve systems of equations are classified as "Equation Solving Problem".  
- Problems involving the application of inequality properties, such as the mean inequality or Cauchy-Schwarz inequality, are classified as "Inequality Proof Problem".  
- Problems requiring students to analyze and discuss the distribution of roots of equations containing parameters are classified as "Equation with Parameter Discussion Problem".  
- Problems testing students' understanding and application of function properties, computations, or function graph transformations are classified as "Function Problem".  
- Problems testing students' understanding and application of real number limits, integrals, and derivatives are classified as "Analysis Problem".  
- Problems involving the understanding and computation of coordinate objects (like point coordinates, line segments, rays, simple curves) in the plane coordinate system are classified as "Plane Coordinate System Problem".  
- Problems testing students' understanding of concepts like classical probability, conditional probability, analysis of variance, regression line fitting, etc., are classified as "Probability and Statistics Problem".  
- Problems testing students' understanding, application, and computation of permutations and combinations are classified as "Combinatorics Problem".  
- Problems testing students' understanding and computation of sequences and series (e.g., finding general term formulas, summing series) are classified as "Sequence and Series Problem".  
- Problems testing students' understanding and application of vector concepts are classified as "Vector Problem".  
- Problems testing students' understanding and computation of basic matrix properties are classified as "Matrix Problem".  
- Problems testing students' understanding and application of geometric properties, relative positional relationships, and relative shape relationships of plane geometric objects (e.g., triangle congruence, sum of interior angles of a quadrilateral) are classified as "Plane Geometry Problem".  
- Problems testing students' understanding and application of relative positional relationships (parallelism, collinearity, skew lines) and metric properties of spatial geometric objects (points, lines, planes), without concern for absolute position and not described in a coordinate system, are classified as "Spatial Geometric Object Position Relationship Problem".  
- Problems involving quantitative calculation or reasoning about the relative position, shape relationships, and metric properties (volume, surface area, cross-sectional area, distance, etc.) of geometric solids are classified as "Spatial Geometric Solid Property Calculation Problem".  
- Problems where students establish a coordinate system to transform geometric problems into algebraic operations (vectors, equations, etc.) are classified as "Spatial Coordinate System and Algebraic Analysis Problem".  
- Problems testing students' understanding of the positional relationships and analytical solutions involving lines and conic sections (circles, ellipses, parabolas, hyperbolas) are classified as "Analytic Geometry Problem".  
- Problems requiring students to abstract real-life concepts into mathematical objects are classified as "Word Problem".  


Note: A math problem may belong to multiple categories. For example, comprehensive problems may involve both plane geometric figures and plane coordinate objects.  
Note: In principle, you should only choose from the given predefined types. However, if you believe the predefined types are insufficient to fully express the current problem's type, you may fill in the "Additional Type" field and provide a supplementary explanation.  
Note: In principle, you should only choose from the given predefined objects. However, if you believe the current problem involves other mathematical objects, you may fill in the "Additional Mathematical Objects" field and provide a supplementary explanation.  
Note: Because the subsequent step involves formalizing the math problem using Lean 4, you must extract the objects involved in the problem as comprehensively as possible. If there are special non-standard objects, you must fill in the "Additional Mathematical Objects" field.  
Note: If the problem's classification is ambiguous, classify it based on the mathematical objects involved. For example, if it involves equations, classify it as an "Equation Solving Problem"; if it involves sets, classify it as a "Set Problem"; if it involves functions, classify it as a "Function Problem".


problem for you to tackle:{{
{problem_info_str}
}}
problem: 
example:
problem: {example_generator("info_extract")[0]}

Your response should be json:
{example_generator("classification")[0]}

exmaple:
problem: {example_generator("info_extract")[1]}

Your response should be json:
{example_generator("classification")[1]}

example:
problem: {example_generator("info_extract")[2]}

Your response should be json:
{example_generator("classification")[2]}

"""

    return classification_prompt_str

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

"""
    return baseline_prompt_1_str

def baseline_NL_2_lean4_prompt(original_problem):
    baseline_NL_2_lean4_prompt_str = f"""
Please translate the following mathematical problem into lean4 by completing the template provided. Do not try to solve the problem, your task is formalization. Do not make any derivation or comutation as that would be inconsistent with the original problem. Enclose your lean4 code in a ```lean4``` section.

Problem:
{original_problem}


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
    return baseline_NL_2_lean4_prompt_str




def NL_2_Lean4_prompt(row,path,lean_path,prompt_path,reduce_or_not = False):
    problem = row["problem"]
    problem_type_list = row['problem_type']
    object_type_list = row['objects_type']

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
    
    with open(prompt_path.format(file_name="formalization_prompt_v3.md"), "r", encoding="utf-8") as file:
        prompt_content = file.read()
    enviroment_declare_prompt_str = prompt_content.replace("{original_problem}",problem)

    example_str = ""
    i = 1
    for example_idx in examples_set:
        with open(lean_path+f"/Test/problem_{example_idx}.lean", "r", encoding="utf-8") as file:
            lean_content = file.read()
        example_str += example_template.format(example_id=i,exp_problem_str=df_examples.iloc[example_idx]["problem"],exp_lean4=lean_content)
        i += 1
    # print(len(examples_set))
    # print(problem_dict["id"])
    # print(problem_type_list)
    # print("=======================================================================")
    
    return enviroment_declare_prompt_str + example_str

def principle_recheck_prompt():
    principles_check_prompt_str = """
## requirement
Recheck the code for Clarify Point-Space Principle and Non-Exhaustion Principle, and if the code can be optimized, refine it to strictly follow the formalization guidelines. Otherwise, re-output the original code. In either case, ensure the response fully adheres to the specified template.
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.
   - In certain problems involving combinatorial concepts, the mathematical system is often concerned not with a specific configuration, but with the collection of all configurations. See Example 4 (the set of VoteDistribution instead of one specific VoteDistribution) for a concrete application.
   - In formalizing mathematics:
     * Use point declarations (e.g., x : T) only for uniquely determined instances. For example, a : T (e.g., a : Nat) → The system works with a specific (possibly unknown) instance of type T.
     * Use space declarations (e.g., S : Set T) for objects with multiple valid possibilities. For example, S : Set T (e.g., {x : Nat | x > 0}) → The system describes a space of possible values.
Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.
"""
    template = """
## template
```lean4
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
/-
The foundational environment has been established, and you can not modify it. For the sake of automated control, declaring additional notations or opening more namespaces is not allowed.
The purpose of this formalization project is for educational purposes, so we strive to minimize reliance on implementations from the Mathlib library. Apart from `import Mathlib`, no additional imports should be included.
-/

noncomputable section
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  <objects>
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
end
```
"""
    recheck_str = principles_check_prompt_str + template
    return recheck_str

def parse_error_info_prompt(df_row,parse_error_info):

    parse_error_correct_prompt_str = """
There is something wrong in your lean4 code, try to fix them, the error information are as follows:
{error_info}
Print the rectified lean4 code directly according to the error information. Do not make further thinking.
Your response should strictly follow the below template.
"""
    template = """
## template
```lean4
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
/-
The foundational environment has been established, and you can not modify it. For the sake of automated control, declaring additional notations or opening more namespaces is not allowed.
The purpose of this formalization project is for educational purposes, so we strive to minimize reliance on implementations from the Mathlib library. Apart from `import Mathlib`, no additional imports should be included.
-/

noncomputable section
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  <objects>
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
end
```
"""
    if(parse_error_info!=None):
        recheck_str =  parse_error_correct_prompt_str.format(error_info="\n".join(parse_error_info)) + template

    return recheck_str


def aux_funcs_NL_prompt(declare_auxiliary_types,lean4_code):
    aux_funcs_NL_prompt_str = f"""
# Requirement: Please translate the following auxiliary functions in lean4 into natural language. Note the distinction between certain Lean4 data structures—for example, between List and Set, where a List may contain duplicate elements, while a Set enforces uniqueness. Focus on the functions or predicates, other information are just for reference.

## Lean4 code to analyze
```lean4
import Mathlib
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex
notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y
variable {{V : Type}} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

{declare_auxiliary_types}

{lean4_code}
```

## Your response should be like:
### Analysis
<analysis about the lean4 code>

### Translation To NL
```markdown
<natural language version of the auxiliary functions or predicates>
```
"""
    return aux_funcs_NL_prompt_str

def aux_func_consistency_analyse_prompt(aux_func_name,lean4_code,original_problem):
    aux_func_consistency_analyse_prompt_str = f"""
# Requirement: The Lean4 code is part of a complete formalization of the original problem. This part aims to declare auxiliary functions for further use. Please analyze whether the function `{aux_func_name}` is consistent with the original problem. Your analyse must be concise but accurate.

Note: Focus on the `{aux_func_name}`, and the other information are just for reference, cause this is a part of a complete lean4 code.
Note: If you think there is something wrong in the lean4 code, feel free to include it in your summary.
Note: Your focus should be solely on the current portion; you may assume that the rest of the Lean4 code has already correctly formalized other aspects of the problem. As long as the helper function performs its task correctly, it should be considered consistent. 
Note: There are predicates that utilize this helper function to express concrete constraints. If the current helping function is incorrect, severe semantic inconsistency would exist in the complete lean4.
Note: Avoid tediously long analysis.
Note the distinction between certain Lean4 data structures—for example, between List and Set, where a List may contain duplicate elements, while a Set enforces uniqueness.

## Original problem
{original_problem}

## Lean4 code to analyze
```lean4
{lean4_code}
```

## Your response should be like:
<analysis about the lean4 code and original problem>

```markdown
<concise summary of the above analysis>
```
"""
    return aux_func_consistency_analyse_prompt_str

def aux_func_consistency_check_prompt(aux_func_name):
    constraints_consistency_check_prompt_str = f"""
# Requirement: please determine wether the above lean4 code is semantically consistent with the original problem based on your previous analyse. And if it is inconsistent please provide reasons.

Note: Focus on the `{aux_func_name}`, and the other information are just for reference, cause this is a part of a complete lean4 code.
Note: Your focus should be solely on the current portion; you may assume that the rest of the Lean4 code has already correctly formalized other aspects of the problem. As long as the helper function performs its task correctly, it should be considered consistent. 
Note: There are predicates that utilize this helper function to express concrete constraints. If the current helping function is incorrect, severe semantic inconsistency would exist in the complete lean4.

## Your response should be like:
```json
{{
"consistent_or_not" : "<yes or no>",
"discrepancies" : "<According to your previous analysis, list all the semantic discrepancies here.If the consistent_or_not is yes, leave this field blank.>"
}}
```
"""
    return constraints_consistency_check_prompt_str

def lean4_2_NL_per_cons_prompt(lean4_code_per_cons,magic_method_or_not,prompt_path):

    with open(prompt_path.format(file_name = "lean4_2_NL_per_cons.md"), "r", encoding="utf-8") as file:
        prompt_content = file.read()
    lean4_2_NL_per_cons_prompt_str = prompt_content.replace('<lean4_code>', lean4_code_per_cons)\
    .replace('@magic_method_or_not',magic_method_or_not)
    return lean4_2_NL_per_cons_prompt_str

def constraints_check_prompt(lean4_code,original_problem,lean4_2_NL,constraints_name_list,_NL_dict,sol_obj):
    constraints_check_prompt_str = f"""
# Requirement: There is a original problem and a lean4 code as well as a natural language description of the lean4 code. The lean4 code is part of a complete one. This part express one of the constraint in the original problem. Try to analyse wether the logic of the lean4 code consistent with the original problem.Your analyse must be concise but accurate. Summarize your analyse concisely in the markdown section. 
Note: Avoid tediously long analysis.
Note the distinction between certain Lean4 data structures—for example, between List and Set, where a List may contain duplicate elements, while a Set enforces uniqueness.

## Original Problem:
{original_problem}

## Lean4 Code:
{lean4_code}

Note: in the lean4 code, a redundant object `{sol_obj}` is introduced deliberately to express the concept of `solve` in lean4, by transforming a solve task into a verification task.

## Lean4 Code Natural Language Description:
{lean4_2_NL}

## Other Constraints
The complete lean4 code contains other constraints to constrain the mathematical system, so just focus on the current one, and determine wether this constraint is consistent with the problem assume that the other constraints are all correct.
The other constraints are named as : {constraints_name_list}


## Your Response Should Be Like:
<Here is some analyse of wether the logic of the lean4 code consistent with the original problem.>

```markdown
<A concise summary of the analyse.>
```

"""
    return constraints_check_prompt_str

def constraints_consistency_check_prompt(constraints_name_list):
    constraints_consistency_check_prompt_str = f"""
# Requirement: Please determine wether the above lean4 code is logically correct, and determine wether it is semantically consistent with the original problem based on your previous analyse. And if it is logically incorrect or inconsistent please provide reasons.

## Other Constraints
The complete lean4 code contains other constraints to constrain the mathematical system, so just focus on the current one, and determine wether this constraint is consistent with the problem assume that the other constraints are all correct.
The other constraints are named as : {constraints_name_list}

## The lean4 code should follow the lean4 framwork below:
```lean4
-->>declare_enviroment
<Some enviroment>
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  obj_1 : sometype
  obj_2 : sometype
  sol_object : sometype
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
```

## Your response should be like:
```json
{{
"consistent_or_not" : "<yes or no>",
"discrepancies" : "<According to your previous analysis, list all the semantic discrepancies here. If the consistent_or_not is yes, leave this field blank.>"
}}
```
"""
    return constraints_consistency_check_prompt_str

def discrepancies_in_segment_combination_prompt(discrepancies_in_segment):
    discrepancies_in_segment_combination_prompt_str = f"""
# Requirement: Please seperate each discrepancy and reorganize the content into the given format.

## Content to reorganize:
{discrepancies_in_segment}

## Target Format Example:
```markdown
**Discrepancies:** 
1. There is no discrepancy in types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant.
2. The relationship `sol_expression = (7/2) * q - p` is not derived or justified in `problem_original`. It is asserted as a constraint in `problem_formal`, which assumes the solution rather than deriving it. This violates the principle of formalizing definitions rather than derivations.
3. The `problem_formal` does not formalize the problem as a derivation task but as a verification task. It assumes the solution is known and enforces it as a constraint, which is not equivalent to the original problem's requirement to *find* the expression.
```

## Your Response should be like:
```markdown
<reorganized content>
```
"""
    return discrepancies_in_segment_combination_prompt_str

def discrepancies_merge_prompt(discrepancies_in_segment_combined,sementic_discrepencies):
    discrepancies_merge_prompt_str = f"""
# Requirement: Merge the following two lists and renumber them.

list 1:
{discrepancies_in_segment_combined}

list 2:
{sementic_discrepencies}

## Your Response should be like:
```markdown
<here is your merged content>
```
"""
    return discrepancies_merge_prompt_str

def lean4_logical_check_prompt(lean4_code):
    lean4_logical_check_prompt_str = """
# Requirement: Analyze the provided Lean4 code to identify any logical contradictions that would render the statement unsatisfiable.

## Lean4 Code To Judge
@lean4_code

"""
    lean4_logical_check_prompt_str = lean4_logical_check_prompt_str.replace('@lean4_code',lean4_code)
    return lean4_logical_check_prompt_str

def lean4_logical_error_recommendation_prompt():
    lean4_logical_error_recommendation_prompt_str = """
# Requirement: Based on your above analysis, complete the following json.

```json
{
'logical_error_or_not':'<yes or no>',
'reasons': '<reason for why there is logical error, leave the field blank if there is no>',
'recommendations':'recommendations to rectify the error, leave the field blank if there is no'
}
```
"""
    return lean4_logical_error_recommendation_prompt_str

def lean4_2_NL_system_prompt(lean4_code_system,prompt_path):
    with open(prompt_path.format(file_name ="lean4_2_NL_system.md"), "r", encoding="utf-8") as file:
        prompt_content = file.read()
    lean4_2_NL_sys_prompt_str = prompt_content.replace('<lean4_code>', lean4_code_system)
    return lean4_2_NL_sys_prompt_str

def translation_recheck_prompt():
    translation_recheck_prompt_str = """
Note: When translating Lean4 code into natural language, you must not add any of your own reasoning or calculations or derivations. You should only faithfully express the semantics of the Lean4 code in natural language. Your analyse must be concise but accurate.
Note: Be sure the principles are strictly complied.
Note: Avoid tediously long analysis.

Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.
   - In certain problems involving combinatorial concepts, the mathematical system is often concerned not with a specific configuration, but with the collection of all configurations. See Example 4 (the set of VoteDistribution instead of one specific VoteDistribution) for a concrete application.
   - In formalizing mathematics:
     * Use point declarations (e.g., x : T) only for uniquely determined instances. For example, a : T (e.g., a : Nat) → The system works with a specific (possibly unknown) instance of type T.
     * Use space declarations (e.g., S : Set T) for objects with multiple valid possibilities. For example, S : Set T (e.g., {x : Nat | x > 0}) → The system describes a space of possible values. 

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.

Please recheck whether your response includes any additional computation or reasoning or derivation about the formalized code or the principle are not correctly reflected. If so, output a revised natural language translation; if not, output the original response.(Enclose the natural language translation in markdown section)

"""

    return translation_recheck_prompt_str

def constraints_combination_prompt(system,constraint_1,constraint_2):
    constraints_combination_prompt_str = """
# Requirement: please combine the following two constraints together as one constraint, and describe it concisely, enclose the combined constraint content in a markdown code block.

Just as the Clarify Point-Space Principle says, it is crucial to recognize that in a specified system, any non-set object represents a concrete instance. You need to reflect this principle in the natural language description.

Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.


Just as the Exhaustion Principle of Predicate Satisfaction says, it is key to note that all elements in set A satisfy predicate P does not mean A contains all the possible elements satisfy P.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.

Note: Your task is solely combine the following two constraints, do not make any concrete calculations. 
Note: When combining these two constraints, make sure that all the information and attentions or keynotes in the original version are contained.
Note: In your combination result, it is necessary to reflect and emphasize the above Clarify Point-Space Principle and Exhaustion Principle of Predicate Satisfaction, especially when these two principles are not followed!.
Note: Describing mathematical logic in natural language may introduce ambiguity; Try your best to avoid ambiguity.

Mathematcal System:
@system

Constraint 1:
@constraint_1

Constraint 2:
@constraint_2

Your response should be like:
```markdown
<combined constraint here>
```
"""
    constraints_combination_prompt_str = constraints_combination_prompt_str \
        .replace("@system",system) \
        .replace("@constraint_1",constraint_1) \
        .replace("@constraint_2",constraint_2)
    return constraints_combination_prompt_str

def difference_find_out_obj_coresp_prompt(original_problem,transformed_problem,sol_obj):
    difference_find_out_obj_coresp_prompt_str = f"""
# Requirement: The problem_formal is the result of attempting to formalize the problem_original(transformed into a verification task by introducing `{sol_obj}` to elegantly express the concept of `solve`).However, the formalization process may not be entirely accurate, leading to a semantic inconsistency between problem_formal and problem_original. Please conduct some analysis, try to find out all possible discrepancies between the following two mathematical problem and point out the issues in the formalization of problem_formal. Summarize all the discrepancies in a markdown section. Your analyse must be concise but accurate.

The formalization is grounded in the following conceptual insight: any mathematical problem can be viewed as the study of properties within a specific mathematical system. Such a system consists of multiple mathematical objects, along with a set of constraints that restrict the properties or relationships among these objects, thereby defining the particular mathematical structure under consideration. The goal of the problem is to analyze a certain property of this system. Thus, a mathematical problem can be formally represented by declaring a mathematical system comprising several objects and a collection of constraints, such that for any concrete instance of the system, the conjunction of all constraints implies a proposition about its solution. The object `{sol_obj}` denotes the solution-related object to be investigated, and a relationship with the solution is constructed(this relashionship may be trivial but necessary for the formalization framework).

Focus on the following criterion.

Criterion: Whether all the mathematical objects in problem_original are reflected in problem_formal, and whether these objects' types match exactly, but for some redundant objects in problem_formal no need to compare the type, as these are just for auxiliary. This criterion permits some redundancy in the Lean4 implementation, as long as all objects presented in problem_formal are correctly reflected. In this step, you should compare the types of the objects rather than their concrete definitions, since problem_formal will provide detailed definitions in the subsequent step (in constraints). Redundency or unnecessary complexity are acceptable cause the formalizition must follow a certain template.Focus on the objects presented in problem original and determine wether they are properly reflected in the problem_formal.

## problem_original:
@original_problem

## problem_formal:
@transformed_problem


Note: Avoid tediously long analysis.
## Your response should be like:
### Analysis
<Here is the analysis of the criteria with two principles considered and try to find out any discrepancies>

### Discrepancies Found
```markdown
<Here is all the discrepancies(combining the prebious ones), all the discrepancies must be included in detail without any summarization. Please provide a detailed description that specifies which aspects of the formalization violate which criteria and how, ensuring it is concrete rather than high-level.>
```

## For example:
### Analysis
**Mathematical Objects and Types Comparison:**
   - **Problem Original:** 
     - Defines `p` and `q` as infinite series sums (concrete values).
     - Defines a double sum `∑∑ 1/(j + k)^3` (concrete value).
     - Seeks an expression for the double sum in terms of `p` and `q`.
   - **Problem Formal:**
     - Correctly formalizes `p`, `q`, `double_sum`, and `sol_expression` as concrete `ℝ` values.
     - Matches the types exactly: all are uniquely determined real numbers.
**Discrepancy:** None in types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant.


### Discrepancies Found
```markdown
**Discrepancies:** 
There is none discrepancy in types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant.

```
"""
    difference_find_out_obj_coresp_prompt_str = difference_find_out_obj_coresp_prompt_str.replace("@original_problem",original_problem)\
        .replace("@transformed_problem",transformed_problem)
    return difference_find_out_obj_coresp_prompt_str


def difference_find_out_constraints_prompt(original_problem,transformed_problem,sol_obj):
    difference_find_out_constraints_prompt_str = f"""
# Requirement: The problem_formal is the result of attempting to formalize the problem_original(transformed into a verification task by introducing `{sol_obj}`to elegantly express the concept of `solve`).However, the formalization process may not be entirely accurate, leading to a semantic inconsistency between problem_formal and problem_original. Please conduct some analysis, try to find out all possible discrepancies between the following two mathematical problem and point out the issues in the formalization of problem_formal. Summarize all the discrepancies in a markdown section. Your analyse must be concise but accurate.

The formalization is grounded in the following conceptual insight: any mathematical problem can be viewed as the study of properties within a specific mathematical system. Such a system consists of multiple mathematical objects, along with a set of constraints that restrict the properties or relationships among these objects, thereby defining the particular mathematical structure under consideration. The goal of the problem is to analyze a certain property of this system. Thus, a mathematical problem can be formally represented by declaring a mathematical system comprising several objects and a collection of constraints, such that for any concrete instance of the system, the conjunction of all constraints implies a proposition about its solution. The object `{sol_obj}` denotes the solution-related object to be investigated, and a relationship with the solution is constructed(this relashionship may be trivial but necessary for the formalization framework).

## In this step, you must systematically compare definitions, properties, and relational structures.Try your best to find out any discrepancies;

Focus on the following criteria, and reflect the Clarify Point-Space Principle and Exhaustion Principle of Predicate Satisfaction in your analysis. Please be rigorously strict in your analysis to catch any tiny discrepancies, as they could potentially result in serious semantic inconsistencies. Redundency or unnecessary complexity are acceptable cause the formalizition must follow a certain template. Focus on wether the objects' definitions or properties or relationships in problem_original are properly reflected in the problem_formal.

Object-Type-Completeness-Reflection Criterion: All the mathematical objects in problem_original must be reflected in lean4 code , and for these objects the type must be the same or equivalently the same.
Logical Equivalence Criterion: Wether the constraints in problem_formal are logically equivalent with the problem_original. You have to conduct concrete logic analysis on every constrint. This criterion permits some redundancy in the Lean4 implementation, as long as all objects presented in problem_formal are correctly constrained. This criterion requires that the logic and semantics must be consistent between the Lean4 code and the original problem.
Constraint Completeness Criterion: Whether the constraints of the problem_formal constitute a complete set of constraints for the original problem, meaning that both explicit and implicit constraints in the original problem are correctly expressed (emphasizing completeness).
Over-simplification Avoid Criterion: Conducting concrete computation or derivation may simplify the problem unintendedly, lead to semantic inconsistency.

Note: Pay attention to the following Principles, because they are extremely critical to semantics. Consider these principles in all your analysis.
Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.


## problem_original:
@original_problem

## problem_formal:
@transformed_problem

Note: The Clarify Point-Space Principle and the Exhaustion Principle of Predicate Satisfaction mentioned in problem_formal are provided solely as explanatory guidance to aid your understanding and are not part of the problem itself.

Note: Avoid tediously long analysis.
## Your response should be like:
### Analysis
<Here is the analysis of the criteria with two principles considered and try to find out any discrepancies>

### Discrepancies Found
```markdown
<Here is all the discrepancies(combining the prebious ones), all the discrepancies must be included in detail without any summarization. Please provide a detailed description that specifies which aspects of the formalization violate which criteria and how, ensuring it is concrete rather than high-level.>
```

## For example:
### Analysis
**Properties and Relationships as well as definitions Comparison:**
    - **Problem Original:**
        - `p` and `q` are defined as sums of specific series.
        - The double sum is defined independently.
        - The goal is to relate the double sum to `p` and `q`.
    - **Problem Formal:**
        - Preserves the definitions of `p`, `q`, and `double_sum` as sums.
        - Asserts `sol_expression = double_sum` and `sol_expression = (7/2) * q - p`.

**Constraints in problem_formal logic examine:**
The definitions for `p` `q` and double sum are correct.
The relation between the double sum and `p` `q` are expressed by `sol_expression = (7/2) * q - p`, which is a computation or derivation from the problem_original, so this may lead to inconsistency.

**Previous Observed Discrepancy:** None in objects reflection and types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant.       

**Discrepancy in this step:** The relationship `sol_expression = (7/2) * q - p` is not derived in `problem_original`. The `problem_formal` employs an overly simplified approach by presenting the solution expression (7/2) * q - p directly. This constitutes a violation of the **Over-simplification Avoidance Criterion**.

### Discrepancies Found
```markdown
**Discrepancies:** 
1. None in objects reflection and types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant.
2.The `problem_formal` employs an overly simplified approach by presenting the solution expression (7/2) * q - p directly. This constitutes a violation of the **Over-simplification Avoidance Criterion**.
```
"""
    difference_find_out_constraints_prompt_str = difference_find_out_constraints_prompt_str.replace("@original_problem",original_problem)\
        .replace("@transformed_problem",transformed_problem)
    return difference_find_out_constraints_prompt_str


def difference_find_out_solution_prompt(original_problem,transformed_problem,previous_analysis,sol_obj):
    difference_find_out_solution_prompt_str = f"""
# Requirement: The problem_formal is the result of attempting to formalize the problem_original(intendedly transformed into a verification task by introducing `{sol_obj}` to elegantly express the concept of `solve`).However, the formalization process may not be entirely accurate, leading to a semantic inconsistency between problem_formal and problem_original. Please conduct some analysis, try to find out all possible discrepancies between the following two mathematical problem and point out the issues in the formalization of problem_formal. Your analyse must be concise but accurate. Summarize all the discrepancies in a markdown section. 

The formalization is grounded in the following conceptual insight: any mathematical problem can be viewed as the study of properties within a specific mathematical system. Such a system consists of multiple mathematical objects, along with a set of constraints that restrict the properties or relationships among these objects, thereby defining the particular mathematical structure under consideration. The goal of the problem is to analyze a certain property of this system. Thus, a mathematical problem can be formally represented by declaring a mathematical system comprising several objects and a collection of constraints, such that for any concrete instance of the system, the conjunction of all constraints implies a proposition about its solution. The object `{sol_obj}` denotes the solution-related object to be investigated, and a relationship with the solution is constructed(this relashionship may be trivial but necessary for the formalization framework).

## In the previous step, we have examined the object correspondence between the problem_formal and problem_original, along with their definitions, properties, and relationships. The results are as follows:
@previous_analysis

## In this step, you should focus on the solution of the problem_formal and problem_original.Try your best to find out any discrepancies;

Focus on the following criterion, and reflect the Clarify Point-Space Principle and Exhaustion Principle of Predicate Satisfaction in your analysis. Please be rigorously strict in your analysis to catch any tiny discrepancies, as they could potentially result in serious semantic inconsistencies.

**Criterion:**
The formalized verification objective in problem_formal does not correctly correspond to the original problem’s solution requirement. Specifically, a solution that verifies successfully in problem_formal does not necessarily represent a valid or complete solution to the problem_original, vice versa. Indicating a misalignment in the formalization of the solution requirement.

Note: Pay attention to the following Principles, because they are extremely critical to semantics. Consider these principles in all your analysis.
Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.

## problem_original:
@original_problem

## problem_formal:
@transformed_problem

Note: Avoid tediously long analysis.
## Your response should be like:
<Here is the analysis of the criteria with two principles considered and try to find out any discrepancies>

```markdown
<Here is the summary of all the discrepancies(combining the prebious ones), all the discrepancies must be included.Please provide a detailed summary that specifies which aspects of the formalization violate which criteria and how, ensuring it is concrete rather than high-level.>
```

## For example:
### Analysis
- **Problem Original:**
    - The **solution requirement** is to express the double sum in terms of `p` and `q`.
- **Problem Formal:**
    - The **verification objective** is to confirm the solution expression (7/2) * q - p, which is explicitly stated in terms of p and q, albeit in an overly simplified manner.
    - **Discrepancy:** None descrepancy exists between the solution requirement and verification objective.
**Previous Observed Discrepancy:** 1. None in objects reflection and types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant. 2.The `problem_formal` employs an overly simplified approach by presenting the solution expression (7/2) * q - p directly. This constitutes a violation of the **Over-simplification Avoidance Criterion**.

**Discrepancy in this step:** None descrepancy exists between the solution requirement and verification objective.

### Summary
```markdown
**Discrepancies:** 
1. None in objects reflection and types, but the naming in `problem_formal` (`sol_expression`) is misleading as it implies a solution expression rather than a concrete value. However, per the note, names are irrelevant.
2.The `problem_formal` employs an overly simplified approach by presenting the solution expression (7/2) * q - p directly. This constitutes a violation of the **Over-simplification Avoidance Criterion**.

**Conclusion:**
The formalization captures all the mathematical objects and their types correctly. But for constraints, the relationship `sol_expression = (7/2) * q - p` is an over simplitication of the problem, constitutes a violation of the **Over-simplification Avoidance Criterion**.But **solution requirement** and **verification objective** is the same.
```
"""
    difference_find_out_solution_prompt_str = difference_find_out_solution_prompt_str.replace("@original_problem",original_problem)\
        .replace("@transformed_problem",transformed_problem)\
        .replace('@previous_analysis',previous_analysis)
    return difference_find_out_solution_prompt_str


def magic_method_or_not_prompt(row, purpose):
    magic_method_or_not_prompt_str = """
The Mathlib community is still under development, and certain methods may not yet be implemented (for example, finding the set of interior points of an arbitrary closed curve in two-dimensional Euclidean space requires the use of the Jordan curve theorem, which has not yet been implemented in the Mathlib library). So temporary magic method may be used, which utilize sorry as the expression body, and a comment line to describe the function of this method.
For example:
def magic_method_get_interior_points (curve : Set ℝ^2) : Set ℝ^2 := sorry
--This magic method can return the set of interior points of the given curve by the Jordan curve theorem.
"""
    if row['constraints_using_magic_method'] == {}:
        return ""
    elif purpose == 'consistency_check':
        return magic_method_or_not_prompt_str + "\nThe utilization of magic method should not be interpreted as inconsistencies in the formalization."
    elif purpose == 'lean4_2_NL':
        return magic_method_or_not_prompt_str + "\nInterpret the method's functionality from the magic method's comment line."

"""
**Violation Criterion 5:  Verification Objective Misalign Solution Requirement**
The formalized verification condition in Lean4 does not correctly correspond to the original problem’s solution requirement. A solution that verifies successfully in Lean4 does not necessarily represent a valid or complete solution to the problem_original, vice versa. Indicating a misalignment in the formalization of the solution requirement.
"""

def discrepancy_recheck_prompt(lean4_code,problem,discrepancy):
    discrepancy_recheck_prompt_str = f"""
# Requirement: The following is a Lean4 code formalizing a certain mathematical problem `problem_original`. Please determine wether the following semantic discrepancy do really exist between the lean4 formalization and the problem_original. The lean4 code must follow the **Mandatory Lean4 Template** for automated processing, the discrepancy should not violate the template. If the discrepancy do exist, provide a recommendation to rectify the lean4 code to better align with the problem_original. Your recommendation must comply with the Mandatory Lean4 Template. It is imperative to concentrate solely on the current discrepancy, disregarding any other potential issues. Your analyse must be concise but accurate.
The lean4 code is indentedly designed to follow this template for automatic process. If the discrepancy is intend to disobey this template, consider it do not exist. 

## **Note:** A thorough analysis of the Lean4 code's semantics is required, ensuring that the interpretation is not misled by superficial descriptions of differences.
## **Note:** Your recommendation should be concise, do not provide tedious recommendation.

## Problem Original
{problem}

## Lean4 Formalization
{lean4_code}

## Mandatory Lean4 Template:
Note: The lean4 code is indentedly designed to follow this template for automatic process. Any discrepancy that 
```lean4
-->>declare_enviroment
<Some enviroment>
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  obj_1 : sometype
  obj_2 : sometype
  sol_object : sometype
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
```

## Discrepancy To check
{discrepancy}

Note: Avoid tediously long analysis.
## Your Response Should Be Like
### Analysis of the lean4 code
<Here is a thorough analysis of the related part of the lean4 code.>
### Analysis wether the discrepancy exist
<Here is your analysis about wether the discrepancy exist between the problem_formal and the lean4 formalizaiton according to previous analysis.>

### Determination
```json
{{
    "discrepancy_exist_or_not":"<yes or no>",
    "discrepancy":"<A detailed description of the discrepancy,leave this field blank if this discrepancy do not exist.>",
    "recommendation":"<Your recommendation should be concise.Do not enclose the lean4 code in ```lean4\n``` section, because that will prevent the extractin of ```json\n``` section! Leave this field blank if this discrepancy do not exist.>"
}}
```
"""
    return discrepancy_recheck_prompt_str


def semantic_consistency_reanalyse_prompt(lean4_code,magic_method_or_not,rectification_explain,former_judgement,original_problem,potential_sementic_discrepancies,sol_obj):
    semantic_consistency_reanalyse_prompt_str = f"""
# Requirement: The following is a Lean4 code formalizing a certain mathematical problem `problem_original`(intendedly transformed into a verification task by introducing `{sol_obj}`,since there is no concept such as `solve` in Lean4). I have noticed some potential semantic discrepancies between the Lean4 code and the original problem. Please evaluate whether these identified semantic discrepancies are critical or acceptable based on the Lean4 code. By critical discrepancies, I mean such a discrepancy can cause severe semantic inconsistency. And by acceptable discrepancies, I mean that such a discrepancy is acceptable and won't cause some severe inconsistency. You should make your determination according to the following criteria. Additionally an exception criterion allow the flexibility of the solution format. I have noted an observed discrepancy, focus on this and conduct a detailed analyse. First, analyze whether the discrepancy actually exists by examining the original problem and the Lean4 code. If it does, then assess whether the level of discrepancy is acceptable or critical based on the established criteria. Your analyse must be concise but accurate.

## **Consistency Criteria **
The Lean 4 code is deemed **consistent** with the original problem if and only if it satisfies **all** of the following **Mandatory Criteria**  and **does not violate**  any of the following **Violation Criteria** .

### **A. Mandatory Criteria **
*(These are the "good" practices that are required or encouraged.)*
**Mandatory Criterion 1: Solution Object Transformation to Verification**
Since Lean4 lacks a native `solve` concept, the problem must be transformed into a verification task by introducing a solution object (`{sol_obj}`). This approach is considered consistent and is **required**.

**Mandatory Criterion 2: Template Compliance**
The Lean4 code **must** follow the specified template for automated processing. This structural requirement **shall not** be considered a source of inconsistency.

### **B. Violation Criteria **
*(If any of these are true, the code is **inconsistent**.)*
**Violation Criterion 1: Object Omission**
Not all mathematical objects in `problem_original` are reflected in the Lean4 code or their types mismatch(except for `{sol_obj}`, the type of `{sol_obj}` can be different but must be equivalent). As long as the objects are correctly reflected, some redundancy in the lean4 code are acceptable.

**Violation Criterion 2: Semantic Alteration**
The definitions, properties, or relationships of any mathematical object from `problem_original` are not exactly preserved in the Lean4 code. *(Note: Some redundancy is permitted as long as the core semantics are constrained correctly.)*

**Violation Criterion 3: Constraint Incompleteness**  
The constraints expressed in problem_formal fail to comprehensively represent all explicit and implicit constraints present in problem_original. (Note: Full completeness is essential—both explicitly stated and implicitly inferred constraints must be accurately formalized.)

**Violation Criterion 4: Over-Simplification**
The Lean4 code conducts concrete computation or derivation that simplifies the original problem, leading to a semantic inconsistency.

### **C. Exceptions Criteria**
**Exception Criterion 1: Formatting Flexibility**
There is no need to strictly adhere to the original problem's formatting requirements for the solution, as Lean4 does not support extensive formatting options (such as requiring decimal numbers, etc.).

## Formalization Principles for reference
Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.


## Mandatory Lean4 Template:
```lean4
-->>declare_enviroment
<Some enviroment>
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  obj_1 : sometype
  obj_2 : sometype
  sol_object : sometype
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
```

## problem_original:
@original_problem

## Lean4 Code To Judge:
```lean4
@lean4_code
```

## Potential Sementic Discrepancy:
@potential_sementic_discrepancies

Note: Avoid tediously long analysis.
## Your response must follow the below template:
### Analyse of the discrepancy
#### Discrepancy Existence Analyse
<Here is the analysis about wether each discrepancy is actually exist by examining both the lean4 code and the orginal problem.>

#### Severe Level Determination
<If the discrepancy does exist, here is the analysis about wether the discrepancy is **acceptable** or **critical** by the above criteria.>

### Determination
```json
{{
"discrepancy_level": "<non-exist or acceptable or critical>"
}}
```
"""
    semantic_consistency_reanalyse_prompt_str = semantic_consistency_reanalyse_prompt_str.replace('@lean4_code',lean4_code)\
    .replace('@original_problem',original_problem)\
    .replace('@potential_sementic_discrepancies',potential_sementic_discrepancies)
    return semantic_consistency_reanalyse_prompt_str

def semantic_consistency_analyse_prompt(lean4_code,magic_method_or_not,rectification_explain,former_judgement,original_problem,potential_sementic_discrepancies,sol_obj):
    semantic_consistency_analyse_prompt_str = f"""
# Requirement: The following is a Lean4 code formalizing a certain mathematical problem `problem_original`(intendedly transformed into a verification task by introducing `{sol_obj}`,since there is no concept such as `solve` in Lean4). I have noticed some potential semantic discrepancies between the Lean4 code and the original problem. Please evaluate whether these identified semantic discrepancies are critical or acceptable based on the Lean4 code. By critical discrepancies, I mean such a discrepancy can cause severe semantic inconsistency. And by acceptable discrepancies, I mean that such a discrepancy is acceptable and won't cause some severe inconsistency. You should make your determination according to the following criteria. Additionally an exception criterion allow the flexibility of the solution format. Your analyse must be concise but accurate.

## **Consistency Criteria **
The Lean 4 code is deemed **consistent** with the original problem if and only if it satisfies **all** of the following **Mandatory Criteria**  and **does not violate**  any of the following **Violation Criteria** .

### **A. Mandatory Criteria **
*(These are the "good" practices that are required or encouraged.)*
**Mandatory Criterion 1: Solution Object Transformation to Verification**
Since Lean4 lacks a native `solve` concept, the problem must be transformed into a verification task by introducing a solution object (`{sol_obj}`). This approach is considered consistent and is **required**.

**Mandatory Criterion 2: Template Compliance**
The Lean4 code **must** follow the specified template for automated processing. This structural requirement **shall not** be considered a source of inconsistency.

### **B. Violation Criteria **
*(If any of these are true, the code is **inconsistent**.)*
**Violation Criterion 1: Object Omission**
Not all mathematical objects in `problem_original` are reflected in the Lean4 code or their types mismatch(except for `{sol_obj}`, the type of `{sol_obj}` can be different but must be equivalent). As long as the objects are correctly reflected, some redundancy in the lean4 code are acceptable.

**Violation Criterion 2: Semantic Alteration**
The definitions, properties, or relationships of any mathematical object from `problem_original` are not exactly preserved in the Lean4 code. *(Note: Some redundancy is permitted as long as the core semantics are constrained correctly.)*

**Violation Criterion 3: Constraint Incompleteness**  
The constraints expressed in problem_formal fail to comprehensively represent all explicit and implicit constraints present in problem_original. (Note: Full completeness is essential—both explicitly stated and implicitly inferred constraints must be accurately formalized.)

**Violation Criterion 4: Over-Simplification**
The Lean4 code conducts concrete computation or derivation that simplifies the original problem, leading to a semantic inconsistency.

### **C. Exceptions Criteria**
**Exception Criterion 1: Formatting Flexibility**
There is no need to strictly adhere to the original problem's formatting requirements for the solution, as Lean4 does not support extensive formatting options (such as requiring decimal numbers, etc.).

## Formalization Principles for reference
Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.


## Mandatory Lean4 Template:
```lean4
-->>declare_enviroment
<Some enviroment>
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  obj_1 : sometype
  obj_2 : sometype
  sol_object : sometype
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
```

## problem_original:
@original_problem

## Lean4 Code To Judge:
```lean4
@lean4_code
```

## Potential Sementic Discrepancies:
@potential_sementic_discrepancies
If there is no discrepancy listed, just mean that there is no discrepancy founded, then there is no need to analysis, just clarify this situation is enough.

Note: Avoid tediously long analysis.
## Your response should be like:
### Analyse of the discrepencies
<Some analyse of the discrepencies listed and first determine wether each discrepancy is indeed exist by examining both the lean4 code and the orginal problem. Then determine wether each existed discrepency is **acceptable** or **critical** by the above criteria.>

### All the critical discrepancies
```markdown
<Here are all the critical discrepancies. For these, please restate them without modification and retain the original wording to prevent any loss of information.If some discrepancie are duplicated, just combine them together in detail.>
```
## For Example:
### Analyse of the discrepencies
1. **Difference in representation of terminating reciprocals**: The original problem implicitly defines the set of integers with terminating reciprocals within the probability calculation, while the formalization explicitly defines it as `terminating_reciprocals`. This is a difference in representation but not in types.  
   - **Existence**: This discrepancy do not actually exist in the lean4 code, cause ...(some analyse)

2. **Naming of `sol_sum`**: The original problem does not explicitly name the sum `a + b`, while the formalization names it `sol_sum`.
   - **Existence**: This discrepancy indeed exist in the lean4 code, cause ...(some analyse)
   - **Evaluation**: This is an **acceptable discrepancy** because naming differences are irrelevant per the note, and it does not affect the semantic consistency (Violation Criterion 1 and 2 are not violated).

3. **Lack of explicit subset constraint**: The formalization does not explicitly enforce that `terminating_reciprocals` must be a subset of `positive_odd_integers`. While this is implied by the problem's logic, it is not explicitly stated as a constraint.
   - **Existence**: This discrepancy indeed exist in the lean4 code, cause ...(some analyse)
   - **Evaluation**: This is a **critical discrepancy** because it violates **Violation Criterion 3 (Constraint Incompleteness)**. The subset relationship is an implicit constraint in the original problem and must be explicitly formalized to avoid ambiguity.

### All the critical discrepancies
```markdown
3. The formalization does not explicitly enforce that `terminating_reciprocals` must be a subset of `positive_odd_integers`. While this is implied by the problem's logic, it is not explicitly stated as a constraint.
```
"""

    semantic_consistency_analyse_prompt_str = semantic_consistency_analyse_prompt_str.replace('@lean4_code',lean4_code)\
    .replace('@original_problem',original_problem)\
    .replace('@potential_sementic_discrepancies',potential_sementic_discrepancies)

    return semantic_consistency_analyse_prompt_str

def semantic_consistency_check_prompt_1(lean4_code,magic_method_or_not,rectification_explain,former_judgement,original_problem,potential_sementic_discrepancies,sol_obj):
    semantic_consistency_check_prompt_str = f"""
# Requirement: The lean4 code is a formalization of problem_original(intendedly transformed into a verification task by introducing `{sol_obj}`,since there is no concept such as `solve` in Lean4), but it may have some issues in the formalization procedure. I have observed some semantic discrepancies between the lean4 code and the problem_original but I can not be sure wether these discrepencies is severe enough to break the semantic consistency. Please analyse every discrepancy listed and determine the consistency level of the lean4 code, by the final criterion and definitions of consistency level. Your analyse must be concise but accurate.

## **Consistency Criteria **
The Lean 4 code is deemed **consistent** with the original problem if and only if it **does not violate**  any of the following **Violation Criteria** .
### ** Violation Criteria **
*(If any of these are true, the code is **inconsistent**.)*
**Violation Criterion 1: Object Omission**
Not all mathematical objects in `problem_original` are reflected in the Lean4 code or their types mismatch(except for `{sol_obj}`, the type of `{sol_obj}` can be different but must be equivalent). As long as the objects are correctly reflected, some redundancy in the lean4 code are acceptable.

**Violation Criterion 2: Semantic Alteration**
The definitions, properties, or relationships of any mathematical object from `problem_original` are not exactly preserved in the Lean4 code. *(Note: Some redundancy is permitted as long as the core semantics are constrained correctly.)*

**Violation Criterion 3: Constraint Incompleteness**  
The constraints expressed in problem_formal fail to comprehensively represent all explicit and implicit constraints present in problem_original. (Note: Full completeness is essential—both explicitly stated and implicitly inferred constraints must be accurately formalized.)

**Violation Criterion 4: Over-Simplification**
The Lean4 code conducts concrete computation or derivation that simplifies the original problem, leading to a semantic inconsistency.

### **Exceptions Criteria**
**Exception Criterion 1: Formatting Flexibility**
There is no need to strictly adhere to the original problem's formatting requirements for the solution, as Lean4 does not support extensive formatting options (such as requiring decimal numbers, etc.).

### **Final Criterion **
Your determination should focus on the discrepancies listed, other aspects are irrelevant.
The Lean 4 code is **consistent** with the original problem **if and only if**: All the discrepancies listed are acceptable under the above criteria.
As long as the core properties and relationships of the essential objects are preserved, some redundancy or unnecessary complexity in the Lean4 code is acceptable.

## Formalization Principle for reference:
Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if it can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.

## Mandatory Lean4 Template:
```lean4
-->>declare_enviroment
<Some enviroment>
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  obj_1 : sometype
  obj_2 : sometype
  sol_object : sometype
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
```

## problem_original:
@original_problem

## Lean4 Code To Judge:
```lean4
@lean4_code
```

## Potential Sementic Discrepancies:
@potential_sementic_discrepancies

## Consistency level:
There are three levels of consistency you can choose.
level_1: Fully consistent by the final criterion.
level_2: Consistent without loss of generality: The Lean4 code formalizes the problem by analyzing representative cases. In each of these cases, the final criterion are fully satisfied, and the general case follows through straightforward deduction.Or the formalization rely on equivalent conversions, such as transforming canonical equations into general form. In such cases, the formulation can be regarded as consistent without loss of generality.
level_3: Inconsistent, any criterion breaked can lead to this.

Note: Your reasons and recommendations should avoid including any specific calculations or derivations, as this may lead to inconsistency.

Note: Avoid tediously long analysis.
## Your response should be like:
### Analyse of all the listed discrepancies:
<Analyse the discrepancies by examining the lean4 code and original problem to determine wether it is severe engough to impair the semantic consistency. Make sure every discrepancy listed is analysed in detail.>

### Analyse Of each consistency level:
<According to the definitions of consistency level and your above analyse about the discrepancies listed, determine which consistency level is appropriate.Your determination should focus on the discrepancies listed, other aspects are irrelevant.>

### Consistency Level Determination
```json
{{
"consistency_level" : "<level_1 or level_2 or level_3>",
"discrepancies" : ["<According to your previous analysis, list all the semantic discrepancies here. If consistency_level is `level_1`, leave this filed blank.Please provide some detailed descriptions of the discrepancies, ensuring it is concrete rather than high-level. Exclude discrepancies related to unnecessary abstractions, complexity, or redundancy, as that is not really matter.>"],
"recommendations" : ["<Some specific recommendations to rectify the lean4 code instead of high-level recommendations such as rectify which declaration into what. Your recomentation must align with the Formalization Basement and Mandatory Lean4 Template. The recommendations must directly correspond to the discrepancies. If consistency_level is `level_1`, leave this filed blank.>"]
}}
```
"""

    semantic_consistency_check_prompt_str = semantic_consistency_check_prompt_str.replace('@lean4_code',lean4_code)\
    .replace('@original_problem',original_problem)\
    .replace('@potential_sementic_discrepancies',potential_sementic_discrepancies)

    return semantic_consistency_check_prompt_str

"""
Additionally, since there is no concept such as `solve` in Lean4, the inherently deductive nature of problem_original is transformed into a verification task by introducing `{sol_obj}`. This approach is acceptable and should not be regarded as an inconsistency.
"""


def semantic_inconsistency_rectification_prompt(reasons,recommendations,previous_recommendations):
    semantic_inconsistency_rectification_prompt_str = """
# Requirement: There appears to be a discrepancy between your Lean4 formalization and the original problem, due to the following reasons, and some recommendations to rectify the lean4 code are provided. Please rectify the Lean4 code accordingly. Print the rectified lean4 code directly according to the error information. Do not make further thinking.
Note: All suggestions are indicative, not mandatory. Rectify the lean4 code based on your understanding.
Note: Your rectification must meet all the formalization principles mentioned above.
Note: Your formalization must adopt this treatment: the solution to the original problem is taken as a free variable in the proposition **problem_statement**, such that **problem_statement** holds true if and only if the **solution** is indeed a valid solution to the original problem.

The determination of consistency follows the criteria below.
## **Consistency Criteria **
The Lean 4 code is deemed **consistent** with the original problem if and only if it **does not violate**  any of the following **Violation Criteria** .
### ** Violation Criteria **
*(If any of these are true, the code is **inconsistent**.)*
**Violation Criterion 1: Object Omission**
Not all mathematical objects in `problem_original` are reflected in the Lean4 code or their types mismatch(except for `{sol_obj}`, the type of `{sol_obj}` can be different but must be equivalent). As long as the objects are correctly reflected, some redundancy in the lean4 code are acceptable.

**Violation Criterion 2: Semantic Alteration**
The definitions, properties, or relationships of any mathematical object from `problem_original` are not exactly preserved in the Lean4 code. *(Note: Some redundancy is permitted as long as the core semantics are constrained correctly.)*

**Violation Criterion 3: Constraint Incompleteness**  
The constraints expressed in problem_formal fail to comprehensively represent all explicit and implicit constraints present in problem_original. (Note: Full completeness is essential—both explicitly stated and implicitly inferred constraints must be accurately formalized.)

**Violation Criterion 4: Over-Simplification**
The Lean4 code conducts concrete computation or derivation that simplifies the original problem, leading to a semantic inconsistency.

### **Exceptions Criteria**
**Exception Criterion 1: Formatting Flexibility**
There is no need to strictly adhere to the original problem's formatting requirements for the solution, as Lean4 does not support extensive formatting options (such as requiring decimal numbers, etc.).

### **Final Criterion **
Your determination should focus on the discrepancies listed, other aspects are irrelevant.
The Lean 4 code is **consistent** with the original problem **if and only if**: All the discrepancies listed are acceptable under the above criteria.
As long as the core properties and relationships of the essential objects are preserved, some redundancy or unnecessary complexity in the Lean4 code is acceptable.

Reflect the Clarify Point-Space Principle and the Exhaustion Principle of Predicate Satisfaction in your analysis. For some cases, violation of these principles may lead to severe semantic inconsistencies.

Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if can be uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.

Final criterion: 
The Lean 4 code is consistent with the original problem if and only if, for any concrete instance of MySystem satisfying the constraints, the three basic criteria are satisfied. As long as the properties or relationships of those essential objects are not compromised, some redundancy or unnecessary complexity in the lean4 code is acceptable as long as the above three criteria are fully satisfied.

## Reasons:
@reasons

## Recomendations:
@recommendations

@previous_recommendations

## Your response should strictly follow the following template:

```lean4
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
/-
The foundational environment has been established, and you can not modify it. For the sake of automated control, declaring additional notations or opening more namespaces is not allowed.
The purpose of this formalization project is for educational purposes, so we strive to minimize reliance on implementations from the Mathlib library. Apart from `import Mathlib`, no additional imports should be included.
-/

noncomputable section
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  <objects>
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
end
```

"""
    if isinstance(reasons,list):
        reasons_str = ''
        for reason in reasons:
            reasons_str += reason + "\n"
    else:
        reasons_str = reasons
    if isinstance(recommendations,list):
        recommendations_str = ''
        for recommendation in recommendations:
            recommendations_str += recommendation + "\n"
    else:
        recommendations_str = recommendations
    previous_recommendations = ''
    if previous_recommendations == '':
        semantic_inconsistency_rectification_prompt_str = semantic_inconsistency_rectification_prompt_str\
            .replace('@reasons',reasons_str)\
            .replace('@recommendations',recommendations_str)\
            .replace('@previous_recommendations','')
    else:
        semantic_inconsistency_rectification_prompt_str = semantic_inconsistency_rectification_prompt_str\
            .replace('@reasons',reasons_str)\
            .replace('@recommendations',recommendations_str)\
            .replace('@previous_recommendations','## Some additional hints may be useful:\n' + previous_recommendations)
    return semantic_inconsistency_rectification_prompt_str

def syntax_error_rectification_baseline_prompt(err_msg_str):
    syntax_error_rectification_prompt_str = """
# Requirement: There appears to be some errors in your lean4 code. Please rectify the Lean4 code accordingly. 
Note: You only need to correct syntax errors, do not change any declaration's name, parameters, type, or semantic, otherwise the lean4 code will be inconsistent with the original problem.
Note:Try to implement the same logic using simpler syntax by yourself, rather than relying on Lean4 or Mathlib's built-in special features, to reduce the possibility of syntax errors or compilation errors.

Print the rectified lean4 code directly according to the error information. Do not make further thinking.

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


def syntax_error_rectification_prompt(err_msg_str):
    syntax_error_rectification_prompt_str = """
# Requirement: There appears to be some errors in your lean4 code. Please rectify the Lean4 code accordingly. 
Note: You only need to correct syntax errors, do not change any declaration's name, parameters, type, or semantic, otherwise the lean4 code will be inconsistent with the original problem.
Note:Try to implement the same logic using simpler syntax by yourself, rather than relying on Lean4 or Mathlib's built-in special features, to reduce the possibility of syntax errors or compilation errors.

## Errors:
@err_msg_str


## Your response should strictly follow the following template:

```lean4
import Mathlib

-->>declare_enviroment
open Real InnerProductGeometry Matrix Topology Filter ENNReal Polynomial Classical Complex

notation "ℝ^"n => EuclideanSpace ℝ (Fin n)
notation "𝕄[" m "," n "]" => Matrix (Fin m) (Fin n) ℝ
notation "⟪" x ", " y "⟫" => @inner ℝ _ _ x y

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
/-
The foundational environment has been established, and you can not modify it. For the sake of automated control, declaring additional notations or opening more namespaces is not allowed.
The purpose of this formalization project is for educational purposes, so we strive to minimize reliance on implementations from the Mathlib library. Apart from `import Mathlib`, no additional imports should be included.
-/

noncomputable section
-->>declare_auxiliary_types
<some auxiliary types>
-->>declare_mathematical_system
structure MySystem where
  <objects>
-->>declare_auxiliary_functions_or_predicates
<some auxiliary definitions, without any parameter be of type MySystem>
-->>declare_constraints
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def <name>_constraint (sys:MySystem) : Prop :=
  <expr_body>
def solution_constraint (sys:MySystem) : Prop :=
  <expr_body>
-->>declare_the_problem_statement
def problem_statement (solution : <type>) : Prop :=
  ∀ sys:MySystem,
    <name>_constraint sys ∧
    <name>_constraint sys ∧
    solution_constraint sys →
    <expression of solution and sol_object>
end
```

"""
    syntax_error_rectification_prompt_str = syntax_error_rectification_prompt_str\
        .replace('@err_msg_str',err_msg_str)
    return syntax_error_rectification_prompt_str

