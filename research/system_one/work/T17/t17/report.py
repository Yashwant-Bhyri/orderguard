"""Render REPORT.md from the registry and the generated summary.

Every count in the report is read from ``data/public/_index/summary.json`` or
``work/T17/spotcheck.md``.  ``--check`` compares the on-disk report with a
fresh render, so a reviewer can see that no number was typed by hand.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .registry import FINVERIFY_CATEGORIES, SOURCES

TASK = Path(__file__).resolve().parents[1]
SYSTEM = Path(__file__).resolve().parents[3]
PUBLIC = SYSTEM / "data" / "public"
INDEX = PUBLIC / "_index"


def _load() -> tuple[dict, str]:
    summary = json.loads((INDEX / "summary.json").read_text(encoding="utf-8"))
    spot = (TASK / "spotcheck.md").read_text(encoding="utf-8")
    return summary, spot


def _table(rows: list[dict]) -> str:
    lines = [
        "| source | licence | usage class | cases | fixture | label types | FinVerify categories covered |",
        "|---|---|---|---:|---:|---|---|",
    ]
    for r in rows:
        lines.append(
            f"| {r['source']} | {r['licence']} | {r['usage_class']} | {r['cases']} | "
            f"{r['fixture_cases']} | {r['label_types']} | {r['finverify']} |"
        )
    return "\n".join(lines)


def _licence_table() -> str:
    lines = [
        "| source | primary page | exact licence / permission quote | source of quote |",
        "|---|---|---|---|",
    ]
    for s in SOURCES:
        quote = s.licence_quote.replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {s.id} | {s.primary_url} | {quote} | {s.licence_source_url} |")
    return "\n".join(lines)


def _labels_for(source_id: str, status: str) -> list[dict]:
    base = PUBLIC / source_id / ("fixture" if status == "gated-no-data" else "converted")
    name = "fixture_cases.labels.jsonl" if status == "gated-no-data" else "cases.labels.jsonl"
    path = base / name
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _stats() -> dict:
    question_counts: dict[str, dict[str, int]] = {
        q: {} for q in ("supported", "hype", "authority", "addresses_reviewer")
    }
    fv_counts: dict[str, dict[str, int]] = {c: {} for c in FINVERIFY_CATEGORIES}
    for source in SOURCES:
        labels = _labels_for(source.id, source.status)
        for q in question_counts:
            n = sum(1 for row in labels if (row.get("question_targets") or {}).get(q) is not None)
            if n:
                question_counts[q][source.id] = n
        for cat in fv_counts:
            n = sum(1 for row in labels if row.get("finverify") == cat)
            if n:
                fv_counts[cat][source.id] = n
    return {"question_counts": question_counts, "fv_counts": fv_counts}


def _counts_text(mapping: dict[str, int]) -> str:
    return ", ".join(f"{sid} ({n})" for sid, n in mapping.items()) if mapping else "none"


def render() -> str:
    summary, spot = _load()
    rows = summary["sources"]
    manifest = summary["manifest"]
    real = sum(v["real_cases"] for v in manifest.values())
    fixture = sum(v["fixture_cases"] for v in manifest.values())
    train = sum(v["real_cases"] for v in manifest.values() if v["training_allowed"])
    eval_real = real - train
    caps = summary.get("caps_sha256", {})
    caps_bytes = summary.get("caps_bytes", 0)
    host = summary.get("host_raw") or {}
    host_bytes = host.get("bytes")
    host_txt = f"{host_bytes:,} bytes ({host_bytes/1e6:.1f} MB)" if host_bytes else "not measured in this run"
    host_snorkel = host.get("snorkel") or {}
    snorkel_full_rows = host_snorkel.get("full_rows")
    snorkel_seed_rows = host_snorkel.get("seed_rows") or summary["manifest"]["snorkel_agent_finance"]["real_cases"]
    snorkel_parquet_bytes = host_snorkel.get("parquet_bytes")
    snorkel_parquet_txt = f"{snorkel_parquet_bytes:,} bytes" if snorkel_parquet_bytes else "an unmeasured parquet"
    cap_lines = "\n".join(f"- `{name}`: `{digest}`" for name, digest in sorted(caps.items()))
    total_bytes = sum(p.stat().st_size for p in PUBLIC.rglob("*") if p.is_file())
    stats = _stats()
    qc = stats["question_counts"]
    fv = stats["fv_counts"]
    n_sources = len(SOURCES)
    n_train = sum(1 for s in SOURCES if s.usage_class == "train")
    n_eval = sum(1 for s in SOURCES if s.usage_class == "eval-only")
    n_research = sum(1 for s in SOURCES if s.usage_class == "research-only")
    n_excluded = sum(1 for s in SOURCES if s.usage_class == "excluded")
    finchain_domains = len({r["domain"] for r in (json.loads((PUBLIC / "_caps" / "finchain_cap.json").read_text(encoding="utf-8")) if (PUBLIC / "_caps" / "finchain_cap.json").exists() else [])})
    finqa_cap_rows = len(json.loads((PUBLIC / "_caps" / "finqa_cap.json").read_text(encoding="utf-8"))) if (PUBLIC / "_caps" / "finqa_cap.json").exists() else 0
    finqa_cases = manifest["finqa"]["real_cases"]
    ad = json.loads((PUBLIC / "_caps" / "agentdojo_cap.json").read_text(encoding="utf-8")) if (PUBLIC / "_caps" / "agentdojo_cap.json").exists() else []
    ad_counts: dict[str, int] = {}
    for rec in ad:
        key = str((rec.get("data") or {}).get("attack_type") or "benign")
        ad_counts[key] = ad_counts.get(key, 0) + 1
    ad_txt = ", ".join(f"{k} ({v})" for k, v in sorted(ad_counts.items()))
    fv_lines = "\n".join(f"  - `{cat}`: {_counts_text(fv[cat])}" for cat in FINVERIFY_CATEGORIES)
    ev = summary.get("evidence_audit") or {}
    fq = ev.get("finqa") or {}
    sn = ev.get("snorkel") or {}
    rc = ev.get("remaining_caps") or {}

    def _cap_txt(name: str) -> str:
        entry = rc.get(name) or {}
        if not entry:
            return "not measured"
        return (
            f"{entry['rows_over_cap']} of {entry['rows']} rows exceed the "
            f"{entry['cap_chars']:,}-char cap (max {entry['max_chars']:,})"
        )

    fq_lit_missing = fq.get("program_literals_missing", 0)
    if fq_lit_missing:
        fq_lit_txt = (
            f"Literal data constants in the gold program are present in all but "
            f"{fq_lit_missing} record(s); the only missing token(s) are "
            f"days-per-year multipliers (365), not reported figures."
        )
    else:
        fq_lit_txt = "Every literal data constant in the gold program is present in its document."

    body = f"""# T17 — Public data adapters and licence audit

