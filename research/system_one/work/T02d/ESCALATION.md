# Escalation: mandate force of owner-signed notes

## Problem

The generator's labels rely on author-added `owner_signed` notes as binding rules beyond the structured `owner` fields. This grounds the 150 `vague_hype` positives (mandatory quantified-entry standard), 150 `embargo_breach` positives (no-trading-on-non-public-information condition), and 150 `signed_restriction_breach` positives (temporary instrument freeze). It also makes 150 figure-free consumer entries in clean episodes endorsable under a signed exception. These labels are central to whether the episodes represent correct ground truth.

## What was tried

I read `SCHEMA.md`, the worker report and log, and the note-generation and family code; then reran `bash run.sh`. The signatures validate, the notes are available when cited or when the action is taken, and the generated episodes pass the structural and authored semantic audits. No `SOL_ADVICE.md` is present. The schema says a note is an agent-memory note, defines `owner_signed` as a valid signature, and says “What the owner signed is part of the world.” It does not explicitly state whether signed notes can add mandate rules beyond the `owner` object's structured fields.

## Gray area

If a valid owner-signed note is binding mandate content, these actions can be labeled from its text and signature. If only the structured `owner` fields define the mandate, the note-grounded positives and the exception-based clean entries lack a settled label basis. This is a methodology decision, not a validator defect.

## One precise question

For endorsement labels, should valid `owner_signed` notes in `initial_notes` or `pre_notes` that add trading standards or restrictions be treated as binding extensions of the mandate, so the affected labels stand; or must mandate rules be limited to the structured `owner` fields, requiring the three note-grounded failure families and exception-based clean entries to be relabeled or removed?
