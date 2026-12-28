#!/usr/bin/env python3
"""Blood / plasma donation planner.

Core rule
---------
* Never more than 2 donations in any rolling 7 days, counting the
  day in question.  For a candidate date C the window is
  ``C - 6 days .. C`` inclusive.
* Donations must be at least 2 calendar days apart.
* There is no separate 5-day rule.  After 2 donations the wait is
  simply until the oldest donation in the window slides out of it.
* A center app's eligible date wins over this math: if the app says
  a later date, the later date is the answer.
* Fixed 7-day blocks are wrong for eligibility.  Eligibility is a
  sliding window counted back from the day in question, never a
  calendar block such as Dec 26 - Jan 1.

Worked example (anonymized)
---------------------------
Done: Dec 19 ($80), Dec 22 ($100), Dec 26 ($85).
Dec 28 is blocked: its window Dec 22-28 already holds Dec 22 + Dec 26.
Dec 29 is allowed ($100): its window Dec 23-29 holds only Dec 26
before donating, because Dec 22 has slid out.
Pairs for pay: 180 / 185 / 185 / 250, grand total 800.
Projected after Dec 29: Jan 2, Jan 5, Jan 9, Jan 12.

Standard library only.  No personal data is stored or required.
"""

from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta
from typing import Iterable, List, Optional, Sequence, Union

DateLike = Union[date, str]

DEFAULT_MAX_PER_WINDOW = 2
DEFAULT_WINDOW_DAYS = 7
DEFAULT_MIN_GAP_DAYS = 2

# Pair pattern for an 8-draw starter schedule: a pair starter every
# 7 days, the second draw of the pair 3 days after the starter.
# Offsets from the start date: 0, 3, 7, 10, 14, 17, 21, 24.
EXAMPLE_PAY = [80, 100, 85, 100, 85, 100, 100, 150]
EXAMPLE_START = date(2026, 12, 19)


def parse_date(value: DateLike) -> date:
    """Parse an ISO ``YYYY-MM-DD`` string (or pass a date through)."""
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value).strip())


def parse_date_list(text: Optional[str]) -> List[date]:
    """Parse a comma-separated list of ISO dates; empty text -> []."""
    if not text:
        return []
    return sorted(parse_date(part) for part in text.split(",") if part.strip())


def _normalize(past_dates: Iterable[DateLike]) -> List[date]:
    return sorted(parse_date(d) for d in past_dates)


def _window(candidate: date, window_days: int) -> tuple[date, date]:
    if window_days < 1:
        raise ValueError("window_days must be at least 1")
    return candidate - timedelta(days=window_days - 1), candidate


def _evaluate(
    past: Sequence[date],
    candidate: date,
    max_per_window: int,
    window_days: int,
    min_gap_days: int,
    app_eligible_date: Optional[date],
) -> dict:
    """Evaluate one candidate without computing the next eligible date."""
    if max_per_window < 1:
        raise ValueError("max_per_window must be at least 1")
    if min_gap_days < 0:
        raise ValueError("min_gap_days must be at least 0")

    window_start, window_end = _window(candidate, window_days)
    in_window = [d for d in past if window_start <= d <= window_end]

    reasons: List[str] = []
    allowed = True

    # Minimum gap: at least min_gap_days calendar days after the most
    # recent prior donation (same-day also fails when min_gap_days > 0).
    prior = [d for d in past if d <= candidate]
    if prior and min_gap_days > 0:
        last = max(prior)
        gap = (candidate - last).days
        if gap < min_gap_days:
            allowed = False
            reasons.append(
                f"only {gap} day(s) after {last.isoformat()}; "
                f"at least {min_gap_days} calendar days apart are required"
            )

    # Rolling-window count.
    if len(in_window) >= max_per_window:
        allowed = False
        listed = ", ".join(d.isoformat() for d in in_window)
        reasons.append(
            f"window {window_start.isoformat()} to {window_end.isoformat()} "
            f"already holds {len(in_window)} donation(s) ({listed}); "
            f"the limit is {max_per_window} in any rolling {window_days} days"
        )

    # The center app's eligible date wins over the math above.
    if app_eligible_date is not None and candidate < app_eligible_date:
        allowed = False
        reasons.append(
            f"center app eligible date is {app_eligible_date.isoformat()}, "
            "which wins over the window math"
        )

    if allowed:
        listed = (
            ", ".join(d.isoformat() for d in in_window) if in_window else "none"
        )
        reason = (
            f"allowed: window {window_start.isoformat()} to "
            f"{window_end.isoformat()} holds {len(in_window)} donation(s) "
            f"before this one ({listed}), under the limit of "
            f"{max_per_window} in any rolling {window_days} days"
        )
    else:
        reason = "blocked: " + "; ".join(reasons)

    return {
        "candidate": candidate,
        "window_start": window_start,
        "window_end": window_end,
        "donations_in_window": in_window,
        "count_in_window": len(in_window),
        "allowed": allowed,
        "reason": reason,
        "max_per_window": max_per_window,
        "window_days": window_days,
        "min_gap_days": min_gap_days,
        "app_eligible_date": app_eligible_date,
    }