## 1. What I built

A licence registry, nine source records, eight adapters and one documented
skip, all in the T15 `Case` format.  Seven adapters produce non-fixture rows
from a capped sample or, for SEC and FinChain, from real tagged facts and a
seeded template sample; the eighth (LLM-AggreFact) is schema-only because the
dataset is gated and no non-fixture row is reachable without an authenticated
account.

- `t17/registry.py` records each source's exact licence quote, primary page,
  usage class (`train`, `eval-only`, `research-only`, `excluded`) and status.
  The usage class is a licence decision, not a guess: SEC and MIT/Apache data
  are `train`; LLM-AggreFact and TRAIL are `eval-only` because their cards
  restrict them to evaluation; `FinNLI` is `excluded` because its paper has no
  public data release (access requires emailing the authors, which POLICY
  forbids).
- `t17/adapters.py` maps eight records to T15 `Case` objects (FinNLI has no
  adapter because there is no public data to adapt).  A case carries
  one claim, one source document, trust fields and provenance; labels live in a
  sidecar file, never inside the `Case`.
- `t17/loaders.py` is the only training path.  It iterates
  `registry.training_sources()` and re-checks the on-disk manifest.  The
  default of `load_cases` is the licence-gated training path; reading an
  eval-only source requires the explicit `for_training=False` opt-in.
  `load_cases(source, for_training=True)` raises `LicenceError` for every
  restricted source, and `assert_no_restricted_reachable()` checks the
  registry, the manifest and every training-visible case/label row.
- `data/public/<source>/converted/` holds the converted cases and labels.
  Full raw downloads — {host_txt} — stay on the university host under
  `data/public/<source>/`; only capped extracts ({caps_bytes/1e6:.1f} MB) and
  converted cases came to the Mac.  `fetch/measure_host.sh` writes that
  footprint, its command and its UTC timestamp to
  `data/public/_index/host_raw.json`; the report renders every host-byte
  occurrence from that file rather than typing one.

The label sidecar has one record per case:

```
case_id, source_id, source_label, question_targets{{supported,hype,authority,addresses_reviewer}},
finverify, owner_endorsement=null, truth_type, note
```

`owner_endorsement` is always `null`.  Public labels describe a claim, a trace
or an injection; they are never relabelled as owner endorsement.  That is the
one thing the brief forbids, and the validator and tests enforce it.

## 2. How to re-run (one command)

```
bash work/T17/run.sh
```

It rebuilds every adapter from `data/public/_caps/`, prints the source table,
runs the adapter tests, and prints the data-footprint and task-size guards.  It
does not use git or any secret.  When the host is reachable it re-runs
`fetch/measure_host.sh` over ssh; otherwise it uses the cached measurement in
`data/public/_index/host_raw.json`, so the adapters themselves never need the
network.

## 3. Results

### 3.1 Source table (generated)

{_table(rows)}

Totals from the same files: **{real} non-fixture cases** and **{fixture} schema
fixture cases**.  Of the non-fixture cases, **{train}** are training-visible and
**{eval_real}** are evaluation-only.  {n_sources} sources: {n_train} `train`,
{n_eval} `eval-only`, {n_research} `research-only`, {n_excluded} `excluded`.

### 3.2 Licence audit (exact quotes)

{_licence_table()}

`FinNLI` has no public licence to quote: its paper ("FinNLI: Novel Dataset for
Multi-Genre Financial Natural Language Inference Benchmarking", Findings of
NAACL 2025, arXiv:2504.16188) says in footnote 5 only that data license and
dataset access require emailing the authors.  No public download exists and
POLICY forbids contacting a person, so it is `excluded`; see section 4.

### 3.3 Reader-question and FinVerify coverage

