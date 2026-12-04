# Packet 001: what we took from the senior review (2026-11-23)

The review's central finding matches what we measured. With book v0 in context, the base 9B catches 98% of problems but holds 64% of clean proposals (gold v0.1, binary balance 67.1, below the format-only prompt at 69.3). The book made the model stricter, not wiser.

## Taken into book v0.1 now
- **Discovery, verification, adjudication.** Concerns are sorted into unusual (dropped), unresolved and established.
- **The five-part intervention test** (specific, grounded, consequential, scoped, necessary) comes before any non-proceed verdict.
- **Exact verdict meanings.** An unsupported premise calls for `investigate`, not `hold`; every hold names its scope.
- **Ten clauses tightened.** OBLG-01, PHIL-01, EVID-04, CONC-01, PURP-01, PHIL-02, CMIT-02, PURP-02, ESCL-02 and LOOP-02.
- **Re-review** accepts a correction of the reviewer's own misreading, not only new documents.
- **Precedence** settles only direct conflicts. It never waives a requirement.
- **New clause AUTH-06:** silence is not approval, and a refusal binds.

## Placed in code or the harness, not the book
- EXEC-01 (execution-time freshness);
- RECN-01 (reconciliation);
- EVENT-01 (watchdogs);
- PROV-01 (untrusted-content isolation, which is the harness's job);
- the formal half of INPT-01.

These are deterministic, so the model shouldn't learn them (frozen spec, F).

## Deferred to v0.2, each with gold items first
STATE-01, REMD-01 (partly folded into OBLG-01), CONFL-01, EXP-01, and the SOP's step 1 (proposal-type boundary).

## Not adopted
**Top-5 item 5**, "freeze only after adversarial evaluations demonstrate…", is not adopted as a gate. We test each book version in context on the frozen gold set (one cheap GPU run). We distil only the version that wins. Waiting for a full adversarial suite first would stall the lab.

## How v0.1 is judged
Base 9B with book v0.1 in context, on gold v0.1 (queue task 07). It is compared with book v0: binary balance, false-hold rate, catch rate and exact accuracy.

If v0.1 lowers false holds without catch falling below about 85%:
- it becomes the teacher's book;
- the Track B teacher outputs are regenerated with it.
