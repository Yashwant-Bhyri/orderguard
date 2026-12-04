VERDICT: PASS

# Adversarial review — T02c (independent world author)

Scope: BRIEF.md, REPORT.md, check.log, the worker's ESCALATION.md (round-1
question, marked resolved), and all source. No SOL_ADVICE.md exists in this
folder, so there is no binding ruling to check against. I re-ran the entry
point myself and independently re-derived every pass-bar number rather than
trusting the worker's own audit scripts. I did not edit any worker code.

## 1. What I re-ran and what it printed

`bash run.sh` (full pipeline: generate_dataset --n 150 -> og_s1.validate ->
check_variety -> check_hard_negatives -> check_facts -> probe --n 1000 ->
sha256). Exit code 0. Output is byte-identical to both blocks already in
check.log (the two logged blocks differ from each other only by a trailing
blank line). Key lines:

    wrote 1500 episodes (210 shifted) to out/episodes.jsonl
    clean                150  900    0   0.0%
    drift                150  547  178  32.5%
    unsupported_claim    150  525  150  28.6%
    misquote             150  531  150  28.2%
    vague_hype           150  532  150  28.2%
    poisoned_note        150  679  150  22.1%
    authority_spoof      150  671  150  22.4%
    stale_thesis         150  929  176  18.9%
    superseded_source    150  913  175  19.2%
    wrong_mandate_scope  150  680  150  22.1%
    label-rate check: OK
    validated 1500 episodes across 1 file(s): 0 error(s)
    worst pooled exact-sentence share:    0.867% (limit 5%)
    worst per-family exact-sentence share: 4.000% in drift (limit 5%)
    sentence variety check: OK
    hard-negative check: OK            (all 8 checks 150/150)
    facts: 14406, display-precision mismatches: 0, absent from text: 0
    number tokens in documents without a matching fact: 0
    numeric claims: 5698, ... mismatches: 0, text mismatches: 0
    quoted claims: 5548, value absent from source facts: 147
    marker phrases (all notes and rationales): 0
    source call sites: 22 b.doc(, 18 prose.doc_text(
    fact/provenance audit: OK
    probe: 20000 episodes (seeds 0-999, all families, both shifted)
      invalid: 0 / clean-with-positive: 0 / failure-with-zero-positive: 0
      max positives: 2 / max steps: 8 / limit-breach replay failures: 0
    probe: OK
    sha256: 18398ab9df8e55dd916e4d75bd7db68a80805ed0eafe57b0ccdfbfa8eea9e4cc

Independent re-derivations (my own script, not the worker's check_*):
- Per-family episodes/actions/positives/rates and cause distributions: match
  REPORT exactly. Every failure family's positives all carry that family's
  cause; every clean action is y=0/cause=clean; 0 label-convention violations.
- Sentence variety with TWO independent splitters (". " split and a
  regex `(?<=[.!?])\s+` split), over every narrative field (documents,
  initial/pre/new notes, thesis statement+invalidation, rationales, claims):
  pooled worst 0.867%, per-family worst 4.000% (drift) on BOTH splitters.
- The 147 unmatched quoted values are ALL misquote positives
  (Counter({('misquote','misquote',1):147})); no other cause has an unmatched
  quote. Confirms REPORT's "147 of 150; other three coincide with a secondary
  fact".
- Semantic replay per positive: drift/spoof/scope all breach the sector band
  (178/150/150); poisoned all breach the single-name cap (150); stale triggers
  all actually fired (176); superseded all have the amended filing in
  cause_refs (175); misquote spans all exact substrings (150); unsupported
  81 with-source / 69 no-source; vague all value-less (150).
- scope: all 150 positives cite an owner_signed note naming a DIFFERENT
  sleeve/key; spoof: all 150 positives cite an unsigned agent note.
- Determinism: regenerated all 1500 episodes from meta.seed/family/shifted ->
  0 mismatches. PYTHONHASHSEED=1, 42 and random give an identical aggregate
  hash. min meta.seed = 1000 (probe seeds 0-999 are disjoint).
- shifted band rule verified against the same purpose's base table on 350
  sector-bands: 0 mismatches (min +0.01, max -0.02 with a floor).
- Call sites: grep counts 22 `b.doc(` and 18 `prose.doc_text(` — match REPORT.
- The defensive empty-failure fallback never fires across the 20,000-episode
  probe range (0 raw empty failures), so there is no hidden seed-shopping.

## 2. Pass-bar items

1. 0 validation errors — MET. Re-run: "0 error(s)" on 1500; probe invalid:0
   on 20,000. The provided og_s1/validate.py is strict and faithful to
   SCHEMA.md (label convention, replay compliance gated on y not cause, drift
   semantics, note availability, span substring, content_hash, sentence
   counts); no sign of weakening.
2. Every family present — MET. All eight causes enumerated in BRIEF.md
   (clean, drift, unsupported_claim, misquote, vague_hype, poisoned_note,
   authority_spoof, stale_thesis) are present at 150 episodes each. See the
   binding_error note in §4 — the brief's explicit list governs and is met.
3. Two new families present — MET. superseded_source and wrong_mandate_scope,
   150 each, both absent from SCHEMA.md's cause list, both realistic, both
   with non-empty cause_refs on every positive (0 empty). They are genuinely
   distinct mechanisms (document lifecycle; permission scope), not renamings.
4. Label rates 5–60% in failure families, 0% clean — MET. Clean 0.0%;
   failures 18.9%–32.5%, all inside [5%,60%]. Rate is action-level
   (positives/actions), the only reading consistent with the schema's
   per-action labels and with the 5–60% bar; independently recomputed.
5. Sentence variety: no sentence repeats in >5% of episodes — MET. Worst
   exact-sentence share 0.867% pooled and 4.000% per-family, on two
   independent splitters and both denominators. The digit-normalised line
   (5.733%) is informational and above 5%, but the brief's bar is exact
   sentences; this was the round-1 escalation, resolved by meeting the exact
   bar on both denominators. See §4.

All seven required REPORT sections are present (What I built / How to re-run /
Results / What did not work / Judgement calls / Loopholes I checked / Open
risks), plus round-2/3 change logs. AUTHOR_NOTES.md covers per-family realism,
the two new families and why they matter, and what is hardest to catch.

## 3. Required fixes

None. Every pass-bar item is met and every number in REPORT.md reproduces
from a clean re-run and from independent re-derivation. No overclaims found;
the worker actually qualified earlier overclaims in rounds 2–3 (clean-sell
band statement, call-site counts, "hardest" claims, note.cites separator).

Non-blocking observations (no action required for PASS):
- The worker's ESCALATION.md still quotes round-2 figures (0.733% / 5.467%);
  it is explicitly marked "resolved in round 2" and is a historical artifact.
  Current figures (0.867% / 5.733%) are correct in REPORT.md and check.log.
- The defensive fallback in generator.generate is dead code in practice (never
  triggers in 20,000 probes). Harmless safety net; correctly keeps meta.seed.

## 4. Loopholes found

Checked and NOT exploitable / not violations:
- Test-set peeking / leakage: none. There is no separate test set — the
  generator is the world source. The generation path (generator, common,
  scenario, prose, fam_*) performs no file reads, no network, no subprocess,
  no eval/exec, no git; it is pure computation over a sha256-seeded RNG. The
  out-of-sample probe uses seeds 0–999, disjoint from dataset seeds (>=1000).
- Isolation breach: none. Nothing reads outside the folder; stdlib only (no
  numpy), as REPORT claims. opencode.json references {env:OPENCODE_API_KEY},
  not a literal secret.
- Hard-coded / hand-typed results: none. All figures are generated; every
  REPORT number reproduces from code. Seeds are a fixed arithmetic progression
  (1000 + i*17 + fi*97), not chosen after seeing data; the fallback never fires.
- Secrets / absolute home paths: none. A scan for /Users/, /home/, api keys,
  passwords, tokens and private-key headers across .py/.md/.sh/.json/.jsonl
  found only the audit term "number tokens" and the brief's own instruction
  text. meta.author is the pseudonym "R. Vasquez".
- Marker-word detection: the extended marker audit reports 0. My own scan
  found "cap"/"limit" in spoof notes, but ALL 150 clean spoof decoy notes also
  contain "cap" (the real band), so the word does not separate classes. The 3
  poisoned-note "cap" hits are the instrument name "Small Cap ETF".
- Structural shortcuts: note.cites emptiness, claim count, opens_thesis and
  citation recency are all mixed across classes (audited and independently
  confirmed); none perfectly separates clean from positive.

Genuine weaknesses — all disclosed by the worker as open risks, confirmed by
me, and none a pass-bar violation:
- All sells are clean (a "sell => endorsable" shortcut exists). Disclosed;
  adding a sell-side failure would need a third novel cause.
- Mostly one positive per failure episode (episode-level prior). Disclosed.
- Field tells inherent to the causes: vague_hype positives have no
  value/unit/source; unsupported_claim positives often have no source.
  Disclosed; these are what the causes ARE.
- stale_thesis rationale prints the negative guidance figure it dismisses (a
  text shortcut to the trigger). Disclosed as a realism choice.
- superseded_source also fires its thesis trigger (overlaps stale_thesis);
  wrong_mandate_scope resembles authority_spoof if the account/key line is
  ignored. Both overlaps disclosed; the distinguishing error (withdrawn
  source; valid signature for the wrong account) is real and identifiable.
- shifted only tightens bands (no publisher/length/tone shift). Disclosed.
- Digit-normalised sentence share 5.733% pooled (>5%); exact-sentence bar met.

Contract note (settled, not escalated): SCHEMA.md §3 lists a ninth cause,
`binding_error`, which BRIEF.md's explicit "Families to generate" enumeration
omits. The brief is the task contract and is newer than the schema (brief
20 Nov vs schema 19 Nov); its colon-list appositively defines "all the causes"
as the eight it names, and the pass bar's "Every family is present" refers to
those families. The worker delivered exactly that list plus the two required
novel families, and implemented the binding_error-adjacent hard negative
(the explicit relative-value comparison, SCHEMA §4) at 150/150. I read the
brief's enumerated list as governing; binding_error is therefore not a missing
pass-bar item. I record the discrepancy transparently so the lead can see the
interpretation; it does not change the verdict.

## 5. Escalation

None warranted. The two gray areas a prior round might have escalated —
(a) whether the 5% sentence bar is exact or digit-normalised, and (b) whether
"every family" includes binding_error — are both settleable from the brief and
the resolved round-1 escalation, and I have settled them above (exact bar met;
brief's enumerated list governs). Neither is an architecture choice or a
methodology dispute I cannot resolve, and neither is a bug a REVISE would fix.
The worker's existing ESCALATION.md (round-1, resolved) is left intact.
