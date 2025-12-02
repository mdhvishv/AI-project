# Reinforcement Learning for Iterative Experiment Strategy

## Overview

This document describes the implementation of a Reinforcement Learning system that models hypothesis testing as a Markov Decision Process (MDP) and learns an adaptive strategy for iterative experiments using Q-Learning.

## MDP Formulation

### State Space

The MDP state is a 6-tuple representing the current experimental situation:

1. **Posterior belief** (continuous [0,1]): Current probability that the hypothesis is promising
   - Initial value: 0.2
   - Updated based on experimental outcomes

2. **Budget remaining** (discrete [0, max_budget]): Available resource budget
   - Initial value: max_budget (default: 5)
   - Decreases with each action based on cost

3. **Time remaining** (discrete [0, max_time]): Available time budget
   - Initial value: max_time (default: 10)
   - Decreases with each action based on time cost

4. **Number of pilots** (discrete): Count of pilot experiments completed
   - Tracks how many pilot runs have been executed
   - Used to compute uncertainty and reproducibility

5. **Uncertainty** (continuous [0,1]): Uncertainty in posterior estimate
   - Computed from variance of pilot outcomes
   - High uncertainty (0.5) initially, decreases with more consistent pilots
   - Formula: `max(0.05, base_uncertainty - uncertainty_reduction)`
   - Base uncertainty depends on variance: `min(0.5, variance * 2)`
   - Reduction: `min(0.3, num_pilots * 0.05)`

6. **Average pilot outcome** (continuous): Mean effect size from pilot experiments
   - Tracks the average effect size observed across all pilots
   - Used to assess overall experimental progress

### Action Space

Seven actions are available:

| ID | Action | Cost | Time | Description |
|----|--------|------|------|-------------|
| 0 | `run_pilot` | 1 | 1 | Run small pilot experiment, updates pilot_outcomes |
| 1 | `collect_data` | 2 | 2 | Collect more data, higher info gain, reduces uncertainty |
| 2 | `tune_hyperparameters` | 1 | 1 | Tune hyperparameters lightly, small info gain |
| 3 | `add_ablation` | 2 | 2 | Add ablation study, moderate info gain |
| 4 | `switch_dataset` | 2 | 1 | Switch dataset, moderate info, may reset progress |
| 5 | `pause_stop` | 0 | 0 | Pause or stop experiment, no cost/info |
| 6 | `escalate_full_study` | 3 | 3 | Escalate to full study, high cost, high info |

### Reward Function

The reward function balances information gain, reproducibility, and efficiency:

```
Reward = uncertainty_reduction + 0.3 * posterior_change + reproducibility_bonus - 0.1 * cost - 0.05 * time_cost
```

**Components:**

1. **Uncertainty reduction** (primary, weight 1.0):
   - Decrease in uncertainty estimate
   - Represents information gain (belief becomes more certain)
   - Formula: `old_uncertainty - new_uncertainty`

2. **Posterior change** (secondary, weight 0.3):
   - Change in posterior belief magnitude
   - Additional signal for information gain
   - Formula: `abs(new_posterior - old_posterior)`

3. **Reproducibility bonus** (+0.2):
   - Awarded when pilot outcomes have low variance (< 0.01)
   - Requires at least 3 pilots
   - Encourages robust, reproducible gains

4. **Resource cost penalty** (-0.1 per unit):
   - Penalizes consumption of budget
   - Encourages efficient resource use

5. **Time cost penalty** (-0.05 per unit):
   - Penalizes consumption of time
   - Encourages timely completion

**Reward Objectives:**
- Maximize information gain (uncertainty reduction)
- Achieve reproducible, robust results
- Minimize resource and time costs

### Transition Dynamics

Each action:
1. Updates posterior belief based on effect size (stochastic)
2. Consumes budget and time according to action costs
3. Updates pilot outcomes (for `run_pilot`)
4. Recomputes uncertainty based on pilot outcome variance
5. Terminates episode if budget/time exhausted or stop/escalate actions taken

## Q-Learning Implementation

### Algorithm

**Q-Learning** is used to learn the optimal policy:

1. **Q-Table**: Stores Q-values for (state, action) pairs
   - States are discretized for tractability
   - 5 bins per state dimension (5^6 = 15,625 possible states)

2. **Update Rule**:
   ```
   Q(s, a) ← Q(s, a) + α * [r + γ * max_a' Q(s', a') - Q(s, a)]
   ```
   - α (learning rate): 0.5
   - γ (discount factor): 0.9
   - ε (exploration): 0.1

3. **Training**:
   - 300 episodes per training run
   - Each episode: reset environment, act until termination
   - ε-greedy exploration: 10% random actions, 90% greedy

4. **State Discretization**:
   - Posterior: 5 bins [0, 0.2, 0.4, 0.6, 0.8, 1.0]
   - Budget: 5 bins (normalized by max_budget)
   - Time: 5 bins (normalized by max_time)
   - Num pilots: 5 bins [0, 1, 2, 3, 4+]
   - Uncertainty: 5 bins [0, 0.2, 0.4, 0.6, 0.8, 1.0]
   - Avg pilot: Not used in discretization (redundant with num_pilots)

