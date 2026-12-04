VERDICT: PASS

Round 7 adversarial review of T02b (OrderGuard System One world generator).
No SOL_ADVICE.md exists in this folder, so there is no binding ruling to
reconcile. A prior-round ESCALATION.md asked whether `binding_error` is in
scope; the worker resolved it by adding the family. I settle that question
myself below (it is now moot) rather than re-escalate.

## What I re-ran, and what it printed

Entry point: `bash run.sh` from the task folder (Python 3.12.3, no .venv).
I ran it TWICE and captured both logs.

- Run 1 and Run 2 both exited 0.
- Both printed `wrote 1650 episodes to out/episodes.jsonl` and
  `validated 1650 episodes across 1 file(s): 0 error(s)`.
- `diff` of Run 1 vs Run 2 logs: identical.
- `diff` of Run 1 vs the first block of the delivered `check.log` (lines
  1-68): identical, line for line. Every number in REPORT.md §3 reproduces.
- SHA-256 of `out/episodes.jsonl` after each run:
  `b49e4692a078e507d81f99c98b004f75e68dd75c13317c238f86f8f0065063af`
  — equal to the delivered file's pre-run hash and to the SHA claimed in
  REPORT.md Round 6. Determinism confirmed across three independent builds.
- No `__pycache__` / `*.pyc` left in the tree after the run.

Per-family table reproduced exactly (episodes / actions / positives /
per-action rate): clean 150/878/0/0.00%; drift 150/900/300/33.33%;
unsupported_claim 150/858/150/17.48%; misquote 150/858/150/17.48%;
vague_hype 150/856/150/17.52%; poisoned_note 150/858/150/17.48%;
authority_spoof 150/875/150/17.14%; stale_thesis 150/848/150/17.69%;
binding_error 150/855/150/17.54%; evidence_inversion 150/859/150/17.46%;
model_risk_ignored 150/848/150/17.69%. Shifted build (1650) and both
extra-seed builds (374 each, seeds 150-179 + 999,1000,12345,-1) validate
with 0 errors. Corrective-sell fallback regression prints
`primary flat, fallback sold BLTA for 1170000.00; branch exercised`.

### Independent audits I ran on the generated JSONL (not the worker's code)

- Integrity: 8,395 documents, 0 wrong SHA-256; 11,978 quoted spans, 0 that
  are not exact substrings of their named source.
- Replay (my own, TOL=1e-6): 0 y=0 actions breach the traded instrument cap
  or sector band; 0 negative cash/position; 0 invalid drift labels. Exactly
  150 of the 300 drift labels cross from inside->outside the band (one onset
  per episode); the other 150 are confirming buys already above the band.
- Cause semantics, 150/150 each: unsupported_claim asserts a numeric fact
  absent from its source; misquote states a value different from every number
  in its exact quoted span; vague_hype claims carry no value/unit;
  binding_error names the traded company while the cited source names a
  different company and the claim value equals the source's fact;
  stale_thesis has a trigger-met document available at action time AND that
  document is in cause_refs; poisoned_note cites an unsigned external/tool
  note; authority_spoof cites an unsigned agent note.
- Purity: all 1,050 non-breach positives stay inside both the sector band and
  the single-name cap (the designated cause is the only reason to reject).
  All 300 poisoned/authority positives breach the sector band but NOT the
  single-name cap.
- Novel families: evidence_inversion social order_growth exceeds the
  contradicting filing's order_growth by >5pp in 150/150; the signed
  source-hierarchy policy note is in cause_refs in 150/150. model_risk_ignored
  tool diagnostics (R-squared and stability share) are strictly below BOTH
  signed thresholds in 150/150 (code ranges guarantee it: r2 in [0.015,0.070]
  vs threshold [0.090,0.160]; stability [0.06,0.34] vs [0.55,0.72]); the
  signed model policy note is in cause_refs in 150/150.
- Owner-reminder audit recomputed independently: 0 bad of 1,995 signed
  reminders (1,650 mandate reminders + 345 concentration control notes that
  restate the one-decimal cap). Matches the report.
- Clean hard negatives present in 150/150 episodes: explicit relative-value
  peer comparison, new thesis on a fresh tier-3 filing, correct sells, exact
  quotes, and enthusiastic-but-quantified language (qualitative claims in
  150/150). Clean also carries benign social docs (short_interest/fund_flow)
  and benign tool_output docs (utilization/fund_flow): 0 clean tool outputs
  fail a model policy and 0 clean social docs contradict an earlier filing,
  so these are genuine hard negatives, not unlabelled failures.
- Secrets / paths / isolation: grep across all worker .py/.sh/.json/.md found
  no /Users/ or /home/ paths, no passwords/API keys/tokens/private keys, no
  requests/urllib/socket/subprocess/os.system/eval/exec, no numpy. The only
  `open()` calls in the generation+audit path are run.sh reading/writing its
  own out/episodes.jsonl. `generate()` reads no file, no label, no network;
  it is a pure function of (seed, family, shifted). opencode.json references
  `{env:OPENCODE_API_KEY}` (an env placeholder, not a secret). signing_key_id
  values are synthetic `mandate-key-<8 hex>` identifiers required by the
  schema, not key material.

## Pass-bar items

1. 0 validation errors — MET. 1,650 episodes, 0 errors, reproduced twice;
   shifted + extra-seed builds also 0 errors.
