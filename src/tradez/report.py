"""Markdown report renderer.

The `why` lines are the point of the whole system: one line per fired criterion, WITH
the number that fired it. That is what makes a screen auditable when a trade fails —
you can see exactly what the screener thought it saw.
"""

from __future__ import annotations

from .candidates import Candidate
from .regime import GATED_SETUPS, Regime

_TITLES = {
    "breakout": "Breakouts (§2)",
    "ep": "Episodic Pivots (§3)",
    "parabolic_short": "Parabolic Shorts (§4)",
    "parabolic_long": "Parabolic Longs (§4.5)",
    "ep_pending": "Reporting after tonight's close — dossier queue (§3.3)",
}

_PENDING_NOTE = (
    "> **These have not reported yet.** No gap exists, no reaction volume exists, and no "
    "share estimate is shown — every one of those is unknowable until tomorrow's open. "
    "They are ranked on what IS knowable tonight: neglect, market cap, float, short "
    "interest and institutional ownership (§3.2).\n"
    "> \n"
    "> This is the `/ep-dossier` queue. Whether any of them becomes a candidate is decided "
    "by tomorrow's **pre-market** run, which is the first moment the gap can be measured.\n"
)

_EXIT_RULE = (
    "**Exit rule for all longs (§2.4)** — one rule, not per-ticker: sell 1/3–1/2 into "
    "strength on days 3–5, move the stop to breakeven, then trail the remainder and exit "
    "on the first **close** below the 10- or 20-day MA.\n\n"
    "**Stops are yours to set live.** Longs: low of the entry day. Shorts: high of day. "
    "Neither is knowable in advance, so none is printed here — only the ADR width beyond "
    "which §2.3 says *skip the trade*."
)


def render(
    asof: str,
    run_label: str,
    regime: Regime,
    groups: dict[str, list[Candidate]],
    cfg: dict,
    stats: dict | None = None,
    regime_override: bool = False,
) -> str:
    L: list[str] = []
    L.append(f"# Candidates — {asof} ({run_label})\n")
    L.append(f"## {regime.banner()}\n")

    if regime_override:
        L.append(
            "> # ⚠️ REGIME OVERRIDE — `--ignore-regime`\n"
            f"> **The long setups below are RESEARCH OUTPUT, not recommendations.** The §1 "
            f"gate is {regime.state} and says do not initiate longs. They are shown because "
            "the override asked to see what the gate was hiding.\n"
            "> \n"
            "> §1: *\"If you buy episodic pivots or breakouts in a downtrending market, you "
            "will be stopped repeatedly, and it will destroy your account.\"* Doing it anyway "
            "for nine months is what cost ~$60M (§5.4).\n"
            "> \n"
            "> Every long candidate here carries `regime_override: true` in the JSON, so it "
            "can be excluded when measuring your own win rate (§8.3). Parabolics are "
            "unmarked — they are regime-agnostic and would have run regardless.\n"
        )
    elif not regime.longs_allowed:
        L.append(
            "> **Long setups are suppressed.** §1: *\"If you buy episodic pivots or "
            "breakouts in a downtrending market, you will be stopped repeatedly, and it "
            "will destroy your account.\"* Parabolic shorts are unaffected — they are "
            "regime-agnostic.\n"
            "> \n"
            "> To see what was suppressed, for research only: `--ignore-regime`.\n"
        )

    if stats:
        bits = [f"{k}: {v}" for k, v in stats.items()]
        L.append(f"<sub>{' · '.join(bits)}</sub>\n")

    total = sum(len(v) for v in groups.values())
    if total == 0:
        L.append("\n**No candidates today.**\n")
        L.append(
            "Expected. §3.3: Bonde had *two* qualifying EPs in an entire earnings season. "
            "A screen producing several a day is mis-tuned, not lucky.\n"
        )
        return "\n".join(L)

    for setup, title in _TITLES.items():
        cands = groups.get(setup) or []
        if not cands:
            continue
        cap = cfg["report"]["max_per_setup"]
        shown = cands[:cap]
        mark = " — ⚠️ RESEARCH ONLY" if regime_override and setup in GATED_SETUPS else ""
        noun = "name(s)" if setup == "ep_pending" else "candidate(s)"
        L.append(f"\n---\n\n## {title} — {len(cands)} {noun}{mark}\n")
        if setup == "ep_pending":
            L.append(_PENDING_NOTE)
        if len(cands) > cap:
            L.append(f"<sub>showing top {cap} by score; all {len(cands)} are in the JSON log</sub>\n")
        for c in shown:
            L.append(_render_one(c))

    L.append(f"\n---\n\n{_EXIT_RULE}\n")
    return "\n".join(L)


def _render_one(c: Candidate) -> str:
    L = [f"\n### {c.ticker} — score {c.score}/10\n"]

    L.append("**Why:**\n")
    for w in c.why:
        L.append(f"- {w}")

    kl = c.key_levels or {}
    if kl:
        L.append("\n**Key levels:**\n")
        L.append(_levels_line(kl))
        if kl.get("adr_note"):
            L.append(f"\n<sub>{kl['adr_note']}</sub>")
        if kl.get("ma_note"):
            L.append(f"\n<sub>{kl['ma_note']}</sub>")
        if kl.get("shares_at_adr_width"):
            L.append(
                f"\n<sub>Size: ~{kl['shares_at_adr_width']:,} shares "
                f"(1R = ${kl.get('one_R_usd', 0):,.0f}, "
                f"{kl.get('position_pct', 0)}% of account). {kl.get('note', '')}</sub>"
            )

    if c.agent:
        L.append("\n**Agent assessment:**\n")
        for k, v in c.agent.items():
            L.append(f"- *{k}*: {v}")

    if c.unscored:
        L.append(f"\n<sub>⚠ Unscored (data unavailable): {', '.join(c.unscored)}</sub>")

    if c.flags:
        L.append("\n<details><summary>Flags & notes</summary>\n")
        for f in c.flags:
            L.append(f"\n- {f}")
        L.append("\n</details>")

    return "\n".join(L)


def _levels_line(kl: dict) -> str:
    order = [
        ("last_close", "close"), ("base_high", "base high"), ("base_low", "base low"),
        ("prior_day_high", "prior high"), ("prior_day_low", "prior low"),
        ("ma10", "10-day"), ("ma20", "20-day"), ("ma50", "50-day"),
        ("adr_20_pct", "ADR"), ("earnings_timing", "earnings"),
    ]
    bits = []
    for key, label in order:
        v = kl.get(key)
        if v is None:
            continue
        bits.append(f"{label} **{v}{'%' if key == 'adr_20_pct' else ''}**")
    if kl.get("basis"):
        bits.append(f"({kl['basis']})")
    return " · ".join(bits)
