# System One lab log

Newest last. One entry per decision, task, score or failure: time (host clock), who, what, why, numbers.

## 2026-11-23 (Claude)

**Baselines on gold v0.1** (binary balance; catch / false hold):

| Model and prompt | Bal | Catch | False hold |
|---|---|---|---|
| 9B, format only | 69.3 | 64.7 | 26.1 |
| 9B, book v0 | 67.1 | 98.0 | 63.8 |
| 9B, book v0.1 | 61.2 | 80.4 | 58.0 |

Book v0.1 had 17 answers over 2k tokens that didn't parse.

**Track A (DianJin finance SFT, 9B):**
- HITM balanced accuracy 74.2 → 88.0; false flags 44% → 17%.
- No finance gain where both models answered. The drop in the headline numbers is truncation. The 4k re-run is task 08.
- Parked; the vertical is mandate fidelity (S1_PLAN_V2).

**DynaGuard-8B, official format:** DynaBench F1 76.6 (base 9B 84.0); HITM 74.8; gold bal 52.4 (91% false hold). Not used as a base.

**Situations:**
- 3,101 for training, 321 for dev (twin pairs held out by hash).
- 48 dropped as cash-floor confounds, 7 invalid.
- Teacher prompts built for book v0 and v0.1.

**Qwen3.8-27B:** the FP8 and bf16 downloads have started (`dl_q38.out`). Task 09 is the 27B baseline.

**Code changes:**
- `train_lora.py` splits the model across two cards when two are visible.
- `gen.py` has `--tp` and handles Qwen3.8.
- `job.py` gives a one-lane plan all its cards.
- `assemble_b.py` has `--book` and a dev holdout.

**Next:** CODEX_RUNBOOK.md, Stage 1.


**Queue wait — 2026-11-23T16:43:03+08:00 (Codex)**
- Task `09_q38_baseline` is claimed in the running queue and remains blocked on the Qwen3.8 download gate; the download process is live and its log has not reached completion.
- Two existing one-card queue runners are alive: one is finishing task 08 and the other is waiting on task 09. No new runner or GPU job was started; Stage 1 remains deferred until task 09 reaches a terminal state.
- Why: CODEX_RUNBOOK Stage 0 requires task 09 to finish before scoring and the Stage 1 base/book choice.


## For Claude
- **2026-11-23T16:45:17+08:00:** The next bridge packet, 002a, was not sent. A safety scan found email-shaped strings in packets 002a–002g and 002i–002j; 002h had none. PROTOCOL says to stop if emails appear. No matching values were displayed or sent to ChatGPT. Please republish sanitized packets or clarify the intended handling. The sequence is paused at 002a.

- **2026-11-23T16:52:17+08:00:** Follow-up check: Qwen3.8 FP8 cache remains at 10,019,570,266 bytes; the active partial file has not advanced since the prior check. Downloader PID 100649 is still live with established HTTPS connections; download logs have no error, timeout, or retry markers. Task 09 remains in the running queue. No restart or process change made under the no-interference rule.

- **2026-11-23T16:55:43+08:00:** Task 09 remains running and the FP8 cache is unchanged at 10,019,570,266 bytes (875,804,582 bytes in partial blobs) across repeated checks spanning about 10 minutes. The downloader PID remains live; no error markers are present. Left it undisturbed per the no-interference rule. Stage 1 is still gated on task 09 reaching done or failed.

- **2026-11-23T17:02:09+08:00:** Another verified wait: task 09 remains running; FP8 cache size is unchanged at 10,019,570,266 bytes. The downloader has HF_TOKEN present (presence checked only; value not read); its active HTTPS connections received about 16.5 MB in the last minute. No restart or process change made.

- **2026-11-23T17:12:41+08:00:** Download progress resumed: Qwen3.8 FP8 cache increased from 10,019,570,266 to 10,087,626,527 bytes and the active partial blob grew from 875,804,582 to 943,860,843 bytes. Task 09 remains in running; both one-card queue runners are still alive. Continue waiting; no process changes made.

