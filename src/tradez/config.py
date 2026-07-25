"""Config loading. Thresholds live in config/screener.yml, never in code."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


@lru_cache(maxsize=8)
def load_config(path: str | Path | None = None) -> dict[str, Any]:
    p = Path(path) if path else repo_root() / "config" / "screener.yml"
    with open(p) as fh:
        return yaml.safe_load(fh)


def one_r_usd(cfg: dict[str, Any]) -> float:
    """1R in dollars — the unit every risk figure is denominated in (R primer)."""
    return cfg["account"]["size_usd"] * cfg["account"]["risk_pct"]
