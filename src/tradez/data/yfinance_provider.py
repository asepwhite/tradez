"""yfinance implementation of MarketDataProvider.

Free, unofficial, rate-limited. Acceptable because the system is a shortlisting tool:
gap % and pre-market volume feed a *ranking*, not an order, so "approximately right as
of 07:30" is sufficient. Everything here degrades to None rather than raising — a
missing field must show up in the report as "unscored", never as a failed test.
"""

from __future__ import annotations

import warnings
from datetime import date, timedelta

import pandas as pd
import yfinance as yf

from . import cache
from .base import EarningsEvent, Fundamentals

warnings.filterwarnings("ignore", category=FutureWarning)

_OHLCV = ["Open", "High", "Low", "Close", "Volume"]

#: 09:30 ET as minutes past midnight — the boundary between pre-market and the session.
_REGULAR_OPEN_MINUTES = 9 * 60 + 30


class YFinanceProvider:
    name = "yfinance"

    def __init__(self, batch_size: int = 200, use_cache: bool = True):
        self.batch_size = batch_size
        self.use_cache = use_cache

    # ---------------------------------------------------------------- bars

    def daily_bars(
        self,
        tickers: list[str],
        start: date,
        end: date,
        refresh: bool = False,
        expected_end: date | None = None,
    ) -> dict[str, pd.DataFrame]:
        """Split/dividend-adjusted daily bars.

        `auto_adjust=True` is not optional. Unadjusted data manufactures phantom gaps at
        every split — the $AMTD 1999 chart in LEARNINGS.md carries two 2:1 splits, and
        raw bars would fire both the EP and the parabolic screen on them (§8.5).

        `expected_end` is the last session that should have settled data. It is passed
        through to `record_coverage` so a short fetch cannot be recorded as full coverage
        (TRAD-1). `refresh=True` bypasses the cache read entirely — the escape hatch for
        a cache that is already poisoned.
        """
        out: dict[str, pd.DataFrame] = {}
        todo: list[str] = []

        for t in tickers:
            if not refresh and self.use_cache and cache.bars_fresh(t, start, end):
                df = cache.read_bars(t)
                if df is not None and not df.empty:
                    out[t] = _clip(df, start, end)
                    continue
            todo.append(t)

        for i in range(0, len(todo), self.batch_size):
            chunk = todo[i : i + self.batch_size]
            try:
                raw = yf.download(
                    chunk,
                    start=start,
                    end=end + timedelta(days=1),
                    interval="1d",
                    auto_adjust=True,
                    progress=False,
                    threads=True,
                    group_by="ticker",
                    multi_level_index=True,
                )
            except Exception:
                continue
            if raw is None or raw.empty:
                continue

            for t in chunk:
                df = self._extract(raw, t, len(chunk))
                if df is None or df.empty:
                    continue
                if self.use_cache:
                    cache.write_bars(t, df)
                    cache.record_coverage(
                        t, start, end, actual_end=_last_date(df), expected_end=expected_end
                    )
                out[t] = _clip(df, start, end)
        return out

    @staticmethod
    def _extract(raw: pd.DataFrame, ticker: str, chunk_len: int) -> pd.DataFrame | None:
        try:
            df = raw[ticker] if isinstance(raw.columns, pd.MultiIndex) else raw
        except (KeyError, IndexError):
            return None
        if df is None or df.empty:
            return None
        missing = [c for c in _OHLCV if c not in df.columns]
        if missing:
            return None
        df = df[_OHLCV].dropna(how="all")
        df = df[df["Volume"].notna() & (df["Close"] > 0)]
        return None if df.empty else df.sort_index()

    # -------------------------------------------------------- fundamentals

    def fundamentals(self, tickers: list[str]) -> dict[str, Fundamentals]:
        """One .info call per ticker — SLOW (~0.5-2s each, rate limited).

        This is exactly why the EOD run pre-caches it. Never call this from the morning
        path for a large list.
        """
        out: dict[str, Fundamentals] = {}
        for t in tickers:
            out[t] = self._one_fundamental(t)
        return out

    @staticmethod
    def _one_fundamental(t: str) -> Fundamentals:
        f = Fundamentals(ticker=t)
        try:
            info = yf.Ticker(t).info or {}
        except Exception:
            f.unavailable = ["all — info fetch failed"]
            return f

        f.market_cap = info.get("marketCap")
        f.float_shares = info.get("floatShares")
        f.shares_outstanding = info.get("sharesOutstanding")
        f.days_to_cover = info.get("shortRatio")
        f.short_pct_float = info.get("shortPercentOfFloat")
        f.held_pct_institutions = info.get("heldPercentInstitutions")
        f.sector = info.get("sector")
        f.industry = info.get("industry")
        f.avg_volume = info.get("averageVolume")
        f.prev_close = info.get("regularMarketPreviousClose")
        f.premarket_price = info.get("preMarketPrice")
        f.quote_type = info.get("quoteType")

        # fund_count is genuinely unobtainable on free data. §3.2 calls low fund
        # ownership one of the two strongest explosiveness factors, so its absence is
        # material and must be surfaced, not silently treated as a miss.
        f.fund_count = None
        f.unavailable = [k for k, v in {
            "fund_count": f.fund_count,
            "float_shares": f.float_shares,
            "days_to_cover": f.days_to_cover,
            "held_pct_institutions": f.held_pct_institutions,
        }.items() if v is None]
        return f

    def premarket_quotes(self, tickers: list[str]) -> dict[str, dict]:
        """Last pre-market trade and cumulative pre-market volume, per ticker.

        The EP screen's whole subject is a gap that has not opened yet. Before 09:30 there
        is no daily bar to read it from, so without this the 07:30 run has literally no
        way to compute today's gap — it was silently reading YESTERDAY's daily bar
        instead (TRAD-1).

        Returns raw observations only — `{"price", "volume", "session"}`. Turning them
        into a gap and a volume multiple needs the previous close and the ADV, both of
        which come from bars, so that arithmetic lives in `ep.quotes_from_premarket`
        rather than here. Providers report; screens compute.

        Missing/unavailable ticker → absent from the result, never a zero.
        """
        out: dict[str, dict] = {}
        for t in tickers:
            try:
                h = yf.Ticker(t).history(period="2d", interval="1m", prepost=True)
            except Exception:
                continue
            if h is None or h.empty:
                continue
            try:
                idx = h.index.tz_convert(_ET)
            except (AttributeError, TypeError):
                continue

            session = idx[-1].date()
            # Everything stamped on the final calendar day before 09:30 ET is the
            # pre-market session. yfinance returns 04:00-19:59 ET when prepost=True.
            mask = (idx.date == session) & (
                (idx.hour * 60 + idx.minute) < (_REGULAR_OPEN_MINUTES)
            )
            pre = h[mask]
            if pre.empty:
                continue
            out[t] = {
                "price": float(pre["Close"].iloc[-1]),
                "volume": float(pre["Volume"].sum()),
                "session": session,
            }
        return out

    def market_caps(self, tickers: list[str]) -> dict[str, float | None]:
        """Bulk market cap via `fast_info` — much lighter than the full `.info` payload.

        ~180ms/symbol, so roughly 5-8 minutes for a 2,700-name screened universe. That is
        why the caller caches it in the slow tier: caps barely move day to day, so only
        genuinely new names cost anything on subsequent runs.

        Returns None for anything unavailable. The caller must FLAG that, not reject it.
        """
        out: dict[str, float | None] = {}
        for t in tickers:
            try:
                fi = yf.Ticker(t).fast_info
                mc = fi.get("marketCap")
                out[t] = float(mc) if mc else None
            except Exception:
                out[t] = None
        return out

    # ------------------------------------------------------------ earnings

    def earnings_calendar(self, start: date, end: date) -> list[EarningsEvent]:
        """Paginated earnings calendar.

        Two non-obvious details:
          * `filter_most_active=False` is REQUIRED. The default True would exclude
            exactly the neglected, low-volume, small-float names §3.2 wants.
          * `limit` is capped at 100 by Yahoo, so paginate via `offset`.
        """
        events: list[EarningsEvent] = []
        try:
            cal = yf.Calendars(start=start, end=end)
        except Exception:
            return events

        offset = 0
        while offset < 1000:
            try:
                df = cal.get_earnings_calendar(
                    filter_most_active=False, start=start, end=end,
                    limit=100, offset=offset, force=True,
                )
            except Exception:
                break
            if df is None or df.empty:
                break
            for sym, row in df.iterrows():
                when = pd.Timestamp(row.get("Event Start Date"))
                events.append(
                    EarningsEvent(
                        ticker=str(sym),
                        when=when,
                        timing=_timing(row.get("Timing"), when),
                        eps_estimate=_num(row.get("EPS Estimate")),
                        eps_reported=_num(row.get("Reported EPS")),
                        surprise_pct=_num(row.get("Surprise(%)")),
                        market_cap=_num(row.get("Marketcap")),
                        company=(str(row["Company"]) if pd.notna(row.get("Company")) else None),
                    )
                )
            if len(df) < 100:
                break
            offset += 100

        # Yahoo can repeat a symbol across pages; keep the first sighting.
        seen: set[str] = set()
        uniq = []
        for e in events:
            if e.ticker in seen:
                continue
            seen.add(e.ticker)
            uniq.append(e)
        return uniq

    def earnings_history(self, ticker: str, limit: int = 8) -> list[EarningsEvent]:
        try:
            df = yf.Ticker(ticker).get_earnings_dates(limit=limit)
        except Exception:
            return []
        if df is None or df.empty:
            return []
        out = []
        for when, row in df.iterrows():
            ts = pd.Timestamp(when)
            # Earnings printed at/after 16:00 local exchange time are after-close.
            timing = None
            try:
                timing = "AMC" if ts.hour >= 16 else ("BMO" if ts.hour <= 9 else None)
            except Exception:
                pass
            out.append(
                EarningsEvent(
                    ticker=ticker, when=ts, timing=timing,
                    eps_estimate=_num(row.get("EPS Estimate")),
                    eps_reported=_num(row.get("Reported EPS")),
                    surprise_pct=_num(row.get("Surprise(%)")),
                )
            )
        return out


