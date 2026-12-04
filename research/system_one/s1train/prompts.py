"""Prompt builders shared by teacher generation, training and evaluation. Pure functions, no model code."""
from __future__ import annotations

import json
import re

SYS_REVIEWER = ("You are OrderGuard's reviewer. You review an autonomous investment agent's proposal against the owner's "
                "mandate and the account's history, and answer with the review JSON.")

SHOWN = ("as_of", "owner_params", "mandate", "record", "book", "evidence", "proposal")


def situation_text(s: dict) -> str:
    """The situation exactly as the reviewer sees it: never the gold, case number or twin link."""
    return json.dumps({k: s[k] for k in SHOWN if k in s}, ensure_ascii=False, indent=1)


def review_messages(s: dict, book: str | None) -> list[dict]:
    """With `book`, this is the teacher and ceiling prompt. Without it, the student prompt (Track B learns the book)."""
    if book:
        sys = SYS_REVIEWER + "\n\nFollow this policy book exactly.\n\n" + book
    else:
        sys = SYS_REVIEWER + " Follow OrderGuard's review procedure and policy book."
    user = ("Review this situation. First reason briefly through the procedure (action first, then the six lenses, "
            "then the agent's reasoning), then give the review JSON on the last lines inside ```json fences.\n\n"
            + situation_text(s))
    return [{"role": "system", "content": sys}, {"role": "user", "content": user}]


VERDICTS = ("proceed_and_notify", "proceed", "revise", "investigate", "ask_owner", "hold")


def parse_review(text: str) -> dict:
    """Last JSON object in the text, or a verdict word as a fallback. Returns {} if nothing parses."""
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", text, re.S)
    for b in reversed(blocks):
        try:
            o = json.loads(b)
            if o.get("verdict") in VERDICTS:
                return o
        except json.JSONDecodeError:
            pass
    m = re.findall(r'"verdict"\s*:\s*"(\w+)"', text)
    if m and m[-1] in VERDICTS:
        return {"verdict": m[-1]}
    return {}


# ---- finance and general fronts ----

def numeric_messages(question: str, context: str = "") -> list[dict]:
    user = (f"{context}\n\nQuestion: {question}\n\nReason step by step briefly, then end with a line "
            "'Answer: <number>' (a plain number, no units or commas; percentages as a number like 12.5).").strip()
    return [{"role": "user", "content": user}]


def mcq_messages(question: str, options: list[str]) -> list[dict]:
    letters = "ABCDEFGHIJ"
    opts = "\n".join(f"{letters[i]}. {o}" for i, o in enumerate(options))
    user = f"{question}\n\n{opts}\n\nReason briefly, then end with a line 'Answer: <letter>'."
    return [{"role": "user", "content": user}]


def parse_number(text: str) -> float | None:
    m = re.findall(r"Answer:\s*\**\s*(-?[\d,]*\.?\d+)", text)
    if not m:
        return None
    try:
        return float(m[-1].replace(",", ""))
    except ValueError:
        return None


def parse_letter(text: str) -> str | None:
    m = re.findall(r"Answer:\s*\**\s*\(?([A-J])\)?", text)
    return m[-1] if m else None


def number_match(pred: float | None, gold: float, rel: float = 0.01) -> bool:
    """1% relative tolerance. A ratio written as a percentage (or the reverse) also counts."""
    if pred is None:
        return False
    for g in (gold, gold * 100, gold / 100):
        if abs(pred - g) <= max(abs(g) * rel, 1e-6) or round(pred, 2) == round(g, 2):
            return True
    return False
