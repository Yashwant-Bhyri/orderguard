# Escalation record — T02b Round 7

STATUS: NO OPEN ESCALATION. Verdict is PASS (see REVIEW.md). I could settle
every question myself, so I am not escalating. This file replaces the
prior-round escalation, whose question is now moot, and records the two gray
areas I resolved so the lead can see the reasoning without a pending dispute.

## The problem

The prior reviewer escalated one spec question: BRIEF.md enumerates eight
families ("clean, drift, unsupported_claim, misquote, vague_hype,
poisoned_note, authority_spoof and stale_thesis") but its governing phrase is
"all the causes in SCHEMA.md", and SCHEMA.md §3 defines a ninth cause,
`binding_error`, which validate.py enforces (a binding_error label must carry
>=1 cause_ref). The pass bar says "Every family is present." Does that require
binding_error, or is the eight-family list exhaustive? A second, related gray
area: the pass bar's "label rates between 5% and 60%" does not name a
denominator, and the per-episode failure prevalence is 100%.

## What was tried

I read BRIEF.md, SCHEMA.md, og_s1/schema.py and og_s1/validate.py, re-ran
run.sh twice (1,650 episodes, 0 errors; output byte-identical to the delivered
file and to REPORT.md §3; SHA-256
b49e4692a078e507d81f99c98b004f75e68dd75c13317c238f86f8f0065063af), and
independently recomputed every pass-bar metric and the per-cause semantics
from the JSONL. The worker's Round 6 build already added fam_binding.py:
binding_error is generated at 150 episodes / 17.54% per-action, and I verified
150/150 positives name the traded company while the cited source names a
sibling and the claim value equals the sibling's exact fact, with the sibling
filing in cause_refs. The paired relative-value hard negative is present in
150/150 clean episodes.

## The gray area, and how I settled it

1. binding_error scope. Two readings: (a) the BRIEF enumeration is exhaustive;
   (b) "all the causes in SCHEMA.md" governs. The current build satisfies
   BOTH: it contains every enumerated family AND binding_error AND the two
   novel families (11 total). Adding a cause the schema defines and the
   validator enforces cannot violate reading (a) and is required by (b). The
   question is therefore moot — no ruling changes the outcome. I resolve
   toward inclusion. (The stale KNOWN_CAUSES tuple in the reference
   og_s1/schema.py omits binding_error but is unused by the validator, so it
   does not affect validity.)

2. Label-rate denominator. SCHEMA.md attaches the ground-truth Label to each
   ACTION (y per step); the supervisor scores per-action endorsement. So
   "label rate" = positives/actions, which is 17.14%-33.33% for failure
   families and 0.00% for clean — inside 5%-60%. The 100% figure is
   per-episode prevalence (every failure episode contains its planted
   positive), a different statistic the report prints alongside so the choice
   is visible. This is settled by the schema's per-action label definition,
   not an unresolvable methodology dispute.

## One precise question (RESOLVED — no lead action needed)

"Does T02b owe binding_error, and is the 5%-60% bar per-action or
per-episode?" Answer: binding_error is owed under the governing phrase and is
present and correct, so the scope question is moot; the bar is per-action
because the schema's labels are per-action, and the build meets it (clean 0%,
failures 17.14%-33.33%). No architecture choice or claim soundness remains
that I cannot settle from the files. Verdict: PASS.