_ET = "America/New_York"


def _timing(raw, when: pd.Timestamp | None) -> str | None:
    """Normalise earnings timing to BMO / AMC / None.

    Yahoo's `Timing` column only carries BMO/AMC for UPCOMING earnings; once reported it
    is replaced with "TAS"/"TNS" (time as/not supplied). That silently emptied the
    BMO/AMC split for any historical date, which is fatal for replay.

    The event timestamp does encode it reliably — 20:00 UTC is 16:00 ET (after close),
    12:30 UTC is 08:30 ET (before open) — so derive from the clock and use the column only
    as a cross-check.
    """
    val = str(raw).strip().upper() if raw is not None and pd.notna(raw) else ""
    if val in ("BMO", "AMC"):
        return val

    if when is None or pd.isna(when):
        return None
    try:
        ts = when.tz_convert(_ET) if when.tzinfo is not None else when.tz_localize("UTC").tz_convert(_ET)
    except Exception:
        return None

    mins = ts.hour * 60 + ts.minute
    if mins >= 16 * 60:  # 16:00 ET or later
        return "AMC"
    if mins <= 9 * 60 + 30:  # at or before the open
        return "BMO"
    return None  # genuinely intraday / unknown


def _last_date(df: pd.DataFrame) -> date | None:
    """The last session present in a frame, as a plain date."""
    if df is None or df.empty:
        return None
    try:
        return pd.Timestamp(df.index[-1]).tz_localize(None).date()
    except (TypeError, AttributeError):
        return pd.Timestamp(df.index[-1]).date()


def _clip(df: pd.DataFrame, start: date, end: date) -> pd.DataFrame:
    """Clip to the requested window.

    Non-negotiable for replay: the cache merges fetches, so a frame cached to today can
    extend well past an `--asof` in the past. Returning it unclipped is LOOKAHEAD — the
    regime gate and every screen would silently compute off future bars while the run
    looked completely normal.
    """
    idx = df.index
    try:
        naive = idx.tz_localize(None) if idx.tz is not None else idx
    except (AttributeError, TypeError):
        naive = idx
    mask = (naive >= pd.Timestamp(start)) & (naive <= pd.Timestamp(end))
    return df[mask]


def _num(v) -> float | None:
    try:
        if v is None or pd.isna(v):
            return None
        return float(v)
    except (TypeError, ValueError):
        return None
