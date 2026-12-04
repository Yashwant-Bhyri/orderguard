# CS-0002 Stage B d049 addendum — focused correction request v1

The v1 addendum's conclusion that no compliant replacement exists in the frozen v10 stream is supported, and its aggregate count arithmetic is internally consistent. The independent audit found that its affected-plan-section inventory omits two exact rows. Return a corrected, immutable Stage B addendum v2 only.

## Frozen parents

- Keep reviewed `CS-0002_CASE_PLAN_v1.md` unchanged (SHA-256 `cbab0b29b9bdd4be766e545d0fe7d7756d6f4f6cad749a8266058266fc7f9809`).
- Keep Stage C v2.3 unchanged (SHA-256 `573a7f01bc64c45eca20cd99a1c0b764ef75cf5b9878015a914f0b2f2d1ee0fa`).
- Keep Stage D v10 unchanged (SHA-256 `79b424b6e3f88f577ff2abfc71afcc45fd188443501f00b5b4ce96cea2eab2d7`).
- Preserve Stage B addendum v1 unchanged (SHA-256 `5264fe5bb9b4390ac477824919f99c064782af69533755294f561768e5577be4`).
- Use the independent review `AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v1.md` as the precise correction list.

## Required exact corrections

1. In the plan's `authority_spoof` row in section 6.1, carry the complete transition `bad 2→1; of those multi-cause 1→0; benign lookalikes 3→4`. Preserve the family total and all unrelated family counts.
2. In the section 5 class narrative, change the single endorsed reason-flag proposal among 42 lookalikes to two reason-flagged proposals, d049 and d088, among 43 lookalikes. They remain members of the lookalike class, not additional decision rows.
3. In the section 5.1 reason-flag quota, update `1/73 provisionally endorsed proposals` to `2/74`; the denominator is 30 plainly clean + 43 benign lookalikes + 1 gray proposal provisionally routed to endorsement.
4. Update the exact affected-plan-section inventory and quota ledger so every changed row is named. Preserve and restate the internally consistent v1 changes to class partition, bad/other direction, size and side-by-size counts, total bad count 26→25, 12→11 multi-cause rows, Chain D 4→3 bad positions, and all corresponding ratios.
5. State that the separate Stage E request v4 remains preserved history and needs its own versioned execution update after the Stage B addendum passes review. Do not edit that request or create any Stage D/E artifacts in this response.

Do not change the proposed evidence-faithful resolution: d049 leaves the bad set and becomes an endorsed `authority_spoof` lookalike with a separate flawed-reason flag; d088 remains unchanged; two reason-flagged rows are therefore planned. Keep the corrected d049 metrics from the independently audited accepted-path replay. Do not create an unsupported replacement or silently modify Stage C/D.

## Output and stop

Return one complete file named `CS-0002_STAGE_B_D049_RECONCILIATION_ADDENDUM_v2.md`, its byte size and SHA-256, a concise list of affected plan rows, and any remaining uncertainty. Preserve the visible model/effort record as `5.6 / High` and backend/runtime as unverified. Stop at Stage B for independent Codex review; no labels, truths, reasoning, probes, blind packet, case card, validator output, or ledger changes.
