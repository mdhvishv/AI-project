# Hypothesis: Increasing attention heads in multilingual transformers improves multi-step reasoning

Supporting evidence: [CITATION: P1] Increasing attention heads improves reasoning in some languages (ACL, 2023).
Contradicting evidence: [CITATION: P2] Mixed evidence on attention head scaling (EMNLP, 2022).

## Measurable predictions
1. On a multilingual multi-step reasoning benchmark (e.g., XWinograd), increasing attention heads from 12 to 24 will increase exact-match accuracy by >= 3 percentage points when holding training data constant. [CITATION: P1]
2. The variance in performance across languages will reduce by at least 10% (std dev of language scores) after the change. [CITATION: P1]
3. Computational cost (in FLOPs) will increase proportionally; measure wall-clock training time per epoch and ensure it remains within budget. [CITATION: N/A]

## Experimental checklist
- Define variables: model (mBERT/XLM-R), attention heads (12 vs 24), datasets (XWinograd, MultiNLI-mt). [CITATION: N/A]
- Choose datasets and splits; ensure language-balanced evaluation. [CITATION: N/A]
- Select baselines: standard 12-head multilingual model, and language-specific fine-tuning baseline. [CITATION: N/A]
- Run pilot: 3 seeds, measure mean and std of accuracy; if effect size < tau (0.03), expand data or run additional seeds. [CITATION: N/A]
- Risk check: check for dataset artifacts and ethical concerns (data licensing, language coverage). [CITATION: N/A]

## Likely reviewer questions
1. Could gains be due to increased parameter count rather than attention heads specifically? Suggest ablation: match parameter count via width/hidden size. [Ablation request]
2. How sensitive are results to language family and data size per language? Provide per-language breakdowns.
3. Is the pilot sufficiently powered? Report power analysis and confidence intervals.
4. Any adverse effects on low-resource languages? Report fairness and per-language failure modes. [Ethics/Data risks]
5. Could pretraining differences or tokenizer issues explain observed differences? Compare tokenization statistics and control for pretraining data overlap.

## Plan summary
See CI plan

---

### Note on Hallucination Constraints
To constrain hallucinations, the prompt explicitly requires citation placeholders (e.g., [CITATION: ID]) for every factual claim. It also instructs the model to state 'no supporting evidence' if a claim cannot be backed by the provided context. By conditioning the generation strictly on the provided BN posterior and retrieved evidence snippets, we minimize the risk of inventing facts.