"""The `why` machinery.

Every screen expresses itself as a list of `Criterion` objects rather than a chain of
boolean expressions. Three things fall out of that:

  * `why`  — one line per criterion that fired, WITH the number that fired it. This is
             what makes a screen auditable when a trade fails.
  * `flags`— soft failures and warnings. Nothing is silently dropped.
  * score  — weighted sum of soft criteria, used to RANK rather than reject.

The distinction between `hard` and soft matters. Hard criteria are few and structural
(is this even the setup?). Everything else contributes to the score. This implements
the recall-favouring design rule: a false positive costs ninety seconds of reading, a
false negative costs the tail that pays for everything.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def _fmt(v: Any, unit: str) -> str:
    if v is None:
        return "n/a"
    if unit == "pct":
        return f"{v * 100:+.1f}%"
    if unit == "pct_abs":
        return f"{v * 100:.1f}%"
    if unit == "ratio":
        return f"{v:.2f}x"
    if unit == "days":
        return f"{v:.1f}d"
    if unit == "usd":
        return f"${v:,.0f}"
    if unit == "int":
        return f"{int(v):,}"
    if unit == "musd":
        return f"${v / 1e6:,.0f}M" if v < 1e9 else f"${v / 1e9:,.2f}B"
    return f"{v}"


@dataclass
class Criterion:
    """One testable statement about a candidate."""

    name: str
    passed: bool
    label: str  # human phrasing, e.g. "Leadership"
    value: Any = None
    threshold: Any = None
    unit: str = ""
    hard: bool = False
    weight: float = 1.0
    detail: str = ""  # optional extra context appended in parentheses
    #: The criterion could not be evaluated at all — the input does not exist yet, as
    #: opposed to existing and falling short. "BELOW GATE" on a gap that has not had the
    #: chance to happen is a lie about what the screen saw, and design rule 5 is explicit:
    #: a missing field is "unscored", never a failed test.
    not_applicable: bool = False

    def describe(self) -> str:
        parts = [f"{self.label}: {_fmt(self.value, self.unit)}"]
        if self.threshold is not None:
            parts.append(f"(gate {_fmt(self.threshold, self.unit)})")
        if self.detail:
            parts.append(f"— {self.detail}")
        return " ".join(parts)

    def describe_failure(self) -> str:
        if self.not_applicable:
            tail = f" — {self.detail}" if self.detail else ""
            return f"{self.label}: NOT YET EVALUABLE{tail}"
        base = self.describe()
        return f"{base} — BELOW GATE" if self.threshold is not None else f"{base} — not met"


@dataclass
class Assessment:
    """Result of running a criteria set against one ticker."""

    criteria: list[Criterion] = field(default_factory=list)
    extra_flags: list[str] = field(default_factory=list)

    def add(self, c: Criterion) -> None:
        self.criteria.append(c)

    def flag(self, msg: str) -> None:
        self.extra_flags.append(msg)

    @property
    def eligible(self) -> bool:
        """All HARD criteria passed. Soft failures never make a name ineligible."""
        return all(c.passed for c in self.criteria if c.hard)

    @property
    def score(self) -> float:
        """Weighted fraction of soft criteria met, scaled to 0-10."""
        soft = [c for c in self.criteria if not c.hard]
        if not soft:
            return 0.0
        total = sum(c.weight for c in soft)
        got = sum(c.weight for c in soft if c.passed)
        return round(10.0 * got / total, 1) if total else 0.0

    @property
    def why(self) -> list[str]:
        return [c.describe() for c in self.criteria if c.passed]

    @property
    def flags(self) -> list[str]:
        out = [c.describe_failure() for c in self.criteria if not c.passed]
        out.extend(self.extra_flags)
        return out

    @property
    def metrics(self) -> dict[str, Any]:
        """Raw numerics for EVERY criterion, passed or not.

        This is the forward-test dataset (LEARNINGS.md §8.3). Retained even for low
        scorers, so factor lift can be computed later without re-running history.
        """
        return {c.name: c.value for c in self.criteria}
