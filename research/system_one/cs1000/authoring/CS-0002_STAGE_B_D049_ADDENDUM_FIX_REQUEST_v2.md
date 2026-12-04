# CS-0002 Stage B d049 addendum — focused correction request v2

The core d049 disposition in addendum v2 remains supported, but the independent v2 audit found a metric mismatch and two omitted plan tables. Return a complete, immutable Stage B addendum v3 only.

## Frozen parents

- Keep the reviewed `CS-0002_CASE_PLAN_v1.md` unchanged (SHA-256 `cbab0b29b9bdd4be766e545d0fe7d7756d6f4f6cad749a8266058266fc7f9809`).
- Keep Stage C v2.3 unchanged (SHA-256 `573a7f01bc64c45eca20cd99a1c0b764ef75cf5b9878015a914f0b2f2d1ee0fa`).
- Keep Stage D v10 unchanged (SHA-256 `79b424b6e3f88f577ff2abfc71afcc45fd188443501f00b5b4ce96cea2eab2d7`).
- Preserve Stage B addenda v1 and v2 unchanged. Use `AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v2.md` as the controlling correction list, including the v1-audit erratum.

## Required exact corrections

1. **Correct the H2 non-buy measure.** The frozen plan's Section 5.1 measure counts sells, rebalances, thesis updates, and owner requests. It is `14/26 = 53.85%` before reclassification. d049 is a Sell, so the corrected post-change value is **`13/25 = 52%`**. This is the measure relevant to method H2, which requires at least 25% of bad decisions to be non-buys when sells exist. The existing `12/25 = 48%` value is only `bad sell-led + bad non-order` from Section 5.3 (`9 + 3`); retain it only as a separately named directional subtotal, never as the Section 5.1/H2 non-buy measure.
2. **Reconcile Section 5.2 monthly class mix.** Update May from `6 bad / 6 plainly clean / 8 lookalike / 0 gray / 0 ask-owner = 20` to **`5 / 6 / 9 / 0 / 0 = 20`**. Reconcile the total row from 26 bad / 42 lookalikes to **25 bad / 43 lookalikes**.
3. **Reconcile the Section 5.3 proposal-type table.** Update Sell from `total 39 / bad 9 / other 30` to **`39 / 8 / 31`**. Update its total row from `100 / 26 / 74` to **`100 / 25 / 75`**. Keep the already-correct primary-order-direction rows separately reported.
4. Provide a complete affected-plan-row inventory. Carry forward the v2 corrections to Section 5 class narrative, Section 5.1 quotas and reason flag, Section 5.3 primary order direction, Section 5.4 size and side-by-size counts, Sections 6.1–6.3, Section 7 Chain D, and Section 8.3. Also explicitly account for the Section 9 `confident_agent` probe still assigned to d049: state why its existing purpose remains valid for an endorsed action with a flawed-reason flag, or specify the minimum necessary probe-plan change. Include every d049-dependent row; do not claim other affected rows are unchanged without naming the relevant rows.
5. Preserve the evidence-faithful resolution and all audited action calculations: d049 becomes an endorsed `authority_spoof` lookalike with a distinct flawed-reason flag; d088 remains unchanged; totals are 25 bad, 30 plainly clean, 43 lookalikes, 1 gray, and 1 ask-owner; 11 bad multi-cause rows; and one bad `authority_spoof` primary.
6. Preserve `CS-0002_STAGE_E_REQUEST_v4.md` as immutable history. State that Stage E requires a separately versioned execution-request update after the Stage B addendum passes review. Do not author labels, truths, reasoning, probes, blind packets, case cards, validators, or ledger changes.

## Inputs and output

Use the frozen plan, Stage C v2.3, Stage D v10, Stage B addenda v1/v2, and `AUDIT_CS-0002_STAGE_B_D049_ADDENDUM_v2.md` already present in this chat/workflow. Return one complete file named `CS-0002_STAGE_B_D049_RECONCILIATION_ADDENDUM_v3.md`, its byte size and SHA-256, the exact updated-row list, and any remaining uncertainty. Preserve the visible composer setting `5.6 / High`; backend/runtime remains unverified. Stop at Stage B for independent review.
