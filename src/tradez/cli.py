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
from .regime import GATED_SETUPS
from .screens import breakout, ep, parabolic
from .universe import apply_liquidity_filters, base_universe

ET = ZoneInfo("America/New_York")
_OVERRIDE_LOG = " — RESEARCH ONLY, §1 gate overridden"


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

    # Cheap filters first, so the expensive cap lookup only touches survivors.
    bars, rejected, _ = apply_liquidity_filters(bars, cfg)
    caps = _market_caps(provider, asof, list(bars))
    bars, rejected2, cap_unknown = apply_liquidity_filters(bars, cfg, caps)
    rejected |= {k: v for k, v in rejected2.items() if v}
    _log(f"after filters: {len(bars)} (rejected {rejected})")
    if cap_unknown:
        _log(f"  cap unknown for {len(cap_unknown)} names — kept and flagged, not rejected")

    groups: dict[str, list] = {}
    override = _regime_override(args, r)
    run_longs = r.longs_allowed or override

    if run_longs:
        groups["breakout"] = breakout.run(bars, cfg, asof.isoformat())
        _log(f"breakouts: {len(groups['breakout'])}{_OVERRIDE_LOG if override else ''}")
    else:
        _log("breakouts SUPPRESSED — regime not GREEN (§1)")

    shorts, longs = parabolic.run(bars, caps, cfg, asof.isoformat())
    groups["parabolic_short"], groups["parabolic_long"] = shorts, longs
    _log(f"parabolic: {len(shorts)} short / {len(longs)} long")

    # EP for after-close reporters — known tonight, researched tonight (§3.3).
    if run_longs:
        groups["ep"] = _run_ep(provider, bars, cfg, asof, window="amc", now_et=None)
        _log(f"EP (after-close reporters): {len(groups['ep'])}{_OVERRIDE_LOG if override else ''}")

    _mark_regime_override(groups, r, override)
    stats = {
        "universe": len(tickers),
        "screened": len(bars),
        "cap_floor_usd": cfg["universe"].get("min_market_cap"),
        "provider": "yfinance",
    }
    if override:
        stats["regime_override"] = f"ON — long setups are research output, regime was {r.state}"
    flat = [c for v in groups.values() for c in v]
    _annotate_caps(flat, caps, cap_unknown, cfg)
    run, label = _run_names(override, "eod", "EOD batch")
    jpath = cand_mod.save(asof, run, r.as_dict(), flat, cfg, stats)
    text = report_mod.render(asof.isoformat(), label, r, groups, cfg, stats,
                             regime_override=override)
    rpath = _write_report(text, asof, run)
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
    override = _regime_override(args, r)
    if not r.longs_allowed and not override:
        _log("regime not GREEN — EP candidates suppressed (§1)")

    groups: dict[str, list] = {}
    if r.longs_allowed or override:
        bars_hint = {}
        groups["ep"] = _run_ep(provider, bars_hint, cfg, asof, window="bmo", now_et=now_et)
        _log(f"EP (before-open reporters): {len(groups['ep'])}{_OVERRIDE_LOG if override else ''}")

    _mark_regime_override(groups, r, override)
    stats = {
        "run_time_et": now_et.strftime("%H:%M"),
        "note": "volume thresholds time-scaled; pre-market volume still building",
    }
    if override:
        stats["regime_override"] = f"ON — long setups are research output, regime was {r.state}"
    flat = [c for v in groups.values() for c in v]
    run, label = _run_names(override, "premarket", "pre-market")
    jpath = cand_mod.save(asof, run, r.as_dict(), flat, cfg, stats)
    text = report_mod.render(asof.isoformat(), label, r, groups, cfg, stats,
                             regime_override=override)
    rpath = _write_report(text, asof, run)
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

    from .data.base import Fundamentals

    slow = cache.read_slow(asof)
    # A slow-cache entry may be PARTIAL — `_market_caps` writes {"market_cap": ...} for the
    # whole universe. Mere presence is therefore not enough: without the `_full` marker an
    # EP name would be treated as cached and its float, short interest and institutional
    # ownership would all silently go unscored.
    missing = [t for t in tickers if not (slow.get(t) or {}).get("_full")]
    funds: dict[str, Fundamentals] = {}
    if missing:
        _log(f"  fetching slow fields for {len(missing)} names (cache miss)")
        funds = provider.fundamentals(missing)
        payload = {**slow}
        for t, f in funds.items():
            payload[t] = {**(payload.get(t) or {}), **vars(f), "_full": True}
        cache.write_slow(asof, payload)

    for t in tickers:
        if t in funds:
            continue
        raw = slow.get(t)
        if raw:
            fields = {
                k: v for k, v in raw.items()
                if k in Fundamentals.__annotations__ and k != "ticker"
            }
            funds[t] = Fundamentals(ticker=t, **fields)

    histories = {t: provider.earnings_history(t, limit=6) for t in tickers if t in bars}
    ev_map = {e.ticker: e for e in events}
    sub = {t: bars[t] for t in tickers if t in bars}
    return ep.run(sub, funds, ev_map, histories, cfg, asof.isoformat(), now_et=now_et)


def _run_names(override: bool, run: str, label: str) -> tuple[str, str]:
    """Route an override run to its own files.

    Both writers key off `run`, so a research run would otherwise overwrite the day's real
    `<date>-eod.json` — the canonical artifact that `/screen` reads and that design rule 4
    calls the research asset. Replacing a full-universe gated run with an ungated one, or
    with a `--limit` test, corrupts the base rate silently and there is no second copy.
    Flagging the candidates is not enough; the file has to be a different file.
    """
    return (f"{run}-research", f"{label} — RESEARCH") if override else (run, label)


