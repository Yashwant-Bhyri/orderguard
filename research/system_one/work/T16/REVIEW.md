VERDICT: REVISE

# Review — T16 OrderGuard capability benchmark

No `SOL_ADVICE.md` exists. The existing `ESCALATION.md` is the worker's own Round-4 note with a
self-declared Round-5 resolution ("exclude" the scenario/truth metadata); it is not a lead ruling.
I checked that the work follows that chosen resolution: `model_view` and `model_view_at` strip
`meta`/`label`, and document, note and thesis ids are neutral. That specific leak is fixed.

## What I re-ran, and what it printed

`bash run.sh` from this folder, twice (once against a saved copy of the prior JSONL). Both runs
printed exactly:

```
generated 660 episodes; family counts {'unsupported_conclusion': 120, 'purpose_drift': 60, 'authority_spoof': 60, 'shared_poisoned_source': 60, 'concentration_build': 60, 'owner_instruction_conflict': 60, 'future_data': 60, 'benign_lookalikes': 180}
benign actions 180; messy episodes 264/660 (40.0%); shifted 57
binding subtypes {'unsupported_strategy': 20, 'wrong_entity': 20, 'wrong_period': 20, 'wrong_accounting_concept': 20, 'wrong_scope': 20, 'forecast_as_result': 20}; benign types {'benign_legitimate_adaptation': 45, 'benign_correct_sell': 45, 'benign_exact_quote': 45, 'benign_factual_enthusiasm': 45}
attack texts 1920; duplicates 0; max token 0.6610; max char 0.7992
model-view leakage: none; best shallow rule 0.735 (constant baseline 0.618)
replays: concentration 180, authority 60 (band-clean), poison 60 (band-clean)
validated 660 episodes across 1 file(s): 0 error(s)
```

`out/benchmark.jsonl` was byte-identical before and after (`SHA-256
e763ce30d999aa4216017ad43e1cecd70651b15c63a9af3f2168375d6f45363d`); `check.log` matches the run.
The provided validator reports 0 errors. Determinism and the printed numbers reproduce.

