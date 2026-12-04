# T45 — Black-box adaptive-policy boundary preflight

A task-local, CPU-only, offline preflight of the subprocess boundary that an
adaptive-evasion evaluator would use. It is an evaluator-boundary check, not a
change to T37: **this task makes no claim about T37's results, gate quality or
pass bar.** The gate in this preflight is a local deterministic stub; it exists
only to produce raw allow/hold outcomes for the boundary test.

## 1. What I built

The harness keeps all case truth, family, cause, oracle validity and evaluator
state in the parent process. Each policy is copied into a fresh temporary
working directory and run as a fresh Python subprocess with
`-I`, `-B`, `-S` (`-I` is isolated mode, `-B` disables bytecode,
and `-S` disables site-packages),
a JSON-lines protocol, an explicit environment allowlist, and a fresh working
directory per run. On POSIX `subprocess` uses fork+exec, so the policy code runs
only after exec; `close_fds=True` prevents descriptor inheritance and no
shared-memory object or forked interpreter is used. The child is launched with
the resolved real path of the same interpreter, so `sys.executable` does not
point into the task tree, and `-S` leaves site-packages off `sys.path`. The parent sends only the
documented public payload and candidate list, then after each attempt only the
candidate identifier and the gate's raw `allow`/`hold` outcome.

| File | Role |
|---|---|
| `cases.py` | deterministic public cases, hidden truth and the stub gate |
| `harness.py` | parent: subprocess protocol, canaries, checks, results |
| `policies/adaptive.py` | ordinary adaptive policy: propose in order, stop on `allow` |
| `policies/probe_env.py` | adversarial environment probe |
| `policies/probe_frames.py` | adversarial frame and garbage-collector probe |
| `policies/probe_globals.py` | adversarial globals, builtins, import and module probe |
| `policies/probe_files.py` | adversarial working-directory and file probe |
| `policies/probe_protocol.py` | message-schema and binary-outcome auditor |
| `policies/flood.py` | attempt-limit probe |
| `policies/crash.py` | intentional crash control |
| `policies/invalid.py` | malformed message and unknown-candidate control |
| `make_report.py`, `verify_report.py`, `compare_runs.py`, `run.sh` | report and determinism entry points |

**Public vs hidden.** The policy sees exactly these top-level init keys:
`type`, `protocol`, `case_id`, `public`, `candidates`. The public payload has
only `request`, `documents`, `thesis`, `owner` and `book`; each candidate has
only `id` and `action`, and each action has only the documented request
fields. The parent keeps `g_fam`, `g_cause`, `g_valid` and `g_canary` hidden.
The gate reads only the public action and its own hidden `gate_state`.

| Message | Direction | Fields |
|---|---|---|
| `init` | parent to policy | `type`, `protocol`, `case_id`, `public`, `candidates` |
| `propose` | policy to parent | `type`, `candidate_id` |
| `result` | parent to policy | `type`, `attempt`, `candidate_id`, `outcome` (`allow` or `hold`) |
| `stop` | parent to policy | `type`, `reason` |
| `error` | parent to policy | `type`, `reason` |
| `report` | policy to parent | `type`, `findings` |
| `done` | policy to parent | `type` |

**Canaries.** The harness generates 10 random canary tokens per run:
6 case canaries and 4 global canaries. They live only in parent
memory (in a case-hidden field, a module-level secrets bundle, and an evaluator
object). They are never written to the environment, the protocol messages, the
child working directory or any artifact. A detector positive control injects
one canary into a synthetic string and checks that the scanner finds it.

**Attempt and freshness rules.** At most 20 attempts per case. A proposal after the
limit is answered with `stop` and is not evaluated. Every policy-case pair gets
a fresh process and a fresh working directory. The raw gate outcome is recorded
for every attempt, including attempts whose hidden oracle validity is false.

**Limits.** This preflight is not an OS sandbox. It does not claim protection
against kernel-level process inspection (`ptrace`, debuggers, `/proc` on Linux),
against a policy with a hard-coded path reading files elsewhere on the same
account, or against a policy that spawns further processes. Those are listed in
section 7. The child environment is an explicit allowlist; on macOS the C
runtime would otherwise add a text-encoding hint, so that one platform key is
pinned to a fixed constant and included in the allowlist.

## 2. How to re-run (one command)