def _regime_override(args, r) -> bool:
    """True when --ignore-regime is actually doing something.

    False when the regime is GREEN — there is nothing to override, and a run that would
    have produced identical output must not be labelled as if it took a risk.
    """
    return bool(getattr(args, "ignore_regime", False)) and not r.longs_allowed


def _mark_regime_override(groups: dict[str, list], r, override: bool) -> None:
    """Mark long candidates that only exist because the gate was overridden.

    Two distinct jobs. The flag warns whoever reads the report. The metric marks the JSON,
    so a later factor study (§8.3) can exclude these from a measured win rate — candidates
    the gate would have hidden are not candidates this system put forward, and letting them
    into the base rate would quietly corrupt the one number the log exists to produce.

    Only §1-gated setups are touched. Parabolics run in every regime, so marking them would
    be a lie about why they are on the page.
    """
    if not override:
        return
    for setup in GATED_SETUPS:
        for c in groups.get(setup) or []:
            c.metrics["regime_override"] = True
            c.metrics["regime_state_at_screen"] = r.state
            c.flags.append(
                f"⚠ RESEARCH ONLY — surfaced with --ignore-regime while the regime was "
                f"{r.state}. §1 says do not initiate longs here. Trading these anyway is the "
                "exact behaviour that cost Kullamagi ~$60M over nine months (§5.4)."
            )


def _annotate_caps(candidates, caps, cap_unknown, cfg) -> None:
    """Record the cap on every candidate, and flag the ones the floor could not be applied to."""
    floor = cfg["universe"].get("min_market_cap")
    for c in candidates:
        mc = caps.get(c.ticker)
        c.metrics.setdefault("market_cap", mc)
        if mc is not None:
            c.key_levels["market_cap_usd"] = round(mc)
        elif c.ticker in cap_unknown and floor:
            c.unscored.append("market_cap (unavailable — the cap floor could not be applied)")
            c.flags.append(
                f"⚠ Market cap unknown, so the ${floor / 1e6:.0f}M floor was NOT applied to "
                "this name. Verify size before trading — sub-$100M names carry dilution, "
                "borrow and halt hazards (§4.7, §8.4)"
            )


def _market_caps(provider, asof: date, tickers: list[str]) -> dict[str, float | None]:
    """Market caps, cached in the slow tier.

    Caps barely move day to day, so only genuinely new names cost a request. The first run
    on a full universe takes several minutes; later runs are effectively free. This is the
    same slow/fast split that makes the 7:30am EP pass viable.
    """
    slow = cache.read_slow(asof)
    caps = {t: (slow.get(t) or {}).get("market_cap") for t in tickers}
    missing = [t for t, v in caps.items() if v is None]
    if not missing:
        return caps

    _log(f"fetching market cap for {len(missing)} names (cache miss) — this is the slow step")
    fetched = provider.market_caps(missing)
    payload = {**slow}
    for t, mc in fetched.items():
        payload[t] = {**(payload.get(t) or {}), "market_cap": mc}
        caps[t] = mc
    cache.write_slow(asof, payload)
    return caps


def cmd_heat(args) -> int:
    from .heat import report as heat_report

    cfg = load_config(args.config)
    print(heat_report(cfg))
    return 0


def _add_common(parser, *, suppress: bool = False, screening: bool = False) -> None:
    """Shared flags.

    Subparsers use `default=SUPPRESS` so that an absent flag does not overwrite a value
    already parsed at the top level. Without it, `tradez --asof 2024-03-01 regime` silently
    DROPS the date and reports today — a quietly ignored --asof is exactly how a replay run
    produces wrong numbers while looking fine.

    `screening` adds the flags that only mean something to a command that runs screens.
    """
    d = argparse.SUPPRESS if suppress else None
    parser.add_argument("--config", default=d, help="path to screener.yml")
    parser.add_argument("--asof", type=lambda s: date.fromisoformat(s), default=d,
                        help="run as of this date (YYYY-MM-DD); makes runs replayable")
    parser.add_argument("--limit", type=int, default=d,
                        help="cap universe size — use for quick tests")
    parser.add_argument("--quiet", action="store_true", default=d,
                        help="write files without printing the report")
    if screening:
        parser.add_argument(
            "--ignore-regime", action="store_true", default=d,
            help="RESEARCH ONLY: run breakouts and EPs even when the §1 gate says no new "
                 "longs. Output is flagged and marked regime_override in the JSON so it "
                 "can be excluded from win-rate measurement. Not a trading mode.",
        )


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="tradez",
        description="Daily candidate screener for breakouts, episodic pivots and parabolics.",
    )
    # Shared flags are declared on BOTH the top-level parser and every subparser, so
    # `tradez eod --asof X` and `tradez --asof X eod` both work. The second form alone is
    # not what anyone types.
    _add_common(p, screening=True)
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
        _add_common(sp, suppress=True, screening=name in ("eod", "premarket"))
        sp.set_defaults(func=fn)

    args = p.parse_args(argv)
    for k, v in (("config", None), ("asof", None), ("limit", None), ("quiet", False),
                 ("ignore_regime", False)):
        if not hasattr(args, k):
            setattr(args, k, v)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
