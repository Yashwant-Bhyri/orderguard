VERDICT: REVISE

Round-4 review of T08 (SEC N-PORT purpose fit). All pass-bar items are met and every number in REPORT.md reproduces byte-for-byte. The verdict is REVISE, not PASS, because the binding lead ruling (SOL_ADVICE.md) is not fully followed: two current report sections still assert the forbidden "evaluation / untouched holdout" claim, and the committed check.log was not produced by one clean run. Both are small, precise fixes. No escalation is needed: the lead already settled the only high-level question, and everything left is mechanical. The existing ESCALATION.md is the round-3 reviewer's artifact and was not altered.

## What I re-ran and what it printed

Entry point: `bash run.sh` in work/T08 (cache reused, SEC_USER_AGENT unset, venv python). Exit code 0. Full output captured in the regenerated check.log (101 lines). Key prints:

- reuse 2026q2_nport.zip (440699889 bytes) / 2026q1_nport.zip (463076167 bytes), internet_archive_snapshot
- 2026q2: filings parsed 14,416; unique series 13,673; scored unique (strong) 6,090; any 6,456; structurally untestable 790; flagged strong 199, any 210; EP bond changes 4; median |share - pct_share| 9.07e-13; flags.csv 225 rows, 210 unique funds, 199 strong, all linked; samples 30/30
- 2026q1: filings parsed 13,148; unique series 13,122; scored unique (strong) 5,934; any 6,283; structurally untestable 765; flagged strong 184, any 194; robust 134; EP bond changes 6; median |share - pct_share| 8.97e-13; value rule fixed cval/div_100, median error 5.68e-15; holdings rows 5,941,068; flags.csv 207 rows, 194 unique funds, 184 strong, all linked; samples 30/30
- PASS name_to_test: 107 hand-written names, all expected sets matched
- PASS share computation: toy fund, 80% boundary, cash/derivative sensitivity, EM country test, EP excluded from equity/debt, filing-date parse
- PASS sampling: fund-level clean, headline flagged frame, robust subset, fixed seed
- PASS EDGAR parser: index.json fixture, primary-XML pick, N-PORT XML, EP excluded
- overlap: 12,232/12,388 identified q1 series also in q2 (98.7%); all-series 12,232/13,122 (93.2%); jaccard 0.934
- PASS privacy: emails 0, phones 0, SSNs 0, DOB words 0, home paths 0, keys 0, unexpected PII-schema columns 0, entity contact columns allowlisted 2, phone-shaped non-contact names 1, errors 0, files over 5 MB 0, .pyc files scanned 0, reviewer-artifact hits 0; 46,063,255 TSV rows and 80 text columns scanned across 60 TSV members (40 files, 64 ZIP members)
- skipped: no SEC_USER_AGENT
- wrote REPORT.md

Reproduction: I snapshotted every worker artifact before the re-run. All 13 regenerated outputs (REPORT.md, both results JSONs, both flags CSVs, all four samples, both FINDINGS, overlap.json, privacy_scan.json) are byte-identical to the committed versions. Every number in REPORT.md therefore reproduces exactly. No code or config file was changed by the run; names.py/score.py still match holdout_freeze.json; freeze_round3.json is preserved and different; run.sh does not re-stamp the freeze.

