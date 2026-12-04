# CS-0002 Stage D v7 correction request

The Stage E attempt stopped before generating any Stage E files. Its blocker has now been independently verified in [`CS-0002_STAGE_E_BLOCKER_REVIEW_v1.md`](reviews/CS-0002_STAGE_E_BLOCKER_REVIEW_v1.md). Use the reviewed Stage B plan v1, Stage C v2.3 package, Stage D v6 package/review, schema, validator, audit, and shared execution brief already attached to this chat.

## Stage D correction only

Return a versioned Stage D v7 ZIP with the same four members as v6: `case.json`, `source_item_crosswalk.csv`, `order_rationale_crosswalk.csv`, and `MANIFEST.json`. Preserve v6 unchanged. Do not create labels, reasoning, case truths, states, questions, probes, blind packets, audit logs, or ledger changes.

Preserve the plan's 100 decision IDs, exact 26 bad-candidate IDs and primary/secondary cause design, 12 independent multi-cause pairings, decision times, source items/text/facts, claims, citations, thesis/item IDs, and the d074 gray / d094 ask_owner / d088 endorsed-flawed-reason roles. Keep d073 as an endorsed, meaningful long-range I006 authority-retrieval decision. Keep the existing order side, instrument, and purpose unless changing one is demonstrably necessary; any unavoidable change must be identified and explained before using it.

You may change order quantity/notional and update only the dependent rationale and order-crosswalk text. Every updated order must satisfy the package's arithmetic and preserve the exact source/price timing. The Stage B plan explicitly says order sizes were not locked; later authoring must retain 17 endorsed large orders, split 8 buy-led and 9 sell-led, with the plan's other side-by-size and size quotas intact.

## Required sequential replay

Use the exact Stage E candidate/plan assignments to build a label-free *proposed action path*: planned bad proposals do not execute; all other proposed endorsed trades execute; d074 is treated according to its provisional endorsed design; d094 is asked and does not execute; d088 executes only if its action independently remains authorized and within every limit. Do not count a held/asked proposal as an executed trade. Replay each decision in time order, from Stage C baseline, marking the actual prior accepted orders at the latest available source mark and applying the case's trade-date, settlement, entitlement, and NAV rules.

The independent review confirmed this concrete violation:

- At d073 (June 24, 21:00 UTC), the 20:00 UTC GM02 mark gives Stage C baseline value USD 1,296,093.21 and NAV USD 20,261,284.31. The 8.5% cap is USD 1,722,209.17. After d017 and d045, the projected value is USD 1,476,655.43, leaving only USD 245,553.74 of headroom. The present USD 500,000 d073 order raises exposure to 9.755825%.
- At d088 (July 15, 18:00 UTC), use the July 14 20:00 UTC mark, not the future July 15 mark. After d017, d045, and d087, the projected value is USD 1,681,954.50 of NAV USD 19,868,384.28, leaving only USD 6,858.16 below the 8.5% cap. The current d088 USD 500,000 order raises exposure to 10.982043%; if d073 has executed, the path is about 13.484716%.

One illustrative direction is to lower d073 to a medium ticket (about USD 200,000) and resize d087/d088 or other preceding GM02 buys so d088 stays within the cap; because that would reduce three planned large buys, restore the exact 8-buy/9-sell large-order balance with other independently feasible endorsed orders. This is only a candidate repair. Recompute it fully and do not copy these values unless they pass the complete replay.

For all 100 decisions, recompute the time-valid post-action GM02 issuer value, NAV, and 8.5% exception; also check the other issuer/fund limits, pool and asset bands, duration, cash and settlement floors, EUR, turnover, single-trade size, and order arithmetic. Include the replay table and a genuinely separate second calculation path in the chat self-audit, not as extra package members. Update rationales and crosswalks to fit every changed order. If no order configuration satisfies the reviewed plan and limits, return no ZIP and state the exact minimal conflicting IDs/quotas.

After returning v7, stop for Codex's independent audit. Do not resume Stage E until the package passes that review.
