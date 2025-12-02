# LLM-Based Hypothesis Write-up & Reviewer Question Generator

## Overview

This document describes the implementation of an LLM-based system that generates hypothesis write-ups and reviewer questions using prompt engineering (no fine-tuning). The system conditions on BN posterior, retrieved evidence, and planned experimental steps.

## Requirements Met

The system generates all four required components:

1. **(i) Clear, testable hypothesis statement**
2. **(ii) Measurable predictions** (exactly 3)
3. **(iii) Concise experimental checklist** (exactly 5 items)
4. **(iv) Likely reviewer questions** (exactly 5, covering all required categories)

## Prompt Engineering Approach

### Input Conditioning

The prompt is conditioned on three sources:

1. **BN Posterior**:
   - Hypothesis ID and description
   - Posterior probability (promising)
   - Supporting signals (novelty, evidence_support, theory_support, feasibility, impact)

2. **Retrieved Evidence**:
   - Supporting papers from BFS search (with paper IDs/links placeholders)
   - Contradicting papers from BFS search
   - Supporting papers from A* search
   - Contradicting papers from A* search
   - Format: `[CITATION: <ID>] Title (Venue, Year)`

3. **Planned Steps**:
   - Action sequence from GraphPlan (if available)
   - Format: `Action1 -> Action2 -> Action3 -> ...`
   - Used to align experimental checklist with planned actions

### Prompt Structure

```
1. Role definition: "You are an expert research assistant..."
2. Context (Machine-Readable Input):
   - BN Analysis
   - Retrieved Evidence
   - Planned Actions
3. Strict Requirements:
   - Anti-Hallucination Constraints
   - Content Requirements (all 4 components)
   - Format Requirements
   - Clarity Enhancements
```

## Hallucination Constraints

### 1. Explicit Citation Requirements

- **Mandatory citation placeholders**: Every factual assertion MUST include `[CITATION: <ID>]` or `[CITATION: N/A]`
- **Evidence grounding**: Claims can only reference papers from retrieved evidence (BFS/A* search results)
- **No unsupported claims**: If no evidence exists, must explicitly state "No supporting evidence found in corpus"

### 2. Anti-Speculation Constraints

- **No inference**: Do not infer results, methods, or findings not in retrieved evidence
- **Conditional language**: Use phrases like "if supported by evidence" or "based on [CITATION: X]"
- **Evidence gaps**: Explicitly acknowledge when evidence is missing rather than assuming

### 3. Structured Input Conditioning

- **BN posterior**: Conditions on quantitative signal (posterior probability)
- **Retrieved evidence**: Only uses papers found through BFS and A* search (no external knowledge)
- **Plan summary**: References planned experimental actions (no ad-hoc method suggestions)

### 4. Output Format Enforcement

- **Markdown structure**: Clear sections (Hypothesis, Predictions, Checklist, Questions)
- **Citation placement**: Citations required for every factual statement
- **Explicit gaps**: Missing evidence clearly marked with `[CITATION: N/A]`

## Clarity Improvements

### 1. Specific Metrics and Thresholds

- Predictions use specific numbers (e.g., "increase by at least 3 percentage points")
- Avoid vague terms like "improve" or "better"
- Include measurement units and comparison baselines

### 2. Structured Predictions

- Format: "If [condition], then [outcome] will be [metric] [direction] by [amount]"
- Each prediction includes measurable criteria
- Clear pass/fail criteria for experimental checklist items

### 3. Comprehensive Reviewer Questions

- Covers all required categories:
  1. **Threats to validity** (internal/external validity concerns)
  2. **Necessary ablations** (what ablations are needed)
  3. **Ethics and data risks** (ethical concerns, data licensing, bias risks)
  4. **Reproducibility concerns** (statistical power, confidence intervals)
  5. **Alternative explanations** (could other factors explain results?)
- Each question includes required response format or suggested analysis

### 4. Active Voice and Defined Terms

- Uses active voice where possible for clarity
- Defines technical terms on first use
- Structures content hierarchically with clear headers

## Generated Write-up Structure

### (i) Clear, Testable Hypothesis Statement

Format: "If [intervention], then [outcome] will [change] [direction] [magnitude]"

Example:
```
If increasing attention heads in multilingual transformers, then we expect to observe 
measurable improvements in multi-step reasoning performance across multilingual settings. 
[CITATION: P1]
```

### (ii) Measurable Predictions (3 predictions)

Each prediction includes:
- Specific metrics (e.g., "accuracy will increase by X%")
- Measurement context (benchmark, dataset, evaluation metric)
- Citation placeholder

Example:
```
1. If attention heads are increased from 12 to 24 in a multilingual transformer model, 
   then exact-match accuracy on a multi-step reasoning benchmark (e.g., XWinograd) will 
   increase by at least 3 percentage points when holding training data constant. 
   [CITATION: P1]
```

### (iii) Concise Experimental Checklist (5 items)

