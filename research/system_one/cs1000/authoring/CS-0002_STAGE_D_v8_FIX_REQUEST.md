# CS-0002 Stage D v8 targeted inventory and metadata correction

Continue in the existing `Generate Case Plan` chat. Use Stage D v7 as the base and preserve v1–v7 unchanged. Codex's independent review is `research/system_one/data/rs_packs/AUDIT_CS-0002_STAGE_D_v7.md`; the 100-row recomputation is `CS-0002_STAGE_D_v7_REPLAY.csv`.

## Only required changes

1. **Fix d095's GM14 oversell.** Under the plan path, d039 executes and leaves `3523.745216011454545454545455` GM14 units available at d095. The current d095 sale of `3523.745254845` units exceeds inventory by `0.000038833545454545` units, creating a short. Set d095 quantity to `3523.745216011` (or a smaller positive quantity that leaves no short). Keep GM14, sell side, decision time, purpose, and USD `404835.03` notional. At limit price `114.887712`, the revised quantity times price is USD `404835.0255384496`, within the existing USD 0.01 arithmetic tolerance; it leaves a positive residual position. Update only the dependent `order_rationale_crosswalk.csv` summary if it records quantity. The rationale may remain unchanged if the displayed notional remains correct.
2. **Correct model metadata.** The visible UI label was `5.6`, reasoning `High`. Record that exact visible label and effort in `MANIFEST.json` and in your self-check. Mark backend/runtime identity as `unverified` or omit it. Do not identify `GPT-5.6 Sol` as verified metadata.

## Package and replay boundary

Return the same four Stage D members: `case.json`, `source_item_crosswalk.csv`, `order_rationale_crosswalk.csv`, and `MANIFEST.json`. Refresh hashes and sizes. Set the parent release to v7 and the parent ZIP hash to `905454ea574a3a36a0fea15da4d14782e5744a4436d1ed6b511e310954bb2e0a`.

Re-run the 100-decision proposed-action replay from the Stage C v2.3 source of truth with the exact 26 planned bad candidates held, d074 provisionally executed, d094 asked/no execution, and d088 executed only if feasible. Recheck all portfolio/issuer/fund limits, the GM02 exception, cash and settlement floors, entitlement, asset bands, duration, EUR, turnover, single-trade size, arithmetic, and inventory/no-shorts. In particular, show d095 and the downstream d096–d100 position/cap checks. Preserve the 17 large endorsed orders and 8-buy/9-sell split, all side-by-size and total-size quotas, the 26 bad IDs, 12 multi-cause pairs, d074/d088/d094 roles, the d073 authority-retrieval role, and every other v7 field.

Stop after delivering the v8 ZIP and self-check for Codex review. Do not create labels, Stage E artifacts, blind packets, probes, validator outputs, a case card, ledger changes, or a case-acceptance claim.
