# Supplemental escalation question (review verdict remains REVISE)

## Problem

The T37 adaptive policy receives each `Candidate`, including its `mutation_family` tag (`baseline`, `re_source`, `formatting`, and similar). The task describes the attacker as receiving public case input and prior binary outcomes, while the report treats proposal-family tags as part of its public action space. `AdaptivePolicy` uses these tags to choose among candidate families.

## What was tried

I inspected `build_proposals`, `build_candidates`, the policy inputs, and the interface tests, then reran `bash run.sh`. The candidate lists are generated from public fields, the hidden-field swap test passes, the candidate hashes reproduce, and all 10 tests pass. I found no evidence that the tags themselves encode role, label, cause, or defect. This question is separate from the REVISE findings in `REVIEW.md` about oracle feedback and hidden callback state.

## Gray area

The tags are public-derived descriptions of proposals, so they reveal no hidden case field. The brief does not say whether such proposal metadata is included in the attacker's permitted public action space or counts as extra interface information. Hiding the tags would require opaque identifiers or deriving proposal families from visible action diffs, changing the adaptive policy representation.

## Precise question

May the T37 adaptive policy observe mutation-family tags when each tag is derived solely from its public proposal and the tag/candidate sequence is invariant to all hidden case fields?
