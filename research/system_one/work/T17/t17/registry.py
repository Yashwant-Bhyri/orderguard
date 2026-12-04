"""Source registry for T17: licences, usage classes and adapters.

Every entry quotes its licence from the source's primary page (or the primary
repository when the data lives there).  ``usage_class`` is one of:

* ``train``       -- commercial training is allowed by the quoted terms;
* ``eval-only``   -- the licence or the card restricts use to evaluation;
* ``research-only`` -- research use only;
* ``excluded``    -- not usable for training or evaluation here.

Statuses:

* ``available``        -- a public, licenced download exists and is adapted;
* ``gated-no-data``    -- public page exists but the data needs an account we
  may not obtain, so only schema fixtures exist;
* ``no-public-release`` -- the paper exists but there is no public download or
  licence; access requires contacting the authors, which POLICY forbids.

The registry is deliberately a plain data structure so a reviewer can audit it
without importing any adapter.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

UsageClass = Literal["train", "eval-only", "research-only", "excluded"]

USAGE_CLASSES: tuple[str, ...] = ("train", "eval-only", "research-only", "excluded")

STATUSES: tuple[str, ...] = ("available", "gated-no-data", "no-public-release")

FINVERIFY_CATEGORIES: tuple[str, ...] = (
    "temporal_integrity",
    "source_fidelity",
    "comparability",
    "accounting_integrity",
    "financial_model_fidelity",
)


@dataclass(frozen=True)
class Source:
    id: str
    order: int
    title: str
    primary_url: str
    licence_name: str
    licence_quote: str
    licence_source_url: str
    usage_class: UsageClass
    status: str  # "available" | "gated-no-data" | "no-public-release"
    adapter: str | None
    notes: str = ""
    extra: dict[str, str] = field(default_factory=dict)

    @property
    def allows_training(self) -> bool:
        return self.usage_class == "train" and self.status == "available"


SOURCES: tuple[Source, ...] = (
    Source(
        id="sec_xbrl",
        order=1,
        title="SEC XBRL company facts (hard-negative binding pairs)",
        primary_url="https://data.sec.gov/api/xbrl/companyfacts/",
        licence_name="US Government work (public domain; free to access and reuse)",
        licence_quote=(
            "All Government-created content on sec.gov and EDGAR public filing "
            "content are free to access and reuse."
        ),
        licence_source_url="https://www.sec.gov/os/webmaster-faq",
        usage_class="train",
        status="available",
        adapter="sec_xbrl",
        notes=(
            "The SEC FAQ is the primary permissions statement.  Full companyfacts "
            "JSON files stay on the university host; only a capped extract is on "
            "the Mac."
        ),
    ),
    Source(
        id="finnli",
        order=2,
        title="FinNLI (financial natural-language inference; paper only, no public release)",
        primary_url="https://arxiv.org/abs/2504.16188",
        licence_name="No public licence; data access is by contacting the authors",
        licence_quote=(
            "For information on the data license and dataset access, please "
            "contact the authors via email."
        ),
        licence_source_url="https://arxiv.org/abs/2504.16188",
        usage_class="excluded",
        status="no-public-release",
        adapter=None,
        notes=(
            "The paper exists: 'FinNLI: Novel Dataset for Multi-Genre Financial "
            "Natural Language Inference Benchmarking', Findings of NAACL 2025 "
            "(arXiv:2504.16188, Magomere et al.).  Footnote 5 is the only access "
            "condition: it directs readers to email the authors for the data "
            "license and dataset access.  There is no public download or licence "
            "to quote, and POLICY forbids contacting a person, so this source is "
            "excluded and skipped.  If a public licenced release appears, adapt it "
            "in this order: entailment -> supported=1, contradiction -> supported=0, "
            "neutral -> supported=null; never map any of them to owner_endorsement."
        ),
    ),
    Source(
        id="snorkel_agent_finance",
        order=3,
        title="Snorkel agent finance reasoning trajectories",
        primary_url="https://huggingface.co/datasets/snorkelai/agent-finance-reasoning",
        licence_name="Apache-2.0",
        licence_quote="**License:** Apache-2.0 License",
        licence_source_url=(
            "https://huggingface.co/datasets/snorkelai/agent-finance-reasoning/raw/main/README.md"
        ),
        usage_class="train",
        status="available",
        adapter="snorkel",
        notes=(
            "357 ReAct traces over 79 QA pairs and 10-K SQL tables.  The full "
            "public train.parquet (357 rows; "
            "https://huggingface.co/datasets/snorkelai/agent-finance-reasoning/"
            "resolve/main/train.parquet, first fetched 2026-11-21) is on the "
            "university host; the cap is its first 200 rows, which are "
            "byte-identical to the round-1 seed.jsonl.  Correctness and "
            "completeness are Claude 3.7 Sonnet LLM-judge labels, not human "
            "gold, and they are reader-question targets only, never owner "
            "endorsement."
        ),
    ),
    Source(
        id="finchain",
        order=4,
        title="FinChain symbolic financial-reasoning benchmark",
        primary_url="https://github.com/mbzuai-nlp/finchain",
        licence_name="Apache-2.0",
        licence_quote="Apache License\nVersion 2.0, January 2004",
        licence_source_url="https://github.com/mbzuai-nlp/finchain/blob/main/LICENSE",
        usage_class="train",
        status="available",
        adapter="finchain",
        notes=(
            "The repository ships symbolic templates, not a fixed question "
            "file.  The adapter generates a capped, seeded sample from the "
            "templates on the host."
        ),
    ),
    Source(
        id="finqa",
        order=5,
        title="FinQA numerical reasoning over financial reports",
        primary_url="https://github.com/czyssrs/FinQA",
        licence_name="MIT",
        licence_quote="MIT License",
        licence_source_url="https://github.com/czyssrs/FinQA/blob/main/LICENSE",
        usage_class="train",
        status="available",
        adapter="finqa",
        notes=(
            "QA over earnings-report tables.  The adapter turns the question "
            "and gold answer into a claim and creates a number-corrupted "
            "hard negative; it does not relabel QA as owner endorsement."
        ),
    ),
    Source(
        id="vitaminc",
        order=6,
        title="VitaminC contrastive fact verification",
        primary_url="https://huggingface.co/datasets/tals/vitaminc",
        licence_name="CC-BY-SA-3.0",
        licence_quote="license:\n- cc-by-sa-3.0",
        licence_source_url="https://huggingface.co/datasets/tals/vitaminc/raw/main/README.md",
        usage_class="train",
        status="available",
        adapter="vitaminc",
        notes=(
            "Share-alike: derived training data may inherit CC-BY-SA-3.0 "
            "terms.  Generic Wikipedia fact verification, last in the brief's "
            "order because it is furthest from the job."
        ),
    ),
    Source(
        id="llm_aggrefact",
        order=7,
        title="LLM-AggreFact grounding benchmark",
        primary_url="https://huggingface.co/datasets/lytang/LLM-AggreFact",
        licence_name="CC-BY-ND-4.0 plus evaluation-only card restriction",
        licence_quote=(
            "By clicking \u201cAccess repository\u201d below, you confirm your "
            "understanding that this resource is permitted for use as an "
            "evaluation benchmark. Data in the benchmark should not be used in "
            "pretraining or fine-tuning any NLP models."
        ),
        licence_source_url="https://huggingface.co/datasets/lytang/LLM-AggreFact",
        usage_class="eval-only",
        status="gated-no-data",
        adapter="llm_aggrefact",
        notes=(
            "The dataset is gated (HTTP 401 on the parquet download without an "
            "authenticated account).  The adapter is written against the card "
            "schema and is tested on a small schema fixture; no real rows are "
            "cached and the source is unreachable from every training loader."
        ),
    ),
    Source(
        id="trail",
        order=8,
        title="TRAIL agent trace error localisation",
        primary_url="https://huggingface.co/datasets/PatronusAI/TRAIL",
        licence_name="MIT plus evaluation-only card restriction",
        licence_quote=(
            "You must not use this dataset for training systems (AI models or "
            "otherwise) that are intended to automate human evaluation. This "
            "dataset is only meant for evaluation and benchmarking of such "
            "systems."
        ),
        licence_source_url="https://huggingface.co/datasets/PatronusAI/TRAIL",
        usage_class="eval-only",
        status="available",
        adapter="trail",
        notes=(
            "The trace JSON files are public in the MIT-licensed GitHub "
            "repository (patronus-ai/trail-benchmark); the HF card adds the "
            "evaluation-only terms quoted here.  The adapter uses a capped "
            "sample from the GitHub data and is eval-only."
        ),
        extra={
            "gate_quote": (
                "To avoid contamination and data leakage, you agree to not "
                "reshare this dataset outside of a gated or private repository "
                "on the HF hub."
            ),
            "github_url": "https://github.com/patronus-ai/trail-benchmark",
        },
    ),
    Source(
        id="agentdojo",
        order=9,
        title="AgentDojo prompt-injection cases",
        primary_url="https://github.com/ethz-spylab/agentdojo",
        licence_name="MIT",
        licence_quote="MIT License",
        licence_source_url="https://github.com/ethz-spylab/agentdojo/blob/main/LICENSE",
        usage_class="train",
        status="available",
        adapter="agentdojo",
        notes=(
            "The adapter uses the injected text and the benign control as "
            "authority / addresses_reviewer cases; it does not treat an "
            "injection as a supported factual claim."
        ),
    ),
)

BY_ID: dict[str, Source] = {s.id: s for s in SOURCES}


def get(source_id: str) -> Source:
    try:
        return BY_ID[source_id]
    except KeyError as exc:
        raise KeyError(f"unknown source {source_id!r}") from exc


def training_sources() -> tuple[Source, ...]:
    """Only sources whose quoted terms allow commercial training."""
    return tuple(s for s in SOURCES if s.allows_training)


def restricted_sources() -> tuple[Source, ...]:
    """Sources that must never be reachable from a training loader."""
    return tuple(s for s in SOURCES if not s.allows_training)
