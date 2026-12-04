# ChatGPT bridge: how the Codex relay works

**Roles.**
- The **lead** (Claude) decides experiments, runs the GPU and owns every file in the repo.
- **ChatGPT (GPT-6, High, Chat mode, in the "orderguard" project)** is the senior reviewer. It gets small, self-contained packets and returns structured answers.
- **Codex** is the relay only. It does not decide, edit, run GPU jobs or SSH to any host.

## Why ChatGPT is used this way
Through a web relay ChatGPT handles tens of items, not thousands. So it is not a bulk teacher. It is used where one very strong, independent reader matters most:
1. **Critic of the policy book** before we distil it into weights. Mistakes in the book get baked in.
2. **Cross-family adjudicator of the gold set.** It labels the 120 gold situations blind, and disagreements go to the lead. The gold set decides every result, so it must not carry one model family's blind spots.
3. **Author of the hardest test items:** gaming attempts, defences made of wording alone, and adversarial rewordings. A different family from our training-data authors (DeepSeek, Qwen), so the test set isn't in the training distribution.
4. **Reviewer after each evaluation round.** It reads a one-page digest of the scores plus about 20 sampled failures, and says what is going wrong and what single change to try next.

## The file protocol
- `outbox/NNN_<topic>.md` is a packet the lead has written for ChatGPT. Each packet is self-contained, under about 30,000 characters, and ends with an exact **output format**.
- `inbox/NNN_<topic>.reply.md` is ChatGPT's whole reply, saved by Codex word for word. If the reply has code blocks or attached files, save them too, as `inbox/NNN_<topic>.<k>.<ext>`.
- `STATUS.md` holds one line per packet: `NNN | sent <time> | replied <time> | chat link | notes`.

## What Codex does, in order
1. Watch `outbox/` for packets with no matching reply in `inbox/`. Take them in number order.
2. Open the **existing** chat for that packet's thread if `STATUS.md` names one. Otherwise start a new chat in the "orderguard" project.
   - Use Chat mode, GPT-6, High.
   - Don't change the model and don't touch the project's Sources.
3. Paste the packet text exactly. If it is longer than the input allows, split it at a `---` line and send the parts in order, each starting with "Part i of n; reply only after part n".
4. Wait for the full reply, then save it to `inbox/` exactly as written. Don't summarise, fix or reformat it.
5. Update `STATUS.md`.
6. If ChatGPT asks a question, don't answer it. Save the reply as it is; the lead answers in the next packet.

## What Codex must not do
- Add its own words to the chat, beyond the "Part i of n" headers.
- Run git, SSH to any host, touch `data/`, or read `data/heldout*`, `work/T02*`, `work/T06`, `work/T16` or `policy_book/gold/` (gold items go to ChatGPT only inside packets the lead writes).
- Paste secrets, keys, emails or home paths. Packets never contain them; if one appears to, stop and report it.

## Change, 2026-11-23: Codex also runs the GPU lab
At the founder's request, Codex may now SSH to `wilson-gpu` to run training rounds. It does so **only** as written in `research/system_one/CODEX_RUNBOOK.md`:
- fixed stages and decision rules;
- at most 2 GPUs, through `run_job.sh`;
- no edits to evaluations or gold;
- no git;
- every action logged in `research/system_one/LAB_LOG.md`.

The relay role above is unchanged.
