"""
Simple planners for experiment design.

This module implements:
- A tiny STRIPS-like representation for actions with preconditions and effects.
- A simple GraphPlan-like leveled planner that expands levels until goals are reachable and
  returns a feasible linearization with mutex detection and causal link tracking.
- A POP-style planner that returns a base plan and conditional branches (flexible plan)
  with proper conditional logic based on pilot effect size threshold (τ).

The implementation is intentionally small and deterministic to serve as a prototype.
"""

from typing import List, Dict, Set, Tuple, Optional


class Action:
    def __init__(self, name: str, pre: Set[str], add: Set[str], delete: Set[str] = None):
        self.name = name
        self.pre = set(pre)
        self.add = set(add)
        self.delete = set(delete or set())

    def __repr__(self):
        return f"Action({self.name})"


def _applicable(action: Action, facts: Set[str]) -> bool:
    return action.pre.issubset(facts)


def _detect_mutexes(actions: List[Action], facts: Set[str]) -> Set[Tuple[str, str]]:
    """Detect mutually exclusive actions at a given fact level.
    Two actions are mutex if:
    1. One deletes a precondition of the other, OR
    2. One deletes an effect of the other (interference)
    """
    mutexes = set()
    applicable = [a for a in actions if _applicable(a, facts)]
    for i, a1 in enumerate(applicable):
        for a2 in applicable[i+1:]:
            # Check if a1 deletes a2's precondition or effect
            if (a1.delete & a2.pre) or (a1.delete & a2.add):
                mutexes.add((a1.name, a2.name))
            # Check if a2 deletes a1's precondition or effect
            if (a2.delete & a1.pre) or (a2.delete & a1.add):
                mutexes.add((a1.name, a2.name))
    return mutexes


def graphplan(actions: List[Action], init: Set[str], goals: Set[str], max_levels: int = 10) -> Dict:
    """Construct a leveled planning graph until goals are reachable or max_levels exceeded.

    Returns a dict with:
    - 'plan': linearized action sequence
    - 'mutexes': list of mutex pairs by level
    - 'causal_links': list of (action, fact, action) tuples showing which action provides a fact needed by another
    - 'ordering': list of (before, after) tuples showing ordering constraints
    """
    levels_facts = [set(init)]
    levels_actions: List[Set[Action]] = []
    levels_mutexes: List[Set[Tuple[str, str]]] = []

    for level in range(max_levels):
        available = set(a for a in actions if _applicable(a, levels_facts[-1]))
        levels_actions.append(available)
        mutexes = _detect_mutexes(actions, levels_facts[-1])
        levels_mutexes.append(mutexes)
        new_facts = set(levels_facts[-1])
        for a in available:
            new_facts |= a.add
            new_facts -= a.delete
        if new_facts == levels_facts[-1]:
            # no expansion
            break
        levels_facts.append(new_facts)
        if goals.issubset(new_facts):
            break

    # If goals not satisfied, return empty plan
    if not goals.issubset(levels_facts[-1]):
        return {"plan": [], "mutexes": [], "causal_links": [], "ordering": []}

    # Backward extraction (greedy): choose actions that provide goal facts
    plan: List[str] = []
    needed = set(goals)
    causal_links: List[Tuple[str, str, str]] = []  # (provider_action, fact, consumer_action)
    ordering: List[Tuple[str, str]] = []  # (before, after)
    
    # Track which actions provide which facts
    action_fact_map: Dict[str, Set[str]] = {}
    for a in actions:
        action_fact_map[a.name] = a.add
    
    for lvl in range(len(levels_actions) - 1, -1, -1):
        candidates = [a for a in levels_actions[lvl] if a.add & needed]
        for a in candidates:
            if a.name not in plan:
                plan.append(a.name)
            # Track causal links: a provides facts needed by actions already in plan
            for fact in a.add & needed:
                for prev_action in plan:
                    if prev_action != a.name:
                        # Check if prev_action needs this fact
                        prev_a = next((act for act in actions if act.name == prev_action), None)
                        if prev_a and fact in prev_a.pre:
                            causal_links.append((a.name, fact, prev_action))
                            ordering.append((a.name, prev_action))
            needed -= a.add
            needed |= a.pre
        if not needed:
            break

    plan = list(reversed(plan))
    
    # Extract all mutexes across levels
    all_mutexes = []
    for level, mutex_set in enumerate(levels_mutexes):
        if mutex_set:
            all_mutexes.append({"level": level, "mutexes": list(mutex_set)})
    
    # Ensure ordering is transitive closure (simplified)
    final_ordering = []
    for before, after in ordering:
        if (before, after) not in final_ordering:
            final_ordering.append((before, after))
    
    return {
        "plan": plan,
        "mutexes": all_mutexes,
        "causal_links": causal_links,
        "ordering": final_ordering
    }