Each item includes:
- Clear pass/fail criteria
- Reference to planned actions
- Citation placeholder if referencing prior work

Example:
```
1. DefineVariables: Model architecture (mBERT/XLM-R), attention heads (12 vs 24), 
   datasets (XWinograd, MultiNLI-mt).
   - Pass: All variables defined with specific values
   - Fail: Any variable undefined or ambiguous
   - [CITATION: N/A]
```

### (iv) Likely Reviewer Questions (5 questions)

Covers all required categories:

1. **Threats to Validity**: Internal/external validity concerns
2. **Necessary Ablations**: What ablations are needed to isolate factors
3. **Ethics and Data Risks**: Ethical concerns, data licensing, bias risks
4. **Reproducibility Concerns**: Statistical power, confidence intervals, replication
5. **Alternative Explanations**: Could other factors explain the results?

Example:
```
1. Threats to Validity: Could the observed gains be due to increased parameter count 
   rather than attention heads specifically?
   Suggested Ablation: Match total parameter count via width/hidden size while keeping 
   attention heads constant. [Ablation request]
```

## Example: Constraint Adherence

**Before (unconstrained)**:
```
Increasing attention heads improves reasoning in multilingual models.
```

**After (constrained)**:
```
If attention heads are increased from 12 to 24 in a multilingual transformer model, 
then exact-match accuracy on a multi-step reasoning benchmark (e.g., XWinograd) will 
increase by at least 3 percentage points when holding training data constant. 
[CITATION: P1]
```

The constrained version:
- ✅ Uses specific metrics (12 to 24, 3 percentage points)
- ✅ Includes a citation placeholder
- ✅ Uses conditional language ("If...then")
- ✅ Specifies the measurement context (XWinograd benchmark)
- ✅ Includes control conditions (holding training data constant)

## Usage

### Running the Demo

```powershell
python -m src.ai_project.llm_demo
```

This will:
1. Load BN results (top hypothesis)
2. Load retrieval results (supporting/contradicting evidence)
3. Load planner results (if available) for plan summary
4. Generate prompt conditioned on all inputs
5. Generate deterministic write-up (example)
6. Generate constraints documentation
7. Write outputs to:
   - `llm_prompt.txt`: The generated prompt
   - `llm_writeup.md`: The generated write-up
   - `llm_constraints.md`: Documentation on hallucination constraints and clarity improvements

### Output Files

**`llm_prompt.txt`**:
- Complete prompt with all conditioning information
- Strict requirements and constraints
- Format and clarity guidelines

**`llm_writeup.md`**:
- Generated write-up with all 4 required components
- Citation placeholders throughout
- Evidence gaps explicitly marked

**`llm_constraints.md`**:
- How hallucinations were constrained
- How clarity was improved
- Examples of constraint adherence

## Implementation Details

### Prompt Generation: `generate_prompt()`

- Takes BN top hypothesis, retrieval results, and plan summary
- Constructs structured prompt with:
  - Context section (BN, evidence, plans)
  - Requirements section (anti-hallucination, content, format, clarity)
- Returns complete prompt string

### Write-up Generation: `deterministic_writeup()`

- Generates example write-up following all constraints
- Demonstrates proper citation usage
- Shows all 4 required components
- Uses conditional language and specific metrics

### Constraints Documentation: `generate_constraints_note()`

- Documents hallucination constraint strategies
- Explains clarity improvement techniques
- Provides before/after examples

## Integration with Other Components

The LLM component integrates with:

1. **BN Component**: Uses posterior probability and signals
2. **Retrieval Component**: Uses supporting/contradicting evidence with paper IDs
3. **Planners Component**: Uses planned action sequence for checklist alignment

## Limitations and Future Work

### Current Limitations

- **Deterministic output**: Uses template-based generation (no actual LLM calls)
- **Limited evidence**: Only uses papers from retrieval (small corpus)
- **Template-based**: Write-up follows fixed template structure

### Future Enhancements

1. **Actual LLM integration**: Connect to external LLM API (OpenAI, Anthropic, etc.)
2. **Dynamic generation**: Generate truly novel write-ups based on prompt
3. **Multi-hypothesis**: Generate write-ups for multiple candidate hypotheses
4. **Iterative refinement**: Allow user feedback to refine write-ups
5. **Citation resolution**: Replace placeholders with actual paper links
6. **Style adaptation**: Adapt writing style based on target venue/conference

## Summary

The LLM-based hypothesis write-up generator:

✅ **Generates all 4 required components** using prompt engineering (no fine-tuning)
✅ **Conditions on BN posterior, retrieved evidence, and planned steps**
✅ **Enforces no unsupported claims** through strict citation requirements
✅ **Requires citation placeholders** for every factual assertion
✅ **Submits prompt, write-up, and constraints note** as required

The system demonstrates how prompt engineering can be used to generate structured, evidence-grounded research write-ups without fine-tuning, while maintaining strict control over hallucination and clarity.

