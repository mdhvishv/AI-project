# Search-Based Retrieval of Supporting & Contradicting Evidence

**Hypothesis**: H1: Increasing attention heads in multilingual transformers improves multi-step reasoning
**BN Posterior**: 0.889

## Literature Graph Model

The literature is modeled as a graph where:
- **Nodes**: Papers/concepts
- **Edges**:
  1. **Citation edges**: Explicit citations between papers
  2. **Semantic edges**: Papers with embedding similarity > 0.6

## Search Methods

### 1. BFS (Uninformed Method)

Breadth-first search over the citation/semantic graph.
- **Strategy**: Explore all neighbors at current depth before moving to next level
- **Advantage**: Systematic exploration ensures good coverage
- **Disadvantage**: No prioritization of high-quality or relevant papers

**Supporting Evidence Found**:
1. [P1] Increasing attention heads improves reasoning in some languages (ACL, 2023, quality=4.5)
2. [P2] Mixed evidence on attention head scaling (EMNLP, 2022, quality=4.2)
3. [P3] Theoretical bounds on attention sparsity (ICML, 2021, quality=4.8)

**Contradicting Evidence Found**:
1. [P2] Mixed evidence on attention head scaling (EMNLP, 2022, quality=4.2)
2. [P1] Increasing attention heads improves reasoning in some languages (ACL, 2023, quality=4.5)

**BFS Statistics (Supporting)**:
- Nodes visited: 3
- Paths found: 3
- Steps: 2

### 2. A* (Informed Method)

A* search with heuristic combining:
- **Embedding similarity** (weight 0.5): Semantic link strength to query
- **Venue quality** (weight 0.3): Publication venue quality score
- **Recency** (weight 0.2): Publication year (more recent = better)

**Supporting Evidence Found**:
1. [P1] Increasing attention heads improves reasoning in some languages (ACL, 2023, quality=4.5)
2. [P2] Mixed evidence on attention head scaling (EMNLP, 2022, quality=4.2)
3. [P3] Theoretical bounds on attention sparsity (ICML, 2021, quality=4.8)

**Contradicting Evidence Found**:
1. [P2] Mixed evidence on attention head scaling (EMNLP, 2022, quality=4.2)
2. [P1] Increasing attention heads improves reasoning in some languages (ACL, 2023, quality=4.5)

**A* Statistics (Supporting)**:
- Nodes visited: 3
- Paths found: 3
- Steps: 2

## Coverage and Precision Comparison

### Supporting Evidence Metrics:

**BFS**:
- Coverage: 75.00% (3/4 relevant found)
- Precision: 100.00% (3/3 visited are relevant)

**A***:
- Coverage: 75.00% (3/4 relevant found)
- Precision: 100.00% (3/3 visited are relevant)

### Contradicting Evidence Metrics:

**BFS**:
- Coverage: 100.00% (1/1 relevant found)
- Precision: 33.33% (1/3 visited are relevant)

**A***:
- Coverage: 100.00% (1/1 relevant found)
- Precision: 33.33% (1/3 visited are relevant)

## Final Evidence Set Justification

### Selection Criteria:
1. **Relevance**: Papers must directly address the hypothesis
2. **Quality**: Prefer papers from high-quality venues
3. **Recency**: Prefer recent papers (within 3-5 years)
4. **Coverage**: Ensure both supporting and contradicting evidence
5. **Precision**: Minimize false positives (irrelevant papers)

### Method Comparison:

**BFS (Uninformed Method)**:
- Supporting evidence coverage: 75.00%
- Supporting evidence precision: 100.00%
- Contradicting evidence coverage: 100.00%
- Contradicting evidence precision: 33.33%
- **Strengths**: Explores citation graph systematically, good coverage
- **Weaknesses**: May visit many irrelevant papers, no quality/recency bias

**A* (Informed Method)**:
- Supporting evidence coverage: 75.00%
- Supporting evidence precision: 100.00%
- Contradicting evidence coverage: 100.00%
- Contradicting evidence precision: 33.33%
- **Strengths**: Prioritizes high-quality, recent, semantically relevant papers
- **Weaknesses**: May miss papers with low heuristic scores but high relevance

### Final Evidence Set Selection:

**Supporting Evidence**: Selected from BFS results (better coverage)
**Contradicting Evidence**: Selected from BFS results (better coverage)

### Selected Supporting Evidence:
1. [P1] Increasing attention heads improves reasoning in some languages (ACL, 2023, quality=4.5)
   Abstract: We find that increasing attention heads leads to modest improvements on multi-step reasoning for hig...
2. [P2] Mixed evidence on attention head scaling (EMNLP, 2022, quality=4.2)
   Abstract: Experiments show mixed results; some settings show no improvement when scaling heads and variance is...

### Selected Contradicting Evidence:
1. [P2] Mixed evidence on attention head scaling (EMNLP, 2022, quality=4.2)
   Abstract: Experiments show mixed results; some settings show no improvement when scaling heads and variance is...
2. [P1] Increasing attention heads improves reasoning in some languages (ACL, 2023, quality=4.5)
   Abstract: We find that increasing attention heads leads to modest improvements on multi-step reasoning for hig...

### Rationale for Final Selection:

- **Supporting evidence from BFS**: BFS provided better coverage, finding more
  relevant papers through systematic exploration of the citation graph.
- **Contradicting evidence from BFS**: BFS found contradicting evidence through
  broader exploration, ensuring comprehensive coverage of negative results.

The final evidence set balances **coverage** (ensuring all relevant evidence is
considered) with **precision** (ensuring high-quality, relevant papers) to provide
a comprehensive yet focused view of the literature supporting and contradicting
the hypothesis.