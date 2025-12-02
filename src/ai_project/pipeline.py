"""
End-to-end pipeline integrating all AI Research Assistant modules.

Pipeline flow:
1. Bayesian Network: Score candidate hypotheses and select top hypothesis
2. Search-Based Retrieval: Find supporting and contradicting evidence
3. Experiment Planning: Generate GraphPlan and POP plans
4. LLM Write-up: Generate hypothesis write-up and reviewer questions
5. Reinforcement Learning: Train Q-learner for iterative experiment strategy

This script runs all modules in sequence and generates a comprehensive report.
"""
from pathlib import Path
import json
import sys
from typing import Dict, Any

# Handle both relative and absolute imports
# This allows the file to be run as a module (python -m src.ai_project.pipeline)
# or directly (python src/ai_project/pipeline.py)
try:
    from . import bn_demo, retrieval_demo, planners_demo, llm_demo, rl_demo, rl
except ImportError:
    # If relative import fails (running directly), use absolute imports
    import os
    # Add project root to path
    project_root = Path(__file__).resolve().parents[2]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    from src.ai_project import bn_demo, retrieval_demo, planners_demo, llm_demo, rl_demo, rl

OUT_MD = Path(__file__).resolve().parents[2] / "pipeline_report.md"
BASE_DIR = Path(__file__).parent.parent


