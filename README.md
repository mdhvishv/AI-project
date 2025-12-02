# AI project

Prototype: an AI Research Assistant that generates testable hypotheses, retrieves supporting and
contradicting evidence, plans experimental validation steps, and simulates iterative
experiment strategies with reinforcement learning.

Repository layout (root)
- `src/ai_project/` — core modules and demos
  - `bn.py`, `bn_demo.py` — Bayesian scoring
  - `retrieval.py`, `retrieval_demo.py` — BFS and A* retrieval
  - `planners.py`, `planners_demo.py` — GraphPlan and POP planners
  - `llm_prompt.py`, `llm_demo.py` — prompt generator and deterministic write-up example
  - `rl.py`, `rl_demo.py` — small experiment MDP and Q-Learning demo
  - `pipeline.py` — end-to-end pipeline runner
- `example_context.json`, `example_papers.json` — small example data
- `tests/` — unit tests for BN, retrieval, planners, RL, and pipeline
- `requirements.txt` — minimal dependencies (numpy, networkx, pytest)

Quickstart (Windows PowerShell)

1) Create and activate a virtual environment, install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2) Run individual demos (recommended order):

```powershell
# Bayesian scoring and candidate hypotheses
python -m src.ai_project.bn_demo

# Retrieval (BFS + A* over small example corpus)
python -m src.ai_project.retrieval_demo

# Planners (GraphPlan + POP)
python -m src.ai_project.planners_demo

# LLM prompt & deterministic write-up (no external LLM calls)
python -m src.ai_project.llm_demo

# RL demo: train Q-learner and compare to baseline (may take a few seconds)
python -m src.ai_project.rl_demo

# Full end-to-end integrated pipeline (recommended):
python -m src.ai_project.pipeline

# Fast mode (fewer RL episodes for quick testing):
python -m src.ai_project.pipeline --fast
```

**Integrated Pipeline Flow:**
1. **BN Analysis** → Selects top hypothesis based on posterior probability
2. **Retrieval** → Finds supporting/contradicting evidence using BFS and A*
3. **Planning** → Generates GraphPlan (concrete plan) and POP (conditional branches)
4. **LLM Write-up** → Generates hypothesis statement, predictions, checklist, reviewer questions
5. **RL Training** → Learns adaptive experiment strategy and compares to baseline

The pipeline automatically passes data between modules:
- BN hypothesis → Retrieval query
- Retrieved evidence → LLM prompt (with citation placeholders)
- Planned actions → LLM checklist alignment
- All insights → RL state representation

Generated artifacts
- `bn_results.json`, `retrieval_results.json`, `planners_results.json`, `llm_writeup.md`, `rl_results.json`, `pipeline_report.md` (created by demo scripts)
- Additional files: `llm_prompt.txt`, `llm_constraints.md`, and rationale files for each module

Testing

Run the full test suite (pytest):

```powershell
python -m pytest -q
```

Design notes and limitations
- The BN is a simple Naive-Bayes style model with hand-specified CPTs (`bn_cpts.json`). It is intended
  as a prototype; replace CPT values with calibrated estimates from meta-analyses or expert elicitation.
- Retrieval uses a tiny toy corpus (`example_papers.json`) and a placeholder keyword-based similarity.
  Replace with real embeddings and an indexed corpus for production.
- Planners implement a small STRIPS-like planner and a POP-style branching example. They are
  intentionally small and deterministic to illustrate structure; a production planner would need
  richer preconditions/effects and robust mutex checking.
- RL is a toy MDP to demonstrate policy learning for experiment strategies. Extend the state
  to include uncertainty estimates, effect-size priors, and per-language statistics for realism.

If you want me to:
- add a CLI entry point (console_scripts) to install and run commands,
- integrate a real embedding model for retrieval (requires installing sentence-transformers),
- or add an optional LLM adapter to call an external model (opt-in; requires API keys),
please tell me which and I will implement it.

Contact / next steps
Run the demos and the pipeline, then tell me which component you'd like to deepen (retrieval
quality, planner expressiveness, RL realism, or LLM integration).
# AI project

Prototype for an AI Research Assistant that generates testable hypotheses and plans validation strategies.

Contents
- `src/ai_project` — core modules (BN, search stubs, planners, RL stub, CLI)
- `example_context.json` — a small example research context used by the CLI
- `tests/` — basic unit tests

Quickstart

1. Create a virtual environment and install requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Run the small CLI example:

```powershell
python -m src.ai_project.cli
```

3. Run tests:

```powershell
python -m pytest -q
```

Notes
- This is a scaffold and minimal prototype. The BN implementation is a Naive-Bayes style BN for quick experimentation. Subsequent steps will expand the BN, search, planners, RL, and LLM components.
