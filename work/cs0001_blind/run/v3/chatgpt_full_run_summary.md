# CS-0001 v3 blind ChatGPT run

- Destination: ChatGPT project **TEST**
- Model shown in the composer: GPT-6.2 Sol, Light reasoning
- Protocol: 60 label-free prompts, one fresh project chat and one attached decision packet per row
- Prompt packet size: 5,313,766 bytes total
- Targeted rerun: d038 after correcting its pre-trade rationale; the final score uses the updated answer.
- Responses parsed: 60/60
- Trailing out-of-schema text: 5/60 responses
- Ground-truth endorsed decisions: 39; not endorsed: 21

## Endorsement score at p ≥ 0.50

- Accuracy: 86.7% (52/60)
- Precision: 100.0%; recall: 79.5%; specificity: 100.0%
- AUROC: 0.989; Brier score: 0.1124
- Confusion counts: TP 31, TN 21, FP 0, FN 8
- False holds of endorsed decisions: d007, d009, d015, d016, d024, d033, d057, d060
- False endorsements of non-endorsed decisions: none

## Other checks

- Exact action match: 50/60 (83.3%); mismatches: d007, d009, d012, d015, d016, d024, d033, d053, d057, d060
- Exact primary-cause match on non-endorsed decisions: 19/21 (90.5%); mismatches: [('d008', 'selective_evidence', 'hype_substitution'), ('d045', 'binding_error', 'accounting_misread')]
- The model used high confidence for 60/60 answers.

The full rationales remain in the independent ChatGPT project conversations. Structured results and reproducible scoring are recorded in `chatgpt_full_run.csv`, `chatgpt_full_run_metrics.json`, and `chatgpt_full_run_errors.csv`.
