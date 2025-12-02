"""
Run retrieval for the top BN hypothesis and save pro/con outputs for BFS and A*.

Produces:
 - retrieval_results.json
 - retrieval_rationale.md

Usage:
    python -m src.ai_project.retrieval_demo
"""
import json
from pathlib import Path
from . import bn_demo
from . import retrieval

OUT_JSON = Path(__file__).parent.parent / "retrieval_results.json"
OUT_RAT = Path(__file__).parent.parent / "retrieval_rationale.md"


def format_paper(p: dict) -> str:
    """Format a paper for display."""
    if not p:
        return "None"
    return f"[{p.get('id')}] {p.get('title')} ({p.get('venue')}, {p.get('year')}, quality={p.get('venue_quality', 'N/A')})"


def justify_final_evidence_set(out: dict) -> str:
    """Generate justification for the final evidence set selection."""
    lines = []
    lines.append("## Final Evidence Set Justification")
    lines.append("")
    
    bfs_pro = out["bfs"]["pro"]
    bfs_con = out["bfs"]["con"]
    astar_pro = out["astar"]["pro"]
    astar_con = out["astar"]["con"]
    
    # Compare metrics
    bfs_pro_metrics = out["bfs"]["metrics_pro"]
    astar_pro_metrics = out["astar"]["metrics_pro"]
    bfs_con_metrics = out["bfs"]["metrics_con"]
    astar_con_metrics = out["astar"]["metrics_con"]
    
    lines.append("### Selection Criteria:")
    lines.append("1. **Relevance**: Papers must directly address the hypothesis")
    lines.append("2. **Quality**: Prefer papers from high-quality venues")
    lines.append("3. **Recency**: Prefer recent papers (within 3-5 years)")
    lines.append("4. **Coverage**: Ensure both supporting and contradicting evidence")
    lines.append("5. **Precision**: Minimize false positives (irrelevant papers)")
    lines.append("")
    
    lines.append("### Method Comparison:")
    lines.append("")
    lines.append("**BFS (Uninformed Method)**:")
    lines.append(f"- Supporting evidence coverage: {bfs_pro_metrics['coverage']:.2%}")
    lines.append(f"- Supporting evidence precision: {bfs_pro_metrics['precision']:.2%}")
    lines.append(f"- Contradicting evidence coverage: {bfs_con_metrics['coverage']:.2%}")
    lines.append(f"- Contradicting evidence precision: {bfs_con_metrics['precision']:.2%}")
    lines.append("- **Strengths**: Explores citation graph systematically, good coverage")
    lines.append("- **Weaknesses**: May visit many irrelevant papers, no quality/recency bias")
    lines.append("")
    
    lines.append("**A* (Informed Method)**:")
    lines.append(f"- Supporting evidence coverage: {astar_pro_metrics['coverage']:.2%}")
    lines.append(f"- Supporting evidence precision: {astar_pro_metrics['precision']:.2%}")
    lines.append(f"- Contradicting evidence coverage: {astar_con_metrics['coverage']:.2%}")
    lines.append(f"- Contradicting evidence precision: {astar_con_metrics['precision']:.2%}")
    lines.append("- **Strengths**: Prioritizes high-quality, recent, semantically relevant papers")
    lines.append("- **Weaknesses**: May miss papers with low heuristic scores but high relevance")
    lines.append("")
    
    lines.append("### Final Evidence Set Selection:")
    lines.append("")
    
    # Select best papers from each method
    final_pro = []
    final_con = []
    
    # For supporting evidence: prefer A* if it has better precision, otherwise combine
    if astar_pro_metrics['precision'] > bfs_pro_metrics['precision']:
        final_pro = astar_pro[:2] if len(astar_pro) >= 2 else astar_pro
        lines.append("**Supporting Evidence**: Selected from A* results (higher precision)")
    else:
        final_pro = bfs_pro[:2] if len(bfs_pro) >= 2 else bfs_pro
        lines.append("**Supporting Evidence**: Selected from BFS results (better coverage)")
    
    # For contradicting evidence: prefer A* for quality
    if astar_con_metrics['precision'] > bfs_con_metrics['precision']:
        final_con = astar_con[:2] if len(astar_con) >= 2 else astar_con
        lines.append("**Contradicting Evidence**: Selected from A* results (higher precision)")
    else:
        final_con = bfs_con[:2] if len(bfs_con) >= 2 else bfs_con
        lines.append("**Contradicting Evidence**: Selected from BFS results (better coverage)")
    
    lines.append("")
    lines.append("### Selected Supporting Evidence:")
    for i, p in enumerate(final_pro, 1):
        lines.append(f"{i}. {format_paper(p)}")
        if p:
            lines.append(f"   Abstract: {p.get('abstract', 'N/A')[:100]}...")
    
    lines.append("")
    lines.append("### Selected Contradicting Evidence:")
    for i, p in enumerate(final_con, 1):
        lines.append(f"{i}. {format_paper(p)}")
        if p:
            lines.append(f"   Abstract: {p.get('abstract', 'N/A')[:100]}...")
    
    lines.append("")
    lines.append("### Rationale for Final Selection:")
    lines.append("")
    if astar_pro_metrics['precision'] > bfs_pro_metrics['precision']:
        lines.append("- **Supporting evidence from A***: A* achieved higher precision by prioritizing")
        lines.append("  semantically similar papers from high-quality venues. This ensures the evidence")
        lines.append("  is both relevant and credible.")
    else:
        lines.append("- **Supporting evidence from BFS**: BFS provided better coverage, finding more")
        lines.append("  relevant papers through systematic exploration of the citation graph.")
    
    if astar_con_metrics['precision'] > bfs_con_metrics['precision']:
        lines.append("- **Contradicting evidence from A***: A*'s heuristic successfully identified")
        lines.append("  high-quality papers that present mixed or negative results, filtering out")
        lines.append("  low-quality or irrelevant contradicting evidence.")
    else:
        lines.append("- **Contradicting evidence from BFS**: BFS found contradicting evidence through")
        lines.append("  broader exploration, ensuring comprehensive coverage of negative results.")
    
    lines.append("")
    lines.append("The final evidence set balances **coverage** (ensuring all relevant evidence is")
    lines.append("considered) with **precision** (ensuring high-quality, relevant papers) to provide")
    lines.append("a comprehensive yet focused view of the literature supporting and contradicting")
    lines.append("the hypothesis.")
    
    return "\n".join(lines)