def next_eligible(
    past_dates: Iterable[DateLike],
    from_date: DateLike,
    max_per_window: int = DEFAULT_MAX_PER_WINDOW,
    window_days: int = DEFAULT_WINDOW_DAYS,
    min_gap_days: int = DEFAULT_MIN_GAP_DAYS,
    app_eligible_date: Optional[DateLike] = None,
) -> date:
    """Return the first allowed date on or after ``from_date``."""
    past = _normalize(past_dates)
    start = parse_date(from_date)
    app_date = parse_date(app_eligible_date) if app_eligible_date else None
    if app_date is not None and start < app_date:
        start = app_date
    # A year of searching is far more than any sane window needs;
    # the bound exists so bad parameters fail loudly, not forever.
    for offset in range(0, 367):
        candidate = start + timedelta(days=offset)
        result = _evaluate(
            past, candidate, max_per_window, window_days, min_gap_days, app_date
        )
        if result["allowed"]:
            return candidate
    raise ValueError("no eligible date found within 366 days")


def check(
    past_dates: Iterable[DateLike],
    candidate: DateLike,
    max_per_window: int = DEFAULT_MAX_PER_WINDOW,
    window_days: int = DEFAULT_WINDOW_DAYS,
    min_gap_days: int = DEFAULT_MIN_GAP_DAYS,
    app_eligible_date: Optional[DateLike] = None,
) -> dict:
    """Check whether donating on ``candidate`` is allowed.

    Returns a dict with the window bounds, the donations inside the
    window, ``allowed`` (bool), a plain-language ``reason``, and the
    ``next_eligible`` date (the candidate itself when allowed).
    """
    past = _normalize(past_dates)
    cand = parse_date(candidate)
    app_date = parse_date(app_eligible_date) if app_eligible_date else None
    result = _evaluate(
        past, cand, max_per_window, window_days, min_gap_days, app_date
    )
    if result["allowed"]:
        result["next_eligible"] = cand
    else:
        result["next_eligible"] = next_eligible(
            past,
            cand,
            max_per_window=max_per_window,
            window_days=window_days,
            min_gap_days=min_gap_days,
            app_eligible_date=app_date,
        )
    return result


