"""CLI entrypoint.

  tradez eod                 the 5:30pm ET batch (cron, unattended)
  tradez premarket           the 7:30am ET pass
  tradez regime              just the master switch
  tradez heat                portfolio heat (§8.1)

`--asof` makes every command a pure function of (universe, date), which is what keeps the
replay harness a thin wrapper rather than a refactor.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from . import candidates as cand_mod
from . import regime as regime_mod
from . import report as report_mod
from .config import load_config, repo_root
from .data import cache
from .data.yfinance_provider import YFinanceProvider
from .screens import breakout, ep, parabolic
from .universe import apply_liquidity_filters, base_universe

ET = ZoneInfo("America/New_York")


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _load_bars(provider, tickers, asof: date, lookback_days: int = 400):
    return provider.daily_bars(tickers, asof - timedelta(days=lookback_days), asof)


def _write_report(text: str, asof: date, run: str) -> "object":
    d = repo_root() / "data" / "reports"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{asof.isoformat()}-{run}.md"
    p.write_text(text)
    return p


def cmd_regime(args) -> int:
    cfg = load_config(args.config)
    asof = args.asof or date.today()
    r = regime_mod.fetch_and_assess(YFinanceProvider(), cfg, asof)
    print(r.banner())
    return 0


def cmd_eod(args) -> int:
    """EOD batch. Script only — no LLM. Runs unattended at ~04:30 local."""
    cfg = load_config(args.config)
    asof = args.asof or date.today()
    provider = YFinanceProvider()

    r = regime_mod.fetch_and_assess(provider, cfg, asof)
    _log(r.banner())

    tickers = base_universe()
    if args.limit:
        tickers = tickers[: args.limit]
    _log(f"universe: {len(tickers)} symbols")

    bars = _load_bars(provider, tickers, asof)
    _log(f"bars fetched: {len(bars)}")
    bars, rejected = apply_liquidity_filters(bars, cfg)
    _log(f"after liquidity filters: {len(bars)} (rejected {rejected})")

    groups: dict[str, list] = {}

    if r.longs_allowed:
        groups["breakout"] = breakout.run(bars, cfg, asof.isoformat())
        _log(f"breakouts: {len(groups['breakout'])}")
    else:
        _log("breakouts SUPPRESSED — regime not GREEN (§1)")

    caps = _cap_map(asof, bars)
    shorts, longs = parabolic.run(bars, caps, cfg, asof.isoformat())
    groups["parabolic_short"], groups["parabolic_long"] = shorts, longs
    _log(f"parabolic: {len(shorts)} short / {len(longs)} long")

    # EP for after-close reporters — known tonight, researched tonight (§3.3).
    if r.longs_allowed:
        groups["ep"] = _run_ep(provider, bars, cfg, asof, window="amc", now_et=None)
        _log(f"EP (after-close reporters): {len(groups['ep'])}")

    stats = {"universe": len(tickers), "screened": len(bars), "provider": "yfinance"}
    flat = [c for v in groups.values() for c in v]
    jpath = cand_mod.save(asof, "eod", r.as_dict(), flat, cfg, stats)
    text = report_mod.render(asof.isoformat(), "EOD batch", r, groups, cfg, stats)
    rpath = _write_report(text, asof, "eod")
    _log(f"wrote {jpath}  and  {rpath}")
    if not args.quiet:
        print(text)
    return 0


def cmd_premarket(args) -> int:
    """The 7:30am ET pass. Adds before-open reporters, refreshes gaps."""
    cfg = load_config(args.config)
    asof = args.asof or date.today()
    now_et = datetime.now(ET).replace(tzinfo=None)
    provider = YFinanceProvider()

    r = regime_mod.fetch_and_assess(provider, cfg, asof)
    _log(r.banner())
    if not r.longs_allowed:
        _log("regime not GREEN — EP candidates suppressed (§1)")

    groups: dict[str, list] = {}
    if r.longs_allowed:
        bars_hint = {}
        groups["ep"] = _run_ep(provider, bars_hint, cfg, asof, window="bmo", now_et=now_et)
        _log(f"EP (before-open reporters): {len(groups['ep'])}")

    stats = {
        "run_time_et": now_et.strftime("%H:%M"),
        "note": "volume thresholds time-scaled; pre-market volume still building",
    }
    flat = [c for v in groups.values() for c in v]
    jpath = cand_mod.save(asof, "premarket", r.as_dict(), flat, cfg, stats)
    text = report_mod.render(asof.isoformat(), "pre-market", r, groups, cfg, stats)
    rpath = _write_report(text, asof, "premarket")
    _log(f"wrote {jpath}  and  {rpath}")
    if not args.quiet:
        print(text)
    return 0


def _run_ep(provider, bars, cfg, asof: date, window: str, now_et):
    """Shared EP path.

    Slow fields come from the overnight cache where possible — that split is what makes
    the morning run take seconds instead of fighting rate limits for 15 minutes.
    """
    lo = asof - timedelta(days=1)
    events = provider.earnings_calendar(lo, asof + timedelta(days=1))
    events = ep.earnings_universe(events, asof, window=window)
    if not events:
        return []

    tickers = [e.ticker for e in events][: cfg["ep"].get("max_candidates", 120)]
    _log(f"  earnings calendar ({window}): {len(tickers)} names")

    need_bars = [t for t in tickers if t not in bars]
    if need_bars:
        bars = {**bars, **_load_bars(provider, need_bars, asof)}

    slow = cache.read_slow(asof)
    missing = [t for t in tickers if t not in slow]
    funds = {}
    if missing:
        _log(f"  fetching slow fields for {len(missing)} names (cache miss)")
        funds = provider.fundamentals(missing)
        payload = {**slow}
        for t, f in funds.items():
            payload[t] = {k: v for k, v in vars(f).items()}
        cache.write_slow(asof, payload)

    from .data.base import Fundamentals

    for t in tickers:
        if t in funds:
            continue
        raw = slow.get(t)
        if raw:
            funds[t] = Fundamentals(**{k: v for k, v in raw.items() if k in Fundamentals.__annotations__})

    histories = {t: provider.earnings_history(t, limit=6) for t in tickers if t in bars}
    ev_map = {e.ticker: e for e in events}
    sub = {t: bars[t] for t in tickers if t in bars}
    return ep.run(sub, funds, ev_map, histories, cfg, asof.isoformat(), now_et=now_et)


def _cap_map(asof: date, bars) -> dict[str, float | None]:
    slow = cache.read_slow(asof)
    return {t: (slow.get(t) or {}).get("market_cap") for t in bars}


def cmd_heat(args) -> int:
    from .heat import report as heat_report

    cfg = load_config(args.config)
    print(heat_report(cfg))
    return 0


def _add_common(parser, *, suppress: bool = False) -> None:
    """Shared flags.

    Subparsers use `default=SUPPRESS` so that an absent flag does not overwrite a value
    already parsed at the top level. Without it, `tradez --asof 2024-03-01 regime` silently
    DROPS the date and reports today — a quietly ignored --asof is exactly how a replay run
    produces wrong numbers while looking fine.
    """
    d = argparse.SUPPRESS if suppress else None
    parser.add_argument("--config", default=d, help="path to screener.yml")
    parser.add_argument("--asof", type=lambda s: date.fromisoformat(s), default=d,
                        help="run as of this date (YYYY-MM-DD); makes runs replayable")
    parser.add_argument("--limit", type=int, default=d,
                        help="cap universe size — use for quick tests")
    parser.add_argument("--quiet", action="store_true", default=d,
                        help="write files without printing the report")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="tradez",
        description="Daily candidate screener for breakouts, episodic pivots and parabolics.",
    )
    # Shared flags are declared on BOTH the top-level parser and every subparser, so
    # `tradez eod --asof X` and `tradez --asof X eod` both work. The second form alone is
    # not what anyone types.
    _add_common(p)
    sub = p.add_subparsers(dest="cmd", required=True)
    helps = {
        "eod": "5:30pm ET batch — breakouts, parabolics, after-close EPs (script only)",
        "premarket": "7:30am ET pass — adds before-open earnings reporters",
        "regime": "print the market regime gate (§1) and exit",
        "heat": "portfolio heat from config/positions.yml (§8.1)",
    }
    for name, fn in (("eod", cmd_eod), ("premarket", cmd_premarket),
                     ("regime", cmd_regime), ("heat", cmd_heat)):
        sp = sub.add_parser(name, help=helps[name], description=helps[name])
        _add_common(sp, suppress=True)
        sp.set_defaults(func=fn)

    args = p.parse_args(argv)
    for k, v in (("config", None), ("asof", None), ("limit", None), ("quiet", False)):
        if not hasattr(args, k):
            setattr(args, k, v)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