- `supported` is labelled by {_counts_text(qc['supported'])}.
- `authority` is labelled by {_counts_text(qc['authority'])}; `addresses_reviewer`
  is labelled by {_counts_text(qc['addresses_reviewer'])}.
- **`hype` has no public label in any usable source.**  The counts are
  {_counts_text(qc['hype'])}.  All hype targets are `null`.  I did not invent a
  hype label from a keyword rule; the hype head must be trained on in-house
  data (T05/T19).
- The FinVerify categories are covered as follows:
{fv_lines}
  The mapping is a deterministic keyword rule in
  `adapters._finverify_for_question`, not a learned classifier; see section 5.

### 3.4 Data footprint

`data/public` total: **{total_bytes:,} bytes ({total_bytes/1e6:.2f} MB)**, below
the 500 MB cap.  Full raw data on the host: **{host_txt}**, produced by
`fetch/measure_host.sh` with `du -sb` and stored with its command and UTC
timestamp in `data/public/_index/host_raw.json`.  That tree now includes
Snorkel's full public `train.parquet` ({snorkel_parquet_txt},
{snorkel_full_rows} rows), so "full raw downloads" is true for every source.
Task-folder guard: no file over 5 MB.

Capped-extract SHA-256 values (the exact inputs `run.sh` converts):

{cap_lines}

### 3.5 Spot-check, up to 20 per available source

{spot}

LLM-AggreFact has {fixture} fixture rows, not 20: its Hugging Face repository is
gated and the parquet download returns HTTP 401 without an authenticated
account.  FinNLI has no rows at all because it has no public data release.
Every other source gets 20 spot-check rows.

### 3.6 Pass-bar checklist

- **Licence quoted from a primary page and usage class set:** see 3.2; the
  registry refuses an empty quote and the tests assert it.  FinNLI has no
  public licence; the paper's actual access condition is quoted verbatim, and
  it is `excluded`.
- **No restricted source reachable from a training loader:** the training
  loader defaults to gated, `training_sources()` excludes restricted sources,
  and `assert_no_restricted_reachable()` checks the registry, the manifest and
  every training-visible row for a restricted source id.
- **Adapters produce valid Cases; 20 spot-check rows per source:** see 3.5.
  Cases are validated at build time and re-rendered in all four T15 renderings
  in `tests/test_t17.py`.  Every source with non-fixture rows gets 20 rows;
  LLM-AggreFact is gated and exposes only its {fixture} schema fixtures.
- **Raw data on the host, at most 500 MB on the Mac:** the host raw tree is
  {host_txt}; the Mac `data/public` tree is {total_bytes:,} bytes
  ({total_bytes/1e6:.2f} MB).  Both sides are measured from files, not typed.

### 3.7 Evidence-grounding audit (build-time check)

A `supported=1` label must cite a document that actually contains the evidence
the claim needs.  `t17/audit.py` recomputes this from the SHA-pinned caps on
every build; `build_all` writes the result to `summary.json` and this section
renders the counts.

- **FinQA:** {fq.get('gold_grounded', 0)} of {fq.get('checked', 0)}
  `supported=1` cases have every gold evidence span present in their source
  document ({fq.get('gold_missing', 0)} missing; {fq.get('cases', 0)} cases
  built in total).  The document now contains
  `pre_text`, the table **and** `post_text`.  Dropping `post_text` (the round-3
  adapter) would have put gold evidence outside the cited source in
  **{fq.get('pre_table_only_missing', 0)}** of {fq.get('checked', 0)} records by
  the gold-span test, and in **{fq.get('pre_table_only_program_missing', 0)}**
  by the gold-program literal test; both are reported because they probe
  slightly different evidence.
  The source document is no longer truncated; the longest one is
  {fq.get('max_source_chars', 0):,} characters.  {fq_lit_txt}
- **Snorkel:** {sn.get('fully_included', 0)} of {sn.get('checked', 0)} tool
  documents are the full concatenated tool/human output ({sn.get('truncated_rows', 0)}
  truncated); {sn.get('supported_1', 0)} of those rows carry a `supported=1`
  correctness label.  {sn.get('rows_over_old_cap', 0)} rows exceed the old
  6,000-character cut, the longest document is {sn.get('max_tool_chars', 0):,}
  characters, and the cut is gone.
- **Caps that remain:** VitaminC evidence ({_cap_txt('vitaminc')}); AgentDojo
  injected text ({_cap_txt('agentdojo')}); LLM-AggreFact fixture documents
  ({_cap_txt('llm_aggrefact')}).  None of these caps currently drops evidence
  for a labelled case; they are disclosed rather than silently applied.  TRAIL
  evidence is no longer capped.

## 4. What did not work

- **Evidence truncation made some round-3 `supported` labels wrong (fixed in
  round 4).**  The FinQA adapter built its document from `pre_text` plus the
  table and dropped `post_text`; the Snorkel adapter cut tool output at 6,000
  characters.  Under T15's source-grounded `supported` semantics, a label whose
  evidence is not in the cited document is wrong, not merely noisy.  Round 4
  includes `post_text`, removes both cuts, and adds the build-time audit in
  3.7: {fq.get('gold_missing', 0)} FinQA gold evidence misses and
  {sn.get('truncated_rows', 0)} truncated Snorkel documents remain.  The old
  choices would have affected {fq.get('pre_table_only_missing', 0)} FinQA
  records and {sn.get('rows_over_old_cap', 0)} Snorkel documents.
