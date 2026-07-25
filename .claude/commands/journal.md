---
description: Log a trade with 1R fixed at entry, for measuring your own win rate
argument-hint: "<TICKER> <setup> <entry> <stop> <shares> [notes]"
allowed-tools: Read, Write, Edit, Bash(uv run:*)
---

Append a trade to `data/journal.csv`: `$ARGUMENTS`

Columns: date, ticker, setup, regime_state, entry, stop, shares, one_R_usd,
risk_per_share, exit, exit_date, r_multiple, notes.

**Compute and record `1R` at entry and never change it.** Per the R primer in
LEARNINGS.md, widening a stop after entry retroactively rewrites R and makes every number
in the log meaningless — you take a −2R loss and record it as −1R.

Pull `regime_state` from the newest file in `data/candidates/` so outcomes can later be
segmented by regime.

Purpose (§8.3): after 50–100 trades this yields your own measured win rate and average R
per setup, and factor lift from the `metrics` in the candidate log. Until then, "25–30%
win rate is enough" is someone else's folklore, not your number.

If the trade is an exit, find the open row and fill `exit`, `exit_date` and `r_multiple`
= (exit − entry) × shares ÷ one_R_usd (negated for shorts).
