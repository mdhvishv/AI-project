"""
Demo runner for the prompt generator. Produces `llm_prompt.txt`, `llm_writeup.md`, and `llm_constraints.md` in the repo root.
This is deterministic and does not call an external LLM.
"""
from pathlib import Path
import json
from . import llm_prompt

OUT_PROMPT = Path(__file__).parent.parent / "llm_prompt.txt"
OUT_WRITEUP = Path(__file__).parent.parent / "llm_writeup.md"
OUT_CONSTRAINTS = Path(__file__).parent.parent / "llm_constraints.md"


def run():
    src = Path(__file__).parent.parent / "bn_results.json"
    ret = Path(__file__).parent.parent / "retrieval_results.json"
    planners_file = Path(__file__).parent.parent / "planners_results.json"
    
    if not src.exists() or not ret.exists():
        print("bn_results.json or retrieval_results.json missing; run bn_demo and retrieval_demo first.")
        return
    
    top = json.loads(src.read_text())[0]
    retrieval = json.loads(ret.read_text())
    
    # Try to load planner results for plan summary
    plan_summary = None
    if planners_file.exists():
        try:
            planners_data = json.loads(planners_file.read_text())
            graphplan_plan = planners_data.get("graphplan", {}).get("plan", [])
            if graphplan_plan:
                plan_summary = " -> ".join(graphplan_plan)
        except Exception:
            pass
    
    # Fallback to default if no planner results
    if not plan_summary:
        plan_summary = "DefineVariables -> ChooseDatasets -> SelectBaselines -> DesignAblations -> RunPilot -> AnalyzeResults -> RiskCheck"
    
    # Generate prompt conditioned on BN posterior, retrieved evidence, and planned steps
    prompt = llm_prompt.generate_prompt(top, retrieval, plan_summary=plan_summary)
    OUT_PROMPT.write_text(prompt)
    
    # Generate write-up with all required components
    writeup = llm_prompt.deterministic_writeup(top, retrieval, plan_summary=plan_summary)
    OUT_WRITEUP.write_text(writeup)
    
    # Generate constraints documentation
    constraints_note = generate_constraints_note()
    OUT_CONSTRAINTS.write_text(constraints_note)
    
    print("Wrote prompt to", OUT_PROMPT)
    print("Wrote example write-up to", OUT_WRITEUP)
    print("Wrote constraints note to", OUT_CONSTRAINTS)


def generate_constraints_note() -> str:
    """Generate a note explaining how hallucinations were constrained and clarity improved."""
    lines = []
    lines.append("# LLM-Based Hypothesis Write-up: Hallucination Constraints and Clarity Improvements")
    lines.append("")
    lines.append("## How Hallucinations Were Constrained")
    lines.append("")
    lines.append("### 1. Explicit Citation Requirements")
    lines.append("- **Mandatory citation placeholders**: Every factual assertion MUST include [CITATION: <ID>] or [CITATION: N/A]")
    lines.append("- **Evidence grounding**: Claims can only reference papers from retrieved evidence (BFS/A* search results)")
    lines.append("- **No unsupported claims**: If no evidence exists, must explicitly state 'No supporting evidence found in corpus'")
    lines.append("")
    lines.append("### 2. Anti-Speculation Constraints")
    lines.append("- **No inference**: Do not infer results, methods, or findings not in retrieved evidence")
    lines.append("- **Conditional language**: Use phrases like 'if supported by evidence' or 'based on [CITATION: X]'")
    lines.append("- **Evidence gaps**: Explicitly acknowledge when evidence is missing rather than assuming")
    lines.append("")
    lines.append("### 3. Structured Input Conditioning")
    lines.append("- **BN posterior**: Conditions on Bayesian Network posterior probability (quantitative signal)")
    lines.append("- **Retrieved evidence**: Only uses papers found through BFS and A* search (no external knowledge)")
    lines.append("- **Plan summary**: References planned experimental actions (no ad-hoc method suggestions)")
    lines.append("")
    lines.append("### 4. Output Format Enforcement")
    lines.append("- **Markdown structure**: Clear sections (Hypothesis, Predictions, Checklist, Questions)")
    lines.append("- **Citation placement**: Citations required for every factual statement")
    lines.append("- **Explicit gaps**: Missing evidence clearly marked with [CITATION: N/A]")
    lines.append("")
    lines.append("## How Clarity Was Improved")
    lines.append("")
    lines.append("### 1. Specific Metrics and Thresholds")
    lines.append("- Predictions use specific numbers (e.g., 'increase by at least 3 percentage points')")
    lines.append("- Avoid vague terms like 'improve' or 'better'")
    lines.append("- Include measurement units and comparison baselines")
    lines.append("")
    lines.append("### 2. Structured Predictions")
    lines.append("- Format: 'If [condition], then [outcome] will be [metric] [direction] by [amount]'")
    lines.append("- Each prediction includes measurable criteria")
    lines.append("- Clear pass/fail criteria for experimental checklist items")
    lines.append("")
    lines.append("### 3. Comprehensive Reviewer Questions")
    lines.append("- Covers all required categories: validity threats, ablations, ethics, power, alternatives")
    lines.append("- Each question includes required response format")
    lines.append("- Links questions to specific experimental concerns")
    lines.append("")
    lines.append("### 4. Active Voice and Defined Terms")
    lines.append("- Uses active voice where possible for clarity")
    lines.append("- Defines technical terms on first use")
    lines.append("- Structures content hierarchically with clear headers")
    lines.append("")
    lines.append("## Example of Constraint Adherence")
    lines.append("")
    lines.append("**Before (unconstrained)**: 'Increasing attention heads improves reasoning in multilingual models.'")
    lines.append("")
    lines.append("**After (constrained)**: 'If attention heads are increased from 12 to 24 in a multilingual transformer model, then exact-match accuracy on a multi-step reasoning benchmark (e.g., XWinograd) will increase by at least 3 percentage points when holding training data constant. [CITATION: P1]'")
    lines.append("")
    lines.append("The constrained version:")
    lines.append("- Uses specific metrics (12 to 24, 3 percentage points)")
    lines.append("- Includes a citation placeholder")
    lines.append("- Uses conditional language ('If...then')")
    lines.append("- Specifies the measurement context (XWinograd benchmark)")
    lines.append("- Includes control conditions (holding training data constant)")
    
    return "\n".join(lines)


if __name__ == "__main__":
    run()
