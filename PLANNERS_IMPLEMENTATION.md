# Experiment Design Planning using GraphPlan and POP

## Overview

This document describes the implementation of experiment design planning that turns a chosen hypothesis into an executable research plan using two planning approaches:

1. **GraphPlan**: Produces a concrete action sequence with mutex detection and ordering constraints
2. **POP (Partial Order Planning)**: Produces flexible plans with conditional branches

## Action Definitions

The research plan uses the following actions (STRIPS representation):

### Core Actions

1. **DefineVariables**
   - Preconditions: None
   - Effects: `VariablesDefined`
   - Description: Define independent and dependent variables for the experiment

2. **ChooseDatasets**
   - Preconditions: `VariablesDefined`
   - Effects: `DatasetsChosen`
   - Description: Select appropriate datasets for evaluation

3. **SelectBaselines**
   - Preconditions: `DatasetsChosen`
   - Effects: `BaselinesSelected`
   - Description: Choose baseline methods for comparison

4. **DesignAblations**
   - Preconditions: `BaselinesSelected`
   - Effects: `AblationsDesigned`
   - Description: Design ablation studies to isolate factors

5. **RunPilot**
   - Preconditions: `AblationsDesigned`
   - Effects: `PilotRun`, `PilotDataAvailable`
   - Description: Execute pilot experiment with limited resources

6. **AnalyzeResults**
   - Preconditions: `PilotRun`
   - Effects: `ResultsAnalyzed`, `EffectSizeComputed`
   - Description: Analyze pilot results and compute effect size

7. **RiskCheck**
   - Preconditions: `DatasetsChosen`
   - Effects: `RiskChecked`
   - Description: Check for ethical concerns, data risks, and artifacts

### Conditional Actions (for POP branches)

8. **ExpandData**
   - Preconditions: `EffectSizeComputed`
   - Effects: `DataExpanded`
   - Description: Collect additional data when pilot effect size is low

9. **ReRunPilot**
   - Preconditions: `DataExpanded`
   - Effects: `PilotRun`, `PilotDataAvailable`
   - Description: Re-run pilot with expanded data

10. **FullRun**
    - Preconditions: `ResultsAnalyzed`, `RiskChecked`
    - Effects: `FullExperimentCompleted`
    - Description: Execute full-scale experiment

## GraphPlan Implementation

### Algorithm

GraphPlan constructs a **leveled planning graph**:

1. **Level 0**: Initial state (facts)
2. **Level 1**: Applicable actions (actions whose preconditions are satisfied)
3. **Level 2**: Facts after applying level 1 actions
4. **Level 3**: Applicable actions at level 2, etc.

The graph expands until:
- All goals are reachable, OR
- No new facts can be added (fixpoint), OR
- Maximum levels exceeded

### Mutex Detection

Two actions are **mutually exclusive (mutex)** if:
- One deletes a precondition of the other, OR
- One deletes an effect of the other (interference)

Mutexes are detected at each level and prevent parallel execution of incompatible actions.

### Plan Extraction

After the graph is constructed:
1. **Backward extraction**: Start from goals, work backward
2. **Greedy selection**: Choose actions that provide needed facts
3. **Linearization**: Order actions based on preconditions and causal links

### Output

GraphPlan returns:
- **plan**: Concrete action sequence (linearized)
- **mutexes**: Mutually exclusive action pairs by level
- **causal_links**: (provider_action, fact, consumer_action) tuples
- **ordering**: (before, after) action pairs showing temporal constraints

### Example GraphPlan Output

```
Plan: DefineVariables → ChooseDatasets → SelectBaselines → DesignAblations → RunPilot → AnalyzeResults

Causal Links:
- DefineVariables provides 'VariablesDefined' needed by ChooseDatasets
- ChooseDatasets provides 'DatasetsChosen' needed by SelectBaselines
- SelectBaselines provides 'BaselinesSelected' needed by DesignAblations
- DesignAblations provides 'AblationsDesigned' needed by RunPilot
- RunPilot provides 'PilotRun' needed by AnalyzeResults

Ordering Constraints:
- DefineVariables must occur before ChooseDatasets
- ChooseDatasets must occur before SelectBaselines
- SelectBaselines must occur before DesignAblations
- DesignAblations must occur before RunPilot
- RunPilot must occur before AnalyzeResults
```

## POP (Partial Order Planning) Implementation

### Algorithm

POP produces a **flexible plan** with conditional branches:

1. **Base Plan**: Linear ordering of core actions
2. **Conditional Branches**: Alternative paths based on outcomes

### Conditional Logic

The POP plan includes branches based on **pilot effect size threshold (τ)**:

#### Branch 1: `if_pilot_effect_size_lt_tau`
- **Condition**: `pilot_effect_size < τ` (default τ = 0.03)
- **Actions**: 
  1. ExpandData
  2. ReRunPilot
  3. AnalyzeResults
  4. RiskCheck
- **Rationale**: If pilot shows insufficient effect, expand data and re-run before committing to full study

#### Branch 2: `else_pilot_effect_size_ge_tau`
- **Condition**: `pilot_effect_size >= τ`
- **Actions**: 
  1. [Base plan actions]
  2. FullRun
- **Rationale**: If pilot shows sufficient effect, proceed directly to full experiment

### Output

