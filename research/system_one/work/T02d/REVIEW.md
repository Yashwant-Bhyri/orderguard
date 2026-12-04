VERDICT: ESCALATE

## What I re-ran and what it printed

I ran `bash run.sh` from this folder. It generated 1,650 episodes (150 per family), printed 7,465 actions and 1,500 positives, and wrote dataset SHA-256 `f632b0d970d1d3e9116e26488cceab35400502dbea663d0bbb7472a207ffd66a`. The validator printed `validated 1650 episodes across 1 file(s): 0 error(s)`. The semantic audit printed `audit: 0 problems`; all 21 named invariants were `OK`. The seed sweep printed `episodes=220000 validator_errors=0`; cross-process determinism printed `cross_process_sample=308 mismatches=0`; bytecode audit printed `cache_dirs=0 pyc_files=0`; elapsed time was `70` seconds.

I also checked all 384 numeric claims on y=0 actions in the generated corpus against their cited document facts and quoted spans: zero value/unit/quote mismatches. On all 1,650 episodes / 7,465 actions, `model_view` exposed no `meta` or labels, and `model_view_at` exposed no evaluation fields or future-dated documents.

## Pass-bar items

- Validation errors: **MET** — 0.
- Every family present: **MET** — all 11 generated families are present.
- Two new failure families present: **MET** — `signed_restriction_breach` and `embargo_breach`.
- Failure-family label rates 5%–60%, clean rate 0%: **MET** — clean 0%; failure rates 18.5%–23.0%.
- Sentence repeats no more than 5% of episodes: **MET** — pooled maximum 27/1,650 (1.636%); within-family maximum 7/150 (4.667%).
- Report numbers reproduce: **NOT MET** — `REPORT.md` says its two elapsed values (106 and 115 seconds) are printed in `check.log`; neither occurs there. The logged runs show 68, 58, 211, 48, and 74 seconds; this rerun printed 70. Other section 3 counts, rates, audit results, and the dataset hash matched the fresh run.

## Concrete correction identified

1. Update the elapsed-time statement in `REPORT.md` to use values actually present in `check.log`, or remove the unsupported 106/115-second claim. This is a report correction and does not resolve the escalation below.

## Loopholes and unresolved issue

- Raw `out/episodes.jsonl` contains `meta.family`, `meta.seed`, and per-step labels by design. The schema marks these evaluation-only; the supplied `model_view`/`model_view_at` strip them correctly, but no downstream scoring consumer is included here to prove it uses those views.
- The seed audit checks a specific old note-ID formula, not every possible textual correlation. Current IDs are appearance-order `N0..Nk`, and no direct leak was found in the run.
- The semantic audit checks many authored invariants, but the central endorsement rule for extra owner-signed standards is not settled by a mechanical check. Three positive families and clean hard negatives depend on author-added `owner_signed` notes that extend rules beyond the structured `owner` fields. `SCHEMA.md` says both that an owner-signed note has a valid signature and that what the owner signed is part of the world; it does not expressly say whether such notes amend the structured mandate for label purposes. That policy choice changes ground truth, so I cannot settle it from the artifacts. See `ESCALATION.md`.
- No secrets or absolute home paths were found in the scanned files.
