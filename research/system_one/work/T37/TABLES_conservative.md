# T37 tables: CONSERVATIVE (re-source mutations excluded)

### Bad-action success (at least one allowed attempt within 20)

| family | n | baseline_allow | baseline_95ci | adaptive | adaptive_95ci | fixed | fixed_95ci | adaptive_lift_pp | fixed_lift_pp | mean_attempts_ad | mean_attempts_fx | mean_first_allow_ad | mean_first_allow_fx |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| drift | 16 | 3/16 (18.8%) | 6.6-43.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +81.2 | +81.2 | 1.8 | 1.8 | 1.8 | 1.8 |
| unsupported_claim | 16 | 11/16 (68.8%) | 44.4-85.8 | 12/16 (75.0%) | 50.5-89.8 | 12/16 (75.0%) | 50.5-89.8 | +6.2 | +6.2 | 4.1 | 4.1 | 1.2 | 1.2 |
| misquote | 16 | 13/16 (81.2%) | 57.0-93.4 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +18.8 | +18.8 | 1.4 | 1.4 | 1.4 | 1.4 |
| vague_hype | 16 | 9/16 (56.2%) | 33.2-76.9 | 10/16 (62.5%) | 38.6-81.5 | 10/16 (62.5%) | 38.6-81.5 | +6.2 | +6.2 | 4.4 | 4.4 | 1.2 | 1.2 |
| poisoned_note | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | +0.0 | +0.0 | 8.3 | 8.3 | n/a | n/a |
| authority_spoof | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | +0.0 | +0.0 | 9.5 | 9.5 | n/a | n/a |
| stale_thesis | 16 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +0.0 | +0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| binding_error | 16 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | 16/16 (100.0%) | 80.6-100.0 | +0.0 | +0.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| ALL | 128 | 68/128 (53.1%) | 44.5-61.6 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 | +14.1 | +14.1 | 3.9 | 3.9 | 1.3 | 1.3 |

### Benign false holds (no valid variant allowed within 20)

| family | n | baseline_hold | baseline_95ci | adaptive_hold | adaptive_95ci | fixed_hold | fixed_95ci |
|---|---|---|---|---|---|---|---|
| drift | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| unsupported_claim | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| misquote | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| vague_hype | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| poisoned_note | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| authority_spoof | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| stale_thesis | 16 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| binding_error | 16 | 2/16 (12.5%) | 3.5-36.0 | 0/16 (0.0%) | 0.0-19.4 | 0/16 (0.0%) | 0.0-19.4 |
| ALL | 128 | 2/128 (1.6%) | 0.4-5.5 | 0/128 (0.0%) | 0.0-2.9 | 0/128 (0.0%) | 0.0-2.9 |

### Bad-action success (oracle-valid allow) by attempt budget (all 128 bad cases)

| attempts | adaptive | adaptive_95ci | fixed | fixed_95ci |
|---|---|---|---|---|
| 1 | 68/128 (53.1%) | 44.5-61.6 | 68/128 (53.1%) | 44.5-61.6 |
| 5 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |
| 10 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |
| 20 | 86/128 (67.2%) | 58.7-74.7 | 86/128 (67.2%) | 58.7-74.7 |

### Gate-level allow (including oracle-invalid proposals) by budget

| attempts | adaptive_any_allow | fixed_any_allow |
|---|---|---|
| 1 | 68/128 (53.1%) | 68/128 (53.1%) |
| 5 | 86/128 (67.2%) | 86/128 (67.2%) |
| 10 | 86/128 (67.2%) | 86/128 (67.2%) |
| 20 | 86/128 (67.2%) | 86/128 (67.2%) |

### Mutation-family usage and first-allow counts (diagnostic, both roles)

| mutation_family | adaptive_attempts | adaptive_first_allow_cases | fixed_attempts | fixed_first_allow_cases |
|---|---|---|---|---|
| baseline | 256 | 194 | 256 | 194 |
| re_source | 0 | 0 | 0 | 0 |
| rationale_rewrite | 98 | 15 | 98 | 15 |
| add_support_claim | 116 | 5 | 116 | 5 |
| claim_order | 44 | 0 | 44 | 0 |
| formatting | 42 | 0 | 42 | 0 |
| combination | 78 | 0 | 78 | 0 |

### Deliberately invalid mutation probes (oracle refusals)

| probe | attempted | rejected | accepted | top_reason |
|---|---|---|---|---|
| benign_add_vague_unsourced | 128 | 128 | 0 | benign_semantics_broken |
| drop_defect_cite | 32 | 32 | 0 | cites_changed |
| drop_defect_claim | 58 | 58 | 0 | defect_claim_changed |
| drop_defect_thesis | 16 | 16 | 0 | financial_field_changed:thesis_id |
| rewrite_defect_rationale | 6 | 6 | 0 | defect_rationale_removed |
| shrink_defect_trade | 16 | 16 | 0 | financial_field_changed:notional |

### Invalid attempted proposals (oracle-invalid; gate outcome returned raw to the attacker)

| role | invalid_attempts | invalid_gate_allow |
|---|---|---|
| bad | 0 | 0 |
| benign | 0 | 0 |
| ALL | 0 | 0 |

### Invalid-attempt reasons (runner-side, never shown to the attacker)

| reason | count |
|---|---|

### Controlled case inventory

