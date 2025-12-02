# AI Research Assistant: Complete Integration Guide

## Overview

This guide describes how all modules are integrated into a unified AI Research Assistant system that helps researchers identify promising hypotheses, find supporting evidence, plan experiments, generate write-ups, and learn adaptive strategies.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│           AI Research Assistant Pipeline                     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
        ┌───────────────────────────────────┐
        │  1. Bayesian Network (BN)         │
        │     - Score candidate hypotheses   │
        │     - Compute posterior P(Promising│
        │     - Select top hypothesis        │
        └───────────────┬───────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────┐
        │  2. Search-Based Retrieval        │
        │     - BFS (uninformed)            │
        │     - A* (informed: embedding +   │
        │       venue + recency)            │
        │     - Find pro/con evidence        │
        └───────────────┬───────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────┐
        │  3. Experiment Planning           │
        │     - GraphPlan (concrete plan)   │
        │     - POP (conditional branches)  │
        │     - Mutexes, causal links       │
        └───────────────┬───────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────┐
        │  4. LLM Write-up Generator        │
        │     - Hypothesis statement        │
        │     - Measurable predictions      │
        │     - Experimental checklist       │
        │     - Reviewer questions          │
        └───────────────┬───────────────────┘
                        │
                        ▼
        ┌───────────────────────────────────┐
        │  5. Reinforcement Learning (RL)   │
        │     - Q-Learning MDP              │
        │     - Adaptive experiment strategy│
        │     - Compare to baseline         │
        └───────────────────────────────────┘
```

## Module Integration Details

### 1. Bayesian Network → Retrieval

**Integration Point**: Top hypothesis description becomes the search query

```python
# BN selects top hypothesis
top_hypothesis = bn_results[0]  # e.g., "Increasing attention heads improves reasoning"

# Retrieval uses hypothesis description as query
retrieval_results = retrieve_pro_con(
    hypothesis_desc=top_hypothesis['desc'],
    start_id="P1",
    top_k=3
)
```

**Data Flow**:
- BN outputs: `{id, desc, posterior, signals}`
- Retrieval input: `hypothesis_desc` (from BN)
- Retrieval outputs: Supporting/contradicting papers with paper IDs

### 2. Retrieval → LLM Write-up

**Integration Point**: Retrieved evidence included in LLM prompt with citation placeholders

```python
# Retrieval provides evidence
retrieval = {
    "bfs": {"pro": [...], "con": [...]},
    "astar": {"pro": [...], "con": [...]}
}

# LLM prompt conditions on evidence
prompt = generate_prompt(
    bn_top=top_hypothesis,
    retrieval=retrieval,  # Evidence with paper IDs
    plan_summary=plan_summary
)
```

**Data Flow**:
- Retrieval outputs: Papers with IDs (e.g., `[CITATION: P1]`)
- LLM input: Evidence included in prompt
- LLM output: Write-up with citation placeholders

### 3. Planning → LLM Write-up

**Integration Point**: Planned action sequence aligns experimental checklist

```python
# Planning generates action sequence
graphplan_plan = ["DefineVariables", "ChooseDatasets", "RunPilot", ...]

# LLM uses plan to structure checklist
plan_summary = " → ".join(graphplan_plan)
writeup = deterministic_writeup(
    bn_top=top_hypothesis,
    retrieval=retrieval,
    plan_summary=plan_summary  # Aligns checklist with planned actions
)
```

**Data Flow**:
- Planning outputs: Action sequence from GraphPlan
- LLM input: `plan_summary` used to structure checklist items
- LLM output: Checklist items reference planned actions

### 4. BN → Planning

**Integration Point**: Hypothesis signals inform action preconditions and goals

```python
# BN provides signals
signals = top_hypothesis['signals']  # {novelty, evidence_support, ...}

# Planning uses signals to set goals
goals = {"ResultsAnalyzed", "RiskChecked"}  # Based on hypothesis requirements
plan = graphplan(actions, init, goals)
```

**Data Flow**:
- BN outputs: Hypothesis signals (novelty, feasibility, impact, etc.)
- Planning input: Signals inform which goals are important
- Planning output: Action sequence achieving those goals

### 5. All Modules → RL

**Integration Point**: RL learns adaptive strategies incorporating insights from all steps

```python
# RL state includes posterior (from BN), uncertainty (from pilots), etc.
state = (
    posterior_belief,      # From BN
    budget_remaining,
    time_remaining,
    num_pilots,            # From experiment execution
    uncertainty,           # From pilot outcomes
    avg_pilot_outcome
)

# RL learns policy
agent, returns = train_qlearner(episodes=300)
```

**Data Flow**:
- BN: Provides initial posterior belief
- Planning: Informs which actions are available
- Retrieval: Provides evidence quality signals (can inform venue quality in heuristic)
- RL: Learns adaptive policy using all this information

## Running the Integrated Pipeline

### Quick Start

Run the complete pipeline:

```powershell
python -m src.ai_project.pipeline
```

This will:
1. Run BN analysis → Select top hypothesis
2. Run retrieval → Find supporting/contradicting evidence
3. Run planning → Generate GraphPlan and POP plans
4. Run LLM → Generate write-up with all 4 components
5. Run RL → Train Q-learner and compare to baseline
6. Generate comprehensive report → `pipeline_report.md`

### Fast Mode (for quick testing)

```powershell
python -m src.ai_project.pipeline --fast
```

Uses fewer RL training episodes (50 instead of 300) for faster execution.

### Individual Module Execution

You can also run modules individually:

```powershell
# Step 1: BN Analysis
python -m src.ai_project.bn_demo

# Step 2: Retrieval
python -m src.ai_project.retrieval_demo

# Step 3: Planning
python -m src.ai_project.planners_demo

# Step 4: LLM Write-up
python -m src.ai_project.llm_demo

# Step 5: RL Training
python -m src.ai_project.rl_demo
```

## Output Files

The integrated pipeline generates the following files:

### Core Results
1. **`bn_results.json`** - BN posterior scores for all candidate hypotheses
2. **`retrieval_results.json`** - BFS and A* search results with coverage/precision metrics
3. **`planners_results.json`** - GraphPlan plan (with mutexes, causal links) and POP branches
4. **`llm_writeup.md`** - Generated hypothesis write-up with all 4 components
5. **`rl_results.json`** - Q-learner training results and baseline comparison

### Documentation
6. **`llm_prompt.txt`** - Complete LLM prompt with all conditioning
7. **`llm_constraints.md`** - Hallucination constraints and clarity improvements
8. **`pipeline_report.md`** - Comprehensive integration report

### Rationale Files
9. **`bn_rationale.md`** - BN selection rationale
10. **`retrieval_rationale.md`** - Retrieval comparison and evidence justification
11. **`planners_rationale.md`** - Planning results and POP flexibility explanation
12. **`rl_rationale.md`** - RL policy interpretation

## Data Flow Example

Here's a concrete example of how data flows through the pipeline:

### Input: Research Context
```
Hypothesis candidates:
- H1: "Increasing attention heads improves reasoning"
- H2: "Sparsifying attention improves robustness"
- H3: "Language-specific fine-tuning always better"
```

### Step 1: BN Analysis
```json
{
  "id": "H1",
  "desc": "Increasing attention heads improves reasoning",
  "posterior": 0.889,
  "signals": {
    "novelty": true,
    "evidence_support": false,
    "theory_support": true,
    "feasibility": true,
    "impact": true
  }
}
```

### Step 2: Retrieval
```json
{
  "bfs": {
    "pro": [{"id": "P1", "title": "...", "venue": "ACL", "year": 2023}],
    "con": [{"id": "P2", "title": "...", "venue": "EMNLP", "year": 2022}]
  },
  "astar": {
    "pro": [{"id": "P1", ...}],
    "con": [{"id": "P2", ...}]
  },
  "metrics_pro": {"coverage": 1.0, "precision": 0.5}
}
```

### Step 3: Planning
```json
{
  "graphplan": {
    "plan": ["DefineVariables", "ChooseDatasets", "RunPilot", "AnalyzeResults"],
    "causal_links": [["DefineVariables", "VariablesDefined", "ChooseDatasets"]],
    "mutexes": [],
    "ordering": [["DefineVariables", "ChooseDatasets"]]
  },
  "pop": {
    "base": ["DefineVariables", "ChooseDatasets", "RunPilot", "AnalyzeResults"],
    "branches": {
      "if_pilot_effect_size_lt_tau": {
        "condition": "pilot_effect_size < 0.03",
        "actions": ["ExpandData", "ReRunPilot", "AnalyzeResults"]
      }
    }
  }
}
```

### Step 4: LLM Write-up
```markdown
# (i) Hypothesis Statement
If increasing attention heads in multilingual transformers, then we expect 
measurable improvements in multi-step reasoning. [CITATION: P1]

# (ii) Measurable Predictions
1. Accuracy will increase by at least 3 percentage points. [CITATION: P1]
2. Variance will decrease by at least 10%. [CITATION: P1]
3. Computational cost will increase by no more than 2x. [CITATION: N/A]

# (iii) Experimental Checklist
1. DefineVariables: ... [CITATION: N/A]
2. ChooseDatasets: ... [CITATION: N/A]
...

# (iv) Reviewer Questions
1. Threats to validity: ...
2. Necessary ablations: ...
...
```

### Step 5: RL Training
```json
{
  "q_avg_recent": 0.245,
  "baseline_avg": 0.180,
  "state_features": ["posterior_belief", "budget_remaining", ...],
  "actions": ["run_pilot", "collect_data", ...]
}
```

## Integration Benefits

### 1. End-to-End Workflow
- Single command runs complete research assistant pipeline
- Automatic data flow between modules
- Comprehensive report generated

### 2. Consistent Data Format
- All modules use JSON for structured data
- Paper IDs maintained throughout (for citations)
- Hypothesis IDs tracked across modules

### 3. Modular Design
- Each module can run independently
- Easy to replace or enhance individual components
- Clear interfaces between modules

### 4. Comprehensive Output
- Multiple output formats (JSON, Markdown)
- Both machine-readable and human-readable
- Rationale files explain decisions

## Extending the Integration

### Adding New Modules

To add a new module:

1. Create module file: `src/ai_project/new_module.py`
2. Create demo file: `src/ai_project/new_module_demo.py`
3. Update `pipeline.py` to include new module:
   ```python
   from . import new_module_demo
   # ... in run() function:
   new_module_demo.run()
   ```

### Customizing Data Flow

Modify `pipeline.py` to:
- Change module execution order
- Add custom data transformations
- Include additional output files
- Add validation steps

## Troubleshooting

### Module Dependencies

If a module fails, check:
1. Required input files exist (e.g., `bn_results.json` for retrieval)
2. Dependencies installed (`pip install -r requirements.txt`)
3. File paths are correct (relative to project root)

### Error Handling

The pipeline includes try-except blocks to:
- Continue execution if one module fails
- Report errors in the pipeline report
- Provide verbose error messages

### Performance

For faster execution:
- Use `--fast` flag for RL (fewer episodes)
- Run modules individually (skip completed steps)
- Use smaller datasets (for testing)

## Next Steps

1. **Review Outputs**: Check all generated files
2. **Validate Results**: Verify BN posterior, retrieval evidence, plans
3. **Refine Hypothesis**: Use insights to improve hypothesis statement
4. **Execute Plan**: Follow GraphPlan or POP plan for actual experiments
5. **Iterate**: Run pipeline again with updated hypothesis or evidence

## Summary

The integrated pipeline provides a complete AI Research Assistant that:
- ✅ Scores and selects promising hypotheses (BN)
- ✅ Finds supporting and contradicting evidence (Retrieval)
- ✅ Plans experiments with mutexes and conditional branches (Planning)
- ✅ Generates hypothesis write-ups with citations (LLM)
- ✅ Learns adaptive experiment strategies (RL)

All modules work together seamlessly, with data flowing naturally from one component to the next, creating a powerful tool for research hypothesis generation and validation.

