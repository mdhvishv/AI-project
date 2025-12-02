# AI Research Assistant: Enhancement Summary

This document summarizes the enhancements made to meet the comprehensive requirements for the AI Research Assistant project.

## 1. Experiment Design Planning (GraphPlan and POP)

### GraphPlan Enhancements
- **Mutex Detection**: Added `_detect_mutexes()` function that identifies mutually exclusive actions based on:
  - One action deleting another's precondition
  - One action deleting another's effect (interference)
- **Causal Links**: Tracks which actions provide facts needed by other actions
- **Ordering Constraints**: Captures temporal ordering requirements between actions
- **Structured Output**: Returns a dictionary with:
  - `plan`: Linearized action sequence
  - `mutexes`: Mutex pairs by level
  - `causal_links`: (provider_action, fact, consumer_action) tuples
  - `ordering`: (before, after) action pairs

### POP Enhancements
- **Conditional Branches**: Implements flexible branching based on pilot effect size threshold (τ)
  - `if_pilot_effect_size_lt_tau`: Expands data, reruns pilot, analyzes results
  - `else_pilot_effect_size_ge_tau`: Proceeds to full study
- **Flexibility Rationale**: Explains where and why POP flexibility is beneficial
- **Structured Output**: Returns branches with explicit conditions and action sequences

### Updated `planners_demo.py`
- Displays mutexes by level
- Shows causal links between actions
- Explains ordering constraints
- Documents POP flexibility benefits

## 2. Reinforcement Learning for Iterative Experiment Strategy

### Enhanced State Representation
The MDP state now includes:
- **Posterior belief**: Current probability that hypothesis is promising [0,1]
- **Budget remaining**: Resource budget available [0, max_budget]
- **Time remaining**: Time budget available [0, max_time]
- **Pilot outcomes**: History of pilot experiment effect sizes
- **Uncertainty**: Uncertainty in posterior estimate (based on variance of outcomes)
- **Average pilot outcome**: Mean effect size from pilot experiments

### Expanded Action Space
- `run_pilot`: Low cost, moderate info, updates pilot_outcomes
- `collect_data`: Higher cost, higher info, reduces uncertainty
- `tune_hyperparameters`: Low cost, small info
- `add_ablation`: Moderate cost, moderate info
- `switch_dataset`: Moderate cost, moderate info
- `pause_stop`: No cost, no info
- `escalate_full_study`: High cost, high info

### Enhanced Reward Function
```
Reward = information_gain + 0.5 * uncertainty_reduction + reproducibility_bonus - 0.1 * cost - 0.05 * time_cost
```
- Information gain: Change in posterior belief
- Uncertainty reduction: Decrease in uncertainty estimate
- Reproducibility bonus: Reward for low variance in pilot outcomes (robust gains)
- Cost penalties: Resource and time costs

### Policy Interpretation
- `interpret_policy()` function analyzes learned Q-values for key states
- Shows preferred actions in different scenarios (initial, mid-experiment, high-confidence)
- Provides insights into policy behavior

### Updated `rl_demo.py`
- Includes policy interpretation
- Documents state representation and reward function
- Compares Q-learner to fixed linear pipeline baseline
- Explains how the policy adapts based on state features

## 3. LLM-Based Hypothesis Write-up & Reviewer Question Generator

### Enhanced Prompt with Hallucination Constraints
- **Explicit Citation Requirements**: Every factual assertion MUST include [CITATION: <ID>] or [CITATION: N/A]
- **Anti-Speculation Constraints**: No inference of results not in retrieved evidence
- **Evidence Grounding**: Claims can only reference papers from retrieved evidence
- **Structured Input Conditioning**: Conditions on BN posterior, retrieved evidence, and plan summary
- **Output Format Enforcement**: Clear markdown structure with mandatory citations

### Clarity Improvements
- **Specific Metrics**: Predictions use specific numbers (e.g., "increase by at least 3 percentage points")
- **Structured Predictions**: Format: "If [condition], then [outcome] will be [metric] [direction] by [amount]"
- **Clear Pass/Fail Criteria**: Experimental checklist items have explicit success/failure conditions
- **Comprehensive Reviewer Questions**: Covers validity threats, ablations, ethics, power, alternatives
- **Active Voice**: Uses active voice where possible for clarity

### Updated `llm_demo.py`
- Generates `llm_constraints.md` documenting:
  - How hallucinations were constrained
  - How clarity was improved
  - Examples of constraint adherence

### Enhanced `deterministic_writeup()`
- Includes constraint adherence notes
- Uses specific metrics and thresholds
- Explicitly marks evidence gaps
- Structures content with clear headers and sections

## Files Modified

1. `src/ai_project/planners.py` - Enhanced GraphPlan and POP implementations
2. `src/ai_project/planners_demo.py` - Updated to show mutexes, causal links, POP flexibility
3. `src/ai_project/rl.py` - Enhanced state representation, actions, and reward function
4. `src/ai_project/rl_demo.py` - Added policy interpretation and comprehensive documentation
5. `src/ai_project/llm_prompt.py` - Enhanced prompt with hallucination constraints and clarity improvements
6. `src/ai_project/llm_demo.py` - Added constraints documentation generation

## Testing

All modules maintain backward compatibility where possible. The enhanced components can be tested by running:

```powershell
python -m src.ai_project.planners_demo
python -m src.ai_project.rl_demo
python -m src.ai_project.llm_demo
```

## Next Steps

The system now fully implements:
- ✅ GraphPlan with mutexes, ordering, and causal links
- ✅ POP with conditional branches based on pilot effect size
- ✅ Enhanced RL state representation with posterior, budget, time, pilot outcomes, uncertainty
- ✅ LLM prompt with strict hallucination constraints and clarity improvements

All components are ready for integration and testing.

