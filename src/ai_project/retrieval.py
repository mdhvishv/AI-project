"""
Search-Based Retrieval of Supporting & Contradicting Evidence

Models the literature as a graph where:
- Nodes: papers/concepts
- Edges: citations (explicit) and semantic links (embedding similarity)

Implements:
1. BFS (uninformed method): Breadth-first search over citation graph
2. A* (informed method): A* search with heuristic combining:
   - Embedding similarity (semantic link strength)
   - Venue quality
   - Recency

Retrieves top-k pro and con evidence, compares coverage/precision, and justifies final evidence set.
"""
from typing import List, Dict, Callable, Tuple, Optional, Set
import json
from pathlib import Path
import math
import numpy as np
from . import embeddings

PAPERS_PATH = Path(__file__).resolve().parents[2] / "example_papers.json"

def load_papers() -> Dict[str, Dict]:
    """Load papers from JSON file."""
    data = json.loads(PAPERS_PATH.read_text())
    return {p["id"]: p for p in data}


def build_literature_graph(papers: Dict[str, Dict], query: str = None) -> Dict[str, Set[str]]:
    """Build a literature graph with papers as nodes and edges from:
    1. Citations (explicit edges)
    2. Semantic links (embedding similarity above threshold)
    
    Returns adjacency list: {paper_id: {neighbor_ids}}
    """
    graph = {}
    
    # Initialize graph with citation edges
    for pid, paper in papers.items():
        graph[pid] = set(paper.get("citations", []))
    
    # Add semantic links based on embedding similarity
    if query:
        try:
            ids, vecs = _ensure_embeddings_loaded()
            if ids is not None and len(ids) > 0:
                # Compute semantic similarity between all pairs
                semantic_threshold = 0.6  # Threshold for semantic link
                for i, pid1 in enumerate(ids):
                    if pid1 not in graph:
                        graph[pid1] = set()
                    for j, pid2 in enumerate(ids):
                        if i != j and pid2 in papers:
                            sim = embeddings.cosine_sim(vecs[i], vecs[j])
                            if sim >= semantic_threshold:
                                graph[pid1].add(pid2)
        except Exception:
            pass  # Fall back to citation-only graph
    
    return graph

def bfs_papers(start_id: str, goal_test: Callable[[Dict], bool], 
               max_steps: int = 100, top_k: int = 3, 
               graph: Dict[str, Set[str]] = None) -> Tuple[List[str], List[str], Dict]:
    """
    BFS (uninformed method) over citation/semantic graph.
    
    Returns:
    - paths: List of paths to goal papers
    - visited: All visited paper IDs (for coverage)
    - stats: Statistics about the search
    """
    from collections import deque
    papers = load_papers()
    
    if graph is None:
        graph = build_literature_graph(papers)
    
    q = deque([[start_id]])
    visited = set([start_id])
    goal_paths = []
    steps = 0
    
    while q and steps < max_steps and len(goal_paths) < top_k:
        path = q.popleft()
        node = path[-1]
        paper = papers.get(node)
        
        if paper is None:
            steps += 1
            continue
            
        if goal_test(paper):
            goal_paths.append(path)
            if len(goal_paths) >= top_k:
                break
        
        # Explore neighbors from graph (citations + semantic links)
        neighbors = graph.get(node, set())
        for nei in neighbors:
            if nei not in visited and nei in papers:
                visited.add(nei)
                q.append(path + [nei])
        steps += 1
    
    stats = {
        "nodes_visited": len(visited),
        "paths_found": len(goal_paths),
        "steps": steps
    }
    
    return goal_paths, list(visited), stats

def keyword_score(text: str, query: str) -> float:
    # crude keyword overlap
    tset = set(text.lower().split())
    qset = set(query.lower().split())
    if not qset:
        return 0.0
    return len(tset & qset) / len(qset)

def _ensure_embeddings_loaded():
    PAPERS_PATH = Path(__file__).resolve().parents[2] / "example_papers.json"
    try:
        ids, vecs = embeddings.load_embeddings(PAPERS_PATH)
        return ids, vecs
    except Exception:
        return None, None


def top_k_rank(query: str, k: int = 3) -> List[Dict]:
    """Return top-k papers by embedding cosine similarity for the query. Falls back to keyword ranking if embeddings missing."""
    PAPERS_PATH = Path(__file__).resolve().parents[2] / "example_papers.json"
    papers = load_papers()
    ids, vecs = _ensure_embeddings_loaded()
    if ids is None:
        # fallback: keyword overlap on title+abstract
        scores = []
        for pid, p in papers.items():
            sc = keyword_score(p.get("title", "") + " " + p.get("abstract", ""), query)
            scores.append((sc, p))
        scores.sort(key=lambda x: x[0], reverse=True)
        return [p for s, p in scores[:k]]
    # compute query embedding
    try:
        from sentence_transformers import SentenceTransformer
    except Exception:
        return []
    model = SentenceTransformer(embeddings.MODEL_NAME)
    qvec = model.encode([query], convert_to_numpy=True)[0]
    # compute cosine similarities
    sims = [embeddings.cosine_sim(qvec, v) for v in vecs]
    idxs = np.argsort(sims)[::-1][:k]
    results = []
    for i in idxs:
        pid = ids[i]
        results.append(papers.get(pid))
    return results

