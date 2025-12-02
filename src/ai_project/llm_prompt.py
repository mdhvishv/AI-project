"""
LLM prompt generator that conditions on BN posterior, retrieval pro/con evidence, and a plan summary.
This module does NOT call any external LLMs. It generates a constrained prompt and a deterministic
example write-up (safe, citation-placeholdered) for demonstration and testing.
"""
from typing import Dict, Any, Tuple
from pathlib import Path


def generate_prompt(bn_top: Dict[str, Any], retrieval: Dict[str, Any], plan_summary: str = None) -> str:
    """Create a prompt string that includes BN posterior, evidence placeholders, and plan summary.
    Enhanced with strict hallucination constraints and clarity requirements.
    
    bn_top: a dict with keys 'id','desc','posterior','signals'
    retrieval: dict with keys 'bfs' and 'astar', each containing 'pro' and 'con' paper dicts (or None)
    Returns the prompt string.
    """
    lines = []
    lines.append("You are an expert research assistant. Generate a concise, testable hypothesis write-up and reviewer questions.")
    lines.append("")
    lines.append("## Context (Machine-Readable Input)")
    lines.append("")
    lines.append("Bayesian Network Analysis:")
    lines.append(f"- Hypothesis ID: {bn_top.get('id')}")
    lines.append(f"- Hypothesis Description: {bn_top.get('desc')}")
    lines.append(f"- Posterior Probability (Promising): {bn_top.get('posterior'):.3f}")
    lines.append(f"- Supporting Signals: {bn_top.get('signals')}")
    lines.append("")
    lines.append("Retrieved Evidence (from literature search):")
    evidence_found = False
    for method in ("bfs", "astar"):
        for kind in ("pro", "con"):
            p = retrieval.get(method, {}).get(kind)
            if p:
                evidence_found = True
                lines.append(f"- {method.upper()} {kind.upper()}: [CITATION: {p.get('id')}] {p.get('title')} ({p.get('venue')}, {p.get('year')})")
            else:
                lines.append(f"- {method.upper()} {kind.upper()}: None found in corpus")
    lines.append("")
    if not evidence_found:
        lines.append("**WARNING**: Limited evidence found in corpus. Be explicit about evidence gaps.")
        lines.append("")
    if plan_summary:
        lines.append("Planned Experimental Actions:")
        lines.append(plan_summary)
        lines.append("")

    lines.append("## Strict Requirements for Write-Up")
    lines.append("")
    lines.append("### Anti-Hallucination Constraints:")
    lines.append("1. **NO UNSUPPORTED CLAIMS**: Every factual assertion MUST have a citation placeholder [CITATION: <ID>] or explicitly state 'no supporting evidence in corpus'.")
    lines.append("2. **NO SPECULATION**: Do not make claims about results, methods, or findings that are not directly supported by the retrieved evidence or BN analysis.")
    lines.append("3. **CITATION ENFORCEMENT**: If you reference a specific finding, method, or dataset, you MUST include [CITATION: <ID>] where <ID> matches a paper ID from the retrieved evidence, or use [CITATION: N/A] if no evidence exists.")
    lines.append("4. **EVIDENCE GAPS**: When evidence is missing, explicitly state 'No supporting evidence found in corpus' rather than inferring or assuming.")
    lines.append("5. **CONDITIONAL LANGUAGE**: Use phrases like 'if supported by evidence', 'based on retrieved papers', or 'according to [CITATION: X]' to ground claims.")
    lines.append("")
    lines.append("### Content Requirements (Generate All 4 Components):")
    lines.append("")
    lines.append("**Component (i): Clear, Testable Hypothesis Statement**")
    lines.append("- A single, testable hypothesis statement")
    lines.append("- Must be clear, measurable, and directly related to the BN top hypothesis")
    lines.append("- Format: 'If [intervention], then [outcome] will [change] [direction] [magnitude]'")
    lines.append("- Include citation placeholder if supported by evidence")
    lines.append("")
    lines.append("**Component (ii): Measurable Predictions**")
    lines.append("- Exactly 3 measurable predictions")
    lines.append("- Each prediction must include:")
    lines.append("  - Specific metrics (e.g., 'accuracy will increase by X%', 'variance will decrease by Y')")
    lines.append("  - Measurement context (benchmark, dataset, evaluation metric)")
    lines.append("  - Citation placeholder [CITATION: <ID>] or [CITATION: N/A]")
    lines.append("- Format: 'If [condition], then [outcome] will be [metric] [direction] by [amount]'")
    lines.append("")
    lines.append("**Component (iii): Concise Experimental Checklist**")
    lines.append("- Exactly 5 items")
    lines.append("- Each item must have:")
    lines.append("  - Clear pass/fail criteria")
    lines.append("  - Reference to planned actions where applicable")
    lines.append("  - Citation placeholder if referencing prior work")
    lines.append("- Items should align with the planned experimental steps provided")
    lines.append("")
    lines.append("**Component (iv): Likely Reviewer Questions**")
    lines.append("- Exactly 5 questions covering all required categories:")
    lines.append("  1. **Threats to validity** (internal/external validity concerns)")
    lines.append("  2. **Necessary ablations** (what ablations are needed to isolate factors)")
    lines.append("  3. **Ethics and data risks** (ethical concerns, data licensing, bias risks)")
    lines.append("  4. **Reproducibility concerns** (statistical power, confidence intervals, replication)")
    lines.append("  5. **Alternative explanations** (could other factors explain the results?)")
    lines.append("- Each question should include required response format or suggested analysis")
    lines.append("")
    lines.append("### Format Requirements:")
    lines.append("- Use markdown formatting")
    lines.append("- Use [CITATION: <ID>] for every factual claim")
    lines.append("- Use [CITATION: N/A] when no evidence supports a claim")
    lines.append("- Clearly separate sections with headers")
    lines.append("- Be concise but complete")
    lines.append("")
    lines.append("### Clarity Enhancements:")
    lines.append("- Use active voice where possible")
    lines.append("- Define technical terms on first use")
    lines.append("- Use specific metrics and thresholds (avoid vague terms like 'improve' or 'better')")
    lines.append("- Structure predictions as: 'If [condition], then [outcome] will be [metric] [direction] by [amount]'")
    lines.append("")
    lines.append("Produce the write-up now, following all constraints above.")
    return "\n".join(lines)