## Baseline: Fixed Linear Pipeline

The baseline policy follows a fixed sequence:

1. **If no pilots and resources available**: Run pilot
2. **If pilots exist and resources sufficient**: Collect data
3. **Otherwise**: Pause/stop

This represents a naive, non-adaptive strategy that does not consider:
- Current posterior belief
- Uncertainty level
- Pilot outcome patterns
- Resource efficiency

## Policy Interpretation

### Learned Behavior

The Q-learner learns adaptive strategies:

#### Early Stages (Low Posterior, High Uncertainty, No Pilots)
- **Preferred action**: `run_pilot`
- **Rationale**: Gather initial evidence to reduce uncertainty
- **Strategy**: Build foundation of pilot outcomes

#### Mid Stages (Moderate Posterior, Some Pilots, Moderate Uncertainty)
- **Preferred actions**: `collect_data`, `add_ablation`, `tune_hyperparameters`
- **Rationale**: Balance multiple information-gathering strategies
- **Strategy**: Reduce uncertainty while managing costs
- **May switch datasets** if current approach shows limited promise

#### Late Stages (High Posterior, Low Resources)
- **If confidence high and resources sufficient**: `escalate_full_study`
- **If resources low**: `pause_stop`
- **Rationale**: Adapt to resource constraints while maximizing information gain

#### High Uncertainty Scenarios
- **Preferred actions**: `collect_data`, `run_pilot`
- **Rationale**: Prioritize uncertainty reduction
- **May add ablations** to isolate factors contributing to uncertainty

### Key Learning Insights

1. **Adaptive Resource Allocation**:
   - Policy learns to balance exploration (pilots, ablations) with exploitation (data collection, full study)
   - Adjusts strategy based on current state

2. **Uncertainty-Driven Decisions**:
   - Actions selected to maximize uncertainty reduction (information gain)
   - High uncertainty → prioritize information-gathering actions

3. **Reproducibility Awareness**:
   - Policy learns to sequence pilots to achieve low variance
   - Rewards consistent, robust gains

4. **Early Stopping**:
   - Policy learns to stop when further actions provide diminishing returns
   - Stops when resources exhausted or confidence sufficient

5. **State-Dependent Strategies**:
   - Different action preferences emerge for different state combinations
   - Adapts to posterior, uncertainty, and resource levels

## Comparison: Q-Learner vs Baseline

### Performance Metrics

- **Q-learner average return**: Computed over last 20 episodes
- **Baseline average return**: Computed over 100 episodes

### Expected Outcomes

- **Q-learner typically outperforms baseline** by:
  - Learning to adapt action selection to current state
  - Balancing exploration and exploitation
  - Optimizing resource allocation
  - Prioritizing reproducible results

- **Baseline limitations**:
  - Fixed sequence regardless of state
  - No adaptation to uncertainty or posterior
  - No consideration of pilot outcomes
  - Inefficient resource use

## Usage

### Running the Demo

```powershell
python -m src.ai_project.rl_demo
```

This will:
1. Train Q-learner for 300 episodes
2. Evaluate baseline policy
3. Generate policy interpretation
4. Write results to `rl_results.json` and `rl_rationale.md`

### Output Files

**`rl_results.json`**:
- Q-learner returns (all episodes)
- Average return (recent 20 episodes)
- Baseline average return
- State features and actions

**`rl_rationale.md`**:
- MDP formulation (state, actions, rewards)
- Q-learning results
- Policy interpretation
- Comparison to baseline

## Implementation Details

### Environment Class: `ExperimentEnv`

- **Initialization**: Sets max_budget, max_time, random seed
- **Reset**: Returns to initial state (posterior=0.2, full resources, no pilots)
- **Step**: Executes action, updates state, computes reward, returns (obs, reward, done, info)
- **Uncertainty computation**: Based on variance of pilot outcomes

### Agent Class: `QLearner`

- **Q-table**: Dictionary mapping discretized states to action Q-values
- **State discretization**: Converts continuous state to discrete bins
- **Action selection**: ε-greedy (exploration vs exploitation)
- **Q-update**: Standard Q-learning update rule

### Training Function: `train_qlearner`

- Runs specified number of episodes
- Each episode: reset, act until done, update Q-values
- Returns trained agent and episode returns

### Evaluation Function: `evaluate_policy`

- Evaluates a policy function over multiple episodes
- Returns average return

## Extensions

Potential improvements:
1. **Function approximation**: Replace Q-table with neural network (DQN)
2. **Continuous actions**: Extend to continuous action space (e.g., amount of data to collect)
3. **Multi-objective**: Optimize for multiple objectives (information gain, cost, time)
4. **Hierarchical RL**: Learn sub-policies for different experiment phases
5. **Transfer learning**: Transfer policies across similar hypotheses
6. **Uncertainty estimation**: Better uncertainty quantification (Bayesian methods)
7. **Real-world integration**: Connect to actual experiment execution systems

