import json
import textwrap
import pandas as pd
from pathlib import Path
import re

def example_generator(stage):
    info_extract_example_1 = """
```json
{
  "stem_info": {
    "stem_info_1": "Mary has $30$ dollars",
    "stem_info_2": "Mary wants to buy one large pizza, one medium pizza, and three drinks",
    "stem_info_3": "Each drink costs $p$ dollars",
    "stem_info_4": "The price of a medium pizza is twice the price of a drink",
    "stem_info_5": "The price of a large pizza is three times the price of a drink",
    "stem_info_6": "How much money will Mary have left after purchasing these items? ",
    "stem_info_7": "Express the answer as an expression in terms of $p$."
  }
}
```
"""
    info_extract_example_2 = """
```json
{
  "stem_info": {
    "stem_info_1": "The function $f(x)$ is a piecewise function",
    "stem_info_2": "If $x > 2$, $f(x) = a x + 3$",
    "stem_info_3": "If $-2 \\leq x \\leq 2$, $f(x) = x - 5$",
    "stem_info_4": "If $x < -2$, $f(x) = 2 x - b$",
    "stem_info_5": "The function $f(x)$ is continuous",
    "stem_info_6": "Need to find the value of $a + b$"
  }
}
```
"""
    info_extract_example_3 = """
```json
{
  "stem_info": {
    "stem_info_1": "The equation is in the form $$(x-2)^{(25-x^2)}=1$$",
    "stem_info_2": "Need to find the number of integer solutions x that satisfy the equation"
  }
}
```
"""

    classification_example_for_1 = """
```json
{
"按考察方向分类":{
"类型":["应用题","方程求解题"],
"额外类型":{
"是否需要引入额外类型":"否",
"如果需要引入额外类型则说明原因":""
}
},
"按涉及到的数学对象分类":{
"所涉及数学对象":["方程"],
"额外数学对象":{
"是否需要引入额外数学对象":"否",
"如果需要引入额外数学对象则说明原因":""
}
}
}
```
"""

    classification_example_for_2 = """
```json
{
"按考察方向分类":{
"类型":["函数题"],
"额外类型":{
"是否需要引入额外类型":"否",
"如果需要引入额外类型则说明原因":""
}
},
"按涉及到的数学对象分类":{
"所涉及数学对象":["函数"],
"额外数学对象":{
"是否需要引入额外数学对象":"否",
"如果需要引入额外数学对象则说明原因":""
}
}
}
```
"""
    classification_example_for_3 = """
```json
{
"按考察方向分类":{
"类型":["方程求解题"],
"额外类型":{
"是否需要引入额外类型":"否",
"如果需要引入额外类型则说明原因":""
}
},
"按涉及到的数学对象分类":{
"所涉及数学对象":["方程"],
"额外数学对象":{
"是否需要引入额外数学对象":"否",
"如果需要引入额外数学对象则说明原因":""
}
}
}
```
"""
    match stage:
        case "info_extract":
            return (info_extract_example_1,
                    info_extract_example_2,
                    info_extract_example_3)
        case "classification":
            return (
                classification_example_for_1,
                classification_example_for_2,
                classification_example_for_3
            )
        case _:
            raise ValueError(f"Invalid stage{stage} provided. Please provide a valid stage.")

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

