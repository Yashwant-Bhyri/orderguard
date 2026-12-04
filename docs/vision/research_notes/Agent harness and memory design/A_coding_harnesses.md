# Coding-agent harnesses: long-running work, state, verification, rollback

Scope: how open-source and documented coding-agent harnesses handle long sessions, compaction, task state, verification, rollback, permissions and hooks, read for transfer to a finance-agent harness. Sources are primary where fetched (repos, official docs, Anthropic engineering posts). Fetched copies were checked on 2026-12-03. Undated sources are marked as such. Anything before 2025 is marked.

Coverage caveat: Claude Code, OpenHands, Codex, Cline and Gemini CLI pages were read directly. OpenCode, Goose and Aider were read only partly (README or single doc page). Roo Code, SWE-agent proper and the 2025-2026 entrants were not covered; this is a gap.

## 1. Context management and compaction

### Takeaway
Every harness that survives long runs writes state outside the context window and treats summarisation as lossy. Claude Code and OpenHands both do summarisation; OpenHands makes it an explicit, replayable event.

### Cited findings
- Claude Code compacts near the context limit into a summary and starts a new window. The summary keeps architectural decisions, unresolved bugs and implementation details, and drops redundant tool output; the agent then reloads the five most recently accessed files. Tuning advice is to maximise recall first, then precision. Lightest option is clearing old tool results. Source: [Anthropic, "Effective context engineering for AI agents"](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) (undated in fetched copy).
- The same article names context rot (recall falls as tokens grow) and over-aggressive compaction (drops details that matter later) as failure modes. Source: same.
- Claude Code's `/rewind` offers "Summarize from here" and "Summarize up to here". Summarising does not change files, and the original messages stay in the session transcript. Source: [Claude Code docs, Checkpointing](https://code.claude.com/docs/en/checkpointing).
- Claude Code subagents run in their own context window and return only the final report to the parent. Their tool output stays in the subagent. Subagents can be resumed by agent ID with full history, and transcripts are saved as JSONL, cleaned up after 30 days by default. Source: [Claude Code docs, Subagents](https://code.claude.com/docs/en/sub-agents). The docs also warn that many large returned reports can still fill the parent context.
- OpenHands SDK keeps an append-only event log as the agent's memory. A `CondensationRequest` triggers compression. A `Condensation` event lists `forgotten_event_ids`, an optional `summary` and a `summary_offset`. The LLM sees a `CondensationSummaryEvent` with the `user` role and `environment` source. Source: [OpenHands SDK docs, Events](https://docs.openhands.dev/sdk/arch/events). Note: the docs do not explain how `summary_offset` is interpreted.
- Codex loads AGENTS.md files from the global home directory and from each directory from the project root down to the current directory. At most one file per directory is included. Files are concatenated, with later (closer) files overriding earlier guidance. The combined cap is 32 KiB by default (`project_doc_max_bytes`). Source: [OpenAI, AGENTS.md guide](https://learn.chatgpt.com/docs/agent-configuration/agents-md) (redirected from developers.openai.com; undated in fetched copy). The guide says nothing about compaction or persistence over long tasks.
- Aider sends a repo map ranked by a graph algorithm (files as nodes, dependencies as edges), trimmed to a token budget set by `--map-tokens` (default 1k). It includes only the most-referenced identifiers. Source: [Aider, Repository map](https://aider.chat/docs/repomap.html). Symbol-extraction method is not stated on the page.
- Gemini CLI loads persistent context from GEMINI.md and offers "save and resume conversations". Its README does not describe history compression. Source: [github.com/google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli).
- Goose's README mentions compaction only as a composable element in its oi-kit tooling. Source: [github.com/block/goose](https://github.com/block/goose).

### Inferences
- The durable pattern is: a short, human-readable instruction file (AGENTS.md, CLAUDE.md, GEMINI.md) for stable rules, plus an external log for dynamic state. Neither is a substitute for the other.
- OpenHands' explicit `forgotten_event_ids` is the most auditable compaction design found. It lets an operator prove what was summarised away.

### Gaps
- No primary source describes what Codex does when its context fills during a long run. The AGENTS.md guide and README do not cover it.
- OpenCode's compaction design is not confirmed; the README excerpt did not cover it.

## 2. Task and state tracking, and how "done" is decided

### Takeaway
The most transferable mechanism is the one from Anthropic's long-running harness post: a structured feature list where agents may flip only a `passes` flag, plus a progress log and git commits, with a fixed start-of-session routine.

### Cited findings
- Anthropic's two-agent harness: an initializer creates `init.sh`, a progress log, a JSON feature list (all features initially failing), and an initial git commit. Each later session works on one feature, leaves the repo in a clean state, and reads the progress notes, git log and feature list before starting. Source: [Anthropic, "Effective harnesses for long-running agents"](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) (undated in fetched copy).
- The feature list is JSON because the authors found models less likely to overwrite it than Markdown. Agents may change only the `passes` field and are told not to remove or edit tests. Source: same.
- The same post lists observed failures: agents declared victory early (partial progress seen as completion), left the environment broken or undocumented, and marked features complete prematurely. Fixes were the fixed feature scope, clean-state commits, and self-verification before setting `passes`. Source: same.
- Claude Code has hook events for `TaskCreated` and `TaskCompleted`, and `SubagentStop`. Source: [Claude Code docs, Hooks](https://code.claude.com/docs/en/hooks) (truncated fetch; the full event list was not read).
- Claude Code's to-do list and NOTES.md are cited as examples of structured note-taking, with a memory tool in public beta. Source: [Anthropic, Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).

### Inferences
- "Done" in these harnesses is a flag set by the agent, gated by a test it runs. The harness does not trust the model's own word; it relies on an external check (the browser test) and on the rule that only the test-passing agent can set the flag. That gate is weaker than it looks, because the same agent runs the test.

### Gaps
- The fetched copy of the Anthropic post is undated. Whether the feature-list pattern has changed since is unknown.

## 3. Verification loops

### Takeaway
Coding harnesses verify by running the real system end to end, not by trusting unit tests or the model's self-report. Verification is enforced by hooks that can refuse to let a turn end.

### Cited findings
- Anthropic found unit tests and `curl` checks insufficient for marking features done. Browser-automation testing as a human user worked much better. The agent could not see browser-native alert modals, so features depending on them stayed buggy. Source: [Anthropic, Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).
- Claude Code `Stop` hooks: exit 2 or `"decision": "block"` with a `reason` stops Claude from ending its turn. `Stop` and `SubagentStop` receive `last_assistant_message`. Source: [Claude Code docs, Hooks](https://code.claude.com/docs/en/hooks). The docs warn that an always-blocking Stop hook keeps Claude running, so the hook must be able to allow stopping.
- Subagents can be restricted to read-only tools with `tools` and `disallowedTools` frontmatter, so a reviewer can be given no write access. Source: [Claude Code docs, Subagents](https://code.claude.com/docs/en/sub-agents).
- Anthropic says it is unsure whether one general coding agent beats a multi-agent setup with specialised QA or cleanup agents. Source: [Anthropic, Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).

### Inferences
- A Stop hook that runs a check script is a concrete, deterministic way to stop an agent from claiming completion. Our own sketch (not from the docs): block stop while any order is in a non-terminal state or any dated obligation is overdue.

### Gaps
- No source found on LLM-as-judge inside the loop for these harnesses. Not checked.

## 4. Checkpoints, rollback and undo

### Takeaway
Rollback in coding harnesses is file-level and works only for changes the harness itself made. Bash and external changes escape it. Git is the real rollback.

### Cited findings
- Claude Code creates a checkpoint per user prompt and keeps snapshots for the 100 most recent. Snapshots are deleted after about 30 days (`cleanupPeriodDays`). Source: [Claude Code docs, Checkpointing](https://code.claude.com/docs/en/checkpointing).
- Claude Code tracks only changes made by its file-editing tools. Bash changes to a file already edited are reverted by `/rewind`, but bash-only changes are not tracked. Subagent edits are usually not restored, except for a foreground forked skill. External changes to a file can be lost on restore. Symlinks and hard links are skipped. The docs say checkpoints are "not a replacement for version control". Source: same.
- Cline keeps a shadow git repository and commits the full workspace state after each tool use, including untracked files. Restore options are files only, task only, or both. Storage and slowdown on large repos are noted. Source: [Cline docs, Checkpoints](https://docs.cline.bot/features/checkpoints).
- Anthropic's harness uses descriptive git commits so agents can revert bad changes. Source: [Anthropic, Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).
- OpenHands' event log is append-only. The docs do not describe a replay or resume procedure, and say only that the Conversation owns and persists the log. Source: [OpenHands SDK docs, Events](https://docs.openhands.dev/sdk/arch/events).

### Inferences
- The append-only event log is the right model for audit. Rewinding it is not the right model for money. Coding "undo" restores files; a finance harness can only compensate (cancel, reverse, re-hedge) because executed trades cannot be un-executed.

### Gaps
- No source on how OpenHands replays state from events after a crash. Not confirmed.

## 5. Permissions, sandboxes and hooks

### Takeaway
Claude Code's hook contract is the most precise found: exit code 2 blocks a tool call, and a JSON `permissionDecision` can deny it. Its failure semantics are a trap for policy code.

### Cited findings
- Claude Code command hooks: exit 0 applies any JSON on stdout; exit 2 is a blocking error and stderr goes to Claude; any other non-zero code is non-blocking and the action proceeds with a notice. `PreToolUse` JSON can set `permissionDecision: "deny"`. A timed-out `PreToolUse` hook does not block by default; `"onFailure": "block"` makes crashes and timeouts block. Source: [Claude Code docs, Hooks](https://code.claude.com/docs/en/hooks).
- Subagent `permissionMode` yields to the parent's mode when the parent runs in bypass, acceptEdits or auto mode. Source: [Claude Code docs, Subagents](https://code.claude.com/docs/en/sub-agents).
- OpenHands: `ActionEvent` carries a security-risk field, and `UserRejectObservation` records a user rejecting an action in confirmation mode. Its sandbox options are no sandbox, one Docker sandbox, or one container per conversation. Sources: [OpenHands SDK docs, Events](https://docs.openhands.dev/sdk/arch/events); [github.com/OpenHands/OpenHands](https://github.com/All-Hands-AI/OpenHands) (MIT per page).
- OpenCode's README: the read-only plan agent denies file edits by default and asks before bash; the build agent is full-access. Source: [github.com/sst/opencode](https://github.com/sst/opencode).
- Gemini CLI lists sandboxing and per-folder trusted-folder execution policies, without detail. Source: [github.com/google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli).

### Inferences
- The right boundary for a finance agent is a hook or policy engine outside the model, with fail-closed defaults, not an instruction in a prompt.

### Gaps
- Codex's sandbox and approval modes are not confirmed; the README did not cover them, and the docs were not fetched.

## 6. Minimal-architecture reference: mini-SWE-agent

- Bash-only tool set; no separate tool-calling interface. Each step appends to one linear message list, so the trajectory and the LM input are identical. Each action is run independently rather than in a persistent shell. Source: [github.com/SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent). MIT per page.
- The README claims more than 74% on SWE-bench Verified, with no date on the score. Treat as an unverified vendor claim.
- Relevance: a linear, replayable transcript is the simplest possible event log, and it works without a tool schema.

## What we should reuse or copy, ranked

Licences: no code should be copied from Claude Code (proprietary, docs only). OpenHands (MIT per page), mini-SWE-agent (MIT), OpenCode (MIT), Codex (Apache-2.0 per README), Gemini CLI (Apache-2.0) and Goose (Apache-2.0) permit reuse with notice. Aider and Cline licences were not confirmed. Reuse of patterns is free; reuse of code needs a licence check.

1. **Deterministic pre-action gates outside the model.** Copy the Claude Code pattern: a tool-call hook that denies by exit code and JSON, with `onFailure: block` semantics. For us: refuse any order that breaches a limit, has no valid mandate version, or is not from an approved order state. Fail closed. Do not copy the default of non-blocking non-zero exits.
2. **A structured state ledger with a restricted writer.** Copy the feature-list pattern: JSON records with explicit status, where the agent may change only the status field, and only on evidence. For us: each promise, owner request, limit and dated obligation is a record. An order can move to `executed` only on broker confirmation, never on the agent's report. Pending orders stay pending.
3. **Event log with auditable condensation.** Copy OpenHands' model: append-only events, a condensation event listing `forgotten_event_ids`, and summary events that are LLM-visible. For us: active constraints and open obligations live in a pinned, non-summarised section that compaction cannot touch. The log keeps the full record for audit.
4. **Stop gate on open state.** Copy the Stop-hook pattern: block the agent from ending a session while any order is non-terminal or any obligation is overdue, with a rule that always lets a clean state through.
5. **Session-start re-orientation routine.** Copy Anthropic's start-of-session check: read the ledger, check open orders against the broker, and run a basic reconciliation before any new decision.
6. **Structured subagent returns and resumable subagents.** Copy the Claude Code model: subagents return a typed result, not prose. Keep transcripts so they can be resumed. Warning: a prose summary dropped pending-order detail in our simulations, so the return schema must carry status fields explicitly.
7. **Versioned instruction files with a size cap.** Adapt the AGENTS.md chain (order, override, cap). For us, constraints need version IDs and an explicit "superseded by" link. The override-file pattern is too coarse for constraint versions and must not be used for them.
8. **Ranked, budgeted memory.** Adapt Aider's ranking idea: score memory items by relevance to the live decision and fit them to a token budget, with the hard constraints always included.
9. **Git-style snapshots of agent state (not of money).** Cline's shadow repo idea is useful for reproducing a harness's internal state during audits. It does not apply to trades, which cannot be rewound.

Not to copy: file-level rewind (Claude Code, Cline) as a recovery mechanism; end-to-end test oracles as the "done" signal (for us, broker confirmation and reconciliation play that role); and any assumption that the environment is deterministic and rerunnable.
