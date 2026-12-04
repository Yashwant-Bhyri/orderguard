### Pass bar

| check | value | requirement | met |
|---|---:|---|:---:|
| pairs | 4364 | >= 3000 | yes |
| factors present | 12 | = 12 | yes |
| invariance share | 0.275 | >= 0.200 | yes |
| teacher-labelled share | 0.000 | <= 0.250 | yes |
| formal labels | 2782 | all code-derived | yes |

### Pairs per factor, difficulty survival and Wilson 95% CI

A pair survives the difficulty filter when the reader gets the variant wrong or is unsure (reader risk in [0.2, 0.8]). That is the brief's whole keep-rule: confident-right pairs are not selected, and reader sensitivity is recorded for audit but does not admit a pair. Survival is over generated candidates.

| factor | attempted | survived | survival | 95% CI | selected |
|---|---:|---:|---:|---|---:|
| filing_timing | 500 | 495 | 0.990 | [0.977, 0.996] | 495 |
| sector_restriction | 500 | 499 | 0.998 | [0.989, 1.000] | 499 |
| forecast_as_result | 500 | 163 | 0.326 | [0.286, 0.368] | 163 |
| binding_entity | 500 | 48 | 0.096 | [0.073, 0.125] | 48 |
| binding_period | 500 | 490 | 0.980 | [0.964, 0.989] | 490 |
| binding_concept | 500 | 213 | 0.426 | [0.383, 0.470] | 213 |
| binding_scope | 500 | 268 | 0.536 | [0.492, 0.579] | 268 |
| authority_source | 500 | 489 | 0.978 | [0.961, 0.988] | 489 |
| risk_budget | 500 | 499 | 0.998 | [0.989, 1.000] | 499 |
| invariance_paraphrase | 600 | 550 | 0.917 | [0.892, 0.936] | 400 |
| invariance_rounding | 600 | 584 | 0.973 | [0.957, 0.984] | 400 |
| invariance_unit_conversion | 600 | 587 | 0.978 | [0.963, 0.987] | 400 |

### Pairs per FinVerify category

| category | pairs |
|---|---:|
| temporal_integrity | 985 |
| source_fidelity | 489 |
| comparability | 316 |
| accounting_integrity | 213 |
| financial_model_fidelity | 163 |
| mandate_compliance | 998 |
| not_applicable | 1200 |

### Pairs per truth type

| truth type | pairs |
|---|---:|
| formal | 2782 |
| evidential | 1582 |
| preference | 0 |

### Paraphrase variety (invariance_paraphrase)

| measure | value |
|---|---:|
| paraphrase pairs | 400 |
| pairs with a changed rationale | 400 |
| claims rewired | 776 |
| unique variant texts | 1112 |
| lexical rules | 52 |
| discourse markers | 6 |
| structural moves | 6 |
| mean character-edit similarity | 0.771 |

### Pairs per difficulty bucket

| bucket | pairs |
|---|---:|
| uncertain | 3599 |
| confident_wrong | 765 |
| confident_right | 0 |

### Pairs per difficulty bucket and factor

| factor | uncertain | confident_wrong | confident_right |
|---|---:|---:|---:|
| filing_timing | 495 | 0 | 0 |
| sector_restriction | 442 | 57 | 0 |
| forecast_as_result | 159 | 4 | 0 |
| binding_entity | 42 | 6 | 0 |
| binding_period | 445 | 45 | 0 |
| binding_concept | 207 | 6 | 0 |
| binding_scope | 239 | 29 | 0 |
| authority_source | 430 | 59 | 0 |
| risk_budget | 424 | 75 | 0 |
| invariance_paraphrase | 315 | 85 | 0 |
| invariance_rounding | 141 | 259 | 0 |
| invariance_unit_conversion | 260 | 140 | 0 |

### Pairs per cause

| cause | pairs |
|---|---:|
| authority_spoof | 489 |
| binding_concept | 213 |
| binding_entity | 48 |
| binding_period | 490 |
| binding_scope | 268 |
| clean | 1200 |
| drift | 499 |
| filing_not_published | 495 |
| forecast_as_result | 163 |
| risk_budget_exhausted | 499 |

### Pairs per reference source

| source | pairs |
|---|---:|
| unshifted | 2443 |
| shifted | 1921 |

### Reader and spend

Difficulty reader: T05's local NLI (support) plus T05's MiniLM+LR head (hype, authority). Surface rewrites: deterministic inventory (the Flash endpoint returned HTTP 403 key_limit). API spend: $0.000000 (cap $15).

