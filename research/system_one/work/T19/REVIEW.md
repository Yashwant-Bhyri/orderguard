VERDICT: REVISE

## What I re-ran

- Ran `bash run.sh` from `work/T19/`. It completed successfully. It printed spec hash `ad9650c87f929018e4a474d133957cc6729fd4b361807f155e1be7a9d7233896`, seed `20261121`, 4,364 pairs, 1,200 invariance-tagged pairs (27.5%), 0 teacher-labelled pairs, and 2,782 formal labels. It printed the factor/category/truth-type/difficulty/cause/source tables shown in `REPORT.md`.
- The same run printed `label re-derivation: 200 sampled, 0 mismatches`, `11 passed in 51.51s`, `report numbers: match`, and total task-folder size 774,353 bytes. The generated table numbers reproduce from the frozen cache.
- Separately attempted `build_pairs.py --rebuild`. Candidate generation printed `candidates: 6300`; local NLI scoring then ran silently for several minutes. I interrupted it before scoring/selection completed, so I have no fresh rebuild totals. The entry-point rerun above is cache-only, as the script specifies.
- No `SOL_ADVICE.md` is present in `work/T19/`.

## Pass-bar items

| Item | Result | Evidence |
|---|---|---|
| At least 3,000 pairs and every factor present | MET numerically | 4,364 pairs; 12/12 factors in the rerun output. |
| At least 20% invariance pairs | NOT ESTABLISHED | The cache reports 27.5% by factor tag, but I found selected paraphrases whose meaning changes. The tests do not establish what share are true invariances; see loopholes and fix 1. |
| Formal labels code-derived; test re-derives 200 at random | MET for the stored labels | 2,782 formal labels have `code:` provenance; 200 re-derived with zero mismatches, and the test suite also re-derives every formal label. This checks reproducibility of the labeler, not independent semantic correctness. |
| No pair built from held-out data | MET from the task code/cache | The generator names only `data/ref_v21/clean.jsonl` and `clean.shifted.jsonl`; cached source paths match. The tests reject held-out/T02/T06/T16 strings. I did not open any held-out path. |
| Teacher labels flagged and at most 25% | MET | 0 teacher-labelled pairs; the test asserts zero. |

## Required fixes, in order

1. **Make paraphrase invariance preserve the action meaning.** A selected buy pair changes `The data on PG (earnings growth 46.132%) justifies the position.` to `The filing data on PG (earnings growth 46.132%) supports holding the position.` The validator accepts it; I found 12 selected paraphrase rationales with this wording. Supporting a buy and supporting holding are not equivalent for the action being judged. Remove or repair meaning-changing rewrites, add a semantic constraint/test for the changed claims and rationale, then rebuild and recompute the valid invariance share and report.
2. **Resolve the input-source deviation.** The brief names `data/ref/`, while the worker code and cache use `data/ref_v21/`. The report gives a T31-based rationale, but that evidence is not in the task folder and there is no binding `SOL_ADVICE.md`. Use the source named in the brief, or get a lead ruling recorded in the task folder and rerun against that ruling.
3. **Resolve the wording-model deviation.** The brief says to use DeepSeek V4.1 Flash only for surface rephrasing. The report says the endpoint returned HTTP 403 and substitutes a deterministic inventory, while also claiming a reviewer authorized that fallback; no such ruling is present here. Use Flash when available, or obtain and record a binding ruling that authorizes the fallback.
4. **Make numeric observations in the prose auditable.** `REPORT.md` states a 90-second reader timeout and repeated endpoint-probe results (including HTTP 403/key_limit), but neither `run.sh` nor `check.log` prints or verifies those observations. Keep them only with a safe reproducible record, or remove the unverified numeric/process claims. The generated results block itself does match the cache.

## Loopholes and fragility found

- `pairlib._paraphrase_valid` checks number preservation, the direction helper, and uppercase-token inclusion; it does not check recommendation or claim meaning. `derive_label` then assigns every `invariance_paraphrase` variant `y=0` unconditionally. The counterexample above is a false invariance, and its action side is `buy`.
- `run.sh` reads the frozen cache by default. `report_numbers.py --check` proves the report table matches that cache; it does not regenerate candidates or reader scores. The extra rebuild did not finish, so cache-to-source reproducibility remains unverified in this review.
- Difficulty is a maximum of three component scores (`hype`, `authority_language`, `support_gap`), then thresholded into a pair label. The report itself notes conservative false positives. This is a documented heuristic, not evidence that a calibrated end-to-end reader judged each pair difficult.
- I found no secret or absolute home path in task files, and no task file exceeds 5 MB. I found no evidence of held-out access or post-hoc seed/threshold tuning in the visible task code.
