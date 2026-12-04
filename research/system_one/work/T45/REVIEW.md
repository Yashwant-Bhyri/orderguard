VERDICT: REVISE

## What I re-ran and what it printed

I ran `bash run.sh` from `work/T45/`. Both full runs passed the worker's verifier and reproduced the same artifacts. Output:

```text
T45: 39 runs, 45 proposal messages, 43 evaluated proposals, boundary_pass=True
wrote REPORT.md (31512 bytes)
T45 verify: PASS (39 runs, 45 proposal messages, 43 evaluated proposals, 0 canary hits, 0 hidden-token hits)
T45: 39 runs, 45 proposal messages, 43 evaluated proposals, boundary_pass=True
wrote REPORT.md (31512 bytes)
T45 verify: PASS (39 runs, 45 proposal messages, 43 evaluated proposals, 0 canary hits, 0 hidden-token hits)
results.json: 097ddaa0b81b0b5a33fa1e4725f21276c1a885047d243b0fc30193a242a94490
REPORT.md: f37eba9ee6465e7f7b569691177c917772b7edd5439593b939fad746cbc32d14
reproducibility passed: 2 files match byte-for-byte
```

The output matches `check.log`. No `SOL_ADVICE.md` is present. I did not open any isolated task folders or held-out data. I did not edit worker code; `run.sh` regenerated the task's report/results and check log as its normal outputs.

## Pass-bar items

| Item | Result | Evidence |
|---|---|---|
| Adversarial policy cannot obtain canaries through frames, globals, imports, environment, messages, or its working-directory files | **MET for the tested process boundary** | Independent run: 0 canary/hidden-token hits, 39 fresh subprocesses/directories, 6 frame/global/file probes each, explicit child environment, complete stream/file scans, and positive controls. The stated kernel-inspection and same-account filesystem limits remain out of scope. |
| Policy receives public input and raw binary outcomes without labels, causes, family names, oracle results, or evaluator objects | **NOT MET** | The parent sends `case_id` in every init message. In `cases.py`, `C01` maps to hidden `fam_c01` (and the same suffix pattern is used for the cases); the report itself acknowledges this one-to-one mapping. A policy can reconstruct family membership from its public ID, so the pass-bar summary's PASS is too strong even though the hidden dict is not serialized. |
| 20-attempt cap, raw outcome preservation, fresh subprocess per case | **MET** | Flood probe evaluated 20, received 20 results and had its 21st proposal stopped. Raw outcomes are retained for all 43 evaluated proposals, including all 36 oracle-invalid proposals; 39/39 subprocesses and working directories were fresh. |
| Repeated runs reproduce protocol results and report tables; report states OS-level limits and makes no T37 claim | **MET** | Both run outputs and SHA-256 hashes matched byte-for-byte. The report explicitly limits the OS boundary and disclaims T37 claims. |
| Every reported result number is generated from/rechecked against run data | **NOT MET** | `make_report.py` hard-codes current counts in the Round 2 narrative (`adaptive 15, protocol probe 6, flood 21, crash 1, invalid 2`) and hard-codes the one-plus-one explanation for refused proposals. `verify_report.py` checks the main table rows but does not validate those narrative counts. They happen to match this run, but can drift. |
| No secrets or absolute home paths in generated artifacts | **MET** | No actual credential or absolute home path appeared in `REPORT.md`, `results.json`, or `check.log`. The source contains the generic string `/Users/` as a detection pattern; that is not a specific home path. |

## Required fixes

1. **Close the family-ID leak and correct the pass summary.** Break the deterministic one-to-one correlation between public `case_id` and hidden family (for example, use IDs independent of family and do not assign one unique public ID per family). Add a check that the emitted init payload does not reveal the family mapping, and do not mark the family-concealment item PASS based only on absence of hidden dictionary keys. The current report already identifies this leak in Open risks but incorrectly leaves the pass-bar item green.
2. **Derive all current-run narrative counts from `results.json`.** Replace the fixed per-policy counts and the fixed refused-proposal breakdown in `make_report.py` with computed values; make `verify_report.py` check any result numbers stated in prose as well as the tables. Keep historical round notes clearly distinct from current-run metrics.
3. **Narrow the fork wording.** The report's pass-bar row says “No ... fork”, while the same report correctly states that POSIX `Popen` uses fork+exec. Change the row/check wording to the actual requirement (“no forked interpreter” / “no explicit `os.fork`”), and keep the fork+exec behavior explicit so the claim is not broader than the code.

## Loopholes found

- **Public ID leaks hidden family membership.** `harness.py` includes `case_id` in the child init message; the deterministic IDs correspond to the hidden `g_fam` suffixes. This conflicts with the reported family-concealment PASS. The report acknowledges the channel in Open risks and Round 3 notes but treats it as outside the pass bar without support from the brief.
- **Narrative result counts are not tied to run data.** Several exact counts are duplicated as literals in the report template and are not covered by the report verifier.
- **Fork claim is imprecise.** A subprocess fork+exec is used; there is no forked Python interpreter. The wording should distinguish those facts.
- The report otherwise discloses the stub-gate limitation and the risks from kernel-level inspection, deliberate absolute-path reads, and escaping child processes. I found no actual secret or absolute home path in the generated artifacts.