POP returns:
- **base**: Base linear plan
- **branches**: Conditional branches with conditions and action sequences
- **condition_threshold**: Value of τ
- **flexibility_rationale**: Explanation of where POP flexibility is beneficial

### Example POP Output

```
Base Plan:
1. DefineVariables
2. ChooseDatasets
3. SelectBaselines
4. DesignAblations
5. RunPilot
6. AnalyzeResults
7. RiskCheck

Conditional Branches:

If pilot_effect_size < 0.03:
  1. [Base plan up to RunPilot]
  2. ExpandData
  3. ReRunPilot
  4. AnalyzeResults
  5. RiskCheck

Else (pilot_effect_size >= 0.03):
  1. [Full base plan]
  2. FullRun
```

## Where POP Flexibility is Beneficial

### 1. Decision Point: After RunPilot and AnalyzeResults

POP flexibility is most beneficial at the decision point after analyzing pilot results. This is where the system must decide:
- Proceed to full experiment?
- Expand data and re-run pilot?
- Stop the experiment?

### 2. Key Benefits

#### Adaptive Resource Allocation
- **Low effect size (< τ)**: Expand data, re-run pilot, avoid wasting resources on underpowered experiment
- **High effect size (≥ τ)**: Proceed directly to full study, maximize efficiency

#### Early Stopping
- Allows termination if pilot shows no promise
- Prevents committing to expensive full experiments prematurely

#### Iterative Refinement
- Enables multiple pilot iterations with data expansion
- Supports learning from early results to improve experimental design

#### Risk Mitigation
- Conditional branches allow addressing issues discovered in pilot
- Provides flexibility to adjust methodology based on preliminary findings

### 3. Comparison: GraphPlan vs POP

| Aspect | GraphPlan | POP |
|--------|-----------|-----|
| **Plan Type** | Fixed linear sequence | Flexible with conditional branches |
| **Adaptability** | None (deterministic) | High (responds to outcomes) |
| **Use Case** | Well-defined, predictable experiments | Experiments with uncertain outcomes |
| **Resource Efficiency** | Fixed resource allocation | Adaptive resource allocation |
| **Complexity** | Lower (single plan) | Higher (multiple branches) |

### 4. Example Scenario

**Scenario**: Pilot experiment shows effect size = 0.02 (below τ = 0.03)

- **GraphPlan**: Would proceed with fixed plan, potentially wasting resources on underpowered experiment

- **POP**: Detects effect size < τ, triggers `if_pilot_effect_size_lt_tau` branch:
  1. ExpandData: Collect additional training data
  2. ReRunPilot: Run pilot again with expanded data
  3. AnalyzeResults: Re-evaluate effect size
  4. RiskCheck: Verify data quality and ethical concerns

  If effect size improves ≥ τ, then proceed to FullRun. Otherwise, consider stopping or further refinement.

## Usage

### Running the Demo

```powershell
python -m src.ai_project.planners_demo
```

This will:
1. Load the top hypothesis from BN results
2. Define all required actions
3. Run GraphPlan to produce concrete action sequence
4. Run POP to produce flexible plan with conditional branches
5. Generate comprehensive rationale
6. Write results to `planners_results.json` and `planners_rationale.md`

### Output Files

**`planners_results.json`**:
- Complete GraphPlan results (plan, mutexes, causal links, ordering)
- Complete POP results (base plan, branches, threshold, rationale)

**`planners_rationale.md`**:
- Action definitions
- GraphPlan plan with mutexes, causal links, ordering
- POP base plan and conditional branches
- Explanation of where POP flexibility is beneficial
- Comparison of GraphPlan vs POP

## Implementation Details

### GraphPlan Algorithm

```python
def graphplan(actions, init, goals, max_levels=10):
    levels_facts = [init]
    levels_actions = []
    levels_mutexes = []
    
    # Expand levels until goals reachable
    for level in range(max_levels):
        available = applicable_actions(levels_facts[-1])
        levels_actions.append(available)
        mutexes = detect_mutexes(available, levels_facts[-1])
        levels_mutexes.append(mutexes)
        new_facts = apply_actions(available, levels_facts[-1])
        
        if new_facts == levels_facts[-1]:  # Fixpoint
            break
        if goals.issubset(new_facts):  # Goals reachable
            break
        levels_facts.append(new_facts)
    
    # Extract plan backward from goals
    plan = extract_plan_backward(levels_actions, levels_facts, goals)
    return plan, mutexes, causal_links, ordering
```

### POP Algorithm

```python
def pop_planner(base_actions, condition_threshold=0.03):
    base_plan = [a.name for a in base_actions]
    
    branches = {
        "if_pilot_effect_size_lt_tau": {
            "condition": f"pilot_effect_size < {condition_threshold}",
            "actions": pre_pilot + ["ExpandData", "ReRunPilot", "AnalyzeResults"]
        },
        "else_pilot_effect_size_ge_tau": {
            "condition": f"pilot_effect_size >= {condition_threshold}",
            "actions": base_plan + ["FullRun"]
        }
    }
    
    return base_plan, branches, rationale
```

## Extensions

Potential improvements:
1. **Multiple thresholds**: Different τ values for different metrics
2. **Nested conditions**: More complex branching logic
3. **Parallel actions**: Allow concurrent execution where no mutexes exist
4. **Resource constraints**: Add budget/time constraints to actions
5. **Uncertainty handling**: Model uncertainty in effect size estimates
6. **Learning**: Update plans based on historical experiment outcomes

