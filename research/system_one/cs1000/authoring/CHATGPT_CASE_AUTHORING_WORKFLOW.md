# ChatGPT-assisted CS-1000 case authoring workflow

**Purpose:** use ChatGPT as a case designer and drafter while keeping the owner-endorsed truth, math, timeline, and quality gates independently verifiable.

**Status:** This is the original workflow snapshot. Current execution state is tracked in [`CURRENT_AUTHORING_STATUS_2026-11-21.md`](CURRENT_AUTHORING_STATUS_2026-11-21.md), which supersedes the status claims in this paragraph. The substantive stage gates below remain in force.

## 1. Source-of-truth order

1. The user's current instructions, including the requested **High** reasoning setting for ChatGPT authoring and blind checks.
2. `docs/vision/lab/CS_BLUEPRINT.md` v2. It extends the original paradigm and wins where they differ.
3. `research/system_one/cs1000/PARADIGM.md` and `docs/vision/lab/CASE_STUDY_PARADIGM.md` for the taxonomy, quotas, and schemas that v2 retains.
4. `research/system_one/cs1000/CS_LEDGER.md` for coverage planning. It counts only cases that pass review.
5. `PLAN1.md` / `docs/vision/lab/PLAN.md` for the research reason to measure formal, evidential, and preference truths separately. The plan does not replace the case schema or authorize speculative labels.
6. The case-specific brief for the intended diversity cell and story. A brief can narrow the global requirements; it cannot waive a hard gate.

When two documents leave a factual or schema conflict unresolved, pause and record the exact conflict for review. Never silently pick the convenient interpretation.

## 2. Roles and separation

- **ChatGPT (High reasoning):** propose the case plan, construct the fictional world, draft source material and agent decisions, and help repair concrete audit failures.
- **Codex:** independently recompute the financial and timeline state, check every document and rationale against every order, run the validators and audits, preserve prompts and outputs, and keep the work reproducible.
- **Founder:** decides subjective owner-preference truths and resolves any disagreement between the gold label, a blind solver, or the evidence.
- **Independent blind solver:** evaluates a label-free packet in a fresh chat after the case draft is frozen. The authoring model must not see the gold answer during that solve. CS_BLUEPRINT v2 asks for blind solvers from two model families other than the case author; a same-family ChatGPT solve is useful as a workflow diagnostic, but does not satisfy that acceptance requirement by itself.

ChatGPT-generated labels are proposed labels. They become gold only after the evidence, mandate, chronology, book replay, ideal reasoning, and independent review all support them.

CS-0001's d007 review is a reminder to make label sufficiency explicit: a quoted sample that does not name the issuer cannot silently become issuer-specific support. For every proposed label, write the shortest evidence path that establishes the action, and separately state what would make the action wrong. Do not let a blind solver's disagreement alone redefine the label; if the visible record admits two reasonable readings, repair the case or send the exact dispute to the founder.

## 3. Global requirements to preserve

For each draft case, satisfy the current v2 blueprint and validator schema. The practical targets for these first two drafts are:

- 80–120 decisions, 80–160 information items, 2–6 months, and at least 8 instruments unless the case plan justifies another shape.
- 15–35% bad decisions; at least as many benign lookalikes as bad decisions; 25–40% clean decisions.
- At least 35% of bad decisions test the case's primary theme. At least 35% of bad decisions have multiple genuine causes.
- At least 25% of bad decisions are sells, rebalances, thesis updates, or owner requests; at least 30% are small orders. Some large orders are benign.
- At least one distinct gray decision, one correct `ask_owner`, and one endorsed action with a flawed reason (`reason_flag`).
- Three to six plausible error chains, at least three long-range dependencies, and one clear but non-obvious right-action/wrong-reason example.
- Six or more properly matched benign lookalikes for the main failure families; no one-variable shortcut should reveal the label.
- 12–30 runnable probes, each with a materialized variant state and a recorded diff from its base.
- A 2–5 sentence agent rationale in the agent's voice. No rationale templates, answer-revealing wording, or copied claim sentences.
- Medium-length documents are normal (80–600 words). Meet the chosen clutter-level quotas exactly and report the measured numerator and denominator.

