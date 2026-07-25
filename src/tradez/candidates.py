"""The candidate record — the research asset.

This schema matters more than any individual screen. Two things depend on it:

  * Factor lift (§8.3). Because `metrics` is retained for EVERY candidate including low
    scorers and names you never trade, you can later compute win rate and average R
    *conditional on each factor* — which is what turns "25-30% win rate is enough" from
    someone else's folklore into your own measured number.
  * Fixing the survivorship problem in your own review habit (§8.3). Kullamagi archives
    only winners, which builds recognition but gives no base rate. This log captures the
    rejects too.

Design rule: descriptive, not prescriptive. `key_levels` holds the structural levels
that DEFINE the setup (a breakout means nothing without knowing what level it breaks),
but no stop price and no target — those are intraday decisions, and emitting a guessed
stop would be a guess wearing the costume of a plan.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

from .config import repo_root


@dataclass
class Candidate:
    ticker: str
    setup: str  # "breakout" | "ep" | "parabolic_short" | "parabolic_long"
    asof: str
    score: float
    why: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)
    key_levels: dict[str, Any] = field(default_factory=dict)
    unscored: list[str] = field(default_factory=list)
    agent: dict[str, Any] | None = None  # filled by /ep-dossier, kept separate

    def as_dict(self) -> dict:
        return asdict(self)


def _clean(o):
    """JSON-safe: numpy scalars, NaN, Timestamps."""
    import math

    import numpy as np
    import pandas as pd

    if isinstance(o, dict):
        return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        f = float(o)
        return None if math.isnan(f) else f
    if isinstance(o, float):
        return None if math.isnan(o) else o
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, pd.Timestamp):
        return o.isoformat()
    return o


def candidates_dir(cfg: dict) -> Path:
    d = repo_root() / cfg["report"]["candidates_dir"]
    d.mkdir(parents=True, exist_ok=True)
    return d


def save(
    asof: date, run: str, regime: dict, candidates: list[Candidate], cfg: dict,
    stats: dict | None = None,
) -> Path:
    """Persist one run. `run` is "eod" or "premarket" so both are kept for the same date."""
    p = candidates_dir(cfg) / f"{asof.isoformat()}-{run}.json"
    payload = {
        "asof": asof.isoformat(),
        "run": run,
        "provider": "yfinance",
        "regime": regime,
        "stats": stats or {},
        "config_snapshot": {
            "risk_pct": cfg["account"]["risk_pct"],
            "breakout_top_pct": cfg["breakout"]["leadership"]["top_pct"],
            "ep_min_gap_pct": cfg["ep"]["min_gap_pct"],
            "parabolic_min_days": cfg["parabolic"]["short"]["min_consecutive_up_days"],
        },
        "candidates": [_clean(c.as_dict()) for c in candidates],
    }
    p.write_text(json.dumps(payload, indent=1, default=str))
    return p


def load(asof: date, run: str, cfg: dict) -> dict | None:
    p = candidates_dir(cfg) / f"{asof.isoformat()}-{run}.json"
    return json.loads(p.read_text()) if p.exists() else None