def deterministic_writeup(bn_top: Dict[str, Any], retrieval: Dict[str, Any], plan_summary: str = None) -> str:
    """Return a deterministic example write-up (markdown string) that follows the enhanced prompt requirements.
    Uses citation placeholders for any factual statement drawn from retrieval.
    Demonstrates strict adherence to hallucination constraints.
    """
    # Pick a pro and a con if present
    pro = retrieval.get("astar", {}).get("pro") or retrieval.get("bfs", {}).get("pro")
    con = retrieval.get("astar", {}).get("con") or retrieval.get("bfs", {}).get("con")

    lines = []
    lines.append("# LLM-Generated Hypothesis Write-up")
    lines.append("")
    lines.append(f"**Generated for**: {bn_top.get('id')} - {bn_top.get('desc')}")
    lines.append(f"**BN Posterior Probability**: {bn_top.get('posterior'):.3f}")
    lines.append("")
    
    lines.append("## (i) Clear, Testable Hypothesis Statement")
    lines.append("")
    # Generate hypothesis statement based on BN description
    hypothesis_desc = bn_top.get('desc', '')
    if pro:
        lines.append(f"If {hypothesis_desc.lower()}, then we expect to observe measurable improvements in multi-step reasoning performance across multilingual settings. [CITATION: {pro.get('id')}]")
    else:
        lines.append(f"If {hypothesis_desc.lower()}, then we expect to observe measurable improvements in multi-step reasoning performance across multilingual settings. [CITATION: N/A]")
    lines.append("")
    lines.append("**Evidence Summary**:")
    if pro:
        lines.append(f"- Supporting: [CITATION: {pro.get('id')}] {pro.get('title')} ({pro.get('venue')}, {pro.get('year')})")
    else:
        lines.append("- Supporting: No direct supporting evidence found in the local corpus.")
    if con:
        lines.append(f"- Contradicting: [CITATION: {con.get('id')}] {con.get('title')} ({con.get('venue')}, {con.get('year')})")
    else:
        lines.append("- Contradicting: No clear contradicting evidence found in the local corpus.")
    lines.append("")
    
    lines.append("## (ii) Measurable Predictions")
    lines.append("")
    lines.append("Each prediction includes specific metrics and citation placeholders:")
    lines.append("")
    lines.append("1. **Prediction 1**: If attention heads are increased from 12 to 24 in a multilingual transformer model, then exact-match accuracy on a multi-step reasoning benchmark (e.g., XWinograd) will increase by at least 3 percentage points when holding training data constant. [CITATION: {}]".format(pro.get('id') if pro else "N/A"))
    lines.append("")
    lines.append("2. **Prediction 2**: The standard deviation of performance scores across languages will decrease by at least 10% (relative to baseline) after increasing attention heads. [CITATION: {}]".format(pro.get('id') if pro else "N/A"))
    lines.append("")
    lines.append("3. **Prediction 3**: Computational cost measured in FLOPs will increase proportionally with the number of attention heads; wall-clock training time per epoch will increase by no more than 2x. [CITATION: N/A]")
    lines.append("")
    lines.append("## (iii) Concise Experimental Checklist")
    lines.append("")
    lines.append("Each item has clear pass/fail criteria and references planned actions:")
    lines.append("")
    
    # Reference planned steps if available
    if plan_summary:
        planned_actions = [a.strip() for a in plan_summary.split("->")]
    else:
        planned_actions = ["DefineVariables", "ChooseDatasets", "SelectBaselines", "RunPilot", "AnalyzeResults"]
    
    checklist_items = [
        {
            "action": "DefineVariables" if "DefineVariables" in planned_actions else "Define Variables",
            "desc": "Model architecture (mBERT/XLM-R), attention heads (12 vs 24), datasets (XWinograd, MultiNLI-mt)",
            "pass": "All variables defined with specific values",
            "fail": "Any variable undefined or ambiguous"
        },
        {
            "action": "ChooseDatasets" if "ChooseDatasets" in planned_actions else "Choose Datasets",
            "desc": "Select multilingual datasets with language-balanced evaluation splits",
            "pass": "At least 5 languages represented with balanced train/dev/test splits",
            "fail": "Language imbalance > 20% or missing splits"
        },
        {
            "action": "SelectBaselines" if "SelectBaselines" in planned_actions else "Select Baselines",
            "desc": "Standard 12-head multilingual model and language-specific fine-tuning baseline",
            "pass": "Both baselines implemented and evaluated",
            "fail": "Missing baseline or incomplete evaluation"
        },
        {
            "action": "RunPilot" if "RunPilot" in planned_actions else "Run Pilot",
            "desc": "Execute pilot with 3 random seeds, measure mean and standard deviation of accuracy",
            "pass": "Effect size >= 0.03 (tau) with p < 0.05",
            "fail": "Effect size < 0.03 or p >= 0.05 (requires data expansion or additional seeds)"
        },
        {
            "action": "RiskCheck" if "RiskCheck" in planned_actions else "Risk Check",
            "desc": "Verify dataset artifacts and ethical concerns (data licensing, language coverage, potential biases)",
            "pass": "All risks documented and mitigation strategies defined",
            "fail": "Unaddressed risks or missing documentation"
        }
    ]
    
    for i, item in enumerate(checklist_items, 1):
        lines.append(f"{i}. **{item['action']}**: {item['desc']}")
        lines.append(f"   - **Pass**: {item['pass']}")
        lines.append(f"   - **Fail**: {item['fail']}")
        lines.append(f"   - [CITATION: N/A]")
        lines.append("")
    
    lines.append("## (iv) Likely Reviewer Questions")
    lines.append("")
    reviewer_questions = [
        {
            "category": "Threats to Validity",
            "question": "Could the observed gains be due to increased parameter count rather than attention heads specifically?",
            "response": "**Suggested Ablation**: Match total parameter count via width/hidden size while keeping attention heads constant. [Ablation request]"
        },
        {
            "category": "Necessary Ablations",
            "question": "What ablations are needed to isolate the effect of attention heads from other architectural factors?",
            "response": "**Required**: Ablation studies matching (1) parameter count, (2) model width, (3) training data size, and (4) computational budget. [Ablation request]"
        },
        {
            "category": "Ethics and Data Risks",
            "question": "Are there any adverse effects on low-resource languages or underrepresented language groups?",
            "response": "**Required**: Report fairness metrics (e.g., performance gap between high-resource and low-resource languages) and per-language failure mode analysis. [Ethics/Data risks]"
        },
        {
            "category": "Reproducibility Concerns",
            "question": "Is the pilot study sufficiently powered to detect the expected effect size?",
            "response": "**Required**: Report power analysis (target power >= 0.8) and 95% confidence intervals for all metrics. Include effect size estimates and sample size justification."
        },
        {
            "category": "Alternative Explanations",
            "question": "Could pretraining differences, tokenizer variations, or data distribution shifts explain the observed differences?",
            "response": "**Required**: Compare tokenization statistics, control for pretraining data overlap, and report distribution shift metrics. Include analysis of potential confounders."
        }
    ]
    
    for i, q in enumerate(reviewer_questions, 1):
        lines.append(f"{i}. **{q['category']}**: {q['question']}")
        lines.append(f"   {q['response']}")
        lines.append("")
    lines.append("## Constraint Adherence Notes")
    lines.append("")
    lines.append("- All factual claims include citation placeholders [CITATION: <ID>] or [CITATION: N/A]")
    lines.append("- No unsupported claims: evidence gaps are explicitly stated")
    lines.append("- Predictions use specific metrics and thresholds (avoid vague language)")
    lines.append("- Experimental checklist includes clear pass/fail criteria")
    lines.append("- Reviewer questions cover all required categories (validity, ablations, ethics, power, alternatives)")
    lines.append("")
    if plan_summary:
        lines.append("## Plan Summary")
        lines.append("")
        lines.append(plan_summary)
    return "\n".join(lines)


if __name__ == "__main__":
    # quick smoke demo (requires bn_results.json and retrieval_results.json in src/)
    src = Path(__file__).parent.parent / "bn_results.json"
    ret = Path(__file__).parent.parent / "retrieval_results.json"
    if src.exists() and ret.exists():
        import json
        top = json.loads(src.read_text())[0]
        retrieval = json.loads(ret.read_text())
        prompt = generate_prompt(top, retrieval)
        print(prompt)
        print('\n---\nExample write-up:\n')
        print(deterministic_writeup(top, retrieval))
    else:
        print("bn_results.json or retrieval_results.json not found in src/")
