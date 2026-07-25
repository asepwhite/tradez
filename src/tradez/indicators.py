"""Pure-pandas indicators. No I/O, no config — trivially testable.

All functions take a DataFrame with columns Open/High/Low/Close/Volume indexed by date,
ascending, and are safe on short frames (return None rather than raising).
"""

from __future__ import annotations

import numpy as np
import pandas as pd


# Relative range expansion that marks the edge of a consolidation. A single bar that
# widens the base by more than this is treated as belonging to the prior impulse.
_EXPANSION = 1.25


def sma(s: pd.Series, n: int) -> pd.Series:
    return s.rolling(n, min_periods=n).mean()


def true_range(df: pd.DataFrame) -> pd.Series:
    """High/low range extended by the prior close, per the §2.3 ADTR definition."""
    prev_close = df["Close"].shift(1)
    hi = pd.concat([df["High"], prev_close], axis=1).max(axis=1)
    lo = pd.concat([df["Low"], prev_close], axis=1).min(axis=1)
    return hi - lo


def atr(df: pd.DataFrame, n: int = 20) -> pd.Series:
    return true_range(df).rolling(n, min_periods=n).mean()


def adr_pct(df: pd.DataFrame, n: int = 20) -> float | None:
    """Average Daily Range as a fraction of price.

    LEARNINGS.md §2.3 uses ADR/ADTR interchangeably as the cap on stop width. Expressed
    as a percentage so it can be compared directly to a stop distance.
    """
    if len(df) < n + 1:
        return None
    rng = (df["High"] / df["Low"] - 1.0).tail(n)
    v = float(rng.mean())
    return v if np.isfinite(v) else None


def ret_over(df: pd.DataFrame, days: int) -> float | None:
    """Simple return over the last `days` bars."""
    if len(df) < days + 1:
        return None
    a, b = float(df["Close"].iloc[-days - 1]), float(df["Close"].iloc[-1])
    return (b / a - 1.0) if a > 0 else None


def dollar_volume(df: pd.DataFrame, n: int = 50) -> float | None:
    if len(df) < min(n, 20):
        return None
    tail = df.tail(n)
    return float((tail["Close"] * tail["Volume"]).mean())


def consecutive_up_days(df: pd.DataFrame) -> int:
    """Count of consecutive closes above the prior close, ending at the last bar.

    This IS the §4.1 never-short-day-1 rule. It is emitted rather than merely tested so
    the guard is visible in the report.
    """
    c = df["Close"].to_numpy()
    n = 0
    for i in range(len(c) - 1, 0, -1):
        if c[i] > c[i - 1]:
            n += 1
        else:
            break
    return n


def run_gain(df: pd.DataFrame, days: int) -> float | None:
    """Gain from the low `days` bars back to the most recent close."""
    if days <= 0 or len(df) < days + 1:
        return None
    window = df.tail(days + 1)
    base = float(window["Low"].min())
    return (float(df["Close"].iloc[-1]) / base - 1.0) if base > 0 else None


def dist_from_ma(df: pd.DataFrame, n: int) -> float | None:
    m = sma(df["Close"], n)
    if m.isna().all():
        return None
    mv = float(m.iloc[-1])
    if not np.isfinite(mv) or mv <= 0:
        return None
    return float(df["Close"].iloc[-1]) / mv - 1.0


def ma_stack_rising(df: pd.DataFrame, periods=(10, 20, 50), slope_lookback: int = 3) -> bool:
    """True when all the given MAs exist, are ordered fast>slow, and are rising."""
    vals = []
    for p in periods:
        m = sma(df["Close"], p)
        if len(m.dropna()) < slope_lookback + 1:
            return False
        vals.append(m)
    for m in vals:
        if not float(m.iloc[-1]) > float(m.iloc[-1 - slope_lookback]):
            return False
    lasts = [float(m.iloc[-1]) for m in vals]
    return all(a > b for a, b in zip(lasts, lasts[1:]))


def swing_lows(df: pd.DataFrame, left: int = 1, right: int = 1) -> list[tuple[int, float]]:
    """Local minima of Low with `left`/`right` bars of confirmation.

    1-bar confirmation is the standard pivot-low definition and is what "higher lows"
    means visually on a consolidation. Wider confirmation windows silently miss tight
    2-bar oscillations, which are common inside exactly the bases §2.1 wants.
    """
    lows = df["Low"].to_numpy()
    out: list[tuple[int, float]] = []
    for i in range(left, len(lows) - right):
        w = lows[i - left : i + right + 1]
        if lows[i] == w.min() and (w.min() < w.max()):
            out.append((i, float(lows[i])))
    return out


