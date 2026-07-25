---
description: Render today's candidate report (breakouts, EPs, parabolics) with regime and heat
argument-hint: "[eod|premarket] [--asof YYYY-MM-DD]"
allowed-tools: Bash(uv run tradez:*), Read, Glob
---

Run the screener and present the results.

Arguments: `$ARGUMENTS` (default: `eod`)

1. Run `uv run tradez <run> [--asof DATE] --quiet` where `<run>` is `eod` or `premarket`.
2. Read the generated report from `data/reports/<date>-<run>.md`.
3. Present it, **leading with the regime state** — if it is not GREEN, say plainly that
   long setups are suppressed and why (§1: four out of five stocks move with the market).
4. Then run `uv run tradez heat` and append the portfolio heat summary.

Do not re-derive any number the screener produced. Do not add price targets or stop
prices — the report deliberately omits them because they are intraday decisions (§2.3).

If there are zero candidates, say so without padding. That is the expected outcome most
days: Bonde had two qualifying EPs in an entire earnings season (§3.4).
