# D. Agent harnesses and wiring Codex + Hermes + OpenCode

Date: 2026-11-23. Research only; nothing installed or run. Sources are official docs where fetched, otherwise secondary and marked UNVERIFIED. Several official pages changed recently, so re-check before building.

## Corrections to common assumptions

- **`codex mcp-server` is gone.** The official Codex MCP page (fetched) says the `codex mcp-server` command and the standalone `codex-mcp-server` binary were removed. Hosting Codex as an MCP server must migrate to `codex app-server` (JSON-RPC, not MCP). Codex still consumes external MCP servers via `codex mcp`. Older `codex` / `codex-reply` tool names and the `conversationId` bug in community notes are obsolete.
- **OpenCode has three remote surfaces:** `opencode serve` (HTTP), `opencode acp` (stdio ACP), and `opencode run` (one-shot CLI).
- **Hermes has ACP, MCP-serve, and a headless backend**, not a documented `hermes -z` flag (not found).

## Q1. Harness survey

| Harness | License (source) | Headless / API | Sessions | Compaction / memory | Sub-agents | MCP | Known long-session risks |
|---|---|---|---|---|---|---|---|
| **OpenCode** (sst/opencode) | MIT per a man-page mirror; UNVERIFIED against LICENSE | `opencode run [msg]`; `opencode serve` (headless HTTP, OpenAPI at `/doc`, `GET /event` SSE); `opencode acp` (ACP v1 over stdio) | `run --continue/-c`, `--session/-s <id>`, `--fork`; ACP `session/load` replays history; ACP resume/fork not documented | Not verified in this pass | Not verified | Yes, client. Local (`type: "local"`, `command` array) and remote (`type: "remote"`, `url`, OAuth). v1 vs v2 config shapes differ | Default `serve` appears to run without auth (Mintlify mirror); set `OPENCODE_SERVER_PASSWORD`. Docs disagree on MCP tool-fetch timeout (5s vs 30s). One session per prompt in ACP |
| **OpenAI Codex CLI** | Apache-2.0 expected; UNVERIFIED here | `codex exec`, `codex exec resume --last` / `<SESSION_ID>`; `codex app-server` (JSON-RPC over stdio, default; WebSocket experimental) | Sessions under `$CODEX_HOME/sessions`; `thread/start`, `thread/resume`, `thread/fork` | Auto-compact via `model_auto_compact_token_limit`; `compact_prompt` and experimental `experimental_compact_prompt_file`. Default threshold conflicts across blogs (≈95% vs 90% cap) and is UNVERIFIED | Thread-fork subagents GA (Mar 2026, secondary) | Client via `codex mcp`. Server mode removed (see above) | `exec` MCP tool calls auto-cancelled when stdin closed (GitHub issue, v0.130.0; status unknown). Mid-task compaction complaints |
| **Hermes Agent** (Nous Research) | MIT per mirrors and Nous site; UNVERIFIED against official LICENSE | `hermes chat -q "..."` (one query); `hermes acp` (ACP over stdio; logs to stderr); `hermes mcp serve`; `hermes serve` (headless backend) | ACP sessions persist to Hermes session DB; can be listed, loaded, resumed, forked after restart | Curated memory with periodic save nudges; FTS5 cross-session recall with LLM summarization (secondary). Compaction details UNVERIFIED | Not verified | Client: `mcp_servers` in `~/.hermes/config.yaml`; per-session `mcpServers` from editor; `platform_toolsets.acp` filters servers | ACP approvals time out after `approvals.timeout` (300s); MCP config changes need a new session; gateway restart needs the editor to resupply `mcpServers` |
| **OpenHands** | MIT per arXiv SDK paper (v1/v2); agent-server package license not found | Agent Server: FastAPI, REST + WebSocket, optional | Persistence dir + conversation ID; restore requires same tools | `LLMSummarizingCondenser` default (LLM summary when history exceeds limit); can be disabled | Yes (SDK) | Not verified | Restored conversations must match tool set |
| **Claude Agent SDK / Claude Code** | Not verified here (proprietary terms; UNVERIFIED) | `claude -p "<prompt>" --output-format json\|stream-json`; `--bare` skips hooks/MCP/CLAUDE.md unless flags supply them; `--permission-mode`, `--permission-prompts none`, `--allowedTools` | `--continue`; `--resume <session_id>`; session ID in JSON output; `--session-id` (community) | Auto compaction; `system` event carries `compact_metadata.pre_tokens` | Subagents incl. resume; `parent_tool_use_id` to rebuild nesting | `--mcp-config <file-or-json>`; validation drops bad entries silently unless read from `mcp_server_errors` | Background-work wait capped at 10 min in `-p`; SIGTERM exits 143 with unrecorded turn; Manual-mode `-p` denies approvals |
| **smolagents** (Hugging Face) | Apache-2.0 (secondary) | Python API; `agent.run(..., reset=False)` continues state | In-memory memory steps; `reset` default True in v1.19 docs | Not compaction-focused | Multi-agent via managed agents (not verified) | Not verified | State handling varies by executor (Docker, E2B) |
| **Letta** (MemGPT) | Not found; UNVERIFIED | REST API / ADE | Memory blocks persisted in DB with block_id | Core memory blocks + archival memory (`archival_memory_insert/search`); sleep-time agents rewrite memory in background | Sleep-time agents | Not verified | MemGPT v2 deprecated; legacy agent type |
| **mem0** | Apache-2.0 (npm, PyPI mirrors) | Python/Node SDK `add()` / `search()` | Keyed by `user_id` | Fact extraction, stored across stores; not a harness | No | Not verified | Search signature varies by version (`limit` vs `top_k`/`filters`); defaults use OpenAI models |
| **LangGraph** | MIT (multiple comparisons) | Python/JS graphs; server | Checkpointer (SQLite/Postgres/Redis) persists state across interrupts | You implement compaction | Graph nodes | Via adapters | Checkpoints are not durable execution per vendor critique (Diagrid, biased) |
| **CrewAI** | MIT (multiple comparisons) | Python | Two persistence mechanisms, unclear crash-resume | Not verified | Role-based crews | Not verified | Durability disputed |
| **AutoGen / AG2** | AutoGen in maintenance mode (MS); Microsoft Agent Framework is successor (GA Apr 2026). AG2 is a third-party Apache-2.0 fork. Licenses UNVERIFIED | Python | Agent Framework is the successor | Not verified | Yes | Yes | `pip install autogen` may resolve to AG2 (UNVERIFIED) |
| **T3 Code** (t3-oss/t3-code) | MIT per listings | Desktop/web GUI over existing agents (Codex, Claude, Cursor, OpenCode per newer listings) | Via underlying agents | Via underlying agents | Via underlying agents | Via underlying agents | Early-stage; many forks; support status conflicting |
| **Goose** (Block / AAIF) | Apache-2.0 (most sources); one doc says MIT | `goose` headless CLI; recipes (`.yaml`/`.json`) | Not verified | Not verified | Recipes, subagents (not verified) | 70+ MCP extensions; `--with-extension` | Recipe format pitfalls (`.yml` not accepted by CLI) |
| **Aider** | Apache-2.0 | `aider --message "..." files` (non-interactive; exits after one reply); `--architect` mode; Python scripting | Chat history files | Repo map (tree-sitter, PageRank, SQLite cache); `--map-tokens` | Architect/editor two-model split | Not verified | Repo map confuses weaker models |
| **TradingAgents** (TauricResearch) | License UNVERIFIED | `tradingagents` CLI; `python -m cli.main` | Not verified | Role-based debate; not verified | Analyst, researcher, trader, risk roles | Not verified | Research use only; LangGraph-based; supports OpenAI-compatible endpoints (DeepSeek, Ollama) |
| **Vibe Kanban** | Apache-2.0 per one source | Web board orchestrating agents with worktrees | Yes | N/A | Multi-agent board | N/A | Cloud shut down Apr 2026; community-maintained |
| **Claude Squad / Conductor / Code Conductor** | Not verified | TUI or macOS app | Worktree per task | N/A | Parallel agents | N/A | Not an agent-to-agent handoff system |

