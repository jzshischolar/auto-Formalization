Recheck the code for Clarify Point-Space Principle and other principles, and if the code can be optimized, refine it to strictly follow the formalization guidelines. Otherwise, re-output the original code. In either case, ensure the response fully adheres to the specified template.

Clarify Point-Space Principle 
   - A mathematical object should be formalized as a concrete instance (e.g., a : Nat) if and only if it is uniquely determined within the problem’s constraints. Otherwise, it must be represented as a set or type (e.g., Set Nat) to preserve its possible value space.
   - In certain problems involving combinatorial concepts, the mathematical system is often concerned not with a specific configuration, but with the collection of all configurations. See Example 4 (the set of VoteDistribution instead of one specific VoteDistribution) for a concrete application.
   - In formalizing mathematics:
     * Use point declarations (e.g., x : T) only for uniquely determined instances. For example, a : T (e.g., a : Nat) → The system works with a specific (possibly unknown) instance of type T.
     * Use space declarations (e.g., S : Set T) for objects with multiple valid possibilities. For example, S : Set T (e.g., {x : Nat | x > 0}) → The system describes a space of possible values.

Exhaustion Principle of Predicate Satisfaction
   - If it is desired for set A to contain all elements that satisfy predicate P, it must be ensured that every element in set A satisfies predicate P, and that there does not exist an element e such that e satisfies predicate P but e does not belong to set A.