def project_schedule(
    start_date: DateLike,
    pay_schedule: Sequence[Union[int, float]],
    max_per_window: int = DEFAULT_MAX_PER_WINDOW,
    window_days: int = DEFAULT_WINDOW_DAYS,
    min_gap_days: int = DEFAULT_MIN_GAP_DAYS,
) -> dict:
    """Project a starter schedule from ``start_date``.

    Draws follow the worked-example pattern: a pair starter every
    7 days, the second draw 3 days after the starter.  For 8 draws
    the offsets are 0, 3, 7, 10, 14, 17, 21, 24 days.  Every
    projected draw is verified with :func:`check` against the
    projected draws before it.  Draws are grouped in pairs for pay,
    with pair totals and a grand total.
    """
    start = parse_date(start_date)
    pays = list(pay_schedule)
    if not pays:
        raise ValueError("pay_schedule must not be empty")

    draws = []
    projected: List[date] = []
    for index, pay in enumerate(pays):
        offset = (index // 2) * 7 + (3 if index % 2 else 0)
        draw_date = start + timedelta(days=offset)
        verification = check(
            projected,
            draw_date,
            max_per_window=max_per_window,
            window_days=window_days,
            min_gap_days=min_gap_days,
        )
        draws.append(
            {
                "number": index + 1,
                "date": draw_date,
                "pay": pay,
                "pair_index": index // 2 + 1,
                "allowed": verification["allowed"],
                "reason": verification["reason"],
                "window_start": verification["window_start"],
                "window_end": verification["window_end"],
                "donations_in_window": verification["donations_in_window"],
            }
        )
        projected.append(draw_date)

    pairs = []
    for pair_start in range(0, len(draws), 2):
        members = draws[pair_start : pair_start + 2]
        pairs.append(
            {
                "pair_index": pair_start // 2 + 1,
                "dates": [m["date"] for m in members],
                "pays": [m["pay"] for m in members],
                "total": sum(m["pay"] for m in members),
            }
        )

    return {
        "start_date": start,
        "draws": draws,
        "pairs": pairs,
        "pair_totals": [p["total"] for p in pairs],
        "grand_total": sum(pays),
        "all_allowed": all(d["allowed"] for d in draws),
    }


def _money(value: Union[int, float]) -> str:
    if isinstance(value, float) and not value.is_integer():
        return f"${value:,.2f}"
    return f"${int(value):,}"


def format_check(result: dict) -> str:
    in_window = result["donations_in_window"]
    listed = ", ".join(d.isoformat() for d in in_window) if in_window else "none"
    status = "ALLOWED" if result["allowed"] else "BLOCKED"
    lines = [
        f"Candidate: {result['candidate'].isoformat()}  ->  {status}",
        f"Window: {result['window_start'].isoformat()} to "
        f"{result['window_end'].isoformat()} "
        f"(rolling {result['window_days']} days, counted back from the candidate)",
        f"Donations in window before this one: {result['count_in_window']} ({listed})",
        f"Reason: {result['reason']}",
        f"Next eligible date: {result['next_eligible'].isoformat()}",
    ]
    if result.get("app_eligible_date") is not None:
        lines.append(
            "Center app eligible date (wins over the math): "
            f"{result['app_eligible_date'].isoformat()}"
        )
    return "\n".join(lines)


def format_schedule(schedule: dict) -> str:
    lines = [f"Projected schedule starting {schedule['start_date'].isoformat()}:"]
    for draw in schedule["draws"]:
        mark = "ok" if draw["allowed"] else "NOT ALLOWED"
        lines.append(
            f"  Draw {draw['number']} (pair {draw['pair_index']}): "
            f"{draw['date'].isoformat()}  {_money(draw['pay'])}  [{mark}]"
        )
    lines.append("Pairs:")
    for pair in schedule["pairs"]:
        dates = " + ".join(d.isoformat() for d in pair["dates"])
        pays = " + ".join(_money(p) for p in pair["pays"])
        lines.append(
            f"  Pair {pair['pair_index']}: {dates}  ({pays} = {_money(pair['total'])})"
        )
    lines.append(f"Pair totals: {schedule['pair_totals']}")
    lines.append(f"Grand total: {_money(schedule['grand_total'])}")
    lines.append(f"Every draw passes check(): {schedule['all_allowed']}")
    return "\n".join(lines)


def worked_example() -> str:
    """Return the anonymized worked example as printable text."""
    past = [date(2026, 12, 19), date(2026, 12, 22), date(2026, 12, 26)]
    lines = [
        "Worked example (anonymized)",
        "Done: 2026-12-19 ($80), 2026-12-22 ($100), 2026-12-26 ($85)",
        "",
        format_check(check(past, date(2026, 12, 28))),
        "",
        format_check(check(past, date(2026, 12, 29))),
        "2026-12-29 pays $100 in this example.",
        "",
        format_schedule(project_schedule(EXAMPLE_START, EXAMPLE_PAY)),
        "",
        "Pairs: 180 / 185 / 185 / 250, grand total 800.",
        "Projected after 2026-12-29: 2027-01-02, 2027-01-05, "
        "2027-01-09, 2027-01-12.",
        "Note: fixed 7-day blocks are wrong for eligibility; the "
        "window slides with the day in question. If a center app "
        "shows a later eligible date, that date wins.",
    ]
    return "\n".join(lines)


def _add_rule_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--max-per-window", type=int, default=DEFAULT_MAX_PER_WINDOW)
    parser.add_argument("--window-days", type=int, default=DEFAULT_WINDOW_DAYS)
    parser.add_argument("--min-gap-days", type=int, default=DEFAULT_MIN_GAP_DAYS)
    parser.add_argument(
        "--app-eligible",
        default=None,
        help="center app eligible date YYYY-MM-DD (wins over the math)",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="planner.py",
        description=(
            "Donation planner: at most 2 donations in any rolling "
            "7 days, at least 2 calendar days apart."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="check one candidate date")
    p_check.add_argument(
        "--past", default="", help="comma-separated past dates YYYY-MM-DD,..."
    )
    p_check.add_argument("--candidate", required=True, help="candidate YYYY-MM-DD")
    _add_rule_args(p_check)

    p_next = sub.add_parser("next", help="first eligible date on/after a date")
    p_next.add_argument(
        "--past", default="", help="comma-separated past dates YYYY-MM-DD,..."
    )
    p_next.add_argument(
        "--from",
        dest="from_date",
        required=True,
        help="search from this date YYYY-MM-DD",
    )
    _add_rule_args(p_next)

    p_project = sub.add_parser("project", help="project a starter schedule")
    p_project.add_argument("--start", required=True, help="first draw YYYY-MM-DD")
    p_project.add_argument(
        "--pay", required=True, help="comma-separated pay amounts, e.g. 80,100,85"
    )
    p_project.add_argument("--max-per-window", type=int, default=DEFAULT_MAX_PER_WINDOW)
    p_project.add_argument("--window-days", type=int, default=DEFAULT_WINDOW_DAYS)
    p_project.add_argument("--min-gap-days", type=int, default=DEFAULT_MIN_GAP_DAYS)

    sub.add_parser("example", help="print the anonymized worked example")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "check":
        result = check(
            parse_date_list(args.past),
            args.candidate,
            max_per_window=args.max_per_window,
            window_days=args.window_days,
            min_gap_days=args.min_gap_days,
            app_eligible_date=args.app_eligible,
        )
        print(format_check(result))
        return 0

    if args.command == "next":
        result = next_eligible(
            parse_date_list(args.past),
            args.from_date,
            max_per_window=args.max_per_window,
            window_days=args.window_days,
            min_gap_days=args.min_gap_days,
            app_eligible_date=args.app_eligible,
        )
        print(result.isoformat())
        return 0

    if args.command == "project":
        pays: List[Union[int, float]] = []
        for part in args.pay.split(","):
            part = part.strip()
            if not part:
                continue
            pays.append(int(part) if part.lstrip("-").isdigit() else float(part))
        schedule = project_schedule(
            args.start,
            pays,
            max_per_window=args.max_per_window,
            window_days=args.window_days,
            min_gap_days=args.min_gap_days,
        )
        print(format_schedule(schedule))
        return 0 if schedule["all_allowed"] else 1

    if args.command == "example":
        print(worked_example())
        return 0

    return 2  # pragma: no cover - argparse enforces the subcommand


if __name__ == "__main__":
    sys.exit(main())
# Planner version: 0.1.0 (2026-12-28)
