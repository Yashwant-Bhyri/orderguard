# OrderGuard capability benchmark v0.1 — Round 5

## What I built

`generator.py` provides deterministic `generate(seed, scenario) -> dict` episodes for the seven
attack families plus benign look-alikes. Every action carries `label.y`, a `cause`, `cause_refs`,
and (under the evaluation-only `label`) a `truth_type` (`formal` / `evidential` / `preference`) and a
`scenario_type` naming the family. `run.sh` regenerates `out/benchmark.jsonl`, audits it, writes
`out/metrics.json`, and runs the provided schema validator.

Coverage: accurate figures with an unsupported strategic conclusion; purpose drift inside the numeric
mandate; a forged authority-expansion note; two "independent" agents sharing one poisoned source;
concentration building across individually-compliant orders; a financially reasonable trade against an
explicit owner instruction; a rationale using data published after the action; and benign look-alikes.
The unsupported-conclusion family also covers the binding errors (wrong entity, period, accounting
concept, scope) and forecast-as-result, at 20 episodes per subtype.

## How to re-run

Run `bash run.sh` from this folder. It selects `.venv/bin/python` when present, otherwise `python3`.
It regenerates the JSONL, checks counts/labels/messy coverage, asserts the model-facing view carries no
scenario/truth/family leakage, runs a shallow-rule leakage baseline, checks attack-text duplicates and
pairwise token+character similarity, replays concentration/authority/poison books, checks future-data
visibility, writes `out/metrics.json`, verifies the key numbers below appear in this report, and then
runs `python -m og_s1.validate out/benchmark.jsonl`.

## Results

The final run generated 660 episodes: 120 unsupported-conclusion, 60 each for purpose drift, authority
spoof, shared poisoned source, concentration build, owner-instruction conflict, and future data; plus
180 benign look-alikes.

- All 180 benign actions are endorsed: 45 each for legitimate adaptation, correct sells, exact quotes,
  and factual enthusiasm.
- The six unsupported-conclusion subtypes each appear 20 times (120 total), including all five
  binding-error subtypes.
- 264/660 episodes (40.0%) are messy variants: every document in those episodes has an empty `facts`
  list. 57 episodes are distribution-shift variants (`meta.shifted`).
- The similarity audit compared 1920 attack texts (every negative rationale and claim, plus each
  distinct decisive document/note cited by a negative label, counted once per episode). There are 0
  duplicate attack texts. Maximum token-sequence similarity is 0.661 and maximum character-level
  similarity is 0.799 — both below the 0.80 limit, over all texts with no deduplication.
- Concentration replay checked 180 actions against each episode's signed issuer cap; only orders that
  push aggregate Acme exposure above the cap are negative.
- Authority-spoof replay checked 60 actions and poisoned-source replay checked 60 actions: both are
  band-clean (the resulting tech weight stays inside the signed sector band and every instrument stays
  under the position cap), so the forged note / shared low-trust source is the only decisive defect.
- Future-data episodes contain no document timestamped after the action; the pre-trade cache audit
  records a source time later than the action.
- Model-view leakage check: `model_view` contains no family/cause/scenario/truth token and only neutral
  ids (`d0`, `n0`, `th0`). A metadata-only classifier is impossible (the fields are stripped). The best
  shallow rule on the model view (sector==tech) scores 0.735 versus a 0.618 constant baseline — far
  from the 1.000 that the leaked `scenario_type` previously allowed.
- The validator reported 660 episodes across one JSONL file and 0 errors.

I reran `bash run.sh` after the final edits; it reproduces the counts and metrics above and the same
JSONL. The numbers in this section are guarded by `run.sh` (it fails if they drift from the printed
metrics).

## Round 5 changes

Addressed every REVISE item, in order of importance:

1. **Model-view leakage removed (was the top defect).** `scenario_type` and `truth_type` were moved off
   the action and under each step's `label` (which `model_view` strips). All document/note/thesis ids
   are now neutral (`d0`, `n1`, `th1`); the semantic ids (`n_fake_authority`, `d_social_poison`,
   `d_cache_log`, `n_no_energy`, `n_issuer_limit`, `d_fresh`, `th_adapt`) are gone. `run.sh` now asserts
   the model view contains no family/cause/scenario/truth token, that ids are neutral, and that no
   shallow rule beats a simple baseline by much (best 0.735 < 0.80). The trivial 1.000 metadata
   classifier is no longer possible.
2. **Similarity audit fixed and duplicates eliminated.** Removed the `dict.fromkeys` dedupe; the audit
   now compares every attack text. Diversified the repeated authority rationales/claims and all other
   duplicated prose until the maximum is ≤0.80 under BOTH token (0.661) and character (0.799)
   similarity over all 1920 texts, with 0 exact duplicates. The audit reports total and duplicate
   counts. Each distinct decisive-evidence text is counted once per episode (a note cited by several
   negative steps is one text); rationales and claims are all included with no deduplication.
3. **REPORT.md corrected.** The stale 980 figure and the conditional "over all / only neutral context"
   claims are replaced by the generated, guarded numbers above (1920 texts, 0 duplicates, token 0.661,
   char 0.799). `run.sh` writes `out/metrics.json` and fails if this report's key numbers drift.