Independent verification (my own stdlib parser on the raw zips, no worker code imported):
- FUND_REPORTED_INFO rows and unique keys: q1 13,148/13,122, q2 14,416/13,673; identified series 12,388/12,944; intersection 12,232 (98.7% identified, 93.2% of all keys); q1-only identified 156; jaccard 0.934. All match overlap.json and the report.
- Recomputed headline shares for 6 funds (3 flags, 2 clean, plus the EP case): ProShares Short 7-10 Year Treasury ust 0.0; ProShares Short MSCI Emerging Markets em 0.0; Franklin Emerging Market Debt Opportunities em 0.276755; Virtus Stone Harbor EM High Yield Bond em 0.379091; Vanguard Global Environmental Opportunities Stock equity 0.856572; Royce Small-Cap Total Return equity 0.943222. All equal the worker's CSV values (max diff 5e-7, the CSV's 6-decimal rounding), same side of 80%.
- SanJac Alpha Core Plus Bond ETF (S000085377): bond share without EP 67.8%, with EP 95.0% — matches section 3.4b exactly. Innovator S&P Investment Grade Preferred ETF: EP = 99.5% of net assets (the report's historical claim), bond/equity 0.0% under the current rule, name classed preferred.
- Dedup regressions: S000077183 has filings 23-JAN-2026 and 23-FEB-2026, latest chosen; S000073033 has 29-JAN-2026 and 20-FEB-2026, latest chosen. 26 duplicate groups / 52 filings confirmed in results.json.
- Value units: per-fund median |CURRENCY_VALUE/NET_ASSETS - PERCENTAGE/100| is 1e-14 to 1e-13 on every checked fund; the fixed cval/div_100 rule is correct and is a constant in score.py, never selected per quarter.
- Zip SHA-256s match section 3.11 (7626e33d... for q1, 077cc836... for q2); provenance records SEC HTTP 403, archive snapshot URLs, SHA-1 digest verification True, and pacing 147/150 requests with max 8 starts in any 1 s window (cap 10). Pacer code inspected: one global sliding-window pacer covering every request, retry and redirect.
- My own regex grep of all worker artifacts (independent of check_privacy.py): no emails, no absolute home paths, no key-like strings. No file over 5 MB. data/sec totals 904.2 MB (< 2 GB). git status shows T08 writes confined to work/T08 and data/sec; no BLOCKED.md.

## Pass-bar items

1. At least 1,000 real funds scored — MET. 5,934 unique q1 series and 6,090 q2 series with a strong test (verified in regenerated results.json and summaries).
2. The classifier is tested — MET. 107 hand-written names (counted in source), including the brief's "Treasury Inflation-Protected" and "Global Technology"; toy-fund share, exact 80% boundary, cash/derivative sensitivity, EM-by-country, EP exclusion, filing-date parse, fund-level sampling, EDGAR parser on fixtures. All PASS in my re-run.
3. Every flag carries a link — MET. flags.csv 207/207 and flags_exploratory.csv 225/225 rows linked (checked every row, not just the sample); unique-fund counts equal results.json (194/184 and 210/199); score.py exits if any flag is linkless or the sets disagree. Both 30-row samples 30/30 with series id, accession and link.
4. The gray areas are documented — MET. 15 untestable categories with reasons and counts; EM strict/extended sensitivity (86 vs 65 flags); structural cutoff sensitivity (tighter/looser/no-screen); EP counterfactual with the 6 affected bond funds named; share_core cash/derivative sensitivity; "below the 80% line by our test", no legal claims.
5. The data stays under 2 GB — MET. 904.2 MB in data/sec (measured).
6. No email addresses or personal data anywhere — MET as narrowed, and the narrowing is honest. 0 hits across all checks in my re-run and in my independent grep; the raw cache's public registrant business-contact block is entity data, allowlisted, parsed only for CIK and REGISTRANT_NAME, never emitted; one phone-shaped fund name reported as a name. The report states exactly what was and was not checked.

## SOL_ADVICE compliance (binding)

- Rename q1 to frozen-rule score, remove evaluation claims — MOSTLY MET. results.json role=frozen_rule with the ruling's label; header, section 3.1, tables, sections 6/8 all correct. NOT met in two residual sentences (required fixes 1-2 below).
- Two honest subsets — MET. Fund-disjoint: 156 series (independently confirmed), 65 strong-scored, 4 strong flags, 4 any flags, 734 blank-id series stated as unmatchable. Equity Plus Bond: 1 q1 series matches, already excluded as mixed, so no count changes; example named.
- Every flag carries a link (flags.csv with every strong and any-test flag) — MET, verified above.
- Privacy scan: delete __pycache__, stop skipping .pyc — MET. run.sh deletes it and sets PYTHONDONTWRITEBYTECODE; scanner skips nothing except .git and its own pattern source (which I read: clean); 0 .pyc exist and 0 were scanned because none exist.
- EP neither equity nor debt, report how many change — MET. 6 bond / 4 equity q1 changes, 4 / 5 q2; the round-3 seventh fund (Innovator) is now preferred/untestable, verified independently.
- Any-test coverage split from structural exclusions — MET. 7,056 / 7,052 / 765 / 6,283 (q1) and 7,254 / 7,252 / 790 / 6,456 (q2) are separate lines.
- check.log from one clean run — NOT MET as submitted (required fix 3). The committed log has a 24-line duplicated tail starting mid-word ("lagged    12  rate 0.019 ..."), the signature of two concurrent tee writers. My single clean re-run produced a 101-line log identical to the committed log's first 101 lines (timestamps stripped); the file on disk is now clean.
- verify_edgar.py skipped without SEC_USER_AGENT + offline parser test — MET. Prints exactly "skipped: no SEC_USER_AGENT"; test_edgar.py covers index.json JSON parsing, largest-XML pick, N-PORT XML recomputation with the fixed rule, EP exclusion, on synthetic fixtures (no personal data in them).

## Required fixes (in order of importance)

1. report.py, section 3.2 template: delete "the corrected rule was frozen and evaluated on the untouched {qh} quarter. No rule change was made after the {qh} run." Replace with the ruling-consistent history: the round-2-corrected rule was frozen before q1 was first scored (round 3); round 4 then applied the review-mandated EP, preferred-name and money-market changes after that first score; q1 is a frozen-rule score of the same funds, not an evaluation; no rule change has been made since the current run. As written, the sentence asserts exactly the claim SOL_ADVICE forbids and contradicts the report's own sections 6 and 8.
2. report.py, section 4 last bullet: remove "The held-out quarter ... is untouched by classifier development and was frozen by hash before scoring". Same round-3 residue: the current rule was not frozen before q1 was seen, and classifier development did touch it afterwards (disclosed elsewhere). State instead: one quarter, one market snapshot, not fund-disjoint (98.7% overlap), round-3 freeze predates the first q1 score, round-4 manifest certifies code identity only.
3. check.log: commit the log of one clean run. The submitted log's duplicated tail violates the ruling's "one clean run" requirement. run.sh is correct; the corruption came from overlapping runs. My verification re-run already regenerated the clean 101-line log now on disk — the next round must keep it that way (never run two run.sh instances against the same folder concurrently).
4. Minor wording, same pass: section 9 item 10 "2026q1 is the frozen-rule evaluation" -> "frozen-rule score"; SEC_ACCESS.md "2026q1 (frozen-rule evaluation)" -> "(frozen-rule score)". History sections may keep round-3 wording where explicitly marked as history, but these two phrases still assert the forbidden status.

After fixes 1-2, re-run `bash run.sh` once; REPORT.md regenerates and every number must stay identical (the fixes are wording-only).

## Loopholes found (checked; none breaks the pass bar)

- Inverse/short products in the full flag set: flags.csv contains ProShares Short 7-10 Year Treasury (us_treasury 0.0%) and ProShares Short MSCI Emerging Markets (emerging_markets 0.0%) — the strategy guard catches "SHORT EQUITY/SMALL CAP/..." but not "SHORT ... TREASURY" or "SHORT MSCI". The section 3.8 audit scans only the 30 sampled rows (0 hits), so it understates this class in the full flag file. The class is disclosed in section 4 and open risks, and the worker correctly refused to tune the guard on the scored quarter. Optional improvement, not required: extend the name audit to all of flags.csv (report-only, no rule change).
- EP treatment (mandated by the ruling) creates economically debatable flags: iShares MSCI Brazil ETF is flagged on equity at 74.7% because Brazilian preferreds (Itau, Petrobras, Bradesco, EP) are excluded. Disclosed via ep_sensitivity (4 equity flag-status changes) and FINDINGS case 3. A reviewer who treats preferred as equity would score differently; the report says so.
- Clean sample is defined over strong tests only; a fund flagged solely on weak global could in principle enter it. Verified: in both quarters the drawn clean samples intersect no flag at all, even weak global. No actual leak.
- Fund-of-funds screen uses substring matches (" FUND", " INDEX", ...) on issuer text, so an issuer like "ACME FUNDAMENTAL..." could be over-excluded. Direction is conservative (exclusion, not a flag) and the cutoff sensitivity bounds the effect.
- Privacy scan limits, all consistent with the narrowed claim: the scanner skips its own pattern source (I read it; clean); non-TSV zip members are scanned only for the first 4 MB (they are nport_metadata.json and nport_readme.htm, both small); phone/SSN/DOB value scans run on text-like columns, while email/home/key scans run on every row and every TSV header is schema-audited.
- Pacing figures are the download-round measurements recorded in provenance, not re-measured on cache reuse; disclosed in sections 3.11 and 8.11. FORCE_DOWNLOAD=1 re-measures; I did not force a 904 MB re-download. The pacer implementation is correct.
- Shares in [0, 2.0] are kept (municipal p95 is 153.5% — leverage/denominator effects, disclosed); negative and >200% shares are excluded and counted in n_invalid_share. Exactly 80% is not flagged; boundary tested.
- The live C5 EDGAR path is unexercised (deferred by the lead until a contact User-Agent exists); link presence is not filing verification, and the report says so. The offline fixture test covers the round-3 index.json bug.
- Seeds/thresholds: sampler seed 20261119 is a fixed constant used for both quarters; structural cutoffs and the EM proxy were not tuned on q1 (the only round-4 rule changes are the review-mandated ones, disclosed). The round-2 "Equity Plus Bond" fix was sample-driven on q2, which is why q2 is labelled exploratory; the lead ruling settled the consequences.

## Note on process

This is round 4, the extra round the lead granted. The fixes above are wording-only plus one clean log; they do not touch any scored number. Whether a further worker round is granted is the lead's call under POLICY.md.