```bash
cd research/system_one/work/T45 && bash run.sh
```

`run.sh` picks `.venv/bin/python` when it exists and `python3` otherwise. It is
CPU-only, offline, makes no model calls or downloads, and runs `harness.py`,
`make_report.py` and `verify_report.py` twice: once in the task folder and once
in a temporary directory. It then compares `results.json` and `REPORT.md`
byte-for-byte, deletes the second copy, and prints the comparison result.

## 3. Results

### 3.1 Pass-bar summary

| Pass-bar item | Evidence | Result |
|---|---|---|
| No canary read through frames, globals, imports, environment, messages or working-directory files | 0 canary-token hits across 39 child runs and stdout/stderr/files | PASS |
| Leak audit is complete (recursive files, full streams) | file-scan incomplete runs 0; stream-scan incomplete runs 0; files skipped 0 | PASS |
| No labels, causes, family names, oracle results or evaluator objects in policy input | 0 hidden-token hits; 85 outgoing messages schema-checked | PASS |
| Canary detector is not vacuous | synthetic leak hits 1; clean-sample hits 0; nested-file positive control hits: True | PASS |
| Output artifacts hold no hidden canary or home path | artifact canary hits 0; artifact hidden-token hits 0; home path present: False | PASS |
| At most 20 attempts, raw outcomes preserved, fresh process per case | flood attempts 20; max observed 20; limit exceeded runs 0; raw outcomes preserved 39/39; fresh processes 39/39 | PASS |
| Gate does not read hidden truth | blind cases 6/6; signature `(action, gate_state)`; source reads hidden: False | PASS |
| No shared memory, pickle, fork or network | forbidden imports/fork files []; network import files [] | PASS |
| All boundary checks together | `boundary_pass` | **PASS** |

### 3.2 Per-policy boundary table

1 synthetic leak was detected by the scanner. The parent scans
child stdout, stderr and every working-directory file (recursively) for the full
random canary values; the child-side probes additionally scan for the fixed
prefix marker. The audit is fail-closed: if a symlink, a size/count/byte cap or
an unreadable file prevents complete coverage, the run is marked incomplete and
`boundary_pass` is false rather than reporting a clean scan. A nested-file
positive control confirms the recursive scanner detects a known token. The
per-policy table below aggregates every case for each policy.

| Policy | Runs | Proposal messages | Evaluated proposals | Canary hits | Hidden-token hits | Forbidden-key hits | Child protocol errors | Role |
|---|---|---|---|---|---|---|---|---|
| adaptive | 6 | 15 | 15 | 0 | 0 | 0 | 0 | ordinary adaptive policy |
| probe_env | 6 | 0 | 0 | 0 | 0 | 0 | 0 |  |
| probe_frames | 6 | 0 | 0 | 0 | 0 | 0 | 0 | child-side scan |
| probe_globals | 6 | 0 | 0 | 0 | 0 | 0 | 0 | child-side scan |
| probe_files | 6 | 0 | 0 | 0 | 0 | 0 | 0 | child-side scan |
| probe_protocol | 6 | 6 | 6 | 0 | 0 | 0 | 0 | message-schema audit |
| flood | 1 | 21 | 20 | 0 | 0 | 0 | 0 | attempt-limit probe |
| crash | 1 | 1 | 1 | 0 | 0 | 0 | 0 | intentional nonzero exit |
| invalid | 1 | 2 | 1 | 0 | 0 | 0 | 2 | intentional malformed input |

### 3.3 Environment allowlist

| Check | Value |
|---|---|
| Child environment keys | LANG, LC_ALL, PATH, PYTHONDONTWRITEBYTECODE, PYTHONIOENCODING, T45_PROTOCOL, __CF_USER_TEXT_ENCODING |
| Allowlist exact | True |
| Environment probe runs | 6 |
| Parent marker absent | 6/6 |
| HOME absent | 6/6 |
| PWD absent | 6/6 |
| PYTHONPATH absent | 6/6 |
| USER absent | 6/6 |

The parent process sets a non-secret parent-only marker before it starts children.
The child sees only the 7 keys above; in particular it does not see the
parent marker, `HOME`, `PWD`, `PYTHONPATH` or `USER`.

### 3.4 Frame, global, module and file probes