def pop_planner(base_actions: List[Action], condition_threshold: float = 0.03) -> Dict:
    """Produce a base linear plan and a POP-style branching plan with conditional logic.

    The base plan is a straightforward ordering. The branches model conditional behavior:
    - if pilot effect size < τ: ExpandData -> ReRunPilot -> AnalyzeResults
    - else (effect size >= τ): proceed to FullRun

    Returns a dict with:
    - 'base': base linear plan
    - 'branches': conditional branches with conditions
    - 'flexibility_rationale': explanation of where POP flexibility is beneficial
    """
    base_order = [a.name for a in base_actions]
    
    # Find where RunPilot and AnalyzeResults are in the base plan
    pilot_idx = next((i for i, name in enumerate(base_order) if name == "RunPilot"), -1)
    analyze_idx = next((i for i, name in enumerate(base_order) if name == "AnalyzeResults"), -1)
    
    # Base plan up to and including RunPilot
    pre_pilot = base_order[:pilot_idx+1] if pilot_idx >= 0 else base_order
    
    # Conditional branches
    branches = {
        "if_pilot_effect_size_lt_tau": {
            "condition": f"pilot_effect_size < {condition_threshold}",
            "actions": pre_pilot + ["ExpandData", "ReRunPilot", "AnalyzeResults", "RiskCheck"]
        },
        "else_pilot_effect_size_ge_tau": {
            "condition": f"pilot_effect_size >= {condition_threshold}",
            "actions": base_order + ["FullRun"]
        }
    }
    
    flexibility_rationale = (
        f"POP flexibility is beneficial at the decision point after RunPilot and AnalyzeResults. "
        f"If the pilot effect size is below threshold τ={condition_threshold}, the system can "
        f"dynamically expand data collection or run additional pilot experiments before committing "
        f"to a full study. This avoids wasting resources on underpowered experiments while allowing "
        f"for adaptive resource allocation based on early results."
    )
    
    return {
        "base": base_order,
        "branches": branches,
        "condition_threshold": condition_threshold,
        "flexibility_rationale": flexibility_rationale
    }


if __name__ == "__main__":
    # Example usage: define simple actions and run planners
    A = [
        Action("DefineVariables", pre=set(), add={"VariablesDefined"}),
        Action("ChooseDatasets", pre={"VariablesDefined"}, add={"DatasetsChosen"}),
        Action("SelectBaselines", pre={"DatasetsChosen"}, add={"BaselinesSelected"}),
        Action("DesignAblations", pre={"BaselinesSelected"}, add={"AblationsDesigned"}),
        Action("RunPilot", pre={"AblationsDesigned"}, add={"PilotRun"}),
        Action("AnalyzeResults", pre={"PilotRun"}, add={"ResultsAnalyzed"}),
        Action("RiskCheck", pre={"DatasetsChosen"}, add={"RiskChecked"}),
    ]
    init = set()
    goals = {"ResultsAnalyzed"}
    result = graphplan(A, init, goals)
    print("GraphPlan result:", result)
    print("\nPOP example:")
    pop_result = pop_planner(A)
    import json
    print(json.dumps(pop_result, indent=2))
