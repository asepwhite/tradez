"""Trading sessions, derived from the index rather than a calendar library.

Every date question this system asks — "what is the last session that should have
settled data?", "which session preceded this one?" — has to respect market holidays and
early closes. `asof - 1 day` is wrong on every Monday and after every holiday, and a
hardcoded holiday table goes stale silently.

So sessions are read off the regime index's own bar index (`SPY` by default). SPY trades
every session there is, so its bars ARE the calendar: holidays, half-days and the
occasional unscheduled close all come for free, and there is no new dependency and no
table to maintain.

The one requirement is that the reference frame is fetched WITHOUT the bar cache. Reading
the calendar through the same cache whose staleness it is meant to detect is circular —
that is precisely how a two-session-old cache went unnoticed for two days (TRAD-1).

Pure functions of the frame, per design rule 3.
"""

from __future__ import annotations

from datetime import date

import pandas as pd


def sessions_from_bars(df: pd.DataFrame | None) -> list[date]:
    """Ascending list of session dates present in a reference frame."""
    if df is None or df.empty:
        return []
    idx = df.index
    try:
        naive = idx.tz_localize(None) if idx.tz is not None else idx
    except (AttributeError, TypeError):
        naive = idx
    return sorted({pd.Timestamp(ts).normalize().date() for ts in naive})


def last_session(sessions: list[date], on_or_before: date | None = None) -> date | None:
    """The most recent session at or before `on_or_before` (default: the newest known).

    This is the "expected end" every bar fetch is measured against. A frame that stops
    short of it has not been refreshed, whatever the coverage metadata claims.
    """
    if not sessions:
        return None
    if on_or_before is None:
        return sessions[-1]
    earlier = [s for s in sessions if s <= on_or_before]
    return earlier[-1] if earlier else None


def previous_session(sessions: list[date], before: date) -> date | None:
    """The session immediately preceding `before`.

    Monday's previous session is Friday; the Tuesday after Memorial Day reaches back to
    the preceding Friday. This is what makes the EP pre-market window able to pick up an
    after-close reporter across a weekend or a long weekend (§3.3).
    """
    earlier = [s for s in sessions if s < before]
    return earlier[-1] if earlier else None