def heuristic(paper: Dict, query: str, query_vec: np.ndarray = None, 
              paper_vec: np.ndarray = None) -> float:
    """
    A* heuristic combining:
    1. Embedding similarity (semantic link strength) - weight 0.5
    2. Venue quality - weight 0.3
    3. Recency - weight 0.2
    
    Lower heuristic = better candidate (for A* minimization).
    """
    # Compute embedding similarity
    if query_vec is not None and paper_vec is not None:
        sim = embeddings.cosine_sim(query_vec, paper_vec)
    else:
        # Fallback to keyword overlap
        sim = keyword_score(paper.get("abstract", "") + " " + paper.get("title", ""), query)
    
    # Normalize venue quality (0-5 scale -> 0-1)
    venue = paper.get("venue_quality", 3.0)
    venue_norm = venue / 5.0
    
    # Recency: more recent = better (0 for very old, 1 for current)
    current_year = 2025
    year = paper.get("year", current_year)
    recency = max(0, 1 - (current_year - year) * 0.1)  # Decay 0.1 per year
    
    # Combine: lower is better for A*, so invert similarity and venue
    # We want high similarity, high venue, high recency -> low heuristic
    heuristic_score = (1 - sim) * 0.5 + (1 - venue_norm) * 0.3 + (1 - recency) * 0.2
    
    return heuristic_score

def astar_papers(start_id: str, goal_test: Callable[[Dict], bool], query: str,
                 max_steps: int = 100, top_k: int = 3,
                 graph: Dict[str, Set[str]] = None) -> Tuple[List[str], List[str], Dict]:
    """
    A* (informed method) over citation/semantic graph with heuristic combining:
    - Embedding similarity (semantic link strength)
    - Venue quality
    - Recency
    
    Returns:
    - paths: List of paths to goal papers
    - visited: All visited paper IDs (for coverage)
    - stats: Statistics about the search
    """
    import heapq
    papers = load_papers()
    
    if graph is None:
        graph = build_literature_graph(papers, query)
    
    start = papers.get(start_id)
    if start is None:
        return [], [], {"nodes_visited": 0, "paths_found": 0, "steps": 0}
    
    # Pre-compute query embedding for efficiency
    query_vec = None
    try:
        ids, vecs = _ensure_embeddings_loaded()
        if ids is not None:
            try:
                from sentence_transformers import SentenceTransformer
                model = SentenceTransformer(embeddings.MODEL_NAME)
                query_vec = model.encode([query], convert_to_numpy=True)[0]
            except Exception:
                pass
    except Exception:
        pass
    
    # Pre-compute paper embeddings
    paper_vecs = {}
    if query_vec is not None and ids is not None:
        for pid in papers.keys():
            try:
                idx = list(ids).index(pid)
                paper_vecs[pid] = vecs[idx]
            except ValueError:
                pass
    
    frontier = [(heuristic(start, query, query_vec, paper_vecs.get(start_id)), 0, [start_id])]
    visited = set()
    goal_paths = []
    steps = 0
    
    while frontier and steps < max_steps and len(goal_paths) < top_k:
        _, g_cost, path = heapq.heappop(frontier)
        node = path[-1]
        
        if node in visited:
            continue
            
        visited.add(node)
        paper = papers.get(node)
        
        if paper is None:
            steps += 1
            continue
        
        if goal_test(paper):
            goal_paths.append(path)
            if len(goal_paths) >= top_k:
                break
        
        # Explore neighbors from graph
        neighbors = graph.get(node, set())
        for nei in neighbors:
            if nei in visited or nei not in papers:
                continue
            
            nei_p = papers[nei]
            nei_vec = paper_vecs.get(nei)
            h_cost = heuristic(nei_p, query, query_vec, nei_vec)
            new_g_cost = g_cost + 1  # Step cost = 1
            f_cost = new_g_cost + h_cost
            
            new_path = path + [nei]
            heapq.heappush(frontier, (f_cost, new_g_cost, new_path))
        
        steps += 1
    
    stats = {
        "nodes_visited": len(visited),
        "paths_found": len(goal_paths),
        "steps": steps
    }
    
    return goal_paths, list(visited), stats

