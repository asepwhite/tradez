# Ranking and scoring

Every screen emits features and a score, never a verdict. The score exists to **order a
reading queue**, not to accept or reject — that is the recall-favouring design rule: a
false positive costs ninety seconds of reading, a false negative costs the tail that pays
for everything.

Implementation: `src/tradez/criteria.py`. Per-setup criteria live in
`src/tradez/screens/{breakout,ep,parabolic}.py`. Every threshold is data in
`config/screener.yml`, never an `if` in code.

---

## The two-tier structure

Each screen expresses itself as a list of `Criterion` objects rather than chained
booleans. Each criterion is either **hard** or **soft**, and the distinction is the whole
design:

| | Hard | Soft |
|---|---|---|
| Asks | *Is this even the setup?* | *How good an example is it?* |
| Failing means | Not a candidate, dropped entirely | Ranked lower, still reported |
| Contributes to score | **No** | Yes, by weight |
| How many | 1–3 per setup | 3–10 per setup |

`eligible` is `all(c.passed for c in criteria if c.hard)` (`criteria.py:83-86`). Soft
failures never make a name ineligible — they only push it down the list.

## The formula

```python
soft  = [c for c in self.criteria if not c.hard]
total = sum(c.weight for c in soft)
got   = sum(c.weight for c in soft if c.passed)
return round(10.0 * got / total, 1)
```
`criteria.py:88-96`

A weighted fraction of soft criteria met, scaled to 0–10. The denominator is **fixed per
setup**, so scores are comparable within a setup and *not* across setups — a breakout 7.7
and an EP 7.7 mean different things.

Criteria with `weight=0.0` are recorded in `why` and `metrics` but do not move the score.
They exist to carry a number into the log that is worth having later but is not evidence of
quality.

---

## Weights by setup

### Breakout (§2) — denominator **6.5**

Hard: `leadership_pctile`, `consolidation_range_pct`, `impulse_gain`.

| Soft criterion | Weight | Passes when |
|---|---|---|
| Range tightening (ATR5/ATR20) | 1.5 | ratio ≤ `atr_contraction_max` |
| Volume drying up | 1.5 | consolidation vs impulse ≤ `volume_contraction_max` |
| MA stack | 1.5 | 10 > 20 > 50 and all rising |
| Higher lows | 1.0 | ≥ 2 ascending swing lows |
| Riding the 10-day | 1.0 | \|distance from MA10\| ≤ `ma_proximity_pct` |
| Consolidation length | 0.0 | recorded only |

### Episodic Pivot (§3) — denominator **12.5**, or **14.0** with an EPS surprise

Hard: `gap_pct`, `volume_mult`, `neglect_ret_126d`.

| Soft criterion | Weight | Note |
|---|---|---|
| Gap at the §3.1 ideal | 2.0 | the stated 10%+ bar — scored, not gated |
| Volume at the §3.1 ideal | 2.0 | the stated ~10x ADV — scored, not gated |
| Market cap | 2.0 | ≤ `cap_buckets.good_max` |
| Float | 2.0 | §3.2 lower float = more explosive |
| Short interest (days to cover) | 2.0 | §3.2 rates this the strongest factor |
| Institutional ownership | 1.5 | counter-intuitive: **low** is what you want |
| EPS surprise | 1.5 | *only added when the data exists* |
| Neglect (3-mo return) | 1.0 | |
| Quiet before the catalyst | 1.0 | prior dollar volume < $50M |
| Prior earnings shakeout | 0.0 | recorded only (§3.4) |

The gap and volume ideals being **scored rather than gated** is the calibration note in
`screener.yml`: Bonde's own ENPH case gapped +8.9% on ~4x ADV and still ran $216→$340.
Gating at the stated numbers rejects the canonical example.

### Parabolic short (§4) — denominator **4.0**

Hard: `consecutive_up_days` (the never-short-day-1 rule), `run_gain`.

| Soft criterion | Weight |
|---|---|
| Extension above 20-day | 2.0 |
| Extension above 10-day | 1.0 |
| Small cap | 1.0 |

### Parabolic long (§4.5) — denominator **4.0**

Hard: `drop_from_peak`.

| Soft criterion | Weight |
|---|---|
| Speed of the break | 2.0 |
| Was it parabolic first | 2.0 |

---

## Worked example

Three real breakouts from the 2026-07-25 run, denominator 6.5:

| Ticker | Failed soft criteria | Numerator | Score |
|---|---|---|---|
| ACHC | none | 6.5 | **10.0** |
| FSLY | Higher lows (1.0) | 5.5 | **8.5** — 5.5/6.5 = 8.46 |
| APPS | MA stack (1.5) | 5.0 | **7.7** — 5.0/6.5 = 7.69 |

Every failed criterion is reported in `flags` with the number that failed it, so a score is
always reconstructible from the candidate record.

---

## Ranking

Each screen sorts descending by score before returning
(`breakout.py:192`, `parabolic.py:163`, `ep.py:291`). Nothing re-sorts afterwards; the
report renders each group in the order the screen produced.

**Read the score as a band, not a precise ordering.** Because the denominator is small and
fixed, scores land on a coarse ladder rather than a continuum:

| Setup | Distinct possible scores |
|---|---|
| Breakout | 12 — 0, 1.5, 2.3, 3.1, 3.8, 4.6, 5.4, 6.2, 6.9, 7.7, 8.5, 10.0 |
| Episodic pivot | 26, or 29 when an EPS surprise is present |
| Parabolic short | 5 — 0, 2.5, 5.0, 7.5, 10.0 |
| Parabolic long | **3** — 0, 5.0, 10.0 |

The 2026-07-25 run produced 103 breakouts across only eight distinct values, and five
parabolic longs all sitting on 10.0 or 5.0. Ties are common, the sort is stable, and so
ties fall back to the order names happened to be screened in — which carries no meaning.
Two names on the same score are not ranked relative to each other at all.

---

## Missing data

Design rule 5 says a missing field is *"unscored", never a failed test*. Candidates carry an
`unscored` list naming every field that could not be evaluated, and the report prints it.

**The score does not honour that rule consistently**, and it is worth knowing which way
each field falls:

| Field | If missing | Effect on score |
|---|---|---|
| EPS surprise | criterion is not added | denominator shrinks — **no penalty** |
| Prior earnings shakeout | criterion is not added | none (weight 0 anyway) |
| Float, days-to-cover, institutional %, market cap | criterion is added and **fails** | denominator unchanged — **penalised** |
| Small cap (parabolic short) | `cap is None` → fails | caps that name at 7.5 |

So on free data an EP with no float or short-interest coverage is scored as though it
*failed* both, losing 4.0 of 12.5 — indistinguishable in the number from a name that
genuinely has a huge float and no short interest. The `unscored` list is the only place
that distinction survives. When comparing two EP scores, check `unscored` on both before
treating the gap as real.

`fund_count` is unobtainable on free data and always reported unscored; §3.2 rates it
highly, so an EP score is structurally incomplete, not merely noisy.

---

## What the score is not

- **Not a probability, an expectancy, or an edge.** It is the fraction of a checklist met.
  Whether any factor predicts anything is an open question — that is what
  `data/candidates/*.json` is retained to answer (§8.3).
- **Not comparable across setups.** Different denominators, different checklists.
- **Not a filter.** Nothing downstream drops low scorers. The report shows the top
  `report.max_per_setup` (currently 40) per group, but the JSON keeps every candidate,
  including the ones scoring 1.5.
- **Not a reason to skip reading.** §3.3: Bonde had two qualifying EPs in an entire
  earnings season. A screen producing several high scorers a day is mis-tuned, not lucky.