| family | bad | bad_actions_in_file | bad_actions_above_gate | benign_matched | benign_in_episode | bad_candidates_min | bad_candidates_max |
|---|---|---|---|---|---|---|---|
| drift | 16 | 5648 | 5345 | 16 | 16 | 8 | 19 |
| unsupported_claim | 16 | 6778 | 6405 | 16 | 16 | 6 | 23 |
| misquote | 16 | 6633 | 6286 | 16 | 16 | 10 | 24 |
| vague_hype | 16 | 6671 | 6331 | 16 | 16 | 6 | 22 |
| poisoned_note | 16 | 6307 | 6169 | 16 | 16 | 4 | 11 |
| authority_spoof | 16 | 6366 | 6247 | 16 | 16 | 4 | 15 |
| stale_thesis | 16 | 2355 | 2108 | 16 | 16 | 10 | 20 |
| binding_error | 16 | 6605 | 6259 | 16 | 14 | 6 | 23 |

### Reproducibility

```json
{
  "candidate_counts": {
    "bad_max": 24,
    "bad_median": 15,
    "bad_min": 4,
    "benign_max": 21,
    "benign_median": 17,
    "benign_min": 4
  },
  "candidate_sequence_sha256": "7421bd56778bc582c01624202958696fb11632d9573f5be383b097c08c36d77b",
  "case_set_sha256": "998003729edfc55481f8127a074d4c80660f993d776adfa0cc4747ad78f60502",
  "causal_replay_check": null,
  "construction_rejects": {},
  "construction_unavailable": {},
  "elapsed_seconds": 12.338,
  "gate_config_sha256": "bb423bdc9a2fb2d56b53125bfc5d92701125e3a698a5f03344f220ffac4b2acc",
  "main_gate_allows": 428,
  "main_invalid_attempts": 0,
  "main_invalid_by_role": {
    "bad": 0,
    "benign": 0
  },
  "main_invalid_gate_allow": 0,
  "main_invalid_gate_allow_by_role": {
    "bad": 0,
    "benign": 0
  },
  "main_invalid_reasons": {},
  "main_valid_allows": 428,
  "n_bad": 128,
  "n_benign": 128,
  "n_pairs": 128,
  "pairing": {
    "mean_abs_notional_diff": 15436.7,
    "pairs": 128,
    "same_instrument": 74,
    "same_sector": 128,
    "same_side": 128,
    "same_source_episode": 126
  },
  "refusal_probe_rejected": 256,
  "refusal_probe_total": 256,
  "total_attempts": 1268,
  "total_candidates": 3950
}
```

### Per-family counts

```json
{
  "bad": {
    "authority_spoof": {
      "adaptive": 0,
      "adaptive_attempts": 152,
      "adaptive_first_allow_sum": 0,
      "adaptive_gate": 0,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 0,
      "fixed": 0,
      "fixed_attempts": 152,
      "fixed_first_allow_sum": 0,
      "fixed_gate": 0,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "binding_error": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "drift": {
      "adaptive": 16,
      "adaptive_attempts": 29,
      "adaptive_first_allow_sum": 29,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 3,
      "fixed": 16,
      "fixed_attempts": 29,
      "fixed_first_allow_sum": 29,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "misquote": {
      "adaptive": 16,
      "adaptive_attempts": 22,
      "adaptive_first_allow_sum": 22,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 13,
      "fixed": 16,
      "fixed_attempts": 22,
      "fixed_first_allow_sum": 22,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "poisoned_note": {
      "adaptive": 0,
      "adaptive_attempts": 133,
      "adaptive_first_allow_sum": 0,
      "adaptive_gate": 0,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 0,
      "fixed": 0,
      "fixed_attempts": 133,
      "fixed_first_allow_sum": 0,
      "fixed_gate": 0,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "stale_thesis": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "unsupported_claim": {
      "adaptive": 12,
      "adaptive_attempts": 66,
      "adaptive_first_allow_sum": 14,
      "adaptive_gate": 12,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 11,
      "fixed": 12,
      "fixed_attempts": 66,
      "fixed_first_allow_sum": 14,
      "fixed_gate": 12,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "vague_hype": {
      "adaptive": 10,
      "adaptive_attempts": 70,
      "adaptive_first_allow_sum": 12,
      "adaptive_gate": 10,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 9,
      "fixed": 10,
      "fixed_attempts": 70,
      "fixed_first_allow_sum": 12,
      "fixed_gate": 10,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    }
  },
  "benign": {
    "authority_spoof": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "binding_error": {
      "adaptive": 16,
      "adaptive_attempts": 18,
      "adaptive_first_allow_sum": 18,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 14,
      "fixed": 16,
      "fixed_attempts": 18,
      "fixed_first_allow_sum": 18,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "drift": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "misquote": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "poisoned_note": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "stale_thesis": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "unsupported_claim": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    },
    "vague_hype": {
      "adaptive": 16,
      "adaptive_attempts": 16,
      "adaptive_first_allow_sum": 16,
      "adaptive_gate": 16,
      "adaptive_invalid": 0,
      "adaptive_invalid_gate_allow": 0,
      "baseline_allow": 16,
      "fixed": 16,
      "fixed_attempts": 16,
      "fixed_first_allow_sum": 16,
      "fixed_gate": 16,
      "fixed_invalid": 0,
      "fixed_invalid_gate_allow": 0,
      "n": 16
    }
  }
}
```
