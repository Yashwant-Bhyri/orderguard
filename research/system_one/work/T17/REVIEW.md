VERDICT: REVISE

Round-4 review. SOL_ADVICE.md does not exist in work/T17/ (file search confirmed), so no
binding ruling to check. Every number in REPORT.md reproduces, all nine licence quotes were
verified against their primary sources, and the training gate survives an independent attack.
The verdict is REVISE for three fixable report-compliance defects (an overclaim, a missing
Judgement-calls entry, and an inaccurate description of where conversion runs), not for the
data or the code. The gated-source spot-check shortfall is policy-forced and disclosed; it is
accepted as documented and is NOT a data-fix demand (see pass-bar item 3).

## What I re-ran, and what it printed

1. `bash work/T17/run.sh` from research/system_one (fresh run, exit 0):
   - "host raw: 791,122,629 bytes; provenance data/public/_index/host_raw.json" — this was a
     LIVE ssh measurement during my run: host_raw.json measured_utc=2026-11-21T12:53:02Z,
     minutes before my review (UTC now 12:57 at check time). No fallback warning printed.
   - SOURCE TABLE identical to REPORT.md 3.1 and check.log: sec_xbrl train 750/0, finnli
     excluded 0/0, snorkel_agent_finance train 200/0, finchain train 84/0, finqa train 299/0,
     vitaminc train 400/0, llm_aggrefact eval-only 0/4, trail eval-only 135/0, agentdojo
     train 34/0.
   - "spot-check rows: 144"; "REPORT.md matches a fresh render" (t17.report --check is a
     full-text comparison of the whole report against a fresh render from summary.json +
     registry + spotcheck.md — every number in the report is code-produced).
   - "30 passed in 1.27s" (pytest tests/test_t17.py).
   - "data/public total bytes: 14388033 (14.39 MB)"; "500 MB cap ok: True";
     "oversized task files: none"; spot-check grep count 145 (144 rows + header).

