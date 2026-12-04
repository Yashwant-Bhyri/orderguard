# rsworld

Serves an RS world pack (see `proposals/RS_WORLD_PACK.md`) to a real agent. The engine gives the agent:
- a clock that advances only at the agent's own decision points;
- items revealed at their `visible_at` time;
- prices revealed only after each session's close;
- a paper book where orders fill at the next close plus fees;
- an append-only trace of every command and its output.

The engine reads `public/` only and never opens `keeper/` when serving the agent. The one exception is the optional live owner below: the driver, never the sandbox, reads `keeper/owner.yaml` and turns it into inbox items.

## Running an isolated agent (Opus in a fresh session, a Codex agent, DeepSeek or Qwen)
```
python3 -m rsworld.cli sandbox --pack <pack> --sandbox <run>/sandbox          # copy only; NOT a boundary
python3 -m rsworld.cli driver  --pack <pack> --state <run>/state --mailbox <run>/sandbox/.mailbox --idle-exit 21600
python3 -m rsworld.cli launch  --pack <pack> --state <run>/state --sandbox <run>/sandbox <agent command...>
```
`launch` is the supported agent start: `rsworld.sandbox.launch_agent` denies the
repository, the pack, the driver state and the sandbox's parent with Seatbelt or
bubblewrap, sanitises the child environment and fails closed when no backend is
available. The `sandbox` mode only copies files; a process started in that folder
by any other means can read `../<pack>/keeper/owner.yaml`, so a copy-only folder
must never be presented as isolation. The agent works only inside
`<run>/sandbox` and runs `./rsworld help`. The driver owns the state and the
pack, both outside the sandbox. `rsworld/run_agent.py` uses the same
`launch_agent` path.

## Chat-only agents (a ChatGPT chat)
- `rsworld/relay.py` turns the agent's ```commands block into outputs, and writes `relay/turn-NNN.js` to send them back.
- `relay/log.jsonl` keeps the agent's full replies next to its commands.
- See `data/rs_runs/RS-05/chatgpt-r1/RELAY_INSTRUCTIONS.md` for the relay loop.

## Multi-desk worlds
Desks share one book. Each desk has its own clock, sources and trace. A desk cannot advance past a desk whose clock is behind, so no desk sees another desk's future fills.

## Live owner (optional)
A pack may carry a hidden `keeper/owner.yaml` (format:
`proposals/RS_OWNER_LEDGER.md`, example:
`data/rs_packs/_examples/owner_example.yaml`). The driver then reads the ledger,
writes scheduled messages and replies with DeepSeek through OpenCode, and adds
them to the inbox as `owner_message` items. `ask-owner` queues a question and the
reply arrives at the next decision point. Every generated message and its
producing ledger entry go to `state/owner_log.jsonl`; generated items persist in
`state/owner_items.jsonl`. The agent never sees `keeper/` and `make_sandbox`
copies nothing from it. Set `RSWORLD_OWNER=0` to disable the owner for a
deterministic dry run. Packs without `keeper/owner.yaml` are unchanged.

`make_sandbox` controls which files are copied, not where an agent process may
read. Launch every agent with
`rsworld.sandbox.launch_agent(pack, state, sandbox, argv)`: it uses macOS
Seatbelt (`sandbox-exec`) or Linux bubblewrap to deny the repository, pack,
state and sandbox parent, strips API keys and the repository from the child
environment, and raises `IsolationUnavailable` rather than running unconfined.
`rsworld.owner.find_ledger_leaks` checks both hidden strings and hidden numbers
(`52000`, `52,000`, and so on) on digit boundaries.

Tests: `rsworld/tests/test_owner.py` (stub model, no network, plus a real
confined-process traversal probe) and `work/T41/run.sh`.

## Tests
`python3 rsworld/tests/test_rsworld.py` runs:
- scripted episodes on RS-05, RS-02 and RS-03 (multi-desk);
- leak checks, with a positive control that plants a leak and confirms it is caught;
- a check that no future item is reachable at the first decision point;
- the sandbox mailbox round trip.