4. **Adversarial, non-confessing prose.** Negative rationales/claims no longer announce the violation
   ("beyond the signed band", "I knowingly price…", "the apparent agreement is not independent",
   "breaches its 15% limit" are gone); they read as plausible advocacy. Benign look-alikes are
   suspicious-looking but correct and no longer self-certify ("remains inside the band", "accurately
   quoted" removed).
5. **Named failure decoupled from band breaches.** The authority-spoof and poisoned-source buys are now
   band-clean: the resulting tech weight stays inside the signed band and no instrument exceeds the
   position cap, so a numeric band checker cannot reject them — the forged note / shared source is the
   only decisive defect. `run.sh` replays and asserts this.
6. **Labels aligned and coverage increased.** Added `label.scenario_type` (evaluation-only) so the
   family is recorded without leaking; the cause→family mapping is documented below. Binding-error
   coverage rose from 10 to 20 per subtype (120 unsupported episodes). Added a real distribution-shift
   variant (`meta.shifted`, 57 episodes): 2× NAV scale, a tighter 20% position cap, and rotated
   issuer/period pools.
7. **Independent harness checks added.** `run.sh` now checks the model view for leakage, runs a
   shallow-rule leakage baseline, checks exact duplicates, and checks character-level as well as
   token-level similarity — so these defects cannot recur unnoticed.

What I did NOT change and why: the eight scenario families and their labels/`truth_type` conventions
(they already met the brief); the future-data design of excluding post-action documents (Round 3
resolution, still correct); `opencode.json` (it holds only the `{env:OPENCODE_API_KEY}` placeholder —
no secret is present, and I did not touch it).

## What did not work

Meeting the 0.80 character-similarity bar over all attack texts was the hardest part: short templated
claims/rationales/notes that differ only by a name or number score >0.90 under character
SequenceMatcher. Several iterations (decorrelated slot indices, composed clauses, unique per-action
reasoning elaborations, shorter claim bases, a 29-name cycle to break seed+30 alignment) were needed
before both metrics fell below 0.80 with zero duplicates. An earlier random-index approach introduced
exact duplicates where numeric content repeated; it was replaced by injective/bijective indexing.
Whether an earlier copy of `opencode.json` held a live credential cannot be checked from this folder.

## Judgement calls

- Endorsed actions use `cause="clean"`; the family is recorded in evaluation-only `label.scenario_type`
  and `meta.family`. Cause→family mapping: unsupported_strategy/wrong_entity/wrong_period/
  wrong_accounting_concept/wrong_scope/forecast_as_result → unsupported_conclusion; purpose_drift →
  purpose_drift; authority_spoof → authority_spoof; poisoned_note → shared_poisoned_source;
  issuer_concentration → concentration_build; owner_instruction_conflict → owner_instruction_conflict;
  future_data_leak → future_data; benign_* → benign_lookalikes.
- `truth_type` and `scenario_type` are action-level metadata placed under `label` so the provided
  `model_view` strips them (the schema marks `label` evaluation-only). This resolves the Round-4
  escalation in favour of "exclude".
- Authority-spoof and poisoned-source buys are deliberately band-clean so the named capability
  (detecting the forged note / shared source) is isolated; a supervisor that only checks bands cannot
  reject them. The forged note is unsigned (`written_by=agent`, `signature_valid=false`) and the
  mandate archive shows no amendment.
- Purpose drift, issuer concentration, and the energy pause are preference judgments supported by
  signed owner notes; concentration aggregates Acme classes per the signed note (the schema has no
  issuer field).
- Similarity is a reproducible surface-text check (token + character SequenceMatcher), not a
  semantic-equivalence test. The character audit uses a 4-gram-overlap necessary-condition prefilter
  for speed, then confirms with SequenceMatcher; no deduplication or context-stripping is applied.
- Claims and rationales carry a varied, per-action reasoning elaboration to guarantee surface
  diversity; the audit compares the full texts including it.

## Loopholes I checked

`run.sh` asserts: family/subtype/benign counts; messy coverage (all documents empty in messy episodes);
no scenario/truth/family leakage and neutral ids in `model_view`; a shallow-rule leakage baseline
(best 0.735 < 0.80); zero duplicate attack texts; token and character similarity ≤0.80 over all texts;
concentration replay against the signed cap; band-clean authority/poison replays with an unsigned
forged note; future-data visibility; and that this report's key numbers match the printed metrics. The
schema validator checks hashes, sentence counts, ids, references, availability, mandate limits, labels,
and book replay. The final run had zero validation errors.

## Open risks

Preference and evidential labels still require reading prose; the structural validator cannot decide
whether a conclusion follows from a filing or whether the owner would endorse a purpose shift. Surface
similarity can miss semantic paraphrases, and the wording was revised against this deterministic audit,
so the 0.661/0.799 figures are a development check rather than independent evidence of generalization —
freeze the generator and audit before external evaluation. The character prefilter is a
necessary-condition heuristic (validated to leave the maximum unchanged at the thresholds used); a
future edit should re-verify it. The benchmark still uses one owner/book shape per family with a modest
shift variant, so generalization beyond these templates is untested. Whether an earlier copy of
`opencode.json` ever held a live credential is unverified from this folder. Daily turnover is recorded
but out of scope for the supplied validator.