def classification_prompt(problem_info_str):
    classification_prompt_str = f"""
请你按照如下的分类标准对给出的数学问题进行分类并明确该问题中涉及到的数学对象，以方便后续利用lean4对该问题进行形式化描述。
首先按考察方向分类，预设的分类包括：["算术题","集合题","数论题","复数题","方程求解题","不等式证明题","含参方程讨论题","函数题","分析题","平面直角坐标系题","概率与统计题","组合数学题","数列与级数题","向量题","矩阵题","平面几何题","空间几何对象位置关系题","空间几何体性质运算题","空间坐标系与代数分析题","解析几何题","应用题"]
考察学生运算能力的问题为"算术题"；

考察学生对集合的运算（交、并、差、求势等）与理解的问题为"集合题";

考察学生对整数、有理数性质的理解与应用的问题为"数论题"；

考察学生对复数运算、几何表示的理解与运用的问题为"复数题"；

考察学生对方程求根、方程组解法的问题为"方程求解题"；
考察学生对均值不等式、柯西不等式应用等不等式性质运用的题为"不等式证明题"；
考察学生对含参方程根的分布进行分析讨论的题为"含参方程讨论题"；

考察学生对函数性质的理解与运用、计算或函数图像变化的题为"函数题"；
考察学生对实数极限、积分、导数性质的理解与运用的题为"分析题"；

考察学生对平面直角坐标系中点坐标、直线、线段、简单曲线等坐标对象的理解运算的题目为"平面直角坐标系题"

考察学生对古典概型、条件概率、方差分析、回归直线拟合等概念理解的问题为"概率与统计题"；

考察学生对排列组合的理解、运用、计算的问题为"组合数学题"；

考察学生对数列、级数等对象性质理解与运算（推导通项公式、级数求和）的题为"数列与级数题"；

考察学生对向量概念理解与运用的问题为"向量题"；

考察学生对矩阵基本性质理解与运算的问题为"矩阵题"；

考察学生对平面几何对象的几何性质、相对位置关系、相对形状关系等（如三角形全等、四边形内角和等性质）的理解与运用的问题为"平面几何题"；

考察学生对空间几何对象（点线面）相对位置关系（平行、共线、异面）、度量性质理解与运用，不关心其绝对位置，不在坐标系中描述的问题为"空间几何对象位置关系题"；

考察学生对几何体的相对位置、形状关系、度量性质（体积、表面积、截面面积、距离等）进行定量计算或推理的问题为"空间几何体性质运算题"；

考察学生通过建立坐标系，将几何问题转化为代数运算（向量、方程等）的问题为"空间坐标系与代数分析题"；

考察学生对直线与圆锥曲线（圆、椭圆、抛物线、双曲线）位置关系与解析求解的问题为"解析几何题"；

考察学生将现实生活概念抽象为数学对象的问题为"应用题"；

然后按涉及的数学对象分类，预设的分类包括：["数","复数","方程","函数","平面坐标对象","解析几何对象","平面几何图形","三维基础几何对象","三维复杂几何图形","坐标系立体几何对象","集合","命题","概率统计对象","排列组合对象","数列","向量","矩阵"]
其中：

"数"包括自然数、整数、有理数、无理数、实数；
"方程"包括一元一次方程、一元二次方程、二元方程、不等式方程等；
"函数"包括一次函数、二次函数、多项式函数、反比例函数、分段函数、指数函数、对数函数、三角函数、幂函数等；
"平面坐标对象"包括点坐标、线段端点坐标、射线起点坐标、曲线端点坐标等通过坐标点描述的对象；
"解析几何对象"包括抛物线方程、椭圆方程、双曲线方程等通过坐标系中的解析方程描述的对象；
"平面几何图形"包括三角形、四边形、圆形等研究相对位置形状关系（相似、相切）及性质（面积）为目的的几何对象，不关心其绝对位置，不在坐标系中描述；
"三维基础几何对象"包括三维空间中的点、线、面等以研究其相对位置关系为目的，不关心绝对位置，不在坐标系中描述；
"三维复杂几何图形"包括棱柱、球体、锥体等，以研究其形状性质为目的，不关心其绝对位置，不在坐标系中描述；
"坐标系立体几何对象"包括在三维直角坐标系中描述的棱柱、锥体、球体等；
"集合"包括以各种数学对象为元素的集合，如实数几何、整数集合、其它复杂对象的集合等；
"概率统计对象"包括样本空间、概率函数、随机变量等；
"排列组合对象"包括排列、组合等组合数学对象；
"数列"包括等差数列、等比数列等；
"向量"包括平面向量、三维向量等；
"矩阵"包括各种阶数的矩阵对象；

注意：一个数学问题可能属于多个分类，如一些综合性较强的题目既涉及到平面几何图形又涉及到平面坐标对象。
注意：原则上你只能从给定的预设类型中进行选择，但是如果你认为给定的预设类型不能充分表达当前问题的类型，可以填写\"额外类型\"字段，并给出补充说明。
注意：原则上你只能从给定的预设对象中进行选择，但是如果你认为当前问题涉及到其它数学对象，可以填写\"额外数学对象\"，并给出补充说明。
注意：因为后续会利用lean4对该数学问题进行形式化描述，你必须尽可能全面的提取题目中涉及到的对象，如果存在某些特殊的非标准对象，则必须填写\"额外数学对象\"字段。
注意：如果问题的分类比较模糊，则通过该问题涉及到的数学对象给出分类，如涉及到方程则为"方程求解题"，涉及到集合则为"集合题"，涉及到函数则为"函数题"


待处理的问题：question:{{
{problem_info_str}
}}

第一个参考示例如下：
问题：{example_generator("info_extract")[0]}

你的回答应该是严格的json格式。
{example_generator("classification")[0]}

第二个参考示例如下：
问题：{example_generator("info_extract")[1]}

你的回答应该是严格的json格式。
{example_generator("classification")[1]}

第三个参考示例如下：
问题：{example_generator("info_extract")[2]}

你的回答应该是严格的json格式。
{example_generator("classification")[2]}

"""

    return classification_prompt_str


