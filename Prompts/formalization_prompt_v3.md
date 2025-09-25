# Please use Lean4 code to convert the textual description of the problem into a formal representation.
## Instruction
The following is a middle school mathematics problem. Please use Lean4 code to convert the textual description of the problem into a formal representation. 

Any mathematical problem can be viewed as the study of the properties of a specific mathematical system. A mathematical system consists of several mathematical objects, along with a set of constraints that limit the properties or relationships of these objects, thereby defining the mathematical system under investigation. The requirement of the mathematical problem is to study a particular property of this mathematical system. Therefore, a mathematical problem can be formally expressed by declaring a mathematical system composed of several mathematical objects and a series of constraints, and for any concrete instance of the system, the conjunction of all these constraints imply a statement about the solution. 

## Attentions
Note: You do not need to solve the problem, your task is solely to translate the problem's description into formal Lean4 code.
Note: For the naming of any symbols, if the stem explicitly provides a name, it should be consistent with the stem; otherwise, provide a reasonable name.
Note: The sole purpose of naming is to improve code readability. Names cannot be relied upon to convey semantic meaning or mathematical structure—all such information must be expressed through the code's logic.
Note: Please pay attention to distinguishing the syntax differences between Lean 3 and Lean 4.

## Problem 
The problem to be processed is as follows:  
{original_problem}

## Response Template
Here, you should formalize the above problem in Lean4, strictly following the provided Lean4 template as shown below.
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
In this context, the following symbols all have special meanings:
-π: ℝ,pi.
-exp: Real.exp (x : ℝ) : ℝ,natural exponential function, similarly 'log' is natural logarithm.
-sin cos tan arcsin arccos arctan: trigonometric and inverse trigonometric functions.
-sqrt: Real.sqrt (x : ℝ) : ℝ,sqrt function.
-norm(‖ ‖) : Norm.norm.{u_8} {E : Type u_8} [self : Norm E] : E → ℝ,norm function, which can be used to calculate the norm of real numbers (absolute value), vector norms, and complex norms, and ‖x‖ = norm x.
-angle: InnerProductGeometry.angle.{u_1} {V : Type u_1} [NormedAddCommGroup V] [InnerProductSpace ℝ V] (x y : V) : ℝ，Vector angle.
-dist: Dist.dist.{u_3} {α : Type u_3} [self : Dist α] : α → α → ℝ,distance between two points.
-det: Matrix.det.{v, u_2} {n : Type u_2} [DecidableEq n] [Fintype n] {R : Type v} [CommRing R] (M : Matrix n n R) : R,matrix determinant.
-𝓝: ?m.32 → Filter ?m.32,neighborhood.
-Tendsto: Filter.Tendsto.{u_1, u_2} {α : Type u_1} {β : Type u_2} (f : α → β) (l₁ : Filter α) (l₂ : Filter β) : Prop,taking the limit.
-ℝ≥0∞: Type,extended non-negative real number set.
-X: Polynomial.X.{u} {R : Type u} [Semiring R] : R[X],variables in polynomials.
-C: Polynomial.C.{u} {R : Type u} [Semiring R] : R →+* R[X],embedding scalars into polynomials as constant terms.
-/


noncomputable section
-->>declare_auxiliary_types
/-
Some mathematical objects have complex types and need to be declared using the `structure` or `inductive` keywords. At this stage, you can declare the types of certain complex mathematical objects for ease of later use.
-/

-->>declare_mathematical_system
/-
In Lean 4, declaring a mathematical system involves defining a structure (must be named as `MySystem` for automatic code check) composed of mathematical objects that may represent either structural spaces (possible value domains) or concrete instances (specific values). The mathematical system consists of several mathematical objects, along with a set of constraints that limit their properties or relationships. Follow the below principles when constructing this system:

1. Complete System Declaration Principle:
   - For readability, the mathematical system structure must contain all objects mentioned or implied in the problem statement, which enables immediate visual mapping between problem text and formal structure, and help the readers to understand.

2. Type Specification Principle:
   - Declare only the types of mathematical objects at this stage.
   - Detailed definitions and property relationships will be established later through constraint predicates.

3. Solution Object Principle:
   - There must exists a special mathematical object that named with the prefix `sol_`,denotes the target property/solution the problem seeks
   - Analyze the problem to determine:
     * What constitutes a valid solution
     * Whether it represents a concrete value or solution space
     * The appropriate type representation (set/type for spaces, direct type for unique solutions)

4. Clarify Point-Space Principle
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if it is uniquely determined within the problem's constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.

5. Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.
-/ 

-->>declare_auxiliary_functions_or_predicates
/-
The definitions, properties, or relationships of declared objects need to be specified later by declaring predicate constraints. However, some predicates may be overly complex, so you can define auxiliary functions or predicates at this stage to simplify the subsequent predicate constraints. Predicates defined here cannot serve as antecedents in problem_statement implications. They require encapsulation as constraint predicates in the next step before usage.

For the purpose of automated control, parameters of type MySystem cannot be used in this step.
-/

-->>declare_constraints
/-
In this step, you need to express the definitions, properties, or relationships of mathematical objects in the system by declaring predicates. The names of these predicates must end with `_constraint` for better readability. 

All constraints from the original problem must be reflected in this step, and all constraint predicates declared here must appear in the problem statement as antecedents in implication expressions. 

While maintaining strict logical rigor, prioritize code readability and semantic clarity by avoiding the conflation of multiple constraints within a single restrictive predicate. For the sake of code readability and semantic clarity, a reasonable amount of code redundancy is acceptable. Avoid sacrificing readability in pursuit of excessive brevity.

Additionally, the constraint describing the property of the `sol_` object should be named `solution_constraint`, which is used to constrain the `sol_` object so that it satisfies the requirements of the original problem and becomes the solution to it.
-/

-->>declare_the_problem_statement
/-
In this step, you need to declare a special predicate called `problem_statement`, which takes the `solution` variable as a free input variable. This predicate applies all constraint predicates to the mathematical system, thereby completing the declarative expression of the original problem. The format of the `problem_statement` predicate is strictly defined: for any mathematical system, the following implication holds, where the antecedent is the logical AND of all constraint predicates, and the consequence is `solution = sol_object`.  

The semantics of `problem_statement` are as follows: the proposition is true if and only if the value of `solution` is the solution to the original problem.
-/

end
```


## Examples