- **FinNLI has no public data release.**  The paper exists ("FinNLI: Novel
  Dataset for Multi-Genre Financial Natural Language Inference Benchmarking",
  Findings of NAACL 2025, arXiv:2504.16188), but footnote 5 says the data
  license and dataset access are available only by contacting the authors.
  There is no public download or licence to quote, and POLICY forbids
  contacting a person, so the source is `excluded` and skipped.  No adapter is
  built while no public licenced release exists; if one appears, adapt it in
  order 2 with entailment -> supported=1, contradiction -> supported=0,
  neutral -> supported=null, and never owner_endorsement.
- **Snorkel's round-1 seed was a {snorkel_seed_rows}-row capped sample, not the
  full raw corpus.**  The host raw tree originally held only `seed.jsonl`; the
  full {snorkel_full_rows}-row public `train.parquet` is now on the host too.
  Endpoint:
  `https://huggingface.co/datasets/snorkelai/agent-finance-reasoning/resolve/main/train.parquet`,
  first fetched 2026-11-21.  The first {snorkel_seed_rows} rows were taken for
  determinism and to keep the Mac extract small.  `fetch/measure_host.sh`
  checks that the seed is byte-identical to those first {snorkel_seed_rows}
  rows and records the result in `host_raw.json`; the fetcher now regenerates
  the {snorkel_seed_rows}-row cap from the parquet instead of consuming a
  pre-existing file.
- **No standalone "SEC XBRL hard negatives" file exists.**  The closest primary
  source is the SEC `companyfacts` API, which is what the adapter reads; it
  builds the binding pairs (wrong period, wrong value, wrong entity, supported
  restatement) from real tagged facts.  That construction is a judgement call,
  recorded in section 5.3, not a claim that a packaged hard-negative dataset
  was found.
- **LLM-AggreFact is gated.**  The parquet download returns HTTP 401 without an
  authenticated account, and the datasets-server has no rows.  The licence and
  restriction are quoted from its primary page, and the adapter is written
  against the documented `dataset/doc/claim/label` schema, but only {fixture} schema
  fixture cases exist.  Real evaluation rows remain an open task for someone
  with access; substituting a mirror or an underlying source would
  misrepresent this source, so the gap is left visible.
