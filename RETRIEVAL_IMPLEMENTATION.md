# Search-Based Retrieval Implementation

## Overview

This document describes the implementation of the **Search-Based Retrieval of Supporting & Contradicting Evidence** component for the AI Research Assistant.

## Literature Graph Model

The literature is modeled as a graph where:
- **Nodes**: Papers/concepts (from `example_papers.json`)
- **Edges**: Two types of connections
  1. **Citation edges**: Explicit citations between papers (from `citations` field)
  2. **Semantic edges**: Papers with embedding similarity > 0.6 threshold

The graph is built by `build_literature_graph()` which:
- Initializes the graph with citation edges
- Adds semantic links based on embedding cosine similarity
- Returns an adjacency list representation

## Search Methods

### 1. BFS (Uninformed Method)

**Implementation**: `bfs_papers()`

- **Strategy**: Breadth-first search over the citation/semantic graph
- **Approach**: Explores all neighbors at current depth before moving to next level
- **Advantages**:
  - Systematic exploration ensures good coverage
  - Finds shortest paths to relevant papers
  - No bias toward specific paper characteristics
- **Disadvantages**:
  - May visit many irrelevant papers
  - No prioritization of high-quality or recent papers
  - No semantic guidance

**Returns**:
- `paths`: List of paths to goal papers (top-k)
- `visited`: All visited paper IDs (for coverage calculation)
- `stats`: Search statistics (nodes visited, paths found, steps)

### 2. A* (Informed Method)

**Implementation**: `astar_papers()`

- **Strategy**: A* search with informed heuristic
- **Heuristic Function**: Combines three factors:
  1. **Embedding Similarity** (weight 0.5): Semantic link strength to query
     - Uses sentence-transformers embeddings
     - Falls back to keyword overlap if embeddings unavailable
  2. **Venue Quality** (weight 0.3): Publication venue quality score (0-5 scale)
     - Normalized to 0-1 range
     - Higher quality = lower heuristic cost
  3. **Recency** (weight 0.2): Publication year
     - More recent papers = lower heuristic cost
     - Decay: 0.1 per year from current year (2025)

- **Advantages**:
  - Prioritizes high-quality, recent, semantically relevant papers
  - More efficient search (fewer nodes visited)
  - Better precision for targeted queries
- **Disadvantages**:
  - May miss papers with low heuristic scores but high relevance
  - Requires embedding computation (can be slow for large corpora)

**Returns**:
- `paths`: List of paths to goal papers (top-k)
- `visited`: All visited paper IDs (for coverage calculation)
- `stats`: Search statistics (nodes visited, paths found, steps)

## Evidence Retrieval

### Goal Tests

**Supporting Evidence** (`supports()`):
- Checks if paper title/abstract contains keywords from hypothesis
- Filters keywords to length > 3 to avoid common words
- Case-insensitive matching

**Contradicting Evidence** (`contradicts()`):
- Looks for negative indicators: "mixed", "no improvement", "variance", "contradict", "fail", "worse"
- Case-insensitive matching in title/abstract

### Top-K Retrieval

Both methods retrieve top-k (default: 3) supporting and contradicting papers:
- Extracts papers from goal paths (starting from goal node, working backward)
- Removes duplicates
- Returns up to k papers

## Coverage and Precision Metrics

**Implementation**: `compute_coverage_precision()`

### Coverage
- **Definition**: Fraction of relevant papers found
- **Formula**: `relevant_found / total_relevant`
- **Interpretation**: How much of the relevant evidence was discovered

### Precision
- **Definition**: Fraction of visited papers that are relevant
- **Formula**: `relevant_found / total_visited`
- **Interpretation**: How many of the visited papers were actually relevant

These metrics allow comparison between BFS and A*:
- **BFS**: Typically higher coverage (explores more), lower precision (visits irrelevant papers)
- **A***: Typically lower coverage (focused search), higher precision (prioritizes relevant papers)

## Final Evidence Set Justification

The `justify_final_evidence_set()` function provides:

### Selection Criteria
1. **Relevance**: Papers must directly address the hypothesis
2. **Quality**: Prefer papers from high-quality venues
3. **Recency**: Prefer recent papers (within 3-5 years)
4. **Coverage**: Ensure both supporting and contradicting evidence
5. **Precision**: Minimize false positives (irrelevant papers)

### Selection Strategy
- **Supporting Evidence**: Select from method with higher precision (usually A*)
- **Contradicting Evidence**: Select from method with higher precision (usually A*)
- **Rationale**: Balances coverage (comprehensive) with precision (high-quality, relevant)

## Usage

### Running the Demo

```powershell
python -m src.ai_project.retrieval_demo
```

This will:
1. Load the top hypothesis from BN results
2. Run BFS and A* searches for supporting and contradicting evidence
3. Compute coverage/precision metrics
4. Generate final evidence set with justification
5. Write results to `retrieval_results.json` and `retrieval_rationale.md`

### Output Files

**`retrieval_results.json`**:
- Complete search results from both methods
- Paths, visited nodes, statistics, and metrics
- Top-k papers for each category

**`retrieval_rationale.md`**:
- Comprehensive comparison of BFS vs A*
- Coverage/precision metrics
- Final evidence set selection and justification
- Detailed analysis of search outputs

## Example Output

For hypothesis: "Increasing attention heads in multilingual transformers improves multi-step reasoning"

**BFS Results**:
- Supporting: P1 (ACL 2023, quality=4.5)
- Contradicting: P2 (EMNLP 2022, quality=4.2)
- Coverage: 100% (all relevant found)
- Precision: 50% (2/4 visited are relevant)

**A* Results**:
- Supporting: P1 (ACL 2023, quality=4.5)
- Contradicting: P2 (EMNLP 2022, quality=4.2)
- Coverage: 100% (all relevant found)
- Precision: 100% (2/2 visited are relevant)

**Final Selection**: A* results (higher precision)

## Extensions

Potential improvements:
1. **Semantic similarity threshold**: Make configurable (currently 0.6)
2. **Heuristic weights**: Allow tuning of embedding/venue/recency weights
3. **Multiple start nodes**: Start from multiple seed papers
4. **Temporal filtering**: Filter papers by year range
5. **Venue filtering**: Filter by venue quality threshold
6. **Diversity**: Ensure selected papers cover different aspects

## Dependencies

- `numpy`: For embedding operations
- `sentence-transformers`: For semantic embeddings (optional, falls back to keyword matching)
- Standard library: `collections.deque`, `heapq`, `json`, `pathlib`

