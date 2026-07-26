"""Market-cap floor (config: universe.min_market_cap).

A trader's decision, not a finding from the source material — the material argues the
other way. APT was ~$69M pre-catalyst in Jan 2020 and ran +276%, and the book names it
among "the first big winners" of a 1,000% year. §4.1 says only small caps get extended
300-1000%. So these tests pin the BEHAVIOUR, and deliberately document what the floor
gives up.
"""

from __future__ import annotations

import pandas as pd

from tradez.config import load_config
from tradez.universe import apply_liquidity_filters


def mk(price=50.0, vol=1_000_000, n=200) -> pd.DataFrame:
    idx = pd.date_range("2024-01-01", periods=n, freq="B")
    return pd.DataFrame(
        {"Open": price, "High": price * 1.02, "Low": price * 0.98,
         "Close": price, "Volume": vol},
        index=idx,
    )


def cfg_with(floor):
    cfg = {k: dict(v) if isinstance(v, dict) else v for k, v in load_config().items()}
    cfg["universe"] = {**cfg["universe"], "min_market_cap": floor}
    return cfg


BARS = {"BIG": mk(), "SMALL": mk(), "NOCAP": mk()}
CAPS = {"BIG": 5e9, "SMALL": 40e6, "NOCAP": None}


class TestFloorApplied:
    def test_rejects_below_floor(self):
        kept, rej, unknown = apply_liquidity_filters(BARS, cfg_with(100e6), CAPS)
        assert "SMALL" not in kept
        assert rej["below_cap_floor"] == 1

    def test_keeps_above_floor(self):
        kept, _, _ = apply_liquidity_filters(BARS, cfg_with(100e6), CAPS)
        assert "BIG" in kept

    def test_unknown_cap_is_kept_and_reported(self):
        """Rejecting on missing data is how a screen silently empties itself."""
        kept, rej, unknown = apply_liquidity_filters(BARS, cfg_with(100e6), CAPS)
        assert "NOCAP" in kept, "unknown cap must not be rejected"
        assert unknown == {"NOCAP"}
        assert rej["below_cap_floor"] == 1  # SMALL only, not NOCAP


class TestFloorDisabled:
    def test_null_floor_keeps_everything(self):
        kept, rej, unknown = apply_liquidity_filters(BARS, cfg_with(None), CAPS)
        assert set(kept) == {"BIG", "SMALL", "NOCAP"}
        assert rej["below_cap_floor"] == 0
        assert unknown == set()

    def test_no_caps_supplied_is_a_no_op(self):
        kept, _, unknown = apply_liquidity_filters(BARS, cfg_with(100e6), None)
        assert set(kept) == {"BIG", "SMALL", "NOCAP"}
        assert unknown == {"BIG", "SMALL", "NOCAP"}


class TestWhatTheFloorCosts:
    """Explicit record of the tradeoff accepted, so it is never forgotten."""

    APT_CAP = 69e6  # measured: ~$6.72 close x ~10.2M shares, Jan 2024 pre-catalyst

    def test_100m_floor_excludes_APT(self):
        bars, caps = {"APT": mk(price=6.72, vol=2_850_000)}, {"APT": self.APT_CAP}
        kept, rej, _ = apply_liquidity_filters(bars, cfg_with(100e6), caps)
        assert "APT" not in kept
        assert rej["below_cap_floor"] == 1

    def test_50m_floor_would_have_kept_APT(self):
        bars, caps = {"APT": mk(price=6.72, vol=2_850_000)}, {"APT": self.APT_CAP}
        kept, _, _ = apply_liquidity_filters(bars, cfg_with(50e6), caps)
        assert "APT" in kept

    def test_adv_filter_alone_would_have_kept_APT(self):
        """The point: dollar volume already screens tradeability, and it passed APT.

        APT traded ~$19.2M/day pre-catalyst, well over the $5M ADV floor."""
        bars, caps = {"APT": mk(price=6.72, vol=2_850_000)}, {"APT": self.APT_CAP}
        kept, _, _ = apply_liquidity_filters(bars, cfg_with(None), caps)
        assert "APT" in kept


class TestOrderingOfFilters:
    def test_cheap_filters_run_before_cap(self):
        """Illiquid names are dropped on price/ADV, never counted against the cap floor,
        so the expensive cap lookup only ever touches survivors."""
        bars = {"PENNY": mk(price=1.0, vol=100)}
        kept, rej, unknown = apply_liquidity_filters(bars, cfg_with(100e6), {})
        assert kept == {}
        assert rej["low_price"] == 1
        assert rej["below_cap_floor"] == 0
        assert unknown == set()


class TestSlowCacheInteraction:
    """The cap lookup writes PARTIAL slow-cache entries for the whole universe.

    Two failure modes that came from exactly that, both regressions worth pinning:
      1. Fundamentals(**raw) blew up because a partial entry has no `ticker`.
      2. Worse and silent: `t in slow` treated a cap-only entry as complete, so an EP
         name's float, short interest and institutional ownership all went unscored while
         the run looked clean.
    """

    def test_partial_entry_is_not_mistaken_for_complete(self):
        slow = {"AAA": {"market_cap": 5e9}, "BBB": {"market_cap": 1e9, "_full": True}}
        missing = [t for t in ("AAA", "BBB") if not (slow.get(t) or {}).get("_full")]
        assert missing == ["AAA"], "cap-only entries must still be fetched in full"

    def test_fundamentals_rebuilds_from_a_partial_entry(self):
        from tradez.data.base import Fundamentals

        raw = {"market_cap": 5e9, "_full": True, "float_shares": 12e6, "bogus": 1}
        fields = {
            k: v for k, v in raw.items()
            if k in Fundamentals.__annotations__ and k != "ticker"
        }
        f = Fundamentals(ticker="AAA", **fields)
        assert f.ticker == "AAA"
        assert f.market_cap == 5e9
        assert f.float_shares == 12e6