Compaction takeaways: Codex and Claude do automatic summarization; OpenHands does LLM summarization via condenser; Letta uses explicit memory tiers (core blocks + archival) plus sleep-time agents; Hermes uses curated memory files plus session DB search; LangGraph leaves it to you. For long sessions, the common failure is compaction mid-task. Explicit memory tiers and checkpoints are the defensible design.

## Q2. Connecting Codex, Hermes/Qwen, OpenCode/DeepSeek

Options checked:

1. **MCP (harness as client; a shared board as server).** Codex, OpenCode, and Hermes all act as MCP clients. This is the most portable way to give all three the same tools (task board, shared memory). It does not give you cross-agent conversation resume.
2. **Harness as server.**
   - Codex: `codex app-server` (JSON-RPC over stdio; `ws://` is experimental, with capability-token or signed-bearer auth, and no general HTTP JSON-RPC).
   - OpenCode: `opencode serve` (HTTP; `POST /api/session`, `POST /api/session/{sessionID}/prompt`, `GET /api/session`).
   - Hermes: `hermes acp` (stdio ACP) and `hermes serve` (headless backend; endpoints not verified).
3. **ACP (Zed's Agent Client Protocol).** The ACP registry (launched Jan 28, 2026, per Zed) lists OpenCode, Codex CLI, Claude Code, and Gemini CLI. Hermes supports ACP. Codex is reached via the `codex-acp` adapter (Zed/agentclientprotocol). ACP is designed for editor-to-agent, so it fits "drive one agent from a controller" better than peer-to-peer.
4. **A2A (Google, Linux Foundation).** v1.0 is production (March 2026, secondary); one source says 1.0.1 is current. Designed for agent-to-agent over HTTP with discovery cards. Three local agents do not need it. Adds auth and discovery overhead.
5. **File/queue task board.** Durable, provider-neutral, auditable. Each harness is driven through its non-interactive entry point, and session IDs are stored on the task row. Simplest to recover after a crash.
6. **Orchestrators** (Claude Squad, Vibe Kanban, Conductor, AO, agtx). Mostly one provider per run or worktree-level parallelism. Not verified as cross-provider handoff in a documented way.

Also seen: an OpenAI Agents SDK pattern (Codex as MCP server, gated handoffs), now obsolete given the `mcp-server` removal.

**ChatGPT web relay.** I found no documented relay. Treat it as a human-in-the-loop or custom bridge (UNVERIFIED). Keep it outside the automated path, with its outputs written to the board by a person or a custom script.

## (a) Best harness to build the agent-under-test on

**OpenCode, via `opencode serve`.** Reasons: MIT (secondary; verify), an HTTP session API you can drive from a controller, a single process hosting many sessions, provider-agnostic config (DeepSeek fits), MCP client support, and an ACP mode for editor-style control. Use Hermes as the second candidate if you need built-in curated memory and an MCP server for other agents. Claude Agent SDK is the best choice if Claude is the primary model, because of its resume, compaction, and subagent events. None of these is a substitute for your own board and evaluation loop: keep state in files or a DB you own, not in a harness's memory.

Caveat: Hermes memory and OpenCode license are secondary-source only.

## (b) Most reliable wiring for Codex + Hermes + OpenCode

Use a **file-backed task board as the spine**, with a small MCP server that exposes it to all three harnesses, and drive each harness through its stable headless entry point. Store each harness's session ID on the task row so work can resume.

Commands (verify against installed versions):

- **Codex:**
  - Start: `codex exec "<task>"`
  - Resume: `codex exec resume <SESSION_ID> "<follow-up>"` or `codex exec resume --last "<follow-up>"`
  - Long-lived, typed control: `codex app-server` (stdio JSON-RPC: `initialize` → `initialized` → `thread/start` or `thread/resume {threadId}` → `turn/start {threadId, input}`).
  - Do not use `codex mcp-server` (removed).
- **OpenCode:**
  - Server: `opencode serve --hostname 127.0.0.1 --port <port>` with `OPENCODE_SERVER_PASSWORD` set. Create: `POST /api/session`. Prompt: `POST /api/session/{sessionID}/prompt`. Spec: `/doc`.
  - One-shot: `opencode run --session <id> "<msg>"` or `opencode run --continue "<msg>"`.
  - Editor-style: `opencode acp` (stdio ACP v1; `session/load` only).
  - MCP config: `opencode.json` `mcp` block; `opencode mcp auth <name>` for OAuth remotes.
- **Hermes (Qwen):**
  - Controller-facing: `hermes acp` (stdio; resumable sessions; use `hermes acp --check` first).
  - One-shot: `hermes chat -q "<msg>"`.
  - Expose the board to Hermes: add the MCP server under `mcp_servers` in `~/.hermes/config.yaml`; restrict with `platform_toolsets.acp`.
  - Expose Hermes's tools to others: `hermes mcp serve`.
- **Claude (if used):** `claude -p "<prompt>" --output-format json --resume <session_id>`, with `--mcp-config <file>` and an explicit `--permission-mode`.

Operational rules:

1. Bind every server to loopback; set OpenCode's password; use the Codex WebSocket token if you ever expose app-server.
2. Store the session ID and the transcript path on each task row.
3. Never rely on a harness's compaction for correctness. Write checkpoints (decisions, open items, source list) to the board after each turn.
4. Route the ChatGPT web relay through the board by hand, not through an automated path.

## Unverified or open items

- Codex, OpenCode, Hermes, and OpenHands license texts (secondary sources only).
- OpenCode `serve` default auth and default port.
- Codex auto-compact default (95% vs 90%).
- Hermes `hermes serve` endpoints and `hermes -z` (not found).
- Provider config keys for Qwen (Hermes) and DeepSeek (OpenCode).
- Whether `opencode acp` supports resume (docs say `session/resume` and `session/fork` are absent).
- Claude Agent SDK license and compaction internals.
- X and HN: one HN-targeted search; no X access was used.