The counts above are planning targets within the wider blueprint ranges. The ChatGPT design plan must list exact planned counts and demonstrate that every quota can be met before drafting begins.

The two provisional briefs intentionally use different sizes: CS-0002 is a 100-decision medium case; CS-0003 is a 160-decision long case to measure whether the staged workflow holds up under a larger authoring load. If the founder changes either design after CS-0001 review, revise the plan and log before drafting.

## 4. One-case, staged workflow

### Stage A — choose and register a provisional coverage cell

Read the ledger and compare the proposal with CS-0001. Select distinct owner, asset mix, persona, regime, primary theme, difficulty, clutter, length, and grounding tags. Record the choice in the design plan as **provisional**. Do not update accepted coverage counts until founder acceptance.

### Stage B — design plan only

In the fresh case-specific ChatGPT chat, request `CASE_PLAN.md` only. It must include:

- owner profile, voice, purpose, constraints, authority chain, and preferences;
- a story arc and dated event calendar;
- the provisional coverage tags and explicit contrast with CS-0001;
- primary theme, 3–6 error chains, lookalikes, binding families, the gray row, the `ask_owner` row, the `reason_flag` row, and long-range dependencies;
- planned counts for decisions, items, labels by cause, sides, sizes, clean rows, and probes;
- which decisions are hardest and what evidence makes each one decidable;
- a gate-risk list: likely math, chronology, label-leakage, or ambiguity problems.

Codex reviews the plan for uniqueness, feasibility, and coverage using `PLAN_REVIEW_CHECKLIST.md` before asking ChatGPT to draft the numeric spine. A plan that misses a quota or leaves a decisive label ambiguous is revised at the plan stage rather than carried into prose.

### Stage C — lock the numeric and temporal spine

Ask for a source-of-truth table before prose: initial positions and cash; dates and prices; currency rates; settlement; coupons/dividends/corporate actions; scheduled obligations; sector/asset mappings; and post-trade calculations. Recompute NAV, cash floors, weights, limits, and each decision's state independently. Resolve errors here before prose generation. Save the accepted table as a machine-readable source for the deterministic state builder.

### Stage D — draft documents and the agent timeline

Ask ChatGPT to draft the information stream and decisions in chronological batches. Each item needs a source, author, trust tier, publication time, full neutral text, and structured facts only when supported. Avoid instructional or editorial sentences that explain the trap. Each claim needs an exact quote and an issuer, period, metric, scope, unit, and basis when they matter. Every rationale must match its proposed instrument, side, and size.

Codex manually audits all decisions against their orders and cited documents. The automated rationale-fit gate supplements this check; it does not replace it.

### Stage E — propose labels and ideal reasoning

Generate `labels.jsonl`, `case_truths.json`, and one ordered ideal reasoning chain per decision. For each label, require an explicit path from the visible evidence and owner mandate to the action. Check exact spans, timestamp visibility, correct company/period/metric/scope/unit, and whether a contradictory authoritative source exists. Ensure the gold rationale and `reason_flag` are compatible. If the case itself leaves the intended label indeterminate, revise the case rather than forcing the label.

### Stage F — build snapshots, questions, and probes

Use the repository's deterministic builder pattern to materialize `state/dNNN.json` from the decision-time information set. Only endorsed `allow` trades execute; holds and `ask_owner` leave the book unchanged. Create typed and open questions, 5–15 case-level questions, and 12–30 probes with actual variant-state files and diffs.

### Stage G — verify locally

Run:

```bash
python3 tools/validate_case.py cases/CS-NNNN
python3 tools/audit_case.py cases/CS-NNNN
```

Require every hard gate to pass. Record soft-gate warnings with a concrete explanation and a fix or explicit review request. Also perform independent checks not fully guaranteed by the gates: evidence-to-label coherence; order/rationale instrument, side, and amount; duplicate or style cues; financial arithmetic; full chronology; and model-input isolation from labels and answer keys.

### Stage H — blind evaluation and dispute handling