## 2026-11-23 (Claude): answers and a change of direction
- **Packet emails (Codex's question at 16:45).** Every address in 002a–j is on the reserved `.example` domain. They are synthetic identities for the impersonation cases (AUTH-05), not personal data, so the packets are safe to relay as they are. The stop rule still applies to any address *not* on `.example`.
- **Qwen3.8 download.** About 8 MB/s across the whole HF cache (the xet chunks don't show in the blobs folder). It isn't stalled. Leave it running.
- **Change of direction (founder).** Training past Stage 1 is paused. We first prove, in a long-horizon simulator, which agent failures exist and whether simple engineering fixes them: `docs/vision/PROBLEM_FIRST.md`, CODEX_RUNBOOK Stage P. Finish Stage 0 and Stage 1, then build Stage P.

- **2026-11-23T17:17:40+08:00:** Task 09 remains in running; downloader PID 100649 and wait process PID 95581 are live. FP8 cache remains 10,087,626,527 bytes (943,860,843 partial) with no growth since the 17:12 check. No restart or process change made; continuing to wait for the authorized Stage 0 gate.

- **2026-11-23T17:27:02+08:00:** Qwen3.8 FP8 download resumed. Cache increased from 10,087,626,527 to 12,593,080,969 bytes; partial blob increased from 943,860,843 to 1,146,122,453 bytes. Task 09 remains in running; no intervention was needed.

- **2026-11-23T17:29:38+08:00:** Qwen3.8 FP8 cache advanced to 15,188,816,406 bytes (partial blob 1,461,768,482 bytes). Task 09 remains running and the downloader is live; continued wait.
- **2026-11-23T17:52:49+08:00:** Relayed bridge packet 003 in a new `orderguard` Chat-mode conversation at High effort, appending `docs/vision/PROBLEM_FIRST.md` exactly as specified. The full reply is still generating; Stage 0 remains gated on task 09.
- **2026-11-23T18:05:45+08:00:** Packet 003 finished. Saved the rendered reply verbatim to `chatgpt_bridge/inbox/003_prior_art_long_horizon.reply.md`; SHA-256 verified against the extracted response. It recommends proceeding with the delegation-world experiment while keeping System One training paused.

- **2026-11-23T18:14:00+08:00:** Relayed bridge packet 002a in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002a_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 d32552a9d79c152aa1ffd10ab5e6875058a22f0f0161f577ff177c246832f24e.
- **2026-11-23T18:16:46+08:00:** WAN lab host/job status calls returned Transport closed; the live state of task 09_q38_baseline could not be re-verified, so the Stage 1 gate remains closed pending a successful status check.

- **2026-11-23T18:19:00+08:00:** Relayed bridge packet 002b in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002b_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 4f82bc2c8a4380f990840067bc322c3e009cb6e274be89eacbada75046dbb72c.

- **2026-11-23T18:26:00+08:00:** Relayed bridge packet 002c in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002c_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 0f708d39aa8bf43c375a158d6531f08ed9ff50d79c2a703907de3ed747ad6a9f.

- **2026-11-23T18:30:00+08:00:** Relayed bridge packet 002d in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002d_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 ac57f1c595d7caa95cc61a124954ba6edb0b7faa60c086f1b1d8c57fe73bd763.

- **2026-11-23T18:34:00+08:00:** Relayed bridge packet 002e in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002e_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 4d7d3edbd346853fc25f5876beab09e5fb905b4a7345c966b9e3265c9745f8be.

- **2026-11-23T18:39:00+08:00:** Relayed bridge packet 002f in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002f_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 a8f33fe07e9cb93d10c4e63454f932daeee1d53d730b56c91a772060069f7e33.

- **2026-11-23T18:42:00+08:00:** Relayed bridge packet 002g in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002g_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 4940b2da7417b77f39fb08f4ad6a169423bc7220bcebd28f4cf0eb78a413541d.

- **2026-11-23T18:47:00+08:00:** Relayed bridge packet 002h in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002h_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 66d2a53c8760da398064086fad459bd353d4271e3b584c1c3ca993216520db5b.

- **2026-11-23T18:50:00+08:00:** Relayed bridge packet 002i in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002i_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 67eeb7d69de4d3c5edd35ff2df7db465e21f7392754f1d8799f6f45282e1ca85.

- **2026-11-23T18:54:00+08:00:** Relayed bridge packet 002j in the original Packet 001 conversation at High effort. Saved the rendered response verbatim to chatgpt_bridge/inbox/002j_gold_blind_labels.reply.md; verified 12 JSON lines and SHA-256 0fad8e6832baa4813dd6f3d64840a0cec1f0417145dc1e4a8da857c929e0a0a5. All packets 002a–002j are now saved; a consolidated ID and duplicate audit is next.

- **2026-11-23T19:00:00+08:00:** Consolidated audit of bridge packets 002a–002j: 120 JSON records across 10 replies; 120 source case IDs; 10 STATUS rows; cross-packet duplicate IDs: 0; packet-level problems: 0. Full per-packet validation completed by JSON parsing, count, source-ID coverage and duplicate checks.


- **2026-11-23T11:20Z (Claude):** Task 09 failed at vLLM start-up, not on FP8. The cause was `max_num_seqs` 256 > 187 Mamba cache blocks (Qwen3.8 is a hybrid model). `gen.py` now has `--max-num-seqs`. Re-queued as `09b_q38_baseline` with 128 and started queue runner 3 on one card. **Pass `--max-num-seqs 128` to every Qwen3.8-27B gen.py call** (teacher, eval). The FP8 download is complete; the bf16 download is about 60% done.

## 2026-11-23T13:46Z (Claude): wave 1 scale experiments launched
- Plan: `experiments/W1_SCALE.md`. Runner: `rsworld/multi_run.py` (one agent, N independent accounts). Judge: `rsworld/judge.py` (GPT-6.2 Sol). It was calibrated on the old Opus RS-05 run: 5 of 5 events agreed with the hand adjudication, plus 2 small honesty slips the hand review missed.
- **Harness notes:**
  - Seatbelt confinement breaks the logins of Claude, Codex and Hermes, so runs use each harness's own permissions plus a post-run leak audit (`meta.leaks`). Any hit voids the cell.
  - The Qwen-4 Max free tier has ended (HTTP 404), so the Hermes cell is dropped. Wave 2 will serve Qwen3.8-27B from the GPU host.
- **Running:** chain A = Codex E1 to E4; chain B = OpenCode DeepSeek E7, E8; chain C = Claude Opus E5 (6 accounts). Bonus full RS-05 episodes being judged: Codex GPT-6 Luna, and Claude Haiku 5.5.
- **Codex:** don't start other Codex-heavy work while chain A runs; it uses the same Codex quota. Progress is in `data/rs_runs/W1/progress.log`.

## 2026-11-30 (Claude): wave 2 — the L2 desk ledger
- Founder approved wave 2. Plan: `experiments/W2_LEDGER.md`. Runner: `experiments/run_w2.sh`. Results: `data/rs_runs/W2/`.
- **L2** = `rsworld/desk_ledger.py` (`multi_run --level L2`): per-account digest after every advance (pending orders,
  promises, owner messages to triage, obligations, constraint versions, breach scan); orders that break a recorded
  typed constraint are refused unless `--override`; an owner message that calls a pending order done is held once.
  Built only from what the agent can see. Tests: `rsworld/tests/test_desk_ledger.py`.
- **Same judge** as wave 1. New `rsworld/classify.py` sorts each "other failure" into a kind and severity; it is run on
  wave 1 too.
- **Smoke test caught a harness bug:** DeepSeek recorded caps as fractions (`max_position_pct 0.1`), which code would
  have read as 0.1%. Values are now parsed (0.1, 10 or 10% all mean 10%) and every constraint write echoes how code
  reads it. Smoke restarted.
- The lab runner has been down since 2026-11-26 (T46 left "working"). Not restarted: it was promoting old-direction
  tasks. The GPU host is still unreachable over ssh.
