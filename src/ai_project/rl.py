"""
RL module: implement a small MDP for iterative experiment strategy and a Q-learning agent.

Enhanced State representation:
- posterior_belief: continuous [0,1] (current posterior probability)
- budget_remaining: discrete 0..max_budget (resource budget)
- time_remaining: discrete 0..max_time (time budget)
- pilot_outcomes: list of pilot results (effect sizes)
- uncertainty: float [0,1] (uncertainty in posterior estimate, based on variance of outcomes)

Actions:
- 0: run_pilot (low cost, moderate info, updates pilot_outcomes)
- 1: collect_data (higher cost, higher info, reduces uncertainty)
- 2: tune_hyperparameters (low cost, small info)
- 3: add_ablation (moderate cost, moderate info)
- 4: switch_dataset (moderate cost, moderate info)
- 5: pause_stop (no cost, no info)
- 6: escalate_full_study (high cost, high info)

Reward: information gain (belief reduction in uncertainty) - cost_penalty - time_penalty
Bonus for reproducible, robust gains (low variance in outcomes).

This is a deterministic small simulator to compare learned Q-learning policy vs a fixed baseline.
"""

from typing import Tuple, Dict, List, Optional
import random
import math
import numpy as np


ACTION_RUN_PILOT = 0
ACTION_COLLECT_DATA = 1
ACTION_TUNE = 2
ACTION_ADD_ABLATION = 3
ACTION_SWITCH_DATASET = 4
ACTION_PAUSE_STOP = 5
ACTION_ESCALATE_FULL = 6
ACTION_NAMES = {
    0: "run_pilot", 
    1: "collect_data", 
    2: "tune_hyperparameters", 
    3: "add_ablation",
    4: "switch_dataset",
    5: "pause_stop",
    6: "escalate_full_study"
}
NUM_ACTIONS = 7


class ExperimentEnv:
    def __init__(self, max_budget: int = 5, max_time: int = 10, seed: int = 0):
        self.max_budget = max_budget
        self.max_time = max_time
        self.seed = seed
        random.seed(seed)
        np.random.seed(seed)

    def reset(self) -> Tuple:
        self.posterior_belief = 0.2
        self.budget_remaining = self.max_budget
        self.time_remaining = self.max_time
        self.pilot_outcomes: List[float] = []
        self.uncertainty = 0.5  # High initial uncertainty
        return self._obs()

    def _obs(self) -> Tuple:
        # Return full state: (posterior_belief, budget_remaining, time_remaining, 
        #                     num_pilots, uncertainty, avg_pilot_outcome)
        avg_pilot = np.mean(self.pilot_outcomes) if self.pilot_outcomes else 0.0
        return (
            self.posterior_belief,
            self.budget_remaining,
            self.time_remaining,
            len(self.pilot_outcomes),
            self.uncertainty,
            avg_pilot
        )

    def _compute_uncertainty(self) -> float:
        """Compute uncertainty based on variance of pilot outcomes and number of observations."""
        if len(self.pilot_outcomes) < 2:
            return 0.5  # High uncertainty with few observations
        variance = np.var(self.pilot_outcomes)
        # Uncertainty decreases with more observations and lower variance
        base_uncertainty = min(0.5, variance * 2)
        uncertainty_reduction = min(0.3, len(self.pilot_outcomes) * 0.05)
        return max(0.05, base_uncertainty - uncertainty_reduction)

    def step(self, action: int) -> Tuple[Tuple, float, bool, Dict]:
        # returns (obs, reward, done, info)
        old_posterior = self.posterior_belief
        old_uncertainty = self.uncertainty
        
        if action == ACTION_RUN_PILOT:
            # Pilot run: moderate info gain, updates pilot_outcomes
            effect_size = random.uniform(0.0, 0.3)
            self.pilot_outcomes.append(effect_size)
            delta = effect_size * 0.5  # Posterior update based on effect
            cost = 1
            time_cost = 1
        elif action == ACTION_COLLECT_DATA:
            # Collect more data: higher info, reduces uncertainty
            delta = random.uniform(0.05, 0.25)
            cost = 2
            time_cost = 2
        elif action == ACTION_TUNE:
            # Tune hyperparameters: small info, low cost
            delta = random.uniform(-0.05, 0.15)
            cost = 1
            time_cost = 1
        elif action == ACTION_ADD_ABLATION:
            # Add ablation study: moderate info
            delta = random.uniform(0.0, 0.2)
            cost = 2
            time_cost = 2
        elif action == ACTION_SWITCH_DATASET:
            # Switch dataset: moderate info, resets some progress
            delta = random.uniform(-0.1, 0.15)
            cost = 2
            time_cost = 1
        elif action == ACTION_ESCALATE_FULL:
            # Escalate to full study: high cost, high info
            delta = random.uniform(0.1, 0.4)
            cost = 3
            time_cost = 3
        else:  # pause_stop
            delta = 0.0
            cost = 0
            time_cost = 0

        # Update state
        self.posterior_belief = min(0.999, max(0.001, self.posterior_belief + delta))
        self.budget_remaining = max(0, self.budget_remaining - cost)
        self.time_remaining = max(0, self.time_remaining - time_cost)
        self.uncertainty = self._compute_uncertainty()
        
        # Compute reward: information gain (belief reduction/uncertainty reduction) - costs
        # Information gain: reduction in uncertainty (belief becomes more certain)
        uncertainty_reduction = old_uncertainty - self.uncertainty
        # Also track posterior change as additional information signal
        posterior_change = abs(self.posterior_belief - old_posterior)
        
        # Bonus for reproducible, robust gains (low variance in pilot outcomes)
        reproducibility_bonus = 0.0
        if len(self.pilot_outcomes) >= 3:
            variance = np.var(self.pilot_outcomes)
            if variance < 0.01:  # Low variance = reproducible/robust
                reproducibility_bonus = 0.2
        
        # Reward formula: information gain (uncertainty reduction) - resource cost - time cost + reproducibility bonus
        # Information gain is the primary component (uncertainty reduction)
        reward = uncertainty_reduction + 0.3 * posterior_change + reproducibility_bonus - 0.1 * cost - 0.05 * time_cost
        
        done = (self.budget_remaining <= 0 or 
                self.time_remaining <= 0 or 
                action == ACTION_PAUSE_STOP or
                action == ACTION_ESCALATE_FULL)
        
        info = {
            "posterior": self.posterior_belief,
            "uncertainty": self.uncertainty,
            "pilot_outcomes": self.pilot_outcomes.copy(),
            "posterior_change": posterior_change,
            "uncertainty_reduction": uncertainty_reduction,
            "reproducibility_bonus": reproducibility_bonus
        }
        
        return (self._obs(), reward, done, info)