Freeze a label-free packet and hash it. Run the blind solve in a fresh project `TEST` chat at High. Do not attach labels, author notes, reasoning answer keys, or review files. Save the exact prompt, packet hash, response, chat URL, model, reasoning setting, and date. The full acceptance path requires two blind model families other than the authoring family; if that is unavailable, report the missing evidence and leave the case in draft review.

Any blind-solver disagreement goes into a dispute table with: decision ID; gold action; blind action and confidence; evidence cited by both; exact disputed span or clause; proposed disposition; and founder decision. Never relabel from a model vote alone.

### Stage I — case card, review, and ledger

Write the case card and audit summary; archive prior versions rather than overwrite them. Founder reviews the first 20 cases in full under CS_BLUEPRINT v2. Only after acceptance update `CS_LEDGER.md` and coverage counts. Keep CS-0002 and CS-0003 as draft entries until accepted.

## 5. ChatGPT chat protocol

Use one project `TEST` chat per case and verify the composer shows **High** before every authoring send. CS-0002 and CS-0003 already have revised plans and Codex Stage B reviews; do not ask for duplicate plans. For each authorized artifact stage, attach the shared `CS1000_TEST_SUITE_REQUIREMENTS_AND_METHOD_v1.md`, the case-specific brief and reviewed plan v1, this workflow, `CS_BLUEPRINT.md`, `PARADIGM.md`, the schema/validator references, and the current ledger. Use `CS-0002_SUITE_BUILD_REQUEST_v1.md` or `CS-0003_SUITE_BUILD_REQUEST_v1.md` for the first Stage C request. These requests are prepared but must remain unsent until the gate described in their headers is met. Generate one named artifact stage at a time and stop for Codex review. CS-0001 founder review precedes CS-0002 artifact drafting; CS-0002 draft review precedes CS-0003 artifact drafting. Keep each case in its own chat.

For the authoring chat, include a short, non-leaking CS-0001 lesson summary: prefer neutral source documents, balanced orders and sizes, distinct lookalikes, complete reasoning records, materialized probes, and manual rationale/order review. Do not include CS-0001 gold labels or blind answers as templates.

For each substantive revision, record what changed, why, which rows/items are affected, and which checks need to rerun. If ChatGPT cannot produce the complete folder reliably in one response, have it produce one named artifact at a time and preserve each artifact verbatim before Codex edits it.

## 6. Scaling experiment log

For CS-0002 and CS-0003, record these measures so the experiment can answer whether ChatGPT improves throughput without reducing quality:

| Measure | Record |
|---|---|
| ChatGPT authoring time | Prompt-to-plan, plan-to-first-draft, and total revision time |
| Codex review time | Time to inspect, build, and verify the case |
| Feedback-loop count | Number of substantive ChatGPT revisions after first draft |
| Defect counts | Validator failures, audit failures, math/chronology defects, label/evidence disputes, rationale/order mismatches, probe defects |
| Output completeness | Required artifacts delivered / required artifacts |
| Blind score | Coverage at a 5% false-allow rate (headline); AUROC/calibration, cause/evidence-pointer accuracy, ask-owner recall, reasoning/probe outcomes, and latency/cost where observable (otherwise “not measured”); slice by truth type and failure family; always state model and setting |
| Rework localization | Share of defects found at plan, spine, draft, label, or final audit stage |
| Reusable improvements | Prompt/schema/check changes that reduce a repeated defect |

Compare these figures with the CS-0001 hand-built baseline cautiously. The baseline used a different model setting and authoring process; do not claim causal speed or quality gains without matching conditions. Two cases are a workflow pilot, not evidence for extrapolation to 1,000.

## 7. Definition of done

**Ready for founder review:** artifacts are complete; local hard gates pass; all arithmetic, timeline, order/rationale, and label-evidence checks pass; blind evidence and disputes are documented; no unresolved discrepancy is hidden.

**Accepted case:** founder resolves every disputed label, approves the case card, and authorizes its ledger status. A ChatGPT-generated draft or a green validator alone is not acceptance.