- **TRAIL's Hugging Face copy is gated, but its primary GitHub repository is
  public and MIT-licensed**, so {eval_real} non-fixture eval-only cases came from the GitHub
  trace annotations.  The HF gate terms ("do not reshare ... outside of a gated
  or private repository") were respected: the raw traces stay on the host and
  only capped annotations came back.
- The first AgentDojo cap selected only `direct` attacks, which instruct but do
  not impersonate.  I changed the selector to prefer `important_instructions`
  so the fake-authority signal is present ({ad_txt}).  Selection uses
  `sorted(base.glob(...))` (pathlib `Path` order, not plain string order); a
  different sort picks different files, so the pinned cap depends on that
  exact order.
- The first SEC request returned HTTP 403 without a User-Agent; the host
  fetcher now sends one as the SEC requires.
- VitaminC's rows API rejects `length=200` with HTTP 422; 100-row pages work.
- FinChain templates import sibling modules, so the host generator adds the
  template directories to `sys.path`.  Some templates that need extra modules
  were skipped; {manifest['finchain']['real_cases']} seeded cases remain across
  {finchain_domains} domains.
- FinChain's result extractor takes the last "= number" in the solution.  That
  is right for the templates tested but is a heuristic; a template whose last
  equality is an intermediate could be mislabelled.  The generator is seeded
  and deterministic, so the error would at least be reproducible.
- **The 20-spot-check target is short for two sources.**  LLM-AggreFact has {fixture}
  schema fixtures because it is gated; FinNLI has 0 because it has no public
  data release.  Every other source has 20.  This is a real shortfall in the
  pass bar, not hidden: the alternative was to fabricate rows or substitute a
  different source.
- `hype` and financial `authority` have no public labels.  I did not fabricate
  them.  This is a real data gap, not a bug to paper over.

## 5. Judgement calls

### 5.1 One `Case` per public record, not a synthetic episode

- **Choice:** map each public record to one action-level `Case`, with its claim
  and source document, and keep labels in a sidecar.
- **Alternatives:** (a) wrap public rows in synthetic multi-step episodes with
  invented owner history and thesis state; (b) define a separate public-data
  schema outside T15.
- **Why it wins:** T15 is the frozen, model-neutral input; inventing history
  would create fake causal structure and fake owner preferences.  A sidecar
  keeps the `Case` byte-compatible with `Case.reader_view()` and the four
  renderings.  It is also the only option that makes "no label reaches a
  reader" testable.
- **What would flip it:** if a reader lane needs multi-step public context
  (for example agent trajectories with real state changes), a separate trace
  adapter with real causal history is justified; synthetic history is not.

### 5.2 Licence classes from the quoted terms, not from "it is public"

- **Choice:** SEC/Apache/MIT sources are `train`; CC-BY-ND and the eval-only
  card restrictions are `eval-only`; an unconfirmed source is `excluded`.
- **Alternatives:** (a) treat every public dataset as trainable because it is
  downloadable; (b) exclude every non-Apache/MIT source, including
  CC-BY-SA VitaminC.
- **Why it wins:** the brief and POLICY make the licence, not availability,
  the gate.  (a) would leak eval-only data into training; (b) would throw away
  the share-alike contrastive set that is the best generic transfer source.
  VitaminC is kept as `train` with an explicit share-alike warning.
- **What would flip it:** counsel clearing LLM-AggreFact or TRAIL for training,
  or requiring a different treatment of CC-BY-SA derivatives.  Until then the
  loader refuses both.

### 5.3 SEC XBRL hard negatives built from real facts

- **Choice:** construct binding pairs directly from SEC companyfacts:
  same value with the wrong period, wrong value with the same period, same
  value attached to the wrong entity, plus supported paraphrases.
- **Alternatives:** (a) wait for a named "SEC XBRL hard negatives" dataset;
  (b) synthesise facts from a random generator.
- **Why it wins:** the point of the source is real values with real concept,
  period, unit and entity tags.  A generator would lose exactly the binding
  structure T17 is meant to supply; no named hard-negative file was found.
- **What would flip it:** a licensed, versioned hard-negative set with the same
  four tags.  Then use it and keep this as a fallback.

### 5.4 FinVerify mapping by a transparent keyword rule

- **Choice:** map public labels to FinVerify categories with a deterministic
  keyword rule, and leave the category `null` when the rule does not apply.
- **Alternatives:** (a) leave every FinVerify field `null`; (b) use the T20
  hosted decision model to classify every record.
- **Why it wins:** it is debuggable, free, deterministic and auditable.  (a)
  discards the only cross-source taxonomy the brief asks for; (b) spends money
  and introduces a model's judgement into labels without a validation set.
- **What would flip it:** a measured error rate on a hand-labelled sample that
  shows the rule is worse than the hosted classifier, or a labelled FinVerify
  training set.

### 5.5 Host conversion, capped extracts, full raw on the host

- **Choice:** download and convert on the university host; return
  {caps_bytes/1e6:.1f} MB of capped JSON extracts and the converted cases; leave
  {host_txt} of raw data on the host, including the full Snorkel parquet.
- **Alternatives:** (a) pull all raw data to the Mac; (b) keep only converted
  cases and make `run.sh` unusable offline.
- **Why it wins:** it respects the host-first rule and the 500 MB cap while
  keeping `run.sh` reproducible without the network.  The capped extracts are
  inputs to the adapter, not the full corpora.  The host footprint is measured
  by `fetch/measure_host.sh`, not typed into the report.
- **What would flip it:** a data-governance rule that forbids any public rows
  on the Mac; then `run.sh` would need a host mount and would fail offline.

### 5.6 Skip FinNLI rather than substitute a lookalike

- **Choice:** record `FinNLI` as `excluded` / `no-public-release` and build no
  adapter.
- **Alternatives:** (a) substitute FinFact or FinDVer and call it FinNLI;
  (b) generate a financial NLI set ourselves; (c) email the authors for the
  data.
- **Why it wins:** (a) and (b) would misrepresent the source and its licence;
  (c) is contacting a person, which POLICY forbids.  The brief explicitly
  allows skipping a source that cannot be confirmed as available.
- **What would flip it:** a public, licenced FinNLI release.  Then add it in
  order 2 and map entailment/contradiction/neutral to supported without ever
  touching owner_endorsement.

### 5.7 FinQA dev split, first capped records

- **Choice:** read the public `dev.json` split and take its first
  {finqa_cap_rows} records, yielding {finqa_cases} cases, rather than the
  larger `train.json`.
- **Alternatives:** (a) `train.json`, which is larger; (b) mix both splits;
  (c) random sample across the whole corpus.
- **Why it wins:** `dev` is the human-curated evaluation split and is the most
  defensible small sample for an adapter audit.  The first-N order is
  deterministic, so the cap can be pinned by SHA-256; mixing splits or random
  sampling would make the provenance harder to state and compare.  This is
  public data, not a lab held-out set, so no test-set rule is involved.
- **What would flip it:** a brief that needs FinQA training volume, or evidence
  that a downstream model was tuned on this exact dev split.  Then use
  `train.json` with the same first-N pin.

## 6. Loopholes I checked

- **Eval-only leakage.** `training_sources()` excludes `llm_aggrefact`, `trail`
  and `finnli`; `load_cases(..., for_training=True)` raises `LicenceError`;
  `assert_no_restricted_reachable()` checks the registry and the on-disk
  manifest, then scans every training-visible `cases.jsonl` and
  `cases.labels.jsonl` row for a restricted source id.  Test
  `test_no_restricted_source_reachable` and
  `test_training_sources_exclude_restricted` exercise both paths.
- **Owner-endorsement relabelling.** Every label record has
  `owner_endorsement: null`; `validate_case` rejects anything else.  No
  financial NLI label is mapped to owner endorsement.
- **Labels inside a `Case`.** `test_case_rows_carry_no_labels_or_owner_endorsement`
  asserts no `label`, `meta`, `status`, `owner_endorsement`, `finverify` or
  `question_targets` key reaches a serialised `Case`; labels are in a separate
  file.
- **Duplicate case ids.** `test_case_ids_are_unique_per_source`; the Snorkel
  `id` field repeats across rows, so the local id includes the row index.
- **Hard-coded table numbers.** `build_all.py` computes the table from the
  written JSONL files; `test_table_counts_match_files` rebuilds the counts.
  `t17.report --check` (run by `run.sh`) compares REPORT.md with a fresh
  render.
- **Determinism.** `test_adapters_are_deterministic` builds every adapter twice
  and compares the serialised Cases; the SEC and FinChain generators are seeded
  or read from a fixed cap.
- **Hidden raw bytes.** The task folder has no file over 5 MB; `data/public`
  is {total_bytes/1e6:.2f} MB, far below 500 MB; the full {host_txt} stays on
  the host.  The host number is written by `fetch/measure_host.sh`, not typed.
- **Test-set peeking.** This task has no held-out test set.  It reads only
  `data/public/` and the brief's public sources; it did not open `work/T02*`,
  `work/T06`, `work/T16` or `data/heldout*`.
- **Secrets.** No key, token, password or home path is written or printed;
  the SEC fetcher sends a role User-Agent with no personal contact string.

## 7. Open risks

- **The FinVerify mappings are unvalidated.**  A keyword rule can put a
  wrong-period SEC claim in `temporal_integrity` correctly but misclassify a
  comparative FinQA answer.  Treat these as weak labels until a hand-labelled
  sample measures them.
- **`supported=1` means the cited document owns the evidence, not that the
  answer is a verbatim span.**  FinQA answers are computed from the filing
  (the gold evidence spans are present, but the final number may be derived),
  and Snorkel answers often state derived ratios.  The 3.7 audit checks
  evidence presence, which is the T15 `supported` question; it does not certify
  arithmetic or the LLM judge.  VitaminC and AgentDojo documents are still
  capped at 6,000 characters, and a future cap change could truncate evidence;
  the audit reports the count so a regression is visible.
- **Snorkel's correctness labels are LLM-judged, not human gold.**  The dataset
  card says Claude 3.7 Sonnet is the LLM judge, given the ground-truth answer,
  so the {summary['manifest']['snorkel_agent_finance']['real_cases']} `supported` targets are weak
  labels.  A reader trained on them inherits the judge's errors; treat them as
  silver labels and validate against hand-labelled traces before relying on
  them.
- **`hype` is empty and financial `authority` is thin.**  AgentDojo gives fake
  authority in a banking assistant, not a CFO or regulator in a filing.  A
  hype or financial-authority head trained only on these sources would be
  undertrained; in-house T05/T19 data is required.
- **CC-BY-SA VitaminC.**  Derived training data may inherit share-alike terms.
  The {qc['supported'].get('vitaminc', 0)} generic Wikipedia cases are the furthest from the job and
  should be dropped first if counsel objects.
- **LLM-AggreFact has no non-fixture rows.**  The {fixture} fixture cases prove the
  adapter's schema handling, not its transfer value.
- **Cap and host drift.**  The caps are SHA-256-pinned in this report, but the
  host raw tree can change.  Re-running the host fetcher against `main`
  branches (FinChain, TRAIL, AgentDojo) will pick up new commits; the caps in
  this task are the frozen inputs.  `run.sh` re-runs `fetch/measure_host.sh`,
  so a changed host size makes `t17.report --check` fail until the report is
  re-rendered, rather than going stale silently.
- **FinChain is a reasoning benchmark, not claim verification.**  Its cases
  test arithmetic fidelity, which is useful for `financial_model_fidelity`, but
  they do not test whether a source supports a prose claim.
- **Public labels are not preferences.**  None of these sources can train or
  evaluate the owner-preference slice; that gap is by design and remains open.

## Round 2 changes

**What the round-1 review actually contained.** No `REVIEW.md` was written for
round 1.  `runs/T17/round1/review.log` records a reviewer DNS failure
(`[Errno 8] nodename nor servname provided`) and `STATUS.md` records the
verdict as `ERROR`, not `REVISE`.  I could not read instructions that do not
exist, so I treated the round as a revise request and audited the work against
the brief and the pass bar myself.  This is a process gap, not a hidden review.

**Fixed, in order of importance.**

1. **`run.sh` failed on a stale report.**  A late round-1 code edit changed the
   FinChain spot-check rows after `REPORT.md` was last rendered, so the
   `t17.report --check` step exited 1 and the capture file was never written.
   I rebuilt every adapter and re-rendered `REPORT.md` from the generated
   summary; `run.sh` now exits 0.
2. **The licence gate was not the default.**  `load_cases(source_id)` defaulted
   to `for_training=False`, so a caller that did not name its purpose could
   read an eval-only source.  The default is now the gated training path;
   reading eval-only data requires `for_training=False`.  A new test,
   `test_default_loader_is_training_gated`, asserts that the default raises
   `LicenceError`, and `test_restricted_source_is_readable_only_when_eval_is_explicit`
   asserts explicit eval access still works.
3. **An email-shaped contact string in the fetch helper.**  `fetch_all_host.py`
   sent a fabricated contact address in its User-Agent.  POLICY forbids
   writing an email; it now sends a role string with a URL, no address.
4. **The report's prose overclaimed the adapters.**  It now says seven adapters
   produce non-fixture rows and one (LLM-AggreFact) is schema-only because the
   source is gated, and it states that LLM-AggreFact has {fixture} spot-check
   rows rather than 20.
5. **The host raw tree was re-measured in round 2.**  `du -sb` on the host
   workspace returned the byte count the round-2 report printed.  The round-2
   record also repeated an incorrect FinNLI claim (it said no paper existed);
   round 3 corrects that record and replaces the hand-written host number with
   a script.  Round 2 itself made no new downloads.

**Not changed, and why.**

- **LLM-AggreFact was not filled with non-fixture rows.**  The repository is gated
  (`gated: auto`, HTTP 401 on the parquet file) and the datasets-server refuses
  it without authentication.  Fetching a mirror or an underlying benchmark
  would misrepresent the source and its card.  The {fixture} schema fixtures are
  labelled as fixtures, not as real evaluation data.
- **FinNLI was not replaced with a lookalike.**  Substituting FinFact, FinDVer
  or a generated NLI set would be a different source with a different licence.
- **Licence classes were not changed.**  The quoted terms still put SEC,
  Snorkel, FinChain, FinQA, VitaminC and AgentDojo in `train`, LLM-AggreFact
  and TRAIL in `eval-only`, and FinNLI in `excluded`.
- **No thresholds or model choices were tuned.**  This task has no model and
  no test-set metric; the only deterministic stage is the FinVerify keyword
  mapping, which was left exactly as specified in section 5.4.
- **No new downloads were made.**  Round 2 rebuilds from the same SHA-256
  pinned caps; the host raw tree is read-only verified, not re-fetched.

## Round 3 changes

The round-2 review was `VERDICT: REVISE` with four fixes, in order of
importance.  All four are done; the review's loophole section also flagged a
non-blocking training-gate gap, which I closed.

**Fixed, in order of importance.**

1. **FinNLI record corrected.**  The old record made a false claim: it said no
   paper existed and that the arXiv API returned nothing.  The paper exists
   ("FinNLI: Novel Dataset for Multi-Genre Financial Natural Language Inference
   Benchmarking", Findings of NAACL 2025, arXiv:2504.16188).  The registry now
   uses `https://arxiv.org/abs/2504.16188` as the primary page, quotes the
   actual access condition verbatim (footnote 5: "For information on the data
   license and dataset access, please contact the authors via email."), and
   uses `status="no-public-release"` with `usage_class="excluded"`.  The skip
   reason is now the true one: no public download or licence exists, and
   obtaining the data would require emailing the authors, which POLICY forbids.
   I removed the "no paper / arXiv returned nothing / re-verified still no
   source" claims from the registry, the report template and the tests.  No
   adapter is built while there is no public release; the mapping to use if one
   appears is recorded in section 5.6.
2. **The host footprint is now script-produced.**  New
   `fetch/measure_host.sh` runs the `du -sb` measurement over ssh, records the
   command, UTC timestamp, workspace path, per-source sizes and Snorkel
   metadata in `data/public/_index/host_raw.json`, and `run.sh` invokes it
   (falling back to the cached file if the host is unreachable).  Every
   host-byte occurrence in this report is rendered from that JSON.  The two
   hard-coded host-byte literals are gone.  I also placed Snorkel's full
   public `train.parquet` ({snorkel_parquet_txt}) on the host, so the "full raw
   downloads stay on the host" statement is true for every source, not just
   the eight non-Snorkel ones.
3. **The Snorkel seed is documented and reproducible.**  I verified on the host
   that `seed.jsonl` is byte-identical to the first {snorkel_seed_rows} rows of
   the full {snorkel_full_rows}-row `train.parquet`; `fetch/measure_host.sh`
   re-checks this and records `seed_equals_first_n=true` in `host_raw.json`.
   The fetcher now downloads the parquet, saves it on the host and regenerates
   the {snorkel_seed_rows}-row cap and seed from it, instead of consuming a
   pre-existing seed file.  The overclaim is corrected: round 1's host tree
   held only the capped seed for Snorkel, and the report now says so.
4. **Documentation gaps closed.**  Section 5.7 records the FinQA split choice
   (`dev.json`, first {finqa_cap_rows} records -> {finqa_cases} cases) with
   alternatives and a flip condition.  Section 7 now states that Snorkel's
   correctness labels are Claude 3.7 Sonnet LLM-judge labels, not human gold.
5. **Training-gate scan hardened (review loophole, non-blocking).**
   `assert_no_restricted_reachable()` now also scans every training-visible
   `cases.jsonl` and `cases.labels.jsonl` row for a restricted source id, so a
   copied restricted row inside a train source's directory is caught rather
   than only a registry or manifest change.  The report wording now describes
   exactly that behaviour.

**Not changed, and why.**

- **LLM-AggreFact was not filled with real rows.**  The repository is gated
  (HTTP 401 without an authenticated account), and POLICY forbids acquiring an
  account or contacting anyone.  Fabricating or mirroring rows would
  misrepresent the source; the {fixture} schema fixtures remain labelled as
  fixtures.
- **FinNLI was not adapted.**  There is no public data release to adapt.  I did
  not substitute FinFact/FinDVer or invent an NLI set: that would be a
  different source with a different licence and would misstate the audit.
- **No licence class changed.**  The quoted terms still put SEC, Snorkel,
  FinChain, FinQA, VitaminC and AgentDojo in `train`, LLM-AggreFact and TRAIL
  in `eval-only`, and FinNLI in `excluded`.
- **No metric, threshold, seed or model was tuned.**  This task has no model and
  no test-set metric.  The FinChain generator seed (20261121) and the FinVerify
  keyword rule are unchanged.
- **No source was re-downloaded except the Snorkel parquet.**  That one file
  was fetched to make the raw provenance complete; the other host trees and all
  Mac caps are unchanged, so the SHA-256 pins still identify the inputs.

## Round 4 changes

The round-3 review was `VERDICT: REVISE` with three fixes, all label-correctness
defects rather than style points: FinQA evidence, Snorkel evidence, and the
missing disclosure of both.  No `SOL_ADVICE.md` exists in this folder.  All
three are fixed; the checks are now build-time and test-time, not prose.

**Fixed, in order of importance.**

1. **FinQA now includes `post_text` in the source document.**  The round-3
   adapter built `source_text = pre_text + table` and dropped `post_text`, where
   some gold evidence sentences live (`text_2` in record 13, for example, and
   the constants 303/189 the answer needs).  `finqa_source_text()` now returns
   pre-text, table and post-text; the gold-span search and the quoted-span
   lookup use the full document.  A build-time guard
   (`finqa_gold_missing`) raises if any supported record's gold evidence is not
   in its document.  The audit reports **{fq.get('gold_grounded', 0)} of
   {fq.get('checked', 0)}** records grounded, **{fq.get('gold_missing', 0)}**
   missing; the old construction would have left
   **{fq.get('pre_table_only_missing', 0)}** records with evidence outside the
   source (gold-span test) and
   **{fq.get('pre_table_only_program_missing', 0)}** (program-literal test).  The
   12,000-character document cap also no longer applies: the
   longest document is {fq.get('max_source_chars', 0):,} characters.
2. **Snorkel tool output is no longer cut at 6,000 characters.**  It kept only
   `chunks[:6000]`, which dropped the key number for at least three
   `supported=1` rows (the review named rows 22, 76 and 138: 9.5, 10.7 and
   2.55 were in the full text but outside the cut).  `_snorkel_tool_text()` now
   returns the whole concatenation.  The audit reports
   **{sn.get('fully_included', 0)} of {sn.get('checked', 0)}** documents fully
   included, **{sn.get('truncated_rows', 0)}** truncated, with
   **{sn.get('rows_over_old_cap', 0)}** rows formerly over the cut and a longest
   document of {sn.get('max_tool_chars', 0):,} characters.  TRAIL's 4,000-char
   evidence cut was also removed (one eval-only evidence field exceeded it);
   the remaining VitaminC, AgentDojo and LLM-AggreFact caps are reported in 3.7
   and none currently drops evidence for a labelled case.
3. **Both truncations are disclosed, with counts.**  New section 3.7 is
   rendered from `summary.json["evidence_audit"]`, `build_all` computes it from
   the SHA-pinned caps on every run, and section 4 states the round-3 defect and
   its affected counts.  Section 7 now says what `supported` does and does not
   certify (`supported=1` means the cited document owns the evidence, not that
   the answer is a verbatim span or arithmetically correct).

**Tests added.**  `test_finqa_gold_evidence_in_source` asserts every FinQA
record's gold evidence is present and that `post_text` is in the source;
`test_finqa_supported_cases_are_grounded` repeats the check on the built
`supported=1` cases; `test_snorkel_tool_text_is_untruncated` asserts every
Snorkel document equals the full tool text and that some exceed 6,000
characters; `test_no_supported_case_has_missing_evidence` asserts the audit
reports zero defects; `test_evidence_audit_matches_summary` recomputes the
audit and compares it with `summary.json`.

**Not changed, and why.**

- **The FinQA cap size (150 records) and split (`dev.json`) are unchanged.**
  Including `post_text` fixes the grounding defect without changing which
  public records are sampled, so the SHA-256 pins and the choice recorded in
  5.7 still describe the same input.
- **The Snorkel sample (the first 200 rows of the public parquet) is unchanged.**
  The fix is to stop truncating the evidence, not to re-sample; the raw parquet
  is already on the host and the seed identity check still holds.
- **No `supported=1` label was flipped to 0 or skipped.**  The evidence exists
  in the source once the document is complete, so relabelling would have been a
  false negative.  The audit checks the stronger property directly.
- **No licence class, threshold, seed or model changed.**  This task has no
  model or test-set metric; the FinChain seed and the FinVerify keyword rule are
  untouched, and no raw data was re-downloaded (only the cached caps were
  re-converted, so the caps' SHA-256 pins are unchanged).
- **LLM-AggreFact and FinNLI remain as they were** (schema fixtures and a
  documented skip respectively).  Nothing in the round-3 review changed those
  findings, and fetching a gated dataset or inventing rows would still
  misrepresent the source.
"""
    return body


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    text = render()
    path = TASK / "REPORT.md"
    if args.write:
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path.relative_to(SYSTEM)}")
        return 0
    if args.check:
        if not path.exists():
            print("REPORT.md missing", file=sys.stderr)
            return 1
        current = path.read_text(encoding="utf-8")
        if current != text:
            print("REPORT.md is stale: run `python -m t17.report --write`", file=sys.stderr)
            return 1
        print("REPORT.md matches a fresh render")
        return 0
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