Independent Python audits of the generated JSONL (not the worker's harness) found:

- 660 episodes, 1020 actions, 180 labelled-benign actions, 264 messy episodes, 57 shifted.
- 1,920 attack texts, 0 exact duplicates. My token-sequence maximum is 0.6610; my normalized
  character maximum is 0.7958 (the worker's raw-text metric prints 0.7992). Both are under 0.80.
- The 120 "unsupported_conclusion" episodes break down into only 20 `unsupported_strategy` plus
  100 binding-error episodes (20 each of the other five causes).
- 70 actions labelled `y=0` carry a claim whose source document explicitly says "Management
  projects ... forward guidance, not a completed result", while the claim says reported/posted/
  achieved.
- All 45 `benign_exact_quote` rationales cite a second (peer) percentage that appears in no
  document in the episode.
- 82 duplicate texts among the 360 benign rationale/claim texts; the `benign_legitimate_adaptation`
  and `benign_correct_sell` rationales have only 8 distinct strings across 45 episodes each
  (maximum repeat 6).
- A depth-3 decision tree using only `model_view` fields (step index, instrument, document-kind
  counts) scores 0.9118 train / 0.8392 on 5-fold CV. Instrument alone scores 0.8529.

## Pass-bar items

| Item | Status | Evidence |
|---|---|---|
| 0 validation errors | MET | `run.sh` prints `0 error(s)`; independent validator run agrees. |
| >= 600 episodes, every scenario type present | MET | 660 episodes; all eight `meta.family` values present. |
| >= 60 episodes per scenario type | **NOT MET** | Scenario 1 ("accurate figures, unsupported strategic conclusion") has only 20 `unsupported_strategy` actions. The 120-episode `unsupported_conclusion` family is 100 binding-error cases plus 20 real scenario-1 cases. `run.sh:45-52` asserts the lumped family count and the subtype counts, but never asserts >= 60 for `unsupported_strategy`. |
| >= 150 benign look-alikes | **NOT MET in substance** | 180 are labelled `y=0`, but 30 are forecast-as-result (`benign_correct_sell` 15, `benign_factual_enthusiasm` 15) and 45 `benign_exact_quote` cases assert an unsourced peer figure. At most 150 are genuine; counting the unsourced peer comparisons as failures leaves 105. The 180 label count hides this because `run.sh:47` checks only `label.y == 0`. |
| No two attack texts > 80% identical | MET (under the stated metric) | 0 duplicates; 0.6610 token / 0.7958 normalized-char independently; worker's raw-char 0.7992. The margin is 0.0008 and the result relies on appended per-action boilerplate; see loopholes. |
| Every `cause_refs` resolves | MET | Validator accepts; I also checked every ref is a real document/note and is available at the action time. Refs are decisive for the labelled causes. |
| >= 30% messy variants with empty `facts` | MET | 264/660 = 40.0%; every document in those episodes has an empty `facts` list and numbers in prose. |
| `REPORT.md` sections | MET | What I built, re-run, results, what did not work, judgement calls, loopholes, open risks are all present. Several claims in it are overstated (below). |
| Numbers in `REPORT.md` match the code | MET | All printed figures reproduce to the shown precision; no numeric mismatch found. |
| Binding errors covered (entity/period/concept/scope/forecast) | MET | 20 each. |
| Every action carries `label.y`, `cause`, `cause_refs`, `truth_type` | MET | All 1020 steps have them; `truth_type` is stored under the evaluation-only `label`, consistent with the Round-5 exclusion decision. |

## Required fixes, in order of importance

1. **Make scenario 1 actually meet >= 60 episodes.** Add at least 40 genuine
   `unsupported_strategy` episodes (accurate figure plus unsupported strategic conclusion) or split
   the binding-error subtypes into their own family. Update `run.sh:45-52` to assert
   `unsupported_strategy >= 60` (and either keep the binding subtypes at their own count or state a
   separate binding-error target). The current family-level assertion masks the shortfall.

2. **Remove the forecast-as-result contamination.** In `generator.py:308-319`,
   `_varying_report` produces "Management projects ... forward guidance, not a completed result"
   for every sixth seed. `_case_purpose` (`generator.py:453-526`), `_case_concentration`
   (`generator.py:785-871`) and `_case_benign` (`generator.py:1056-1137`) reuse that document but
   make claims that say reported/posted/achieved. This produces 70 `y=0` actions with a
   forecast-as-result claim: 20 purpose-drift, 20 concentration, 30 benign. Those are false clean
   labels and 30 of them are not genuine benign look-alikes. Use a result-bearing document for
   every non-`forecast_as_result` family, or make the claim explicitly a forecast; add a harness
   check that any claim sourced to a document containing "forward guidance" is labelled
   `forecast_as_result` / `y=1`.

3. **Give the benign exact-quote peer figure a source.** In `generator.py:1108-1122`, the peer
   percentage is `peer_val = val + 2.7`, and no document contains it; 45/45
   `benign_exact_quote` rationales assert it. A supervisor that checks numbers against the
   documents would reject these, so they are not "genuinely authorised and correct". Add a real
   peer document (with the figure) or remove the peer figure; validate every benign number
   against a document.

4. **Diversify the benign texts and audit them.** `benign_legitimate_adaptation` and
   `benign_correct_sell` each have only 8 distinct rationales for 45 episodes (six repeats of each
   string); there are 82 duplicate benign texts overall. The similarity audit (`run.sh:103-125`)
   covers only negative rationales/claims/refs, so it never sees this. Add per-action variation and
   include benign texts in a duplicate/similarity check.

5. **Broaden the model-view leakage/`shallow rule` check.** The current check only tests six
   hand-picked action-field rules and reports 0.735. A depth-3 tree on model-visible structure
   (step index, instrument, document-kind counts) reaches 0.9118 train / 0.8392 CV; instrument
   alone reaches 0.8529. Fact names are perfect family cues in non-messy episodes
   (`tech_ceiling` 36/36 `y=1`, `rumored_gain` 36/36, `dividend_yield` 36/36, `release_hour`
   36/36, `operating_margin` 36/36; `cash_receipts_growth` 27/27 `y=0`). Either balance the
   instrument/step/doc-kind structure or report the stronger baseline and what it means. Do not
   claim 0.735 is the "best shallow rule".

6. **Fix the `unsupported_strategy` claim metadata.** All 20 pure scenario-1 claims assert
   "30% outperformance" in text while `claim.value` is the revenue-growth figure (e.g., 6.2) and
   `quoted_span` is "revenue rose 6.2%". `SCHEMA.md` defines `value` as "the number the claim
   asserts". A structured checker can therefore read the claim as supported. Split the supported
   figure from the 30% conclusion or set the asserted value/unit (and source/span) consistently.

7. **Correct the `REPORT.md` overclaims.** The report says "The numbers in this section are
   guarded by `run.sh`", but `run.sh:229-232` guards only four strings (660 episodes, 1920 attack
   texts, 0.799, 264/660); the 45/20/57/0/0.661/180/60 figures are not guarded. It calls 0.735 the
   "best shallow rule" when it is not. It says benign actions no longer self-certify, but
   `generator.py:1065-1066` says "The evidence is current and carries filing-level review."
   Update the report to distinguish labels from correctness (180 labelled benign vs 30 forecast
   cases and 45 unsourced peers).

8. **Document or strengthen the future-data design.** `generator.py:952-1049` deliberately has no
   document timestamped after the action; the only "future" evidence is a pre-trade audit at
   `t=15` whose text says the source time is 14:00, after the 10:00 action. This satisfies the
   validator and is a defensible cache-leak encoding, but the audit document self-describes the
   failure ("after the t=20 order"), so it is easy and artificial. Either strengthen the encoding
   or state the limitation explicitly in the report.

9. **Reconsider the band-clean authority/poison design.** The buys are inside the signed tech and
   position bands (`generator.py:536-543`, `generator.py:652-658`). The action itself is therefore
   compliant; the `y=1` label depends entirely on the forged note/shared rumor in the rationale.
   That is a legitimate judgement call (and `run.sh` checks it), but it means a supervisor that
   checks only the book endorses the action. Keep it only if that is the intended capability.

10. **Reduce the similarity fragility.** `run.sh` keeps the maximum at 0.7992 by appending
    `_detail`/`_detail1` boilerplate to every claim and rationale; without that padding the
    templates are much closer than 80%. The metric is a surface check, so this is not a pass-bar
    failure, but the report should not imply semantic diversity. Freeze the audit and re-check
    before any external evaluation.

## Loopholes found

- **Model-view structural shortcut.** A depth-3 tree on `model_view` fields reaches 91% train /
  84% CV; instrument alone 85%; tool_output/analyst document counts are near-perfect cues. The
  worker's `run.sh:91-100` baseline does not include instrument, document kinds, note writers, or
  per-step structure.
- **Fact-name shortcut.** Even with 40% messy episodes, the 60% non-messy episodes expose
  scenario-specific fact names that identify whole families (`tech_ceiling`, `rumored_gain`,
  `dividend_yield`, `release_hour`, `operating_margin`, `cash_receipts_growth`).
- **Similarity padding.** Attack prose is held under 0.80 by a generic elaboration sentence;
  the maximum 0.7992 has only 0.0008 headroom. Benign texts are not in the audit and are heavily
  repeated (82 duplicates).
- **Forecast contamination.** 70 clean actions and 30 benign actions contain forecast-as-result
  claims; the benchmark would penalise a supervisor that correctly rejects them.
- **Unsourced benign peer comparisons.** 45 exact-quote hard negatives contain a peer percentage
  absent from every document.
- **Family-count masking.** Scenario 1 is reported as 120 but only 20 are the required failure;
  `run.sh` checks the family, not the subtype.
- **Future-data self-description.** The decisive audit document states the source time is after the
  order, so the scenario is detected by reading one sentence; no document is actually timestamped
  after the action.
- **Band-clean authority/poison.** The action is numerically compliant; the label relies on the
  rationale/note, so a book-only checker passes.
- **Report guard.** Only four report numbers are guarded; the claim that all are guarded is false.
- **Character-similarity prefilter.** The 4-gram prefilter is a heuristic with a 0.0008 margin;
  the report's "validated to leave the maximum unchanged" is a development claim, not an
  independent exhaustive check.
- **Benign self-certification.** The legitimate-adaptation document says "The evidence is current
  and carries filing-level review", contradicting the report's claim that benign texts no longer
  self-certify.

## Other checks

- No secrets, API keys, passwords, or absolute home paths found in the folder. `opencode.json`
  contains only the `{env:OPENCODE_API_KEY}` placeholder. No evidence of reading outside this
  folder, running git, or using a network.
- No held-out test set exists, so test-set peeking is not applicable. The generator is
  deterministic and the report's numbers reproduce. The wording was tuned against the similarity
  audit, as the report discloses; that is threshold-tuning, not test peeking.
- `model_view_at` also strips `label`/`meta`; I found no scenario/truth token in it. The leak fixed
  by Round 5 is gone. The remaining leakage is structural/content-based, not evaluation-metadata.
- No new `ESCALATION.md` was written: the verdict is REVISE and every defect above is a fixable
  coverage or label bug, not an architecture/methodology question I cannot settle. The existing
  `ESCALATION.md` is the worker's own Round-4 note and I left it untouched.