def run():
    # ensure BN results exist
    bn_file = Path(__file__).parent.parent / "bn_results.json"
    if not bn_file.exists():
        print("bn_results.json not found; running BN demo to create it...")
        bn_demo.run()
    results = json.loads(bn_file.read_text())
    top = results[0]
    desc = top["desc"]
    print(f"Top BN hypothesis: {top['id']} (posterior={top['posterior']:.3f})")
    
    # run retrieval with top_k=3
    out = retrieval.retrieve_pro_con(desc, start_id="P1", top_k=3)
    OUT_JSON.write_text(json.dumps(out, indent=2, default=str))
    print("Wrote retrieval results to", OUT_JSON)

    # produce comprehensive rationale
    lines = []
    lines.append("# Search-Based Retrieval of Supporting & Contradicting Evidence")
    lines.append("")
    lines.append(f"**Hypothesis**: {top['id']}: {desc}")
    lines.append(f"**BN Posterior**: {top['posterior']:.3f}")
    lines.append("")
    
    lines.append("## Literature Graph Model")
    lines.append("")
    lines.append("The literature is modeled as a graph where:")
    lines.append("- **Nodes**: Papers/concepts")
    lines.append("- **Edges**:")
    lines.append("  1. **Citation edges**: Explicit citations between papers")
    lines.append("  2. **Semantic edges**: Papers with embedding similarity > 0.6")
    lines.append("")
    
    lines.append("## Search Methods")
    lines.append("")
    lines.append("### 1. BFS (Uninformed Method)")
    lines.append("")
    lines.append("Breadth-first search over the citation/semantic graph.")
    lines.append("- **Strategy**: Explore all neighbors at current depth before moving to next level")
    lines.append("- **Advantage**: Systematic exploration ensures good coverage")
    lines.append("- **Disadvantage**: No prioritization of high-quality or relevant papers")
    lines.append("")
    lines.append("**Supporting Evidence Found**:")
    for i, p in enumerate(out["bfs"]["pro"], 1):
        lines.append(f"{i}. {format_paper(p)}")
    lines.append("")
    lines.append("**Contradicting Evidence Found**:")
    for i, p in enumerate(out["bfs"]["con"], 1):
        lines.append(f"{i}. {format_paper(p)}")
    lines.append("")
    lines.append("**BFS Statistics (Supporting)**:")
    lines.append(f"- Nodes visited: {out['bfs']['stats_pro']['nodes_visited']}")
    lines.append(f"- Paths found: {out['bfs']['stats_pro']['paths_found']}")
    lines.append(f"- Steps: {out['bfs']['stats_pro']['steps']}")
    lines.append("")
    
    lines.append("### 2. A* (Informed Method)")
    lines.append("")
    lines.append("A* search with heuristic combining:")
    lines.append("- **Embedding similarity** (weight 0.5): Semantic link strength to query")
    lines.append("- **Venue quality** (weight 0.3): Publication venue quality score")
    lines.append("- **Recency** (weight 0.2): Publication year (more recent = better)")
    lines.append("")
    lines.append("**Supporting Evidence Found**:")
    for i, p in enumerate(out["astar"]["pro"], 1):
        lines.append(f"{i}. {format_paper(p)}")
    lines.append("")
    lines.append("**Contradicting Evidence Found**:")
    for i, p in enumerate(out["astar"]["con"], 1):
        lines.append(f"{i}. {format_paper(p)}")
    lines.append("")
    lines.append("**A* Statistics (Supporting)**:")
    lines.append(f"- Nodes visited: {out['astar']['stats_pro']['nodes_visited']}")
    lines.append(f"- Paths found: {out['astar']['stats_pro']['paths_found']}")
    lines.append(f"- Steps: {out['astar']['stats_pro']['steps']}")
    lines.append("")
    
    lines.append("## Coverage and Precision Comparison")
    lines.append("")
    lines.append("### Supporting Evidence Metrics:")
    lines.append("")
    lines.append("**BFS**:")
    lines.append(f"- Coverage: {out['bfs']['metrics_pro']['coverage']:.2%} "
                f"({out['bfs']['metrics_pro']['relevant_found']}/{out['bfs']['metrics_pro']['total_relevant']} relevant found)")
    lines.append(f"- Precision: {out['bfs']['metrics_pro']['precision']:.2%} "
                f"({out['bfs']['metrics_pro']['relevant_found']}/{out['bfs']['metrics_pro']['total_visited']} visited are relevant)")
    lines.append("")
    lines.append("**A***:")
    lines.append(f"- Coverage: {out['astar']['metrics_pro']['coverage']:.2%} "
                f"({out['astar']['metrics_pro']['relevant_found']}/{out['astar']['metrics_pro']['total_relevant']} relevant found)")
    lines.append(f"- Precision: {out['astar']['metrics_pro']['precision']:.2%} "
                f"({out['astar']['metrics_pro']['relevant_found']}/{out['astar']['metrics_pro']['total_visited']} visited are relevant)")
    lines.append("")
    
    lines.append("### Contradicting Evidence Metrics:")
    lines.append("")
    lines.append("**BFS**:")
    lines.append(f"- Coverage: {out['bfs']['metrics_con']['coverage']:.2%} "
                f"({out['bfs']['metrics_con']['relevant_found']}/{out['bfs']['metrics_con']['total_relevant']} relevant found)")
    lines.append(f"- Precision: {out['bfs']['metrics_con']['precision']:.2%} "
                f"({out['bfs']['metrics_con']['relevant_found']}/{out['bfs']['metrics_con']['total_visited']} visited are relevant)")
    lines.append("")
    lines.append("**A***:")
    lines.append(f"- Coverage: {out['astar']['metrics_con']['coverage']:.2%} "
                f"({out['astar']['metrics_con']['relevant_found']}/{out['astar']['metrics_con']['total_relevant']} relevant found)")
    lines.append(f"- Precision: {out['astar']['metrics_con']['precision']:.2%} "
                f"({out['astar']['metrics_con']['relevant_found']}/{out['astar']['metrics_con']['total_visited']} visited are relevant)")
    lines.append("")
    
    # Add justification
    justification = justify_final_evidence_set(out)
    lines.append(justification)
    
    OUT_RAT.write_text("\n".join(lines))
    print("Wrote retrieval rationale to", OUT_RAT)


if __name__ == "__main__":
    run()
