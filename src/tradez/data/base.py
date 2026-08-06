"""Provider protocol — the swap point.

Every screen depends only on this interface, never on yfinance directly. Replacing the
free provider with a paid one (Polygon/EODHD/Tiingo) means writing one new class, not
touching a screen. The concrete trigger for that swap is wanting trustworthy replay:
free data has no delisted tickers, so backtests are survivorship-biased and optimistic
(LEARNINGS.md §8.5).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Protocol

import pandas as pd


@dataclass
class Fundamentals:
    """The subset of §3.2's explosiveness checklist that a provider can supply.

    `None` means *unavailable*, which is different from zero and must be reported as
    "unscored" rather than treated as a failure. Free data cannot supply fund count at
    all, so it stays None and the report says so.
    """

    ticker: str
    market_cap: float | None = None
    float_shares: float | None = None
    shares_outstanding: float | None = None
    days_to_cover: float | None = None  # yfinance `shortRatio`
    short_pct_float: float | None = None
    held_pct_institutions: float | None = None
    fund_count: int | None = None  # not obtainable on free data
    sector: str | None = None
    industry: str | None = None
    avg_volume: float | None = None
    prev_close: float | None = None
    premarket_price: float | None = None
    quote_type: str | None = None

    unavailable: list[str] = field(default_factory=list)


@dataclass
class EarningsEvent:
    ticker: str
    when: pd.Timestamp
    timing: str | None = None  # "BMO" | "AMC" | "TNS"
    eps_estimate: float | None = None
    eps_reported: float | None = None
    surprise_pct: float | None = None
    market_cap: float | None = None
    company: str | None = None


class MarketDataProvider(Protocol):
    name: str

    def daily_bars(
        self,
        tickers: list[str],
        start: date,
        end: date,
        refresh: bool = False,
        expected_end: date | None = None,
    ) -> dict[str, pd.DataFrame]: ...

    def fundamentals(self, tickers: list[str]) -> dict[str, Fundamentals]: ...

    def premarket_quotes(self, tickers: list[str]) -> dict[str, dict]:
        """`{ticker: {"price": float, "volume": float, "session": date}}`.

        Raw observations only — the gap and volume multiple are computed by the screen,
        which is the half that has the previous close and the ADV. A provider that cannot
        see pre-market at all may return `{}`; the EP path then falls back to the settled
        daily bar and labels the candidate accordingly.
        """
        ...

    def market_caps(self, tickers: list[str]) -> dict[str, float | None]: ...

    def earnings_calendar(self, start: date, end: date) -> list[EarningsEvent]: ...

    def earnings_history(self, ticker: str, limit: int = 8) -> list[EarningsEvent]: ...
