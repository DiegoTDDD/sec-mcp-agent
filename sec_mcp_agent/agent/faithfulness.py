"""Does the answer's text say what the tools returned?

The verifier already proves every citation is a retrieved passage. It does not read the prose:
in eval run 6 an answer said the fraud model "flags" a purchase the model had not flagged
(t04), with every citation valid. This module checks the prose with code, not another model:

- every number in the answer must appear in a source: the question, the passages the answer
  cites, or the fraud model's output (rounded or truncated to the digits the answer shows, and
  as a percentage of a fraction);
- an answer about a scored transaction must not state the opposite of the model's verdict.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

# Chunk ids, dates and times are identifiers here, not quantities: AAPL-2026-11-03-mda-011,
# 2026-03-01T10:00:20, 2026-03-01, 10:00.
_CHUNK_ID = re.compile(r"\b[A-Z]{1,5}-\d{4}-\d{2}-\d{2}-[a-z_]+-\d+\b")
_DATETIME = re.compile(
    r"\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?)?|\b\d{1,2}:\d{2}(?::\d{2})?\b"
)
# Words with digits inside (card_0005, AAPL-2026-11-03-mda-011, Q4_K_M) are identifiers too.
_IDENTIFIER = re.compile(r"\b\w*[A-Za-z_]\w*\d\w*\b|\b\d+\w*[A-Za-z_]\w*\b")
_NUMBER = re.compile(r"(?<![\w.])-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?")

_NEGATIVE = re.compile(
    r"\b(?:not|n't|no|never|neither)\b[^.;]{0,60}?\b(?:flag\w*|fraud\w*|suspicious|alert\w*|risky)\b"
    r"|\bbelow (?:the|its) threshold\b|\blow (?:risk|probability|likelihood)\b|\bunlikely\b",
    re.IGNORECASE,
)
_POSITIVE = re.compile(
    r"\b(?:flags|flagged|flagging)\b|\b(?:above|exceeds?) (?:the|its) threshold\b"
    r"|\b(?:likely|probably) (?:fraud|fraudulent)\b|\bhigh (?:risk|probability)\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Number:
    text: str
    value: Decimal
    decimals: int
    percent: bool


@dataclass
class Faithfulness:
    unsupported_numbers: list[str] = field(default_factory=list)
    stated_verdict: bool | None = None  # True: says flagged; False: says not flagged; None: silent
    model_verdict: bool | None = None

    @property
    def verdict_mismatch(self) -> bool:
        return (
            self.stated_verdict is not None
            and self.model_verdict is not None
            and self.stated_verdict != self.model_verdict
        )

    @property
    def faithful(self) -> bool:
        return not self.unsupported_numbers and not self.verdict_mismatch


def numbers_in(text: str) -> list[Number]:
    """The quantities in a text, leaving out dates, times and identifiers."""
    text = _IDENTIFIER.sub(" ", _DATETIME.sub(" ", _CHUNK_ID.sub(" ", text)))
    out = []
    for m in _NUMBER.finditer(text):
        raw = m.group(0)
        digits = raw.rstrip("%").replace(",", "")
        try:
            value = Decimal(digits)
        except InvalidOperation:
            continue
        decimals = len(digits.split(".")[1]) if "." in digits else 0
        out.append(Number(raw, value, decimals, raw.endswith("%")))
    return out


def source_values(*sources: Any) -> list[Decimal]:
    """Every number in the sources: strings scanned, numbers as they are, containers walked."""
    values: list[Decimal] = []

    def walk(x: Any) -> None:
        if isinstance(x, bool) or x is None:
            return
        if isinstance(x, int | float):
            values.append(Decimal(repr(x)))
        elif isinstance(x, str):
            values.extend(n.value for n in numbers_in(x))
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, Iterable):
            for v in x:
                walk(v)

    for s in sources:
        walk(s)
    return values


def supported(n: Number, values: Iterable[Decimal]) -> bool:
    """True when some source value, rounded or truncated to the answer's digits, gives n."""
    step = Decimal(1).scaleb(-n.decimals)
    for v in values:
        for candidate in (v, v * 100) if n.percent else (v,):
            if abs(candidate - n.value) < step or abs(abs(candidate) - n.value) < step:
                return True
    return False


def stated_verdict(answer: str) -> bool | None:
    """What the answer says the fraud model decided: flagged, not flagged, or nothing."""
    if _NEGATIVE.search(answer):
        return False
    if _POSITIVE.search(answer):
        return True
    return None


def check(
    answer: str, question: str, passages: Iterable[str], fraud_scores: list[dict[str, Any]]
) -> Faithfulness:
    values = source_values(question, list(passages), fraud_scores)
    unsupported = []
    for n in numbers_in(answer):
        # A bare small integer ("2 transactions") is too ambiguous to check, and a year is a
        # date: "fiscal 2025" names the period, it is not a figure from the passage.
        plain = n.decimals == 0 and not n.percent and "," not in n.text
        if plain and (n.value <= 10 or 1900 <= n.value <= 2100):
            continue
        if not supported(n, values):
            unsupported.append(n.text)
    result = Faithfulness(unsupported_numbers=unsupported)
    if fraud_scores:
        result.model_verdict = bool(fraud_scores[-1].get("flagged"))
        result.stated_verdict = stated_verdict(answer)
    return result