def NL_2_Lean4_prompt(row,path,lean_path,prompt_path,reduce_or_not = False):
    problem = row["problem"]
    problem_type_list = row['problem_type']
    object_type_list = row['objects_type']

    df_examples = pd.read_json(path.format(file_name = "examples.json"), orient='records', lines=False)

    if reduce_or_not ==False:
        example_combinations = [[4,28,29,30,31]+[0,1,13]+[17], # "概率与统计题"|"组合数学题"|"应用题"
                                [11,12,15,18]+[0,1,13], # "平面直角坐标系题"|"平面几何题"|"解析几何题"
                                [16,22,26,37]+[0,1,13], # "空间几何对象位置关系题"|"空间几何体性质运算题"|"空间坐标系与代数分析题"
                                [21,23,24]+[0,1,2,3,13], # "矩阵题"
                                [7,9,10,35]+[0,1,2,3,13], # "复数题"
                                [4,27]+[0,1,2,3,13,31]+[17], # "集合题"|"数论题"
                                [5,9,14,27]+[0,1,2,3,13], # "方程求解题"|"不等式证明题"|"含参方程讨论题"|"函数题"|"分析题"
                                [6,8,21]+[0,1,2,3,13], # "数列与级数题"
                                [19,20,25]+[0,1,2,3,13], # "向量题"
                                [32,33,34,36]+[0,1,13]] # "算术题"
    else:
        example_combinations = [[30,31], # "概率与统计题"|"组合数学题"|"应用题"
                                [15,18], # "平面直角坐标系题"|"平面几何题"|"解析几何题"
                                [26,37], # "空间几何对象位置关系题"|"空间几何体性质运算题"|"空间坐标系与代数分析题"
                                [23,24], # "矩阵题"
                                [10,35], # "复数题"
                                [4,27], # "集合题"|"数论题"
                                [14,27], # "方程求解题"|"不等式证明题"|"含参方程讨论题"|"函数题"|"分析题"
                                [8,21], # "数列与级数题"
                                [20,25], # "向量题"
                                [32,33,34,36]] # "算术题"
    examples_set = set()

    for problem_type in problem_type_list:
        match problem_type:
            case "概率与统计题"|"组合数学题"|"应用题":
                examples_set = examples_set.union(set(example_combinations[0]))
            case "平面直角坐标系题"|"平面几何题"|"解析几何题":
                examples_set = examples_set.union(set(example_combinations[1]))
            case "空间几何对象位置关系题"|"空间几何体性质运算题"|"空间坐标系与代数分析题":
                examples_set = examples_set.union(set(example_combinations[2]))
            case "矩阵题":
                examples_set = examples_set.union(set(example_combinations[3]))
            case "复数题":
                examples_set = examples_set.union(set(example_combinations[4]))
            case "集合题"|"数论题":
                examples_set = examples_set.union(set(example_combinations[5]))
            case "方程求解题"|"不等式证明题"|"含参方程讨论题"|"函数题"|"分析题":
                examples_set = examples_set.union(set(example_combinations[6]))
            case "数列与级数题":
                examples_set = examples_set.union(set(example_combinations[7]))
            case "向量题":
                examples_set = examples_set.union(set(example_combinations[8]))
            case "算术题":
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

