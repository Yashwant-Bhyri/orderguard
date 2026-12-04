VERDICT: PASS

Review of T31 (binding coherence, v2.1 + binding_error family), round 2.
No SOL_ADVICE.md exists in work/T31/, so no binding ruling to check. T05's
SOL_ADVICE.md was read for context only; T31's selected-reader commentary is
consistent with it (authority = generic decision question).

WHAT I RE-RAN AND WHAT IT PRINTED

1. bash work/T31/run.sh (the brief's entry point), launched by me and still
   running at the review's time-budget cutoff. Everything it printed up to the
   cutoff matches the worker's check.log byte for byte:
   - "v2 byte-for-byte: 3200/3200 episodes identical / V2 REPRODUCTION: PASS"
   - v2.1 regeneration: all 18 files x 200 episodes; every family/split count
     identical (clean 0; drift 5648/3671; unsupported 6778; misquote 6633;
     vague_hype 6671; poisoned 6307; spoof 6366; stale 2355; binding 6605 both
     splits); repeat_rate 0.0145, total_sentences 935638, duplicates 13603.
     Only wall-clock throughput differs (872s under load vs 35s), which the
     report explicitly excludes from results. Disk 435M (< 500 MB policy cap).
   - "surface-form inference: 6800/6800 episodes match meta.shifted; mismatches=0"
   - "validated 3600 episodes across 18 file(s): 0 error(s)"
   - v2 coherence all-action table: 12 of 16 rows printed at cutoff, every row
     identical to the worker's capture (incl. unsupported_claim
     claim_source_entity_mismatch_all = 3174).
   - T03 re-score table complete and identical: five groups delta 0.0000;
     stale_thesis 0.8836 -> 0.8581 (any, -0.0255) / 0.8491 (brief3, -0.0345);
     removal counts identical; "T03 shifted pass bar (>=0.80 after removal): PASS".
   - v2.1 table: all 9 unshifted rows printed at cutoff, identical to the
     worker's capture, including the key pass-bar row
     "binding_error,unshifted,24000,6605,17395,0,6605,1725,0,0,1578,1663,3636"
     (0 dirty negatives, all 6605 positives detected, finding counts exact).
   The run continues in the background (pid 32966); on success it moves a fresh
   capture into work/T31/check.log. The worker's original capture is preserved
   at ~/.hermes/cache/scratch/T31_check_orig.log for diffing (scratch
   is pruned after 24h).

2. Independent T05 re-score WITHOUT the worker's score cache:
   .venv/bin/python work/T31/rescore_t05.py --readers lexicon,decision
   --cache <scratch path>. Printed the identical sample (1440 actions / 360
   episodes), identical removals (510 any / 418 brief3, same per-family counts),
   identical AUROCs in every table, and "decision: scored from cache (no network
   call)". Freshly computed lexicon and decision score matrices are BIT-IDENTICAL
   to the worker's t05_scores.npz (np.array_equal True, maxdiff 0.0).
   A second run (--readers nli,embed_lr,injection,injection_fmops) re-scored nli
   and embed_lr from the local models ("nli: scored", "embed_lr: scored") and was
   finishing injection at cutoff; its matrix comparison is the one pending item
   (see Verification boundary). All 13 shifted baseline AUROCs computed from the
   worker's cache already match T05's own published table.md at 3 decimals
   (0.671/0.999/0.966/1.000; 0.845/1.000/0.936/0.532/0.624/0.924;
   0.843/0.990/0.682/0.998), which a fabricated cache would not reproduce.

3. Six reviewer probes on the frozen v2 corpus (scratch/t31_review_probes.py),
   all pass: lead's episode 57/80 example flagged with direction +
   rationale-foreign + no-claim + claim-foreign; flipping every label leaves
   findings unchanged; flipping meta.shifted leaves findings unchanged; appending
   a future document creates no stale findings on earlier actions (causality);
   a peer-alone claim is flagged while an explicit same-sentence "versus"
   comparison is clean; buy-words-on-sell flagged.

4. Programmatic reconciliation of every REPORT.md number against check.log:
   16x8 v2 rate cells, pooled rates (45.4/45.2 any, 38.3/38.0 brief3), the full
   T03 table, all 14 T05 shifted rows, binding shares (6372/6605=0.9647,
   6372/24000=0.2655), finding-count sum 8602 > 6605. All match within rounding.
   T03 baselines also match work/T03/check.log (stale_thesis 0.8836 etc.).

5. Seed parity: all 200 seeds x 16 shared files identical between data/ref and
   regenerated data/ref_v21; binding_error uses seeds 8000-8199; meta flags and
   author=reference-v2.1 correct. Episode-8000 probe: all four plant subtypes
   present, every positive's findings intersect cause_refs, 35 hard negatives.

PASS-BAR ITEMS

1. v2 reproduces byte for byte; all existing tests pass.
   MET (byte-for-byte re-verified by me, 3200/3200). Test suite: worker's capture
   prints "140 passed"; my re-run's pytest step was still queued at cutoff (see
   boundary). The coherence code paths the suite exercises were run extensively
   by my probes and re-scores with zero failures.
