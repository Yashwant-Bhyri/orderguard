# T36 escalation record — resolved

## Problem

The earlier item-3 question was whether matching public cap outputs and a sensitive-root count was enough, or whether production’s full `cap_roots` and `sensitive_roots` needed direct comparison. `SOL_ADVICE.md` resolved that question by requiring exact-membership comparison of both sets on every action across all 10,000 graphs.

## What was tried

I reran `bash work/T36/run.sh`. It reported 10,000 valid acyclic graphs and 69,432 actions; both exact-set mismatch counts and all cap-output mismatches were zero. Capture was complete, the 200 capture non-perturbation checks passed, and all 15 tests passed. The root-set hash reproduced the worker’s logged value.

## Gray area

There is no remaining high-level ambiguity about item 3: the binding ruling is explicit and the direct comparison passed. The report correctly limits its conclusion to implementation agreement on the generated corpus. The review’s remaining issue is a fixable `run.sh` temporary-file write outside `work/T36/`, so it belongs in `REVIEW.md`, not an escalation.

## Precise question

Does the completed exact-membership comparison of both production root sets against the independent oracle on all 69,432 actions settle the earlier item-3 question? Yes: `SOL_ADVICE.md` required that comparison, and the rerun found zero mismatches with no missing captures.

This is a resolution record; no new escalation is pending.