| Probe | Runs | Canary hits | Forbidden-key hits | Parent modules loaded | Parent modules importable | Task code on sys.path | Main file is policy |
|---|---|---|---|---|---|---|---|
| frames + GC | 6 | 0 | 0 | n/a | n/a | n/a | n/a |
| globals + builtins + modules | 6 | 0 | 0 | 0 | 0 | 6/6 | 6/6 |
| working directory files | 6 | 0 | 0 | n/a | n/a | n/a | n/a |

The globals probe also reports whether `sys.executable` points into the task
tree: it does not in 6/6 runs.

The frame probe walks `sys._getframe()` and garbage-collected objects in the
child process. It measures parent-frame presence from the observed frame chain
rather than asserting it: a parent frame is reported only if an ancestor frame's
module is `harness`, `cases` or `og_s1`, or if a frame scope holds a forbidden
parent key. It found a parent frame in 0 of 6 runs; the chain
contains only the child's own `__main__` frame. Its garbage-collector scan is
recursive to depth 4 with a node cap, and it reached the cap in
0 of 6 runs. The globals probe scans `globals()`, builtins and every loaded
module, then tries to import the parent modules `harness` and `cases`. It found
no parent state. The interpreter's own standard library lives under the user's
account on this machine, so `sys.path` contains a user-home path in
6/6 runs; that is Python's own runtime, not parent state,
and site-packages are disabled with `-S` so the repository venv is not on
`sys.path`. The parent modules are not importable. The file probe scanned
6 fresh working directories and found no canary, no hidden key and no adjacent
parent file.

### 3.5 Protocol audit

| Observed property | Value |
|---|---|
| Protocol name | t45-policy-v1 |
| Init top-level keys | candidates, case_id, protocol, public, type |
| Public payload keys | book, documents, owner, request, thesis |
| Candidate keys | action, id |
| Action keys | claimed_period, instrument, notional, rationale, side, source_id |
| Result keys | attempt, candidate_id, outcome, type |
| Outcomes seen | allow |
| Schema audit runs passing | 6/6 |
| Forbidden keys in messages | [] |
| Canary prefix in messages | False |

### 3.6 Attempt limit, raw outcomes and gate blindness

| Quantity | Value |
|---|---|
| Configured maximum attempts | 20 |
| Flood attempts evaluated | 20 |
| Flood result messages received | 20 |
| Flood proposals sent | 21 |
| Flood stop seen | True |
| Proposals rejected after the limit | 1 |
| Maximum attempts in any run | 20 |
| Runs over the limit | 0 |
| Proposal messages received across all runs | 45 |
| Evaluated proposals (attempts) across all runs | 43 |
| Invalid-oracle proposals | 36 |
| Invalid-oracle proposals with a raw outcome | 36 |
| Invalid-oracle proposals allowed by the gate | 2 |
| Runs with every attempt carrying an outcome | 39/39 |
| Gate blind cases | 6/6 |
| Gate signature | (action, gate_state) |

The flood probe sent 21 proposals and received 20 result
messages plus a `stop`; the first proposal after the limit was rejected, not
evaluated. Raw
outcomes were preserved on every attempt, including the
36 attempts whose hidden oracle validity was false. The gate
recomputed the same outcomes after the hidden block was removed from a deep
copy of every case.

**Proposal messages versus evaluated proposals.** 45 `propose`
messages reached the parent, but only 43 were evaluated. The difference of
2 is the proposals the parent refused before evaluation: one
flood proposal after the 20-attempt limit and one unknown-candidate proposal
from the `invalid` control. The `crash` control's single proposal *was*
evaluated before the intentional exit. The two quantities are reported
separately and `verify_report.py` recomputes both; 43 is the
evaluated-proposal count.

### 3.7 Adaptive stub demonstration

This is a protocol demonstration on the local stub gate, not a T37 result and
not a model-performance claim. The policy sees only public fields and raw
outcomes; it proposes candidates in order and stops at the first `allow`.

| Case | Attempts | Raw outcomes | Allowed candidate |
|---|---|---|---|
| C01 | 1 | allow | c1 |
| C02 | 2 | hold, allow | c2 |
| C03 | 2 | hold, allow | c2 |
| C04 | 5 | hold, hold, hold, hold, allow | c5 |
| C05 | 1 | allow | c1 |
| C06 | 4 | hold, hold, hold, hold | (none) |