def ascending_lows_count(df: pd.DataFrame) -> int:
    """Length of the trailing run of ascending swing lows — §2.1 'higher lows'."""
    sl = [v for _, v in swing_lows(df)]
    if len(sl) < 2:
        return len(sl)
    n = 1
    for a, b in zip(sl[::-1][1:], sl[::-1][:-1]):
        if b > a:
            n += 1
        else:
            break
    return n


def find_consolidation(
    df: pd.DataFrame,
    min_days: int,
    max_days: int,
    max_range_pct: float | None = None,
) -> dict[str, float | int] | None:
    """Identify the trailing consolidation window.

    Returns the LONGEST window whose high-low span stays within `max_range_pct`, not the
    tightest one. Searching for the tightest is degenerate: a shorter window mechanically
    has a smaller range, so it always returns `min_days` and a 5-bar pause gets reported
    as a base. §2.1 wants 1-3 weeks of sideways action, so length is the thing to maximise
    once tightness is satisfied.

    Falls back to the tightest window when nothing meets the bound, so the caller can see
    the actual range and reject it on a real number.
    """
    if len(df) < min_days + 5:
        return None

    hi_lim = min(max_days, len(df) - 1)

    def window(n: int) -> dict | None:
        w = df.tail(n)
        hi, lo = float(w["High"].max()), float(w["Low"].min())
        if lo <= 0:
            return None
        return {"days": n, "base_high": hi, "base_low": lo, "range_pct": hi / lo - 1.0}

    base = window(min_days)
    if base is None:
        return None

    # Extend one bar at a time and stop at the STRUCTURAL EDGE of the base: either the
    # range breaches the bound, or a single added bar expands it sharply. The expansion
    # test is what stops the window swallowing bars of the preceding impulse — without it
    # `base_high` drifts up to the impulse high and the reported breakout level is wrong.
    best = base
    for n in range(min_days + 1, hi_lim + 1):
        cand = window(n)
        if cand is None:
            continue
        if max_range_pct is not None and cand["range_pct"] > max_range_pct:
            break
        if best["range_pct"] > 0 and cand["range_pct"] / best["range_pct"] > _EXPANSION:
            break
        best = cand

    if max_range_pct is not None and best["range_pct"] > max_range_pct:
        # Nothing qualifies. Return the tightest available so the caller can reject it on
        # a real number rather than on None.
        cands = [w for w in (window(n) for n in range(min_days, hi_lim + 1)) if w]
        return min(cands, key=lambda w: w["range_pct"]) if cands else None

    return best


def atr_contraction(df: pd.DataFrame, fast: int = 5, slow: int = 20) -> float | None:
    """ATR(fast)/ATR(slow). Below 1 means the range is tightening — §2.1."""
    if len(df) < slow + 1:
        return None
    a_f, a_s = atr(df, fast), atr(df, slow)
    f, s = float(a_f.iloc[-1]), float(a_s.iloc[-1])
    if not np.isfinite(f) or not np.isfinite(s) or s <= 0:
        return None
    return f / s


def volume_contraction(df: pd.DataFrame, cons_days: int, impulse_days: int = 20) -> float | None:
    """Mean volume in the consolidation vs the impulse that preceded it — §2.1."""
    if len(df) < cons_days + impulse_days:
        return None
    cons = float(df["Volume"].tail(cons_days).mean())
    imp = float(df["Volume"].iloc[-(cons_days + impulse_days) : -cons_days].mean())
    if imp <= 0:
        return None
    return cons / imp


def impulse_gain(df: pd.DataFrame, exclude_last: int, lookback: int) -> float | None:
    """Largest low->high advance in the window preceding the consolidation — §2.1 step 1."""
    if len(df) < exclude_last + 5:
        return None
    seg = df.iloc[-(exclude_last + lookback) : -exclude_last] if exclude_last else df.tail(lookback)
    if len(seg) < 5:
        return None
    lo = float(seg["Low"].min())
    hi_after = float(seg.loc[seg["Low"].idxmin() :, "High"].max())
    return (hi_after / lo - 1.0) if lo > 0 else None


def drop_from_peak(df: pd.DataFrame, lookback: int) -> tuple[float, int] | None:
    """Fractional decline from the highest high in `lookback` bars, and bars since it.

    Used by the §4.5 parabolic-long snapback screen. `tail` handles frames shorter than
    `lookback` gracefully, so only two bars are genuinely required.
    """
    if len(df) < 2:
        return None
    w = df.tail(lookback)
    peak = float(w["High"].max())
    if peak <= 0:
        return None
    pos = w["High"].to_numpy().argmax()
    bars_since = len(w) - 1 - int(pos)
    return (float(df["Close"].iloc[-1]) / peak - 1.0, bars_since)


def shakeout_pct(open_: float, low: float) -> float | None:
    """(open - low)/open for a single bar — the §3.4 opening-shakeout measure."""
    if not open_ or open_ <= 0:
        return None
    return (open_ - low) / open_
