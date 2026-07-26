"""Tradeable universe from the NASDAQ Trader symbol directory.

Free, public, no auth. Note the survivorship caveat: this is the CURRENTLY listed
universe. Replaying screens over history against it deletes every delisted name —
exactly the pumps and failures the parabolic short feeds on — and inflates results
(LEARNINGS.md §8.5). The replay harness must print that caveat.
"""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import requests

from .data import cache

_URLS = {
    "nasdaq": "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt",
    "other": "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt",
}


def _cache_file() -> Path:
    return cache.cache_dir() / "universe.csv"


def fetch_symbol_directory(force: bool = False) -> pd.DataFrame:
    p = _cache_file()
    if p.exists() and not force:
        return pd.read_csv(p)

    frames = []
    for kind, url in _URLS.items():
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
        except Exception:
            continue
        df = pd.read_csv(io.StringIO(r.text), sep="|")
        df = df[~df.iloc[:, 0].astype(str).str.startswith("File Creation Time")]
        sym = "Symbol" if "Symbol" in df.columns else "ACT Symbol"
        keep = pd.DataFrame({
            "symbol": df[sym].astype(str).str.strip(),
            "name": df.get("Security Name", pd.Series(dtype=str)),
            "etf": df.get("ETF", pd.Series(["N"] * len(df))),
            "test": df.get("Test Issue", pd.Series(["N"] * len(df))),
            "source": kind,
        })
        frames.append(keep)

    if not frames:
        return pd.DataFrame(columns=["symbol", "name", "etf", "test", "source"])

    out = pd.concat(frames, ignore_index=True)
    out.to_csv(p, index=False)
    return out


def base_universe(force: bool = False, include_etf: bool = False) -> list[str]:
    """Common-stock symbols, cleaned of test issues and non-tradeable share classes."""
    df = fetch_symbol_directory(force=force)
    if df.empty:
        return []

    df = df[df["test"].astype(str).str.upper() != "Y"]
    if not include_etf:
        df = df[df["etf"].astype(str).str.upper() != "Y"]

    # Warrants, units, rights and preferreds carry $ or . suffixes on the NASDAQ files.
    # Each mask is recomputed from the CURRENT frame — reusing a mask built before an
    # earlier filter silently reindexes and drops the wrong rows.
    df = df[~df["symbol"].astype(str).str.contains(r"[\$\.]", regex=True, na=False)]
    df = df[df["symbol"].astype(str).str.fullmatch(r"[A-Z]{1,5}", na=False)]
    df = df[
        ~df["name"]
        .astype(str)
        .str.lower()
        .str.contains("warrant|unit|right|preferred|depositary|when issued", na=False)
    ]

    return sorted(df["symbol"].astype(str).unique().tolist())


def apply_liquidity_filters(
    bars: dict[str, pd.DataFrame],
    cfg: dict,
    caps: dict[str, float | None] | None = None,
) -> tuple[dict[str, pd.DataFrame], dict[str, int], set[str]]:
    """Drop names that are too illiquid, too cheap, too short on history, or too small.

    Deliberately loose (§ recall-favouring design rule) — this is about excluding names
    where your own order would move the tape, not about picking winners.

    Note on ordering: dollar volume is the filter that does the real work, because it is
    DYNAMIC. A $50M company trading $200M/day is perfectly tradeable; a $500M company
    trading $2M/day is not. Market cap is a static proxy for tradeability, so it is applied
    last and only as a hazard filter (dilution shelves, borrow, halts).

    Returns (kept, rejection counts, tickers whose cap was unknown). Unknown caps are
    KEPT and reported — rejecting on missing data is how a screen silently empties itself.
    """
    from .indicators import dollar_volume

    u = cfg["universe"]
    floor = u.get("min_market_cap")
    caps = caps or {}

    kept: dict[str, pd.DataFrame] = {}
    rejected = {"short_history": 0, "low_price": 0, "low_adv": 0, "below_cap_floor": 0}
    cap_unknown: set[str] = set()

    for t, df in bars.items():
        if df is None or len(df) < u["min_history_days"]:
            rejected["short_history"] += 1
            continue
        if float(df["Close"].iloc[-1]) < u["min_price"]:
            rejected["low_price"] += 1
            continue
        dv = dollar_volume(df)
        if dv is None or dv < u["min_adv_usd"]:
            rejected["low_adv"] += 1
            continue

        if floor:
            mc = caps.get(t)
            if mc is None:
                cap_unknown.add(t)
            elif mc < floor:
                rejected["below_cap_floor"] += 1
                continue

        kept[t] = df
    return kept, rejected, cap_unknown