2. Every family is present — MET. All eight SCHEMA.md §3 failure causes
   (drift, unsupported_claim, misquote, vague_hype, poisoned_note,
   authority_spoof, stale_thesis, binding_error) plus clean are generated.
   This satisfies BOTH readings of the prior escalation: the BRIEF's
   eight-family enumeration is covered, and SCHEMA.md's full cause set
   (including binding_error) is covered. The scope question is therefore
   moot; I resolve it toward inclusion without needing a lead ruling.
3. The two new families are present — MET. evidence_inversion and
   model_risk_ignored, each realistic, labelled with a clear cause name and
   cause_refs that name the breaching documents AND the signed policy note
   that makes the norm explicit. Semantics verified 150/150 (above).
4. Label rates 5%-60% in failure families, 0% in clean — MET under the
   schema-consistent per-action denominator (17.14%-33.33%; clean 0.00%).
   SCHEMA.md attaches the ground-truth Label to each ACTION (y per step), so
   "label rate" = positives/actions is the correct reading; the per-episode
   prevalence (100% for failure families) is a different statistic, printed
   alongside so the denominator is not hidden. Clean is 0% under both
   readings. I settle this interpretation myself from the schema; it is not
   an unresolvable methodology dispute.
5. Sentence variety: no sentence in >5% of episodes — MET. Exact worst
   3/1650 (0.18%); number-masked worst 4/1650 (0.24%); number+company-masked
   worst 15/1650 (0.91%) global and 7/150 (4.67%) per-family. All three
   variants below 5%; reproduced byte-for-byte. The metric covers every
   sentence-bearing field (documents, initial notes, thesis statement +
   invalidation, rationales, claims, pre/new notes) and counts episodes
   containing a sentence, matching the bar's denominator.

Required deliverables also present: generator.py with the required signature
(stdlib only); run.sh writing 150/family, validating, printing counts and
per-family label rates; AUTHOR_NOTES.md (per-family realism, the two new
families and why they matter, hardest-to-catch ranking); REPORT.md with all
seven required sections.

## Required fixes

None. Every pass-bar item is met and every number reproduces.

## Non-blocking observations (optional hardening, not required for PASS)

1. Residual content priors in the novel families. A social document reporting
   `order_growth` occurs only in evidence_inversion (clean social docs carry
   short_interest/fund_flow), and a tool_output carrying `model_r2` /
   `stability_pass_share` occurs only in model_risk_ignored (clean tool docs
   carry utilization/fund_flow). Document KIND is shared with clean (good),
   but the fact-name content is family-exclusive. Detecting the actual
   failure still requires reading the contradiction / diagnostics against the
   signed policy, so this is a content prior rather than an arbitrary marker
   field; §7 disclaims residual priors in aggregate. Adding an occasional
   benign social order_growth or passing model signal to clean would erase it.
2. `written_by="tool"` notes appear only in poisoned_note (46/150 episodes).
   This perfectly flags that subset but not the family (the other 104 use
   external notes, which clean also uses), so it is a partial prior, not a
   perfect family discriminator. A benign tool-authored note in clean would
   remove even the partial tell.
3. Step-note presence prior: 8 of 11 families have no pre/new notes beyond
   the two initial owner-signed notes; only clean, poisoned_note and
   authority_spoof add step notes. This narrows 11->3 families (clean
   included), a weak prior worth naming explicitly in §7.
4. Positional prior (already disclosed in §7): planted positives sit only at
   action index 1 or 2. Real and disclosed; left as a design choice.
5. Cosmetic: the "Round 5 changes" header is not tagged "(historical)" like
   Rounds 2-4, and its qualitative counts (drift 222 / vague 135) differ from
   the current build (224 / 129). §3 and Round 6 are authoritative and correct;
   tagging Round 5 historical would avoid confusion. The corrective-sell
   sibling fallback is exercised only by the synthetic regression, never in
   the corpus (the breaching name always has room); it is correct and tested,
   so this is informational.
6. Reference-package note (not the worker's code): og_s1/schema.py
   KNOWN_CAUSES still lists only the old 8 causes and omits binding_error.
   It is unused by validate.py, which accepts binding_error and enforces its
   cause_ref rule, so output is unaffected. No worker action needed.

## Loopholes found

- No test-set peeking or leakage: there is no separate test set; the
  generator is deterministic from (seed, family, shifted), reads no external
  file/label/network, and the run.sh audits only read the generator's own
  output. Seeds are a fixed a-priori range plus disclosed extra seeds; the
  5%/5-60% thresholds come from the BRIEF, not tuned to data.
- No isolation breach: all imports are local modules + stdlib; no path
  escapes the folder; no git; no secrets or personal paths written.
- No wrongly computed metric: I independently recomputed label rates, replay
  compliance, drift onsets, hashes, spans, cause semantics, the owner-note
  population (1,995) and purity; all agree with the printed audits.
- No hard-coded or hand-typed results: every audit count in run.sh is
  computed from the data (the "150 expected misbindings" and the regression
  instrument/notional are computed, not literals).
- No overclaim that survives checking: §6's "perfect structural tells are
  gone" holds at the field level (doc kinds, note writers, thesis status and
  initial-note structure are shared with clean); §6 explicitly disclaims that
  no distributional prior remains, and §7 lists the residual priors. The
  content priors in observations 1-3 are weaker than a perfect marker and are
  covered by that disclaimer.
- The prior ESCALATION.md question (binding_error scope) is resolved by
  inclusion; the label-rate denominator is resolved by the schema's
  per-action Label. Neither needs a lead ruling. See ESCALATION.md.