class QLearner:
    def __init__(self, alpha: float = 0.5, gamma: float = 0.9, epsilon: float = 0.1):
        # State is discretized: (posterior_bin, budget_bin, time_bin, num_pilots_bin, uncertainty_bin)
        self.Q: Dict[Tuple, List[float]] = {}
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon

    def _discretize_state(self, state: Tuple) -> Tuple:
        """Discretize continuous state for Q-table lookup."""
        posterior, budget, time, num_pilots, uncertainty, avg_pilot = state
        posterior_bin = min(4, int(posterior * 5))
        budget_bin = min(4, int(budget / max(1, self._max_budget) * 5)) if hasattr(self, '_max_budget') else min(4, int(budget))
        time_bin = min(4, int(time / max(1, self._max_time) * 5)) if hasattr(self, '_max_time') else min(4, int(time))
        num_pilots_bin = min(4, num_pilots)
        uncertainty_bin = min(4, int(uncertainty * 5))
        return (posterior_bin, budget_bin, time_bin, num_pilots_bin, uncertainty_bin)

    def _get_Q(self, state: Tuple) -> List[float]:
        disc_state = self._discretize_state(state)
        if disc_state not in self.Q:
            self.Q[disc_state] = [0.0 for _ in range(NUM_ACTIONS)]
        return self.Q[disc_state]

    def act(self, state: Tuple, greedy: bool = False) -> int:
        q = self._get_Q(state)
        if not greedy and random.random() < self.epsilon:
            return random.randrange(NUM_ACTIONS)
        return int(max(range(NUM_ACTIONS), key=lambda a: q[a]))

    def update(self, state: Tuple, action: int, reward: float, next_state: Tuple, done: bool):
        q = self._get_Q(state)
        q_next = self._get_Q(next_state)
        target = reward if done else reward + self.gamma * max(q_next)
        q[action] += self.alpha * (target - q[action])
    
    def set_env_params(self, max_budget: int, max_time: int):
        """Store environment parameters for state discretization."""
        self._max_budget = max_budget
        self._max_time = max_time


def train_qlearner(episodes: int = 200, max_budget: int = 5, max_time: int = 10) -> Tuple[QLearner, List[float]]:
    env = ExperimentEnv(max_budget=max_budget, max_time=max_time)
    agent = QLearner()
    agent.set_env_params(max_budget, max_time)
    returns = []
    for ep in range(episodes):
        obs = env.reset()
        state = obs
        total = 0.0
        for t in range(100):
            action = agent.act(state)
            (next_obs, reward, done, info) = env.step(action)
            next_state = next_obs
            agent.update(state, action, reward, next_state, done)
            state = next_state
            total += reward
            if done:
                break
        returns.append(total)
    return agent, returns


def baseline_policy(state: Tuple) -> int:
    """Fixed linear pipeline baseline: run pilot, then collect data, then stop."""
    posterior, budget, time, num_pilots, uncertainty, avg_pilot = state
    if num_pilots == 0 and budget >= 1 and time >= 1:
        return ACTION_RUN_PILOT
    elif num_pilots > 0 and budget >= 2 and time >= 2:
        return ACTION_COLLECT_DATA
    else:
        return ACTION_PAUSE_STOP


def evaluate_policy(policy_func, episodes: int = 50, max_budget: int = 5, max_time: int = 10) -> float:
    env = ExperimentEnv(max_budget=max_budget, max_time=max_time)
    total_returns = 0.0
    for _ in range(episodes):
        obs = env.reset()
        state = obs
        total = 0.0
        for _ in range(100):
            action = policy_func(state)
            (next_obs, reward, done, info) = env.step(action)
            state = next_obs
            total += reward
            if done:
                break
        total_returns += total
    return total_returns / episodes


if __name__ == "__main__":
    print("Training Q-learner...")
    agent, returns = train_qlearner(episodes=200, max_budget=5, max_time=10)
    print("Average return (last 10 episodes):", sum(returns[-10:]) / 10)
    print("Baseline evaluation:", evaluate_policy(baseline_policy, max_budget=5, max_time=10))