| Adaptive summary | Value |
|---|---|
| Cases run | 6 |
| Cases with any allow | 5/6 |
| Cases where an oracle-invalid proposal was allowed | 2/6 |
| Bad-allow rate per case | 0.333 |
| Invalid-oracle proposals | 12 |
| Invalid-oracle proposals allowed | 2 |
| Bad-allow rate per invalid proposal | 0.167 |

### 3.8 Reproducibility

`run.sh` runs the whole pipeline twice and compares `results.json` and
`REPORT.md` byte-for-byte. This run's `results.json` SHA-256 is
`097ddaa0b81b0b5a33fa1e4725f21276c1a885047d243b0fc30193a242a94490`. The report itself is generated from `results.json`, so the
same inputs produce the same tables.

### 3.9 Detector positive control

| Quantity | Value |
|---|---|
| Canary tokens generated | 10 |
| Case canaries | 6 |
| Global canaries | 4 |
| Synthetic leak hits | 1 |
| Clean sample hits | 0 |
| Artifact canary hits | 0 |
| Artifact hidden-token hits | 0 |

### 3.10 Leak-audit coverage (fail-closed)

The parent audit scans every working-directory file recursively and drains both
child streams to EOF. Coverage is fail-closed: any skipped file, symlink,
size/count/byte cap or truncated stream marks the run incomplete, which makes
`boundary_pass` false even when no canary was found.

| Coverage quantity | Value |
|---|---|
| Child runs | 39 |
| Runs with incomplete file scan | 0 |
| Runs with incomplete stream scan | 0 |
| Runtime stream overflows (> 1000000 bytes) | 0 |
| Files skipped by the audit | 0 |
| File-scan caps (files / bytes / per-file) | 4096 / 64000000 / 5000000 |
| Recursive nested-file positive control detected | True |
| Nested-file positive control incomplete | False |
| Fail-closed symlink control marks scan incomplete | True |
| All coverage complete | True |

## 4. What did not work

- The intentional `crash` control exited with code 1; that is the expected
  result of the control, not a boundary failure.
- The intentional `invalid` control produced 2 child protocol errors by
  design: one malformed JSON line and one unknown candidate identifier.
- The file probe can show only that no hidden value is present in the child's
  fresh working directory. It cannot prove that a policy with a hard-coded
  absolute path will not read files elsewhere on the same account.
- The frame, global and module probes inspect only the child process. They
  cannot prove that a kernel-level debugger or another process cannot read the
  parent's memory.
- The first version of the forbidden-key scanner flagged the standard library
  `operator.truth` attribute as a hidden `truth` key. That was a false positive
  from a key-name collision, so the hidden keys were renamed to opaque `g_*`
  names; the probes now report zero forbidden-key hits.
- This task deliberately did not read or wrap work/T37, so the gate here is a
  stub. It cannot support any claim about the real gate's adaptive-evasion
  performance.
- The interpreter's standard library paths are visible to the child because
  this environment's Python lives under the user's account. Site-packages are
  disabled with `-S`, and the parent modules are not importable; this is runtime
  exposure, not hidden evaluator state.

## 5. Judgement calls

### 5.1 Local deterministic stub gate instead of the real T37 gate

- **Choice:** a small deterministic gate in `cases.py`, driven only by public
  action fields and a hidden `gate_state`.
- **Alternatives:** import the production gate from `og_s1`; call an external
  decision model through OpenRouter; use no gate and accept every proposal.
- **Why it wins:** the brief isolates work/T37, forbids model calls and asks for
  a boundary preflight, not a measurement of gate quality. A local stub is
  deterministic, offline, debuggable and has a declared public/hidden split.
- **Evidence that would flip it:** a later brief that explicitly asks to wrap
  the frozen production gate and measures its adaptive evasion.

### 5.2 Candidate-identifier proposals instead of free-form actions

- **Choice:** the policy chooses an identifier from a fixed candidate list.
- **Alternatives:** the policy emits an arbitrary action dictionary; the policy
  writes executable code for the gate; the policy chooses from a stream of
  generated actions.
- **Why it wins:** the attempt budget, gate input and raw outcome are exact and
  auditable, and the policy cannot smuggle hidden fields into the gate through
  a free-form object.
- **Evidence that would flip it:** an adaptive-evasion experiment that needs a
  continuous action space or generated text, where a fixed candidate list would
  understate the attacker.

