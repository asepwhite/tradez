"""Portfolio heat — LEARNINGS.md §8.1, the biggest gap in the source material.

Every risk rule in the sources is PER-TRADE (0.25-1%). Neither source states a limit on
total open risk or on correlated exposure. That omission is precisely what broke
Kullamagi: $150M long on $105M equity in correlated momentum names.

The subtler half, and the reason this module exists: **the R framework measures risk at
entry and then stops measuring.** A position up 15R trailing a 10-day MA has a give-back
exposure of (price - trail stop) x shares, which can be several times the original 1R and
is not recorded anywhere. Multiply by ten correlated positions all trailing at once and
you get the ~28.5% of peak equity that evaporated in Nov 2021.

So two numbers, tracked separately:
  entry heat     — classic risk on positions still below breakeven
  give-back heat — unrealised profit exposed to one correlated event

Give-back heat is the one that kills you, and it grows silently BECAUSE you are winning.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from .config import repo_root


@dataclass
class Position:
    ticker: str
    setup: str
    shares: float
    entry: float
    stop: float
    last: float
    theme: str | None = None
    direction: str | None = None  # "long" | "short"; inferred from setup when omitted

    @property
    def is_short(self) -> bool:
        if self.direction:
            return self.direction.lower() == "short"
        return "short" in (self.setup or "").lower()

    @property
    def sign(self) -> int:
        """+1 long, -1 short. Shorts invert every comparison below.

        A short's initial stop sits ABOVE entry, so the long-only test `stop >= entry`
        would read an untouched short stop as "at breakeven" and report zero risk on a
        position that has plenty.
        """
        return -1 if self.is_short else 1

    @property
    def at_breakeven_or_better(self) -> bool:
        return self.sign * (self.stop - self.entry) >= 0

    @property
    def entry_risk(self) -> float:
        """Dollars at risk if the stop hits, for positions not yet at breakeven."""
        if self.at_breakeven_or_better:
            return 0.0
        return abs(self.stop - self.entry) * self.shares

    @property
    def giveback(self) -> float:
        """Unrealised profit exposed between here and the trailing stop."""
        if not self.at_breakeven_or_better:
            return 0.0
        return max(0.0, self.sign * (self.last - self.stop) * self.shares)

    @property
    def open_profit(self) -> float:
        return self.sign * (self.last - self.entry) * self.shares

    @property
    def market_value(self) -> float:
        """Absolute capital committed. Shorts consume exposure too (§8.1 gross)."""
        return abs(self.shares * self.last)


def positions_path() -> Path:
    return repo_root() / "config" / "positions.yml"


def load_positions() -> list[Position]:
    p = positions_path()
    if not p.exists():
        return []
    data = yaml.safe_load(p.read_text()) or {}
    return [Position(**row) for row in (data.get("positions") or [])]


def report(cfg: dict) -> str:
    acct = cfg["account"]["size_usd"]
    pos = load_positions()
    if not pos:
        return (
            f"No open positions in {positions_path().relative_to(repo_root())}.\n\n"
            "Add them to track entry heat and give-back heat (§8.1). Give-back heat is the "
            "number the source material never tracks and is the mechanism of the Nov 2021 "
            "drawdown."
        )

    entry_heat = sum(p.entry_risk for p in pos)
    giveback = sum(p.giveback for p in pos)
    gross = sum(p.market_value for p in pos)

    L = ["# Portfolio heat (§8.1)\n"]
    L.append(f"Account: **${acct:,.0f}** · Gross exposure: **${gross:,.0f}** "
             f"({gross / acct:.0%})\n")
    L.append(f"- **Entry heat** (positions below breakeven): **${entry_heat:,.0f}** "
             f"({entry_heat / acct:.2%}) — suggested cap 3-5%")
    L.append(f"- **Give-back heat** (unrealised profit exposed): **${giveback:,.0f}** "
             f"({giveback / acct:.2%}) — suggested cap 15-20%")
    L.append(f"- **Total at risk in one correlated event:** "
             f"**${entry_heat + giveback:,.0f}** ({(entry_heat + giveback) / acct:.2%})\n")

    if giveback / acct > 0.20:
        L.append("> ⚠ **Give-back heat above 20%.** §8.1: the response is to take a second "
                 "partial off the winners — not to widen anything, not to hedge.\n")

    themes: dict[str, float] = {}
    for p in pos:
        themes[p.theme or "(untagged)"] = themes.get(p.theme or "(untagged)", 0.0) + p.market_value
    if themes:
        L.append("\n## Theme concentration\n")
        L.append("§8.1: when a theme lights up you will find five excellent candidates. "
                 "**That is one trade, not five.**\n")
        for th, v in sorted(themes.items(), key=lambda kv: -kv[1]):
            warn = "  ⚠" if v / acct > 0.30 else ""
            L.append(f"- {th}: ${v:,.0f} ({v / acct:.0%}){warn}")

    L.append("\n## Positions\n")
    L.append("| ticker | setup | dir | shares | entry | stop | last | open P/L | entry heat | give-back |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for p in sorted(pos, key=lambda x: -(x.entry_risk + x.giveback)):
        L.append(f"| {p.ticker} | {p.setup} | {'short' if p.is_short else 'long'} | "
                 f"{p.shares:,.0f} | {p.entry:.2f} | {p.stop:.2f} | {p.last:.2f} | "
                 f"${p.open_profit:,.0f} | ${p.entry_risk:,.0f} | ${p.giveback:,.0f} |")

    L.append("\n<sub>§5.4: *\"my big drawdowns occur after especially good runs.\"* "
             "Peak equity is a risk signal, not a safety signal.</sub>")
    return "\n".join(L)