def compute_coverage_precision(visited: List[str], goal_paths: List[List[str]], 
                               papers: Dict[str, Dict], goal_test: Callable) -> Dict:
    """
    Compute coverage and precision metrics.
    
    Coverage: fraction of relevant papers found
    Precision: fraction of visited papers that are relevant
    """
    total_papers = len(papers)
    visited_set = set(visited)
    
    # Find all relevant papers in corpus
    all_relevant = [pid for pid, p in papers.items() if goal_test(p)]
    relevant_visited = [pid for pid in visited_set if pid in all_relevant]
    
    coverage = len(relevant_visited) / len(all_relevant) if all_relevant else 0.0
    precision = len(relevant_visited) / len(visited_set) if visited_set else 0.0
    
    return {
        "coverage": coverage,
        "precision": precision,
        "relevant_found": len(relevant_visited),
        "total_relevant": len(all_relevant),
        "total_visited": len(visited_set)
    }


def retrieve_pro_con(hypothesis_desc: str, start_id: str = "P1", top_k: int = 3) -> Dict[str, Dict]:
    """
    Retrieve top-k supporting and contradicting evidence using BFS and A*.
    
    Returns comprehensive results with coverage/precision metrics and justification.
    """
    papers = load_papers()
    graph = build_literature_graph(papers, hypothesis_desc)
    
    # Goal test for supporting evidence
    def supports(p):
        txt = (p.get("title", "") + " " + p.get("abstract", "")).lower()
        keywords = [w.lower() for w in hypothesis_desc.split() if len(w) > 3]
        return any(kw in txt for kw in keywords)
    
    # Goal test for contradicting evidence
    def contradicts(p):
        txt = (p.get("title", "") + " " + p.get("abstract", "")).lower()
        neg_indicators = ["mixed", "no improvement", "variance", "contradict", "fail", "worse"]
        return any(ind in txt for ind in neg_indicators)
    
    # BFS search
    bfs_pro_paths, bfs_pro_visited, bfs_pro_stats = bfs_papers(
        start_id, supports, max_steps=100, top_k=top_k, graph=graph
    )
    bfs_con_paths, bfs_con_visited, bfs_con_stats = bfs_papers(
        start_id, contradicts, max_steps=100, top_k=top_k, graph=graph
    )
    
    # A* search
    astar_pro_paths, astar_pro_visited, astar_pro_stats = astar_papers(
        start_id, supports, hypothesis_desc, max_steps=100, top_k=top_k, graph=graph
    )
    astar_con_paths, astar_con_visited, astar_con_stats = astar_papers(
        start_id, contradicts, hypothesis_desc, max_steps=100, top_k=top_k, graph=graph
    )
    
    # Extract top papers from paths
    def extract_papers(paths):
        papers_list = []
        seen = set()
        for path in paths:
            for pid in reversed(path):  # Start from goal (end of path)
                if pid in papers and pid not in seen:
                    seen.add(pid)
                    papers_list.append(papers[pid])
                    if len(papers_list) >= top_k:
                        break
            if len(papers_list) >= top_k:
                break
        return papers_list[:top_k]
    
    bfs_pro_papers = extract_papers(bfs_pro_paths)
    bfs_con_papers = extract_papers(bfs_con_paths)
    astar_pro_papers = extract_papers(astar_pro_paths)
    astar_con_papers = extract_papers(astar_con_paths)
    
    # Compute metrics
    bfs_pro_metrics = compute_coverage_precision(bfs_pro_visited, bfs_pro_paths, papers, supports)
    bfs_con_metrics = compute_coverage_precision(bfs_con_visited, bfs_con_paths, papers, contradicts)
    astar_pro_metrics = compute_coverage_precision(astar_pro_visited, astar_pro_paths, papers, supports)
    astar_con_metrics = compute_coverage_precision(astar_con_visited, astar_con_paths, papers, contradicts)
    
    return {
        "hypothesis": hypothesis_desc,
        "bfs": {
            "pro": bfs_pro_papers,
            "con": bfs_con_papers,
            "paths_pro": bfs_pro_paths,
            "paths_con": bfs_con_paths,
            "stats_pro": bfs_pro_stats,
            "stats_con": bfs_con_stats,
            "metrics_pro": bfs_pro_metrics,
            "metrics_con": bfs_con_metrics
        },
        "astar": {
            "pro": astar_pro_papers,
            "con": astar_con_papers,
            "paths_pro": astar_pro_paths,
            "paths_con": astar_con_paths,
            "stats_pro": astar_pro_stats,
            "stats_con": astar_con_stats,
            "metrics_pro": astar_pro_metrics,
            "metrics_con": astar_con_metrics
        }
    }

if __name__ == "__main__":
    out = retrieve_pro_con("Increasing attention heads improves reasoning")
    import pprint
    pprint.pprint(out)
