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

A cached frame's own index cannot distinguish *"no bars exist for that day"* (a holiday)
from *"that day was never fetched"*. Both look like a missing row. So coverage is tracked
as the range actually **requested**, not the range present (`cache.py:82-88`).

Without it, a replay run with a later `--asof` silently receives an earlier, narrower
frame — bars missing from the end, which is exactly where every screen looks. That
corrupts a backtest while looking like it worked.

Two consequences to preserve:

- **Writes merge, never overwrite** (`cache.py:47-64`). Coverage is a union, so a narrower
  refetch that overwrote the file would leave the meta claiming the wider range.
- **Disjoint ranges are not unioned** (`cache.py:94-100`). Unioning them would claim
  coverage of the gap between, and a screen would then read a frame with a hole while the
  cache reported a hit.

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
