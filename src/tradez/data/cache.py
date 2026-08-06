"""Parquet cache for market data.

Two tiers, matching the schedule design:

  * bars  — daily OHLCV, keyed by ticker, refreshed by the EOD run.
  * slow  — fundamentals (float, short interest, institutional %, sector, cap, ADV).
            These DO NOT CHANGE OVERNIGHT, which is the whole point: pre-fetching them
            during the 5:30pm ET batch turns the 7:30am EP script from ~15 minutes of
            fighting rate limits into a single batched quote call. That is a hard
            architectural requirement of the schedule, not an optimisation.
"""

from __future__ import annotations

import json
import time
from datetime import date  # noqa: F401  (used in signatures)
from pathlib import Path

import pandas as pd

from ..config import repo_root


def cache_dir() -> Path:
    d = repo_root() / "data" / "cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _bars_path(ticker: str) -> Path:
    d = cache_dir() / "bars"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{ticker.replace('/', '_')}.parquet"


def read_bars(ticker: str) -> pd.DataFrame | None:
    p = _bars_path(ticker)
    if not p.exists():
        return None
    try:
        return pd.read_parquet(p)
    except Exception:
        return None


def write_bars(ticker: str, df: pd.DataFrame) -> None:
    """MERGE into the cached frame rather than overwriting it.

    Merging is what makes the coverage metadata honest. Coverage is tracked as a union
    (min start, max end); if a narrower refetch overwrote the file, the meta would still
    claim the wider range and later reads would silently get truncated history — bars
    missing from the end, which is exactly where a screen looks.
    """
    if df is None or df.empty:
        return
    try:
        existing = read_bars(ticker)
        if existing is not None and not existing.empty:
            df = pd.concat([existing, df])
            df = df[~df.index.duplicated(keep="last")].sort_index()
        df.to_parquet(_bars_path(ticker))
    except Exception:
        pass


def _meta_path() -> Path:
    return cache_dir() / "bars_meta.json"


def _read_meta() -> dict:
    p = _meta_path()
    if not p.exists():
        return {}
    try:
        return json.loads(p.read_text())
    except Exception:
        return {}


def record_coverage(
    ticker: str,
    start: date,
    end: date,
    actual_end: date | None = None,
    expected_end: date | None = None,
) -> None:
    """Record what a fetch actually delivered — NOT simply what it asked for.

    The requested range is still the right thing to store in the normal case, because the
    cached frame's own index cannot distinguish "no bars exist for that day" (a weekend,
    a holiday, or an `end` that falls before today's close) from "that day was never
    fetched". Both look like a missing row, and treating the second as the first is how a
    replay run with a later --asof silently receives a narrower frame.

    But storing the request UNCONDITIONALLY is how TRAD-1 happened. A throttled fetch that
    came back two sessions short was recorded as full coverage through the requested date;
    `bars_fresh` then reported a hit for twelve hours and every screen scored stale bars
    while the report displayed today's date. 5,199 of 5,651 tickers were in that state.

    So the request is only trusted when the fetch reached `expected_end` — the last
    session that genuinely should have data (see `tradez.sessions`). Short of that, record
    what actually arrived, which forces a refetch instead of laundering a failed fetch
    into a cache hit.

    `actual_end=None` keeps the old behaviour for callers that cannot know it.
    """
    meta = _read_meta()
    cur = meta.get(ticker) or {}
    prev_s, prev_e = cur.get("start"), cur.get("end")

    claim_end = end
    if actual_end is not None and expected_end is not None and actual_end < expected_end:
        # Short fetch. Claim only what arrived — never past the last bar we hold.
        claim_end = min(end, actual_end)
    elif actual_end is not None and expected_end is None:
        claim_end = min(end, actual_end)

    s, e = start.isoformat(), claim_end.isoformat()

    if prev_s and prev_e:
        # Only union when the ranges actually touch. Unioning DISJOINT ranges would
        # claim coverage of the gap between them, and a screen would then read a frame
        # with a hole in the middle while the cache reported a hit.
        if s <= prev_e and prev_s <= e:
            s, e = min(s, prev_s), max(e, prev_e)
    meta[ticker] = {"start": s, "end": e}
    _meta_path().write_text(json.dumps(meta))


def bars_fresh(
    ticker: str, start: date, end: date, max_age_hours: float = 12.0
) -> bool:
    """Cache hit only if it is recent AND actually covers the requested range."""
    p = _bars_path(ticker)
    if not p.exists():
        return False
    if (time.time() - p.stat().st_mtime) >= max_age_hours * 3600:
        return False
    cov = _read_meta().get(ticker)
    if not cov:
        return False
    return cov["start"] <= start.isoformat() and cov["end"] >= end.isoformat()


def slow_path(asof: date) -> Path:
    d = cache_dir() / "slow"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{asof.isoformat()}.json"


def read_slow(asof: date) -> dict:
    """Read the pre-fetched slow fields for a date, falling back to the newest older one.

    The fallback matters: on a Monday morning the freshest slow cache is Friday's, and
    float/short-interest/sector are all still valid.
    """
    p = slow_path(asof)
    if p.exists():
        return json.loads(p.read_text())
    d = cache_dir() / "slow"
    if not d.exists():
        return {}
    older = sorted(f for f in d.glob("*.json") if f.stem <= asof.isoformat())
    if not older:
        return {}
    return json.loads(older[-1].read_text())


def write_slow(asof: date, payload: dict) -> None:
    slow_path(asof).write_text(json.dumps(payload, indent=1, default=str))