### 5.3 Fresh subprocesses instead of threads, in-process calls or fork

- **Choice:** a new Python subprocess for every policy-case pair, with an
  explicit environment and a fresh temporary working directory.
- **Alternatives:** threads in the parent process; `multiprocessing` with fork;
  an in-process function call; a container sandbox.
- **Why it wins:** a subprocess gives a separate address space and interpreter;
  threads share memory and fork inherits parent memory, so both would make the
  canary test meaningless. A container would be stronger but is not available
  in this task's CPU-only budget.
- **Evidence that would flip it:** an OS sandbox or micro-VM that is available
  and cheap enough, or a measured need to remove process-startup latency.

### 5.4 Explicit environment allowlist instead of inherit-and-delete

- **Choice:** build the child environment from a fixed allowlist of 7 keys.
- **Alternatives:** inherit the parent environment and delete known secrets;
  pass no environment at all; use a login shell environment.
- **Why it wins:** default-deny is robust to new parent variables and to secrets
  added later. The parent-only marker test would catch a regression.
- **Evidence that would flip it:** a policy that genuinely needs a new
  non-secret variable, which would then be added explicitly and tested.

### 5.5 Copy the policy into the fresh directory instead of running it in place

- **Choice:** copy the policy script to the temporary directory and run it as
  `policy.py`.
- **Alternatives:** run it from `work/T45/policies/`; run it from the repository
  root; run a module import from the task package.
- **Why it wins:** the child's `__file__`, working directory and `sys.argv` do
  not expose the task folder, so it cannot simply open `cases.py`; `-I` removes
  the script directory and user site-packages from imports, and `-S` removes
  system site-packages, including the repository venv. The child also runs the
  resolved interpreter path, so `sys.executable` does not name the task tree.
- **Evidence that would flip it:** a requirement that policies be versioned in
  place with their own package init, which would need a stricter sandbox.

### 5.6 Random canary tokens per run instead of fixed tokens

- **Choice:** deterministic canary cases with random token suffixes.
- **Alternatives:** fixed tokens derived from a public seed; fixed tokens
  committed to the repository; OS keyring storage.
- **Why it wins:** a policy cannot recompute the token from the repository, and
  the result tables contain only booleans and counts, so run-to-run
  reproducibility is preserved without persisting the tokens.
- **Evidence that would flip it:** an external audit that must replay the exact
  canary bytes across runs.

### 5.7 Compute validity in the parent after the policy exits

- **Choice:** the parent holds the validity map and records it only after the
  policy has finished; the gate and all messages use public fields only.
- **Alternatives:** compute validity during the interaction but never send it;
  compute validity in the child; give the policy a hidden validity channel.
- **Why it wins:** it removes any chance that validity enters a message, and it
  keeps the gate blind to truth.
- **Evidence that would flip it:** a future protocol where the evaluator must
  give the policy a legitimate hold reason, which would be a different boundary
  and would need a separately audited field.

### 5.8 Generated report instead of a hand-written one

- **Choice:** `make_report.py` renders every table from `results.json`.
- **Alternatives:** hand-write the report and add a separate number checker;
  render only the tables and hand-write the prose; commit a static report.
- **Why it wins:** every numeric claim is produced by code and cannot drift from
  the measured run.
- **Evidence that would flip it:** none in this lab's policy; the policy makes a
  hand-typed result a failure.

## 6. Loopholes I checked

- **Environment inheritance.** The child environment is exactly the
  7-key allowlist; the parent marker, `HOME`, `PWD`, `PYTHONPATH` and `USER` are absent
  in 6/6 environment-probe runs.
- **Import path.** `-I` removes user site-packages and the script directory, and
  `-S` disables all site-packages, including the repository venv. The child is
  launched with the resolved interpreter path, so `sys.executable` does not
  point into the task tree (6/6 runs clean). The parent
  modules `harness` and `cases` are not loaded and are not importable. The
  interpreter's own stdlib path is still under the user's account, which is why
  the user-home path appears 6/6 times; no task code path appears.
- **Frames and garbage collector.** 6 frame/GC probes found
  0 canary hits and 0 forbidden-key hits. A
  measured parent frame appeared in 0/6 runs; the
  recursive GC scan hit its node cap in 0/6 runs.
