# CS-0002 Stage D v9 manifest-only correction

Continue in the existing `Generate Case Plan` chat. Use the v8 ZIP as the parent. Codex's bounded independent review is `research/system_one/data/rs_packs/AUDIT_CS-0002_STAGE_D_v8.md`; the exact 100-row replay is `research/system_one/data/rs_packs/CS-0002_STAGE_D_v8_REPLAY.csv`.

## Only required changes

Edit `MANIFEST.json` only. Preserve the v8 `case.json`, `source_item_crosswalk.csv`, and `order_rationale_crosswalk.csv` byte-for-byte. Do not alter the d095 order or any other case field.

1. Reconcile the duplicate turnover claims. The manifest's `v8_sequential_replay.independent_decimal_recheck_max_rolling_30d_gross_turnover_fraction` is `0.289940736892` and the response reports 28.9941%. Independent replay of v8 finds the maximum at d098 is `0.289978692186949654...`, or 28.9979%, consistent with the retained v7 value `0.289978692202`. Correct the secondary metric to the independently replayed value and update the percentage text, or remove the duplicate secondary metric if it cannot be verified. Do not alter the correctly matching existing `max_rolling_30d_gross_turnover_fraction` unless you independently establish it is wrong.
2. Replace the stale Stage D v7 text in `unresolved_gates[0]` and `self_check.scope` with Stage D v8. State that the author self-check covers the v8 inventory/metadata correction and sequential replay, while Codex's independent Stage D v8 review is still pending. Keep the Stage E/F boundaries, no-label/no-ledger limits, and all other manifest fields unchanged.

Refresh manifest file sizes/hashes as applicable and package the same four Stage D members. Parent release must be `Stage D v8`; parent ZIP SHA-256 must be `ac4387a29228b4334293d6ca554f5b4df420a6d70e96066f681f5cdd2726c493`. Record visible UI label `5.6`, reasoning `High`, backend/runtime `unverified`.

Return the four-member v9 ZIP and a concise manifest-only self-check, then stop for Codex review. Do not create Stage E labels, truths, reasoning, probes, blind packets, validator outputs, case card, ledger changes, or a case-acceptance claim.