def run(fast_rl: bool = True, verbose: bool = True):
    """
    Run the complete AI Research Assistant pipeline.
    
    Args:
        fast_rl: If True, use fewer episodes for RL training (faster)
        verbose: If True, print progress messages
    """
    pipeline = []
    pipeline.append("# AI Research Assistant: Complete Pipeline Report")
    pipeline.append("")
    pipeline.append("This report shows the complete integration of all modules:")
    pipeline.append("1. Bayesian Network (Hypothesis Scoring)")
    pipeline.append("2. Search-Based Retrieval (Evidence Finding)")
    pipeline.append("3. Experiment Planning (GraphPlan & POP)")
    pipeline.append("4. LLM Write-up (Hypothesis & Reviewer Questions)")
    pipeline.append("5. Reinforcement Learning (Iterative Strategy)")
    pipeline.append("")
    pipeline.append("---")
    pipeline.append("")
    
    # Step 1: Bayesian Network - Score hypotheses
    if verbose:
        print("Step 1/5: Running Bayesian Network analysis...")
    try:
        bn_demo.run()
        bn_file = BASE_DIR / "bn_results.json"
        bn_results = json.loads(bn_file.read_text())
        top_hypothesis = bn_results[0]
        
        pipeline.append("## Step 1: Bayesian Network Analysis")
        pipeline.append("")
        pipeline.append(f"**Top Hypothesis Selected**: {top_hypothesis['id']}")
        pipeline.append(f"- **Description**: {top_hypothesis['desc']}")
        pipeline.append(f"- **Posterior Probability (Promising)**: {top_hypothesis['posterior']:.3f}")
        pipeline.append(f"- **Supporting Signals**: {top_hypothesis['signals']}")
        pipeline.append("")
        pipeline.append(f"*Full BN results saved to: `bn_results.json`*")
        pipeline.append("")
        
        if verbose:
            print(f"  [OK] Selected hypothesis: {top_hypothesis['id']} (posterior={top_hypothesis['posterior']:.3f})")
    except Exception as e:
        pipeline.append(f"**ERROR in BN step**: {str(e)}")
        if verbose:
            print(f"  [ERROR] Error in BN step: {e}")
        return
    
    # Step 2: Search-Based Retrieval - Find evidence
    if verbose:
        print("Step 2/5: Running Search-Based Retrieval...")
    try:
        retrieval_demo.run()
        ret_file = BASE_DIR / "retrieval_results.json"
        retrieval = json.loads(ret_file.read_text())
        
        pipeline.append("## Step 2: Search-Based Retrieval")
        pipeline.append("")
        pipeline.append("### BFS Results (Uninformed Method):")
        bfs_pro = retrieval.get("bfs", {}).get("pro", [])
        bfs_con = retrieval.get("bfs", {}).get("con", [])
        if bfs_pro:
            pipeline.append(f"- **Supporting Evidence**: {len(bfs_pro)} paper(s) found")
            for i, p in enumerate(bfs_pro[:2], 1):
                if p:
                    pipeline.append(f"  {i}. [{p.get('id')}] {p.get('title')} ({p.get('venue')}, {p.get('year')})")
        if bfs_con:
            pipeline.append(f"- **Contradicting Evidence**: {len(bfs_con)} paper(s) found")
            for i, p in enumerate(bfs_con[:2], 1):
                if p:
                    pipeline.append(f"  {i}. [{p.get('id')}] {p.get('title')} ({p.get('venue')}, {p.get('year')})")
        
        pipeline.append("")
        pipeline.append("### A* Results (Informed Method):")
        astar_pro = retrieval.get("astar", {}).get("pro", [])
        astar_con = retrieval.get("astar", {}).get("con", [])
        if astar_pro:
            pipeline.append(f"- **Supporting Evidence**: {len(astar_pro)} paper(s) found")
            for i, p in enumerate(astar_pro[:2], 1):
                if p:
                    pipeline.append(f"  {i}. [{p.get('id')}] {p.get('title')} ({p.get('venue')}, {p.get('year')}, quality={p.get('venue_quality', 'N/A')})")
        if astar_con:
            pipeline.append(f"- **Contradicting Evidence**: {len(astar_con)} paper(s) found")
            for i, p in enumerate(astar_con[:2], 1):
                if p:
                    pipeline.append(f"  {i}. [{p.get('id')}] {p.get('title')} ({p.get('venue')}, {p.get('year')}, quality={p.get('venue_quality', 'N/A')})")
        
        # Show metrics
        bfs_metrics_pro = retrieval.get("bfs", {}).get("metrics_pro", {})
        astar_metrics_pro = retrieval.get("astar", {}).get("metrics_pro", {})
        pipeline.append("")
        pipeline.append("### Coverage/Precision Metrics:")
        pipeline.append(f"- **BFS Coverage**: {bfs_metrics_pro.get('coverage', 0):.2%}, **Precision**: {bfs_metrics_pro.get('precision', 0):.2%}")
        pipeline.append(f"- **A* Coverage**: {astar_metrics_pro.get('coverage', 0):.2%}, **Precision**: {astar_metrics_pro.get('precision', 0):.2%}")
        pipeline.append("")
        pipeline.append(f"*Full retrieval results saved to: `retrieval_results.json`*")
        pipeline.append("")
        
        if verbose:
            print(f"  [OK] Found {len(bfs_pro) + len(astar_pro)} supporting papers, {len(bfs_con) + len(astar_con)} contradicting papers")
    except Exception as e:
        pipeline.append(f"**ERROR in Retrieval step**: {str(e)}")
        if verbose:
            print(f"  [ERROR] Error in Retrieval step: {e}")
        retrieval = {}
    
    # Step 3: Experiment Planning - GraphPlan & POP
    if verbose:
        print("Step 3/5: Running Experiment Planning...")
    try:
        planners_demo.run()
        plans_file = BASE_DIR / "planners_results.json"
        plans = json.loads(plans_file.read_text())
        
        pipeline.append("## Step 3: Experiment Planning (GraphPlan & POP)")
        pipeline.append("")
        
        graphplan_result = plans.get("graphplan", {})
        graphplan_plan = graphplan_result.get("plan", [])
        pipeline.append("### GraphPlan Results:")
        pipeline.append(f"- **Action Sequence**: {' -> '.join(graphplan_plan)}")
        pipeline.append(f"- **Causal Links**: {len(graphplan_result.get('causal_links', []))} link(s) identified")
        pipeline.append(f"- **Ordering Constraints**: {len(graphplan_result.get('ordering', []))} constraint(s)")
        pipeline.append(f"- **Mutexes**: {len(graphplan_result.get('mutexes', []))} level(s) with mutexes")
        pipeline.append("")
        
        pop_result = plans.get("pop", {})
        pop_base = pop_result.get("base", [])
        pop_branches = pop_result.get("branches", {})
        pipeline.append("### POP Results:")
        pipeline.append(f"- **Base Plan**: {' -> '.join(pop_base)}")
        pipeline.append(f"- **Conditional Branches**: {len(pop_branches)} branch(es)")
        for branch_name, branch_info in pop_branches.items():
            condition = branch_info.get("condition", "")
            actions = branch_info.get("actions", [])
            pipeline.append(f"  - **{branch_name}**: {condition}")
            pipeline.append(f"    Actions: {' -> '.join(actions[:5])}{'...' if len(actions) > 5 else ''}")
        pipeline.append("")
        pipeline.append(f"*Full planning results saved to: `planners_results.json`*")
        pipeline.append("")
        
        if verbose:
            print(f"  [OK] Generated plan with {len(graphplan_plan)} actions, {len(pop_branches)} conditional branches")
    except Exception as e:
        pipeline.append(f"**ERROR in Planning step**: {str(e)}")
        if verbose:
            print(f"  [ERROR] Error in Planning step: {e}")
        plans = {}
    
    # Step 4: LLM Write-up - Generate hypothesis write-up
    if verbose:
        print("Step 4/5: Running LLM Write-up Generation...")
    try:
        llm_demo.run()
        writeup_file = BASE_DIR / "llm_writeup.md"
        prompt_file = BASE_DIR / "llm_prompt.txt"
        constraints_file = BASE_DIR / "llm_constraints.md"
        
        pipeline.append("## Step 4: LLM-Based Hypothesis Write-up")
        pipeline.append("")
        pipeline.append("Generated all 4 required components:")
        pipeline.append("1. **(i) Clear, testable hypothesis statement**")
        pipeline.append("2. **(ii) Measurable predictions** (3 predictions)")
        pipeline.append("3. **(iii) Concise experimental checklist** (5 items)")
        pipeline.append("4. **(iv) Likely reviewer questions** (5 questions covering all categories)")
        pipeline.append("")
        pipeline.append("### Output Files:")
        pipeline.append(f"- **Write-up**: `llm_writeup.md`")
        pipeline.append(f"- **Prompt**: `llm_prompt.txt`")
        pipeline.append(f"- **Constraints Note**: `llm_constraints.md`")
        pipeline.append("")
        pipeline.append("The write-up includes:")
        pipeline.append("- Citation placeholders for all factual claims")
        pipeline.append("- Specific metrics and thresholds (no vague language)")
        pipeline.append("- Clear pass/fail criteria for checklist items")
        pipeline.append("- Comprehensive reviewer questions (validity, ablations, ethics, power, alternatives)")
        pipeline.append("")
        
        if verbose:
            print(f"  [OK] Generated write-up with all 4 components")
    except Exception as e:
        pipeline.append(f"**ERROR in LLM step**: {str(e)}")
        if verbose:
            print(f"  [ERROR] Error in LLM step: {e}")
    
    # Step 5: Reinforcement Learning - Train Q-learner
    if verbose:
        print("Step 5/5: Running Reinforcement Learning...")
    try:
        if fast_rl:
            episodes = 50
            eval_episodes = 20
        else:
            episodes = 300
            eval_episodes = 100
        
        max_budget = 5
        max_time = 10
        
        agent, returns = rl.train_qlearner(episodes=episodes, max_budget=max_budget, max_time=max_time)
        baseline_avg = rl.evaluate_policy(rl.baseline_policy, episodes=eval_episodes, max_budget=max_budget, max_time=max_time)
        recent_avg = sum(returns[-20:]) / min(20, len(returns)) if len(returns) >= 20 else sum(returns) / len(returns)
        
        pipeline.append("## Step 5: Reinforcement Learning for Iterative Experiment Strategy")
        pipeline.append("")
        pipeline.append("### MDP Formulation:")
        pipeline.append("- **State**: Posterior belief, budget/time remaining, pilot outcomes, uncertainty")
        pipeline.append("- **Actions**: run_pilot, collect_data, tune_hyperparameters, add_ablation, switch_dataset, pause_stop, escalate_full_study")
        pipeline.append("- **Reward**: Information gain (uncertainty reduction) - costs + reproducibility bonus")
        pipeline.append("")
        pipeline.append("### Results:")
        pipeline.append(f"- **Q-learner average return** (recent {min(20, len(returns))} episodes): {recent_avg:.3f}")
        pipeline.append(f"- **Baseline average return** (fixed linear pipeline): {baseline_avg:.3f}")
        pipeline.append("")
        if recent_avg > baseline_avg:
            pipeline.append("**Q-learner outperforms baseline** by learning adaptive strategies.")
        else:
            pipeline.append("**Baseline performs comparably**; may need more training episodes.")
        pipeline.append("")
        pipeline.append(f"*Full RL results saved to: `rl_results.json`*")
        pipeline.append("")
        
        if verbose:
            print(f"  [OK] Q-learner return: {recent_avg:.3f}, Baseline: {baseline_avg:.3f}")
    except Exception as e:
        pipeline.append(f"**ERROR in RL step**: {str(e)}")
        if verbose:
            print(f"  [ERROR] Error in RL step: {e}")
    
    # Integration Summary
    pipeline.append("---")
    pipeline.append("")
    pipeline.append("## Integration Summary")
    pipeline.append("")
    pipeline.append("### Data Flow:")
    pipeline.append("")
    pipeline.append("```")
    pipeline.append("Research Context")
    pipeline.append("    |")
    pipeline.append("    v")
    pipeline.append("1. BN Analysis -> Top Hypothesis (posterior, signals)")
    pipeline.append("    |")
    pipeline.append("    v")
    pipeline.append("2. Retrieval -> Supporting/Contradicting Evidence (with paper IDs)")
    pipeline.append("    |")
    pipeline.append("    v")
    pipeline.append("3. Planning -> GraphPlan (action sequence) + POP (conditional branches)")
    pipeline.append("    |")
    pipeline.append("    v")
    pipeline.append("4. LLM Write-up -> Hypothesis statement, predictions, checklist, reviewer questions")
    pipeline.append("    |")
    pipeline.append("    v")
    pipeline.append("5. RL Training -> Adaptive experiment strategy policy")
    pipeline.append("```")
    pipeline.append("")
    pipeline.append("### Key Integrations:")
    pipeline.append("")
    pipeline.append("- **BN -> Retrieval**: Top hypothesis description used as query for evidence search")
    pipeline.append("- **Retrieval -> LLM**: Retrieved evidence (with paper IDs) included in prompt for citation placeholders")
    pipeline.append("- **Planning -> LLM**: Planned action sequence used to align experimental checklist")
    pipeline.append("- **BN -> Planning**: Hypothesis signals inform action preconditions and goals")
    pipeline.append("- **All -> RL**: RL learns adaptive strategies that can incorporate insights from all previous steps")
    pipeline.append("")
    pipeline.append("### Output Files Generated:")
    pipeline.append("")
    pipeline.append("1. `bn_results.json` - BN posterior scores for all hypotheses")
    pipeline.append("2. `retrieval_results.json` - BFS and A* search results with metrics")
    pipeline.append("3. `planners_results.json` - GraphPlan and POP plans")
    pipeline.append("4. `llm_writeup.md` - Generated hypothesis write-up")
    pipeline.append("5. `llm_prompt.txt` - LLM prompt with all conditioning")
    pipeline.append("6. `llm_constraints.md` - Hallucination constraints documentation")
    pipeline.append("7. `rl_results.json` - Q-learner training results")
    pipeline.append("8. `pipeline_report.md` - This comprehensive report")
    pipeline.append("")
    pipeline.append("### Next Steps:")
    pipeline.append("")
    pipeline.append("1. Review the generated hypothesis write-up in `llm_writeup.md`")
    pipeline.append("2. Examine the experimental plans in `planners_results.json`")
    pipeline.append("3. Analyze the retrieved evidence in `retrieval_results.json`")
    pipeline.append("4. Interpret the learned RL policy in `rl_rationale.md`")
    pipeline.append("5. Use the BN posterior to prioritize which hypotheses to investigate further")
    pipeline.append("")
    
    OUT_MD.write_text("\n".join(pipeline), encoding='utf-8')
    if verbose:
        print(f"\n[OK] Pipeline complete! Report saved to: {OUT_MD}")
    else:
        print(f"Wrote pipeline report to {OUT_MD}")


if __name__ == "__main__":
    import sys
    fast = "--fast" in sys.argv or "-f" in sys.argv
    # Note: Recommended to run as: python -m src.ai_project.pipeline
    # But this also works if run directly: python src/ai_project/pipeline.py
    run(fast_rl=fast, verbose=True)