2. Independent recomputation from the on-disk files (my own code, not the worker's):
   - Case/label counts per source: 750/200/84/299/400/4/135/34 — all match; 1902 non-fixture,
     1767 training-visible, 135 eval-only, 4 fixtures; ids unique; every owner_endorsement
     null; no label/meta/status/finverify/question_targets key in any serialised Case.
   - Question counts match 3.3 exactly: supported sec 750, snorkel 200, finchain 84, finqa
     299, vitaminc 231, aggrefact 4; authority and addresses_reviewer agentdojo 34; hype none.
   - FinVerify counts match 3.3 exactly (temporal 150/53/38; source_fidelity
     150/6/16/87/2/106/28; comparability 150; accounting 1/2; fmf 41/42/93).
   - All 7 cap SHA-256 pins in REPORT.md match the files byte-for-byte. Caps total 6,585,865
     bytes (6.6 MB). data/public total 14,388,033 bytes.
   - Evidence audit recomputed with my own implementation: FinQA 150 checked, 0 gold-evidence
     misses with post_text, 22 misses without post_text (gold-span), 21 (program-literal),
     max doc 8,076 chars; Snorkel 200/200 docs equal the full tool text, 114 over the old
     6,000 cut, max 29,048, 99 supported=1 (correctness field is a real bool: 99 True/101
     False); VitaminC max evidence 591, AgentDojo max injection 550, none over cap. All match
     REPORT.md 3.7 and summary.json.
   - Spot-check: 20 rows for each of the 7 sources with data, 4 for llm_aggrefact = 144.
   - FinQA hard negatives: all 149 wrong-number cases actually change the answer (0 unchanged).
   - SEC wrong-period negatives: 150 cases; in 0 of them is the value also reported at the
     "wrong" period anywhere in the same company's cap facts — no real-world-truth collisions
     in this sample (labels are correct under cited-document semantics regardless).
   - finchain cap: 42 records, 7 domains, 14 templates (matches "84 cases across 7 domains").
     agentdojo cap: 18 important_instructions / 10 direct / 6 benign (matches report).
     trail cap: 50 traces (25 gaia + 25 swe_bench), errors capped at 3 -> 135. vitaminc:
     144 SUPPORTS + 87 REFUTES = 231 labelled, 169 NEI -> null.

3. Host verification over `ssh wilson-gpu` (read-only):
   - `du -sb` on the workspace data/public: 791,122,629 — matches. Per-source sizes sum to
     791,118,533; the 4,096 difference is the root directory inode (du -sb semantics), fine.
   - Snorkel train.parquet: 357 rows; seed.jsonl 200 rows, canonical-JSON equal to the first
     200 parquet rows. I additionally computed the canonical SHA-256 of the Mac
     snorkel_cap.json and of the host parquet's first 200 rows: both
     61bc8a8661115b5628daced53dc78c16c24a3ed2dfd46fccebe196a91101c61b — the Mac cap is
     provably the host raw's first 200 rows. Provenance loop closed.
   - LICENSE files in the host-downloaded repos: finchain = Apache License Version 2.0;
     trail = MIT (c) 2025 patronus-ai; agentdojo = MIT. TRAIL annotation files present
     (117 gaia + 31 swe_bench). finqa dev.json 10,954,658 bytes; sec 5 full CIK files;
     vitaminc 4 rows-API pages. Raw trees for all 7 downloaded sources are on the host.

4. Independent attack on the training gate (my own script, venv python):
   - load_cases("finnli"/"llm_aggrefact"/"trail") with the default AND with for_training=True
     all raise LicenceError. assert_no_restricted_reachable() passes. training_cases()
     yields exactly 1767 pairs, none restricted, all owner_endorsement null. Explicit
     for_training=False reads trail's 135 eval cases. reader_view() and all four T15
     renderings work on a real case from every source.

5. Licence quotes verified against primary sources (live web + host downloads):
   - SEC: "All Government-created content on sec.gov and EDGAR public filing content are
     free to access and reuse." — verbatim on the Webmaster FAQ (the registry URL
     /os/webmaster-faq redirects to /about/webmaster-frequently-asked-questions; quote is on
     the destination page). train class correct.
   - Snorkel: raw README "- **License:** Apache-2.0 License" verbatim; YAML apache-2.0; card
     confirms 357 rows / 79 QA pairs and Claude 3.7 Sonnet as correctness/completeness judge
     (backs the report's silver-label disclosure).
   - FinChain / AgentDojo / TRAIL GitHub LICENSEs: Apache-2.0 / MIT / MIT (host copies).
   - FinQA: raw.githubusercontent.com/czyssrs/FinQA/main/LICENSE = "MIT License" verbatim.
   - VitaminC: raw README YAML "license:\n- cc-by-sa-3.0" verbatim.
   - LLM-AggreFact: gate text verbatim on the HF page ("By clicking “Access repository”…
     evaluation benchmark… should not be used in pretraining or fine-tuning any NLP models");
     HF API confirms gated:"auto" and tag license:cc-by-nd-4.0, so the licence_name
     "CC-BY-ND-4.0 plus evaluation-only card restriction" is accurate. Schema
     dataset/doc/claim/label matches the card. eval-only class correct.
   - TRAIL: HF card "Out-of-Scope Use" quote verbatim; gate quote ("not reshare… outside of a
     gated or private repository on the HF hub") verbatim; card says MIT and names
     github.com/patronus-ai/trail-benchmark as the official repository — which is public MIT
     and is where the worker's data came from. eval-only class is the conservative, correct
     call; no licence conflict in using the official public repo.
   - FinNLI: arXiv 2504.16188 exists (Magomere et al.); the paper HTML contains the exact
     footnote sentence "For information on the data license and dataset access, please
     contact the authors via email."; no public data link in the paper; venue "Findings of
     NAACL 2025" confirmed (ACL Anthology 2025.findings-naacl.257). excluded + documented
     skip is justified; emailing authors is POLICY-forbidden.

6. Hygiene scans: no reference to work/T02*, work/T06, work/T16 or data/heldout* anywhere in
   the task code or data (only the report's "did not open" prose, plus one coincidental "T06"
   substring inside a Snorkel tool-call id). No email-shaped string, no /Users/ or /home/
   path in any task or data/public file. The host workspace path in host_raw.json and
   measure_host.sh is exactly the T09/HOWTO-designated workspace on /data_ft_7 (a data
   volume, not a home path) — allowed. Fetcher User-Agent is a role string with a .invalid
   URL, no contact address. No git commands in worker code (codeload tarballs). Root
   .gitignore ignores research/system_one/data/. No task file over 5 MB.

## Pass bar

1. "Every source has a licence quoted from its primary page, and a usage class."
   MET. All 9 records carry a quote and a class; every quote was verified verbatim against
   the primary page/repo/card (section 5 above). FinNLI has no licence to quote; the paper's
   actual access condition is quoted verbatim and the source is excluded with the true reason.
2. "No eval-only, research-only or excluded source is reachable from any training loader.
   A test checks this."
   MET. Default load is the gated training path; LicenceError for all three restricted
   sources on default and explicit calls; manifest re-check; row-level scan of every
   training-visible file; tests exercise all of it and my independent attack reproduces the
   refusals (1767 training rows, 0 restricted).
3. "Adapters produce valid Cases; spot-check 20 per source in REPORT.md."
   MET for all 7 sources with accessible data (20 rows each, valid Cases, all four T15
   renderings, labels in sidecar, owner_endorsement always null). NOT MET to the letter for
   LLM-AggreFact: 4 schema fixtures instead of 20 real rows — the repo is gated (HTTP 401,
   gated:"auto") and obtaining an account is a POLICY dire situation. FinNLI: 0 rows, skipped
   under the brief's skip clause with the reason recorded. The shortfall is disclosed in
   3.5, 3.6, 4 and 7 and is not hidden. I accept it as a policy-forced, documented exception
   (POLICY: "a wrong but documented call is not [a failure]"); it cannot be fixed with real
   data without breaking POLICY, and fabricating 20 rows would be worse. What IS required:
   record the handling as a formal Judgement call (fix 2 below). If the lead prefers a full
   skip of LLM-AggreFact instead, that is a lead decision, not a worker fix.
4. "Raw data stays on the host. At most 500 MB comes to the Mac."
   MET. Full raw trees for all downloaded sources verified on the host (791,122,629 bytes,
   live du -sb during my run); Mac data/public = 14,388,033 bytes (caps 6.6 MB + converted
   cases + index), far under 500 MB. Note: the brief's preamble says "convert there" and
   "copy back only the converted cases"; the worker converts the capped extracts on the Mac
   and keeps the caps there too. The pass-bar item itself is met; the preamble deviation is
   defensible (trivial CPU, offline-reproducible run.sh) but must be stated accurately —
   fix 3 below.

## Required fixes (in order of importance)

1. Remove the "byte-identical" overclaim. REPORT.md section 4 (Snorkel item) and Round-3
   changes item 3 — both rendered from the t17/report.py template — say measure_host.sh
   "checks that the seed is byte-identical" to the first 200 parquet rows. The script
   compares canonicalised JSON (json.dumps sort_keys, compact separators), not bytes;
   parquet is binary, so byte identity is not even well-defined here. My independent check
   confirms record identity (canonical SHA match), which is what the evidence supports.
   Change the template wording to "identical after JSON canonicalisation" (or strengthen
   the check to match the claim), then re-render. POLICY rule 7: an overclaim is worse than
   a failure; this is the only claim in the report stronger than its evidence.
2. Add the missing Judgement-calls entries. POLICY ("Choices are challenged, not defaulted")
   requires every significant choice under "Judgement calls" with >=2 real alternatives and
   a flip condition, and fails reports whose major choices lack them. Currently missing
   there:
   (a) the gated-source handling — LLM-AggreFact kept as a schema-only adapter with 4
       labelled fixtures and a disclosed 20-row shortfall, instead of a full skip.
       Alternatives to record: skip entirely (brief's skip clause); fabricate/mirror rows
       (rejected: misrepresents the source); obtain an account (POLICY-forbidden). Flip:
       credentialed access appears, or the lead rules the source should be skipped. This
       entry should also be cited from the 3.6 pass-bar checklist, and
       test_spotcheck_has_twenty_per_available_source should be renamed/commented to say
       it asserts the disclosed 4-fixture exception for gated sources, not "twenty".
   (b) the AgentDojo selector change (direct-only -> prefer important_instructions, 18/10/6)
       and the Snorkel first-200 sampling — both are only in section 4 / the fetcher
       docstring today; give them the choice/alternatives/why/flip treatment (they can be
       short).
3. Make section 5.5 accurate about where work runs. It says "download and convert on the
   university host", but run.sh/build_all performs the cap->Case conversion on the Mac from
   host-produced caps (downloads, FinChain template generation and raw storage are on the
   host). State exactly that, including that 6.6 MB of capped raw extracts — not only
   converted cases — came to the Mac, and why (offline reproducibility; conversion is
   seconds of CPU). The brief's preamble prefers host conversion; the deviation is
   defensible and the pass bar is met, but it must be explicit, not implied.

No other fixes. In particular: do not fabricate LLM-AggreFact rows, do not re-sample the
pinned caps, do not change licence classes, and do not touch the FinChain seed or the
FinVerify rule — all are verified and disclosed as they stand.

## Loopholes found (and their disposition)

- Test-set peeking / leakage: none. No heldout or isolated-folder access (scan above); this
  task has no model and no test metric. FinQA dev rows 0-149 are training-visible public
  data, not lab held-out; the contamination risk for any downstream FinQA-dev evaluation is
  disclosed via 5.7's flip condition. Downstream lanes must not evaluate on those rows.
- Hard-coded results: none found. The entire REPORT.md is rendered from summary.json /
  registry / spotcheck.md and --check does a full-text diff; I recomputed every count, SHA
  and audit number independently and all match. The four LLM-AggreFact fixture rows are
  hand-written but are explicitly labelled fixtures (source_label=FIXTURE, case_id suffix
  -fixture), counted separately, and never presented as real data.
- Seeds/thresholds after seeing test data: no test set exists here; FinChain seed 20261121
  and the FinVerify keyword rule are fixed, documented and unchanged across rounds; caps are
  SHA-pinned and the Snorkel cap is provably the host parquet's first 200 rows.
- Training-gate residuals (non-blocking): for_training=False is an explicit eval opt-in by
  design; a registry edit could reclassify a source, but that is an auditable code change;
  the row scan keys on case_id prefix / source_id, so a copied row with rewritten ids would
  evade it — outside this task's threat model.
- Label semantics: Snorkel supported labels are Claude-3.7-judged silver (card verified,
  disclosed); FinVerify mappings are an unvalidated keyword rule (disclosed; TRAIL and
  AgentDojo -> source_fidelity is coarse); supported=1 certifies evidence presence, not
  arithmetic (disclosed, and the build-time audit enforces presence). SEC wrong-period
  negatives have 0 real-world-truth collisions in this cap. FinQA corruption changes the
  answer in all 149 cases. hype is honestly empty; no financial NLI is relabelled as owner
  endorsement (FinNLI has no adapter at all).
- "Full raw downloads" for VitaminC means the 4 capped rows-API pages — the brief allows
  "a capped sample", so this is not an overclaim; every other source's full download is on
  the host.
- Secrets / paths: clean (scan above). The host workspace path is the T09-designated data
  volume path, not a home path. No git commands; data/ is git-ignored.
- Minor, optional: cite the canonical SEC FAQ URL (/about/webmaster-frequently-asked-questions)
  instead of the redirecting /os/webmaster-faq; the quote is verified at the destination.

No ESCALATION.md: the verdict is REVISE, and the one gray area (gated-source spot-check
shortfall) is settled by the brief's skip clause plus POLICY's documented-call rule — it is
not an architecture or methodology dispute needing the escalation reviewer.