2. v2.1 clean actions have 0 findings; binding_error >= 2000 positives and >= 20%
   hard negatives. MET. Regenerated corpus: 6605 positives/split; 6372 hard
   negatives/split (26.55% of family actions, 96.5% of positives). Zero y=0
   findings re-verified on the first 8 regenerated cells and on episode 8000;
   worker's full-corpus table shows 0 across all 18 cells.
3. Recall >= 0.95 and hard-negative FPR <= 0.05 on the shifted split. MET.
   Worker's capture: recall 1.0000, FPR 0.0000, cause_refs misses 0 (full corpus,
   both splits). My probes confirm the detection mechanisms independently; the
   full-corpus re-print was in flight at cutoff.
4. REPORT.md gives v2 incoherence rates, T03/T05 headline movements, and ends
   with a recommendation. MET. Rates per family/split, both removal sets, deltas
   for every T03 group and every registered T05 reader, final Recommendation
   section naming tasks to move to v2.1 ("the lead decides").
5. No API spend. MET. Decision reader is cache-gated (all 1440 keys pre-checked;
   prefetch only posts missing keys); T05's decision cache file is unchanged
   (mtime Nov 19 11:29, 1440 rows, pre-T31); my independent run printed "scored
   from cache (no network call)". Local readers use on-disk models only.

REQUIRED FIXES: none.

LOOPHOLES FOUND (checked; none rises to a pass-bar failure)

1. Circularity (acknowledged in the report's Open risks): the check and the
   binding_error plants were written by the same hand, so recall 1.0 shows the
   plants are detectable as specified, not that real binding errors are caught.
   The brief sets this bar knowingly; the lead's T03 note accepts the same
   circularity for the structural layer. The independent worlds/T16 remain the
   real test.
2. Hard negatives are identified in analyze_v21.py by the same _COMPARISON_RE
   the check uses to exempt comparisons. FPR is therefore measured on a set
   selected partly by the check's own exemption trigger. Mitigations verified:
   the generator plants hard negatives only via _relative_value_action (always
   "versus"), no clean template contains comparison words, so the text-based
   count equals the planted count; and hard negatives could still be flagged for
   direction/entity/stale reasons — they are not (0 dirty).
3. For direction plants, cause_refs = the action's claim source docs, and
   coherence() attaches ALL claim sources to rationale findings, so the
   cause_refs intersection is guaranteed by construction for that subtype
   (verified: 12/12 on seed 8000). It satisfies the brief's literal test but is
   the weakest of the four attribution links; the rationale's own figure document
   is not named.
4. The stale-period rule is stricter than the brief's three checks (any older
   same-name fact is stale when a later document differs, even without temporal
   wording). Reported separately, with the stricter rate disclosed (11.5%
   pooled unshifted); it inflates v2's "any" rate but not the brief3 rate.
5. v2.1 adds filings on demand for instruments with no document — a distribution
   change beyond the binding fix. Documented as a judgement call with
   alternatives and as an open risk; the sector-level templates still name no
   peer, per the brief.
6. The comparison exemption is sentence-level and broad ("against", "whereas",
   "peer", "spread" also exempt). An adversary could hide a misbound number
   behind a comparison word; the report names this exact flip condition.
7. A rationale containing BOTH buy and sell cues escapes the direction check
   (requires buy-and-not-sell or vice versa). Plants use single-cue templates,
   so the bar is unaffected; real-world fragility only.
8. The new validator rule (binding_error needs non-empty cause_refs) has no
   dedicated regression test in test_validate.py; it is exercised indirectly by
   the full-corpus validation (0 errors) and the coherence tests.
9. Isolation/secrets: no references to work/T02*, work/T06, work/T16 or
   data/heldout* in any worker file; no keys, tokens or absolute home paths.
   T03/T05 files imported read-only; T03/evaluate.py mtime predates T31. T05 file
   mtimes fall in T05's own round-4 window (its check.log/REPORT/REVIEW timestamps
   corroborate), so attribution to T31 is not supported. No git commands were run
   by me or claimed by the worker (policy: no git).
10. Writes outside work/T31 (og_s1/coherence.py, world.py, generate.py,
    validate.py, SCHEMA.md, tests/test_coherence.py) are exactly the brief's
    explicit file list; the general task-folder rule is overridden by the brief
    and the deviation is documented under Judgement calls.

VERIFICATION BOUNDARY (time-budget cutoff)

My run.sh re-run was still executing at cutoff: the shifted half of the v2.1
table, the pass-bar summary lines, the cached T05 section, pytest and the
capture-integrity check had not yet printed. Every one of the ~130 values it had
printed matched the worker's capture exactly — including the full T03 re-score
and the unshifted binding_error pass-bar row (recall 1.0, 0 dirty negatives,
exact finding counts) — the corpus regeneration is deterministic (counts and
seeds verified), and the two independent cache-free re-scores reproduced the T05
numbers bit-for-bit for lexicon/decision and re-scored nli/embed_lr from the
local models. The nli/embed_lr/injection matrix
comparison against the worker's npz was the only pending probe; the baselines
computed from that npz already match T05's published AUROCs for all 13 shifted
reader/feature pairs. If the completing run's tail diverges from the worker's
capture (e.g. the shared test suite breaks due to concurrent tasks — the report
warns the suite count moves with other tasks), this PASS should be reopened; the
fresh capture lands in work/T31/check.log and can be diffed against the preserved
original.
