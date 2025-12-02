"""
Run GraphPlan and POP planners for the top BN hypothesis and save results.
Produces `planners_results.json` and `planners_rationale.md` in the repo root.
"""
import json
from pathlib import Path
from . import bn_demo
from . import planners

OUT_JSON = Path(__file__).parent.parent / "planners_results.json"
OUT_RAT = Path(__file__).parent.parent / "planners_rationale.md"


def run():
    bn_file = Path(__file__).parent.parent / "bn_results.json"
    if not bn_file.exists():
        bn_demo.run()
    top = json.loads(bn_file.read_text())[0]
    
    # Define all required actions for experiment design
    # Each action has preconditions and effects (STRIPS representation)
    A = [
        planners.Action("DefineVariables", 
                       pre=set(), 
                       add={"VariablesDefined"},
                       delete=set()),
        planners.Action("ChooseDatasets", 
                       pre={"VariablesDefined"}, 
                       add={"DatasetsChosen"},
                       delete=set()),
        planners.Action("SelectBaselines", 
                       pre={"DatasetsChosen"}, 
                       add={"BaselinesSelected"},
                       delete=set()),
        planners.Action("DesignAblations", 
                       pre={"BaselinesSelected"}, 
                       add={"AblationsDesigned"},
                       delete=set()),
        planners.Action("RunPilot", 
                       pre={"AblationsDesigned"}, 
                       add={"PilotRun", "PilotDataAvailable"},
                       delete=set()),
        planners.Action("AnalyzeResults", 
                       pre={"PilotRun"}, 
                       add={"ResultsAnalyzed", "EffectSizeComputed"},
                       delete=set()),
        planners.Action("RiskCheck", 
                       pre={"DatasetsChosen"}, 
                       add={"RiskChecked"},
                       delete=set()),
        # Additional actions for POP branches
        planners.Action("ExpandData", 
                       pre={"EffectSizeComputed"}, 
                       add={"DataExpanded"},
                       delete=set()),
        planners.Action("ReRunPilot", 
                       pre={"DataExpanded"}, 
                       add={"PilotRun", "PilotDataAvailable"},
                       delete=set()),
        planners.Action("FullRun", 
                       pre={"ResultsAnalyzed", "RiskChecked"}, 
                       add={"FullExperimentCompleted"},
                       delete=set()),
    ]
    
    init = set()
    goals = {"ResultsAnalyzed", "RiskChecked"}  # Multiple goals
    
    # Run GraphPlan
    graphplan_result = planners.graphplan(A, init, goals)
    
    # Run POP planner with threshold τ = 0.03
    tau = 0.03
    pop = planners.pop_planner(A, condition_threshold=tau)
    
    # Save results
    OUT_JSON.write_text(json.dumps({
        "hypothesis": {"id": top['id'], "desc": top['desc']},
        "graphplan": graphplan_result, 
        "pop": pop
    }, indent=2))

    # Generate comprehensive rationale
    lines = []
    lines.append("# Experiment Design Planning using GraphPlan and POP")
    lines.append("")
    lines.append(f"**Hypothesis**: {top['id']} - {top['desc']}")
    lines.append(f"**BN Posterior**: {top['posterior']:.3f}")
    lines.append("")
    
    lines.append("## Action Definitions")
    lines.append("")
    lines.append("The research plan uses the following actions (STRIPS representation):")
    lines.append("")
    for a in A:
        lines.append(f"- **{a.name}**:")
        lines.append(f"  - Preconditions: {', '.join(sorted(a.pre)) if a.pre else 'None'}")
        lines.append(f"  - Effects: {', '.join(sorted(a.add))}")
        lines.append("")
    
    lines.append("## GraphPlan Results")
    lines.append("")
    lines.append("GraphPlan constructs a leveled planning graph and extracts a concrete action sequence.")
    lines.append("")
    lines.append("### Concrete Action Sequence (Plan):")
    if graphplan_result["plan"]:
        for i, action in enumerate(graphplan_result["plan"], 1):
            lines.append(f"{i}. {action}")
    else:
        lines.append("No plan found (goals may not be achievable)")
    lines.append("")
    
    lines.append("### Mutexes (Mutually Exclusive Actions):")
    if graphplan_result["mutexes"]:
        lines.append("")
        lines.append("Mutexes indicate actions that cannot be executed in parallel due to:")
        lines.append("- One action deleting a precondition of another")
        lines.append("- One action deleting an effect of another (interference)")
        lines.append("")
        for mutex_info in graphplan_result["mutexes"]:
            if mutex_info['mutexes']:
                lines.append(f"**Level {mutex_info['level']}**:")
                for a1, a2 in mutex_info['mutexes']:
                    lines.append(f"  - ({a1}, {a2}) are mutually exclusive")
                lines.append("")
    else:
        lines.append("None detected - all actions in the plan are compatible.")
        lines.append("")
    
    lines.append("### Causal Links:")
    if graphplan_result["causal_links"]:
        lines.append("")
        lines.append("Causal links show which actions provide facts needed by other actions:")
        lines.append("")
        for provider, fact, consumer in graphplan_result["causal_links"]:
            lines.append(f"- **{provider}** → `{fact}` → **{consumer}**")
            lines.append(f"  ({provider} provides the fact '{fact}' that {consumer} requires as a precondition)")
        lines.append("")
    else:
        lines.append("None detected in this plan.")
        lines.append("")
    
    lines.append("### Ordering Constraints:")
    if graphplan_result["ordering"]:
        lines.append("")
        lines.append("Temporal ordering requirements between actions:")
        lines.append("")
        for before, after in graphplan_result["ordering"]:
            lines.append(f"- **{before}** must occur before **{after}**")
        lines.append("")
    else:
        lines.append("None detected (plan may be fully ordered by preconditions).")
        lines.append("")
    
    lines.append("## POP (Partial Order Planning) Results")
    lines.append("")
    lines.append("POP produces a flexible plan with conditional branches that adapt based on experimental outcomes.")
    lines.append("")
    lines.append("### Base Plan (Linear Ordering):")
    if pop["base"]:
        for i, action in enumerate(pop["base"], 1):
            lines.append(f"{i}. {action}")
    lines.append("")
    
    lines.append("### Conditional Branches:")
    lines.append("")
    lines.append(f"The POP plan includes conditional branches based on pilot effect size threshold τ = {tau}:")
    lines.append("")
    for branch_name, branch_info in pop["branches"].items():
        lines.append(f"#### {branch_name.replace('_', ' ').title()}")
        lines.append("")
        lines.append(f"**Condition**: {branch_info['condition']}")
        lines.append("")
        lines.append("**Action Sequence**:")
        for i, action in enumerate(branch_info['actions'], 1):
            lines.append(f"  {i}. {action}")
        lines.append("")
    
    lines.append("### POP Flexibility Rationale:")
    lines.append("")
    lines.append(pop["flexibility_rationale"])
    lines.append("")
    
    lines.append("## Where POP Flexibility is Beneficial")
    lines.append("")
    lines.append("POP flexibility is most beneficial at the **decision point after RunPilot and AnalyzeResults**.")
    lines.append("")
    lines.append("### Key Benefits:")
    lines.append("")
    lines.append("1. **Adaptive Resource Allocation**:")
    lines.append("   - If pilot effect size < τ: System can expand data collection or run additional pilots")
    lines.append("   - If pilot effect size ≥ τ: System proceeds directly to full study")
    lines.append("   - Avoids wasting resources on underpowered experiments")
    lines.append("")
    lines.append("2. **Early Stopping**:")
    lines.append("   - Allows termination if pilot shows no promise")
    lines.append("   - Prevents committing to expensive full experiments prematurely")
    lines.append("")
    lines.append("3. **Iterative Refinement**:")
    lines.append("   - Enables multiple pilot iterations with data expansion")
    lines.append("   - Supports learning from early results to improve experimental design")
    lines.append("")
    lines.append("4. **Risk Mitigation**:")
    lines.append("   - Conditional branches allow addressing issues discovered in pilot")
    lines.append("   - Provides flexibility to adjust methodology based on preliminary findings")
    lines.append("")
    lines.append("### Comparison: GraphPlan vs POP")
    lines.append("")
    lines.append("| Aspect | GraphPlan | POP |")
    lines.append("|--------|-----------|-----|")
    lines.append("| **Plan Type** | Fixed linear sequence | Flexible with conditional branches |")
    lines.append("| **Adaptability** | None (deterministic) | High (responds to outcomes) |")
    lines.append("| **Use Case** | Well-defined, predictable experiments | Experiments with uncertain outcomes |")
    lines.append("| **Resource Efficiency** | Fixed resource allocation | Adaptive resource allocation |")
    lines.append("| **Complexity** | Lower (single plan) | Higher (multiple branches) |")
    lines.append("")
    lines.append("### Example Scenario:")
    lines.append("")
    lines.append("**Scenario**: Pilot experiment shows effect size = 0.02 (below τ = 0.03)")
    lines.append("")
    lines.append("- **GraphPlan**: Would proceed with fixed plan, potentially wasting resources on underpowered experiment")
    lines.append("")
    lines.append("- **POP**: Detects effect size < τ, triggers `if_pilot_effect_size_lt_tau` branch:")
    lines.append("  1. ExpandData: Collect additional training data")
    lines.append("  2. ReRunPilot: Run pilot again with expanded data")
    lines.append("  3. AnalyzeResults: Re-evaluate effect size")
    lines.append("  4. RiskCheck: Verify data quality and ethical concerns")
    lines.append("")
    lines.append("  If effect size improves ≥ τ, then proceed to FullRun. Otherwise, consider stopping or further refinement.")
    lines.append("")
    
    OUT_RAT.write_text("\n".join(lines))
    print("Wrote planners results to", OUT_JSON)
    print("Wrote planners rationale to", OUT_RAT)


if __name__ == "__main__":
    run()