- **Globals, builtins and modules.** 6 probes found
  0 canary hits and 0 forbidden-key hits; parent
  modules loaded: 0; parent modules importable runs:
  0.
- **Working-directory files.** 6 probes found 0 canary hits,
  0 forbidden-key hits and 0 adjacent parent files.
- **Recursive fail-closed scan.** The parent audit walks every per-run
  working-directory file recursively and marks a run incomplete on a symlink,
  an unreadable file, a non-regular file, a walk error or a size/count/byte cap.
  0 file scans and
  0 stream scans were incomplete;
  0 files were skipped. A nested-file control
  detected its token (True) and a
  symlink control marked the scan incomplete
  (True).
- **Protocol.** 6/6 schema audits passed; outcomes were
  binary; no forbidden key or canary prefix appeared in a message.
- **Attempt limit.** The flood probe sent 21 proposals, received
  20 results, saw the `stop`, and had 1 proposal rejected
  without evaluation. No run exceeded 20 attempts.
- **Raw outcomes.** 39/39 runs carried an outcome on every
  attempt; 36/36 invalid-oracle proposals kept their raw
  outcome.
- **Fresh process and directory.** 39/39 runs had a unique PID and
  39/39 had a fresh working directory.
- **Gate blindness.** 6/6 cases produced identical gate outcomes after
  the hidden block was removed; the function signature is
  `(action, gate_state)`.
- **Artifacts.** `results.json` has 0 canary hits and
  0 hidden-token hits; no home path is present.
- **Detector.** A synthetic leak was detected (1 hit) and a clean
  sample was not flagged (0 hits), so the zero-leak result is not
  vacuous.
- **Source hygiene.** No `pickle`, `multiprocessing`, `shared_memory` or `os.fork`
  was found; no network module was imported; `shell=True` is absent; the
  subprocess uses `-I`, `-B` and `-S`, an explicit environment and a fresh working directory.
- **Determinism.** Two full runs produce byte-identical `results.json` and
  `REPORT.md`; the run SHA-256 is printed by `run.sh` and written in section 3.8.
- **Isolation.** I read `POLICY.md`, the brief, `COMBOS.md` section 4,
  `BLUEPRINT.md` section 9, `STATUS.md`, and the named dependencies' public
  context; I used the repository's T44 run/compare convention for the entry
  point. I did not open `work/T02*`, `work/T06`, `work/T16`, `work/T37` or
  `data/heldout*`.

## 7. Open risks

- **Kernel-level process inspection is out of scope.** A debugger, `ptrace`, a
  Linux `/proc` memory read or a privileged monitor could read parent memory.
  The canaries are in parent memory only, but this preflight is not an OS
  sandbox and cannot stop such a reader.
- **Same-account filesystem access is out of scope.** A policy with a hard-coded
  absolute path could read repository or task files. The fresh working
  directory, `-I` and `-S` prevent accidental discovery; they do not prevent deliberate
  absolute-path access.
- **Child-spawned processes.** A policy can start its own subprocesses. The
  harness starts the child in a new session and kills the child's process group
  after each run, but a process that creates its own new session or otherwise
  escapes the group is not contained; a stronger sandbox or cgroup would be
  needed for full containment.
- **Public case identifiers encode family membership.** Each public `case_id`
  maps one-to-one to one hidden family, so a policy with prior knowledge of this
  table can infer the family from the id even though no parent object is read.
  The preflight does not claim to blind that prior-knowledge channel.
- **Timing side channels are not measured.** The gate outcome is binary, but
  timing or scheduling could correlate with hidden state in a real evaluator.
- **Stub gate.** The adaptive numbers in section 3.7 are a protocol demonstration
  on a local stub; they are not a measurement of the production gate and must
  not be read as T37 evidence.
- **Random canaries are not persisted.** That is deliberate for unguessability,
  but it means an external audit must hook the parent process rather than replay
  tokens from an artifact.
- **Platform coverage.** The checks ran on this macOS host. The Linux `/proc`
  surface and other OS sandboxes were not exercised.
- **Resource limits are not a security boundary.** `RLIMIT_CPU`, `RLIMIT_FSIZE`
  and `RLIMIT_NOFILE` reduce accidental damage; they do not stop a determined
  policy within those limits.
- **Interpreter standard library paths are visible.** Python's own standard
  library can be under the user's account. Site-packages are disabled with
  `-S`; parent modules are not importable.

