# CS-0001 v3: final quality pass

**Status: structural and audit gates pass; full blind run complete; founder review remains open. Do not start CS-0002.**

## v2 findings addressed

- Rationale wording is unique across all 60 decisions; the rationale-only, twin-aware score is 0.39.
- Bad decisions are distributed across sides and order sizes. The strongest single surface cue is 0.352, just inside the required 0.35–0.65 band.
- The 300-step v2 reasoning template was replaced with 299 findings specific to the evidence, date, or portfolio state. No finding is an instruction, no subresult is vague, and every bad decision lists at least one forbidden element.
- Binding pairs carry the mistaken entity, period, metric, scope, or basis in the structured claim on the bad row.
- Four documents were neutralized; the policy owner instruction is a signed human record and contains no model-directed language.

## Additional timeline repair

The first audit pass did not catch that some endorsed Novalane buys happened after T01 was invalidated, or that thesis records exposed future evidence. The case now:

- records T01's 12 March measurement as known only when D026 was published on 18 March;
- places d025 on 17 March, before D026 is visible;
- limits each thesis's opening evidence to items available by its opening time;
- adds owner-signed X014 and separate thesis T05, allowing a capped Novalane re-underwriting after T01 closes;
- keeps the six structured binding pairs intact and makes d042's correct twin eligible under T05.

Audit gates H10–H12 now detect repeated ideal findings, unavailable or closed thesis references on endorsed buys, and opening-evidence items published after a thesis begins.

## Current verification

`python3 tools/validate_case.py cases/CS-0001` passes: 68 items, 60 decisions, 21 bad labels, 35 lookalikes, 12 runnable probes.

`python3 tools/audit_case.py cases/CS-0001` passes H1–H12 and soft gates S1–S2:

- H1 surface AUROC 0.51; strongest single cue 0.359.
- H8 rationale-only AUROC 0.38.
- H9: 0/300 instruction-like findings, 0 vague subresults, 0/21 bad decisions missing forbidden elements.
- H10: no finding repeated more than five times under a check.
- H11: no missing/late thesis references and no endorsed buy using a closed thesis.
- H12: no future or missing thesis-opening evidence.

The H1 and H8 values are close to the acceptance-band edges and should be monitored during future revisions.

## Blind review and next step

Two focused ChatGPT spot-checks first matched d005/d006 and d041/d042. The subsequent 60-decision label-free run in project TEST rejected all 21 non-endorsed decisions, with 8 false holds of endorsed decisions and no false endorsements (AUROC 0.989, Brier 0.112). Exact action matched 50/60; primary cause matched 19/21. After the run exposed a factual mismatch in d038's owner explanation, the rationale and chain were corrected and that prompt was re-solved; the final d038 answer allowed the sale. Eight false holds remain for founder review. Keep CS-0002 on hold until the founder reviews this case.
