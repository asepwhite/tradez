# The cache (`data/cache/`)

Everything the screener fetches from the network lands here. Nothing in it is precious —
it can be deleted in full and the next run rebuilds it — but *when* each tier goes stale
differs, and only one of the four expires on its own. That asymmetry is the thing worth
knowing.

Implementation: `src/tradez/data/cache.py`. Read/write call sites are in
`src/tradez/data/yfinance_provider.py:47-80` (bars) and `src/tradez/cli.py:183-196,284-296`
(slow).

---

## What is in it

| Path | Contents | Written by | Typical size |
|---|---|---|---|
| `bars/<TICKER>.parquet` | Daily OHLCV, split/dividend adjusted | every `eod` run | ~90 MB over ~5,650 files |
| `bars_meta.json` | Per-ticker record of the date range **requested** | every `eod` run | ~300 KB |
| `slow/<date>.json` | Market cap, float, short interest, institutional %, sector | `eod`, read by `premarket` | ~140 KB/day |
| `universe.csv` | NASDAQ + NYSE symbol directory | first run only | ~760 KB |

### Why two tiers and not one

The split is a hard requirement of the schedule, not an optimisation
(`cache.py:3-10`). Fundamentals do not change overnight. Pre-fetching them during the
unattended 5:30pm ET batch is what turns the attended 7:30am EP pass from ~15 minutes of
fighting yfinance rate limits into a single batched call. Collapse the tiers and the
pre-market run stops being viable.

### Why `bars_meta.json` exists separately from the bars

A cached frame's own index cannot distinguish *"no bars exist for that day"* (a holiday,
or an `end` that falls before today's close) from *"that day was never fetched"*. Both
look like a missing row. So coverage is tracked as a date range of its own rather than
inferred from the frame.

Without it, a replay run with a later `--asof` silently receives an earlier, narrower
frame — bars missing from the end, which is exactly where every screen looks. That
corrupts a backtest while looking like it worked.

**The range recorded is what the fetch DELIVERED, not simply what it asked for.** That
distinction is the whole of TRAD-1. Coverage used to store the request unconditionally, so
a throttled fetch that came back two sessions short was filed as full coverage through the
requested date. `bars_fresh` then returned a hit for twelve hours, and every screen scored
stale bars while the report header displayed today's date — 5,199 of 5,651 tickers, for
two days, with no symptom anywhere except `regime.asof` buried in the JSON.

`record_coverage` therefore takes both what arrived and what *should* have arrived:

```python
claim_end = end
if actual_end is not None and expected_end is not None and actual_end < expected_end:
    claim_end = min(end, actual_end)      # short fetch — claim only what came back
```

The request is still honoured in the normal case, and it has to be: asking for
`end=today` before the close legitimately returns yesterday's last bar, and recording only
the last bar there would refetch the entire universe on every run. `expected_end` — the
last real session, from `tradez.sessions` — is what separates the two.

Three consequences to preserve:

- **Writes merge, never overwrite** (`cache.py:47-64`). Coverage is a union, so a narrower
  refetch that overwrote the file would leave the meta claiming the wider range.
- **Disjoint ranges are not unioned.** Unioning them would claim coverage of the gap
  between, and a screen would then read a frame with a hole while the cache reported a hit.
- **A short fetch must not be laundered into a hit.** Above.

---

## When each tier goes stale

### `bars/` — automatic, 12 hours

The only tier that expires by itself. A hit requires **both** a recent mtime and recorded
coverage spanning the request (`cache.py:104-116`):

```python
if (time.time() - p.stat().st_mtime) >= max_age_hours * 3600:
    return False
cov = _read_meta().get(ticker)
return cov["start"] <= start.isoformat() and cov["end"] >= end.isoformat()
```

`max_age_hours` defaults to 12 and no caller overrides it, so consecutive same-day runs
reuse bars and the next day refetches. This is why the first `eod` of the day takes ~2
minutes and a re-run takes seconds.

**Twelve hours is long enough to matter.** A cache that goes stale at 07:38 is still being
served at 19:00, which is why TRAD-1 spanned two runs rather than one. Two guards now sit
on top of the age check: coverage records only what arrived (above), and every screening
run compares the *modal* last-bar date across the universe against the last real session,
forces one refetch of the names behind, and **exits non-zero rather than screening** if
they are still short. `--refresh-bars` bypasses the cache read entirely for the case where
it is already poisoned.

The mode is deliberate — not the max, not the min. Individual names are legitimately
short (halted, delisted, freshly listed) and a handful of those must not look like a stale
feed; equally, one current name must not vouch for a stale universe.

### `slow/` — never expires

`read_slow(asof)` falls back to the newest file **older** than `asof`, with no age bound
(`cache.py:125-140`). The intent is right — on a Monday morning the freshest slow cache is
Friday's, and float, short interest and sector are all still valid.

But nothing caps how far back it will reach. If the last `eod` ran three months ago, a
`premarket` run today will silently use three-month-old market caps. **This is the tier to
suspect when cap-dependent behaviour looks wrong**, because market cap feeds both the
`universe.min_market_cap` floor and the parabolic screen's small-cap/large-cap threshold
selection.

Entries can also be **partial**. `_market_caps` writes `{"market_cap": ...}` for the whole
surviving universe, while the EP path writes the full `Fundamentals` record. Presence of a
ticker is therefore not proof its float and short interest were ever fetched — the
`_full: true` marker is what distinguishes them (`cli.py:183-196`). Testing membership
instead of the marker was a real bug: EP names silently went unscored on three factors
while the run looked clean.

### `universe.csv` — never expires, and no flag refreshes it

`fetch_symbol_directory()` refetches only when `force=True` (`universe.py:29-32`), and
`cli.py` always calls `base_universe()` with no arguments. So this file is written once,
on the first run, and never again. New listings, delistings and ticker changes will not
appear until it is deleted by hand.

---

## Invalidating

```bash
# bars only — the usual "this run looks wrong" reset
rm -rf data/cache/bars data/cache/bars_meta.json

# fundamentals — stale market cap, float or short interest
rm -rf data/cache/slow

# symbol directory — pick up new listings
rm data/cache/universe.csv

# everything
rm -rf data/cache
```

**Always delete `bars/` and `bars_meta.json` together.** Removing the Parquet files while
keeping the meta leaves it asserting coverage of data that no longer exists; removing the
meta while keeping the bars merely forces a refetch, which is harmless.

Deleting `data/cache/` entirely is always safe. The next `eod` rebuilds it in ~2 minutes.
Nothing in `data/candidates/` or `data/reports/` depends on it — those are outputs.

---

## Traps

**Lookahead through the cache.** The bar cache merges fetches, so a frame cached up to
today extends past an earlier `--asof`. The provider clips every read and every write to
the requested window (`yfinance_provider.py:50,80`). **Do not remove `_clip`** — without it
a replay sees the future and every backtest number is fiction. A regression test covers it.

**A warm cache hides rate limiting.** yfinance throttles silently: a failed market-cap
lookup returns `None`, and `None` means *keep and flag*, never *reject*. So a throttled run
keeps names a clean run would have dropped, and the screened universe changes size between
runs of the same date. If two runs of the same `--asof` disagree, compare the `screened`
count in `stats` before suspecting a screen.

**`auto_adjust=True` is not optional** (`yfinance_provider.py:62`). Unadjusted bars
manufacture phantom gaps at every split and would fire both the EP and parabolic screens on
them (§8.5). Anything cached before that flag was set is poisoned and must be deleted, not
merged into.