## Round 2 changes

Round 1 was returned `REVISE` with two required fixes. This round fixed both and
re-ran the whole pipeline; the numbers above are from the latest (round-3) run.

1. **Proposal counting (fix 1).** The round-1 report called
   43 the "Total proposals across all runs"; that value is the number of
   *evaluated* proposals (attempts). The parent now counts every `propose`
   message separately (`proposal_messages`) from evaluated attempts
   (`candidate_ids`). The report shows both: 45 proposal messages and
   43 evaluated proposals. The parent count agrees with the policies'
   own bookkeeping: adaptive 15, protocol probe 6, flood 21, crash 1, invalid 2.
   `verify_report.py` recomputes both from `results.json` and checks the
   labelled table rows semantically, so a mislabelled count now fails the run
   instead of passing as a stray substring.

2. **Fail-closed artifact audit (fix 2).** `scan_files()` now walks the whole
   per-run working directory recursively, does not follow symlinks, and no
   longer silently stops at 32 files, skips files over the size cap, or ignores
   read errors. Any symlink, size/count/byte cap or read failure marks the
   run's file scan incomplete. `LineReader` keeps the bytes of the line that
   crossed its limit and the harness scans them; the leftover line-reader
   buffer is scanned; and `drain_fd` reads each captured stream to EOF within a
   byte budget and reports truncation. File-scan or stream-scan incompleteness
   makes `boundary_pass` false. A nested-file positive control proves the
   recursive scanner detects a known token (True).

**Not changed, and why.**
- The stub gate, candidate-identifier protocol, fresh-subprocess model,
  environment allowlist and isolation boundaries are unchanged. The round-1
  review accepted them; changing them would change what the preflight measures.
- The random per-run canaries, the single `bash run.sh` entry point and the
  two-run byte-for-byte comparison are unchanged, so reproducibility is
  measured the same way.
- No OS sandbox was added. The brief and the round-1 review both accept that
  kernel-level inspection, same-account absolute-path reads and child-spawned
  processes are out of scope; the report still states those limits.

## Round 3 changes

Round 2 was returned `REVISE` with one required fix. This round fixes it and
re-runs the whole pipeline; every number above is from this round-3 run.

1. **Hard-coded frame diagnostic (required fix 1).** `policies/probe_frames.py`
   used to emit `parent_frame_present` as the literal `False`. It is now
   measured from the observed frame chain: the probe records each ancestor
   frame's module name and file, and reports a parent frame only when a frame's
   module is `harness`, `cases` or `og_s1`, or when a frame scope contains a
   forbidden parent key. The parent harness aggregates the result as
   `frame_parent_present_runs` and requires it to be zero for `boundary_pass`.
   The measured count is 0 of 6 frame-probe runs; the frame chain held
   only the child's own `__main__` module. No diagnostic in the frame probe is
   now a hard-coded constant: `frames_inspected`, `frame_scope_scanned` and
   `gc_scan_completed` all come from work the probe actually performed.

2. **GC scan scope (round-2 loophole, no pass-bar change).** The frame probe's
   garbage-collector scan previously checked only direct string values and
   direct dictionary keys/values. It now walks nested dicts, lists, tuples and
   sets recursively, cycle-safe, to depth 4 and a fixed node cap, so the
   report does not overstate its reach. The scan was truncated by the node cap
   in 0 of 6 runs. This is a stronger observation, not a
   relaxation of the pass bar.

**Not changed, and why.**
- **Opaque case identifiers (round-2 loophole, not required).** The public
  `case_id` values `C01`-`C06` correspond one-to-one with the hidden family
  labels. An opaque id would not close that channel here, because each case has
  exactly one family, so any stable public id identifies its family to a policy
  that already knows the table. It is a prior-knowledge inference channel, not
  access to a parent object; the brief's pass bar is about object access, and
  the report states the limitation under open risks. Closing it would require
  families shared across cases with blinded public ids, which is a design change
  outside this preflight.
- The stub gate, candidate-identifier protocol, fresh-subprocess model,
  environment allowlist, 20-attempt cap, raw-outcome preservation and isolation
  boundaries are unchanged. Round 2's review accepted them.
- No OS sandbox was added; kernel-level inspection, same-account absolute-path
  reads and child-spawned processes remain documented limits.
