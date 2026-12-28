# MuseAi Blood Donations

![MuseAi Blood Donations: 2 max in any rolling 7 days, the window slides](images/hero.png)

![The sliding 7-day window: Dec 28 blocked, Dec 29 allowed](images/sliding-window.png)

A plain-English planner for plasma / blood donation eligibility. It answers
one question correctly: **can I donate on this day, or not, and why?**

- Live page: https://museaibot.github.io/MuseAi-Blood-Donations/
- Repository: https://github.com/MuseAiBot/MuseAi-Blood-Donations

## The rule

1. **Never more than 2 donations in any rolling 7 days.** For any day you
   are asking about, count back 7 days including that day. If that window
   already holds 2 donations, the day is blocked.
2. **At least 2 calendar days apart** between donations.
3. **There is no separate 5-day rule.** After 2 donations, the wait is
   simply until the oldest donation in the window slides out of it.
4. **The center app's eligible date wins.** If the app says a later date
   than the math, the app date is the answer. This planner never overrides
   the app.

## Fixed blocks are wrong

Eligibility is **not** measured in fixed calendar blocks (for example
Dec 19-25, then Dec 26-Jan 1). That way of counting gives wrong answers:
it can say a day is fine when it is not, and blocked when it is fine.

The window **slides with the day in question**. Every candidate day gets
its own 7-day window counted back from that day. That is the whole idea,
and it is what the second image above shows.

## Eligibility and pay are separate clocks

Two different things run at the same time, and mixing them up is how
people get turned away at the door:

- **Eligibility clock** (the sliding window): decides *whether* you may
  donate on a given day. It only cares about donation dates.
- **Pay clock** (pairs and totals): decides *how much* a donation pays,
  for example a starter schedule of 8 draws grouped into 4 pairs. Pairs
  are for pay bookkeeping. A pair never makes a blocked day allowed, and
  a sliding window never breaks a pair apart.

Show draws grouped in pairs for pay. Explain eligibility with the sliding
window. Never use one clock to answer the other clock's question.

## Worked example (anonymized)

A starter schedule of 8 draws paying
$80 / $100 / $85 / $100 / $85 / $100 / $100 / $150 = **$800 total**.

| Draw | Date | Pay | Status | Why |
| --- | --- | --- | --- | --- |
| 1 | Dec 19 | $80 | Done | Pair 1, first draw |
| 2 | Dec 22 | $100 | Done | Pair 1, second draw |
| 3 | Dec 26 | $85 | Done | Pair 2, first draw |
| - | Dec 28 | - | **Blocked** | Window Dec 22-28 already holds Dec 22 + Dec 26 = 2 draws. Dec 28 would be a 3rd. |
| 4 | Dec 29 | $100 | Allowed | Window slides to Dec 23-29. Dec 22 fell out, only Dec 26 remains, so there is room for one. Pair 2, second draw. |
| 5 | Jan 2 | $85 | Projected | Pair 3, first draw |
| 6 | Jan 5 | $100 | Projected | Pair 3, second draw |
| 7 | Jan 9 | $100 | Projected | Pair 4, first draw |
| 8 | Jan 12 | $150 | Projected | Pair 4, second draw |

Pay pairs (never broken apart):

| Pair | Draws | Total |
| --- | --- | --- |
| 1 | $80 + $100 | $180 |
| 2 | $85 + $100 | $185 |
| 3 | $85 + $100 | $185 |
| 4 | $100 + $150 | $250 |
| **All 8** | | **$800** |

Where the example stands: **3 done = $265** ($80 + $100 + $85),
**5 left = $535** ($100 + $85 + $100 + $100 + $150). Dec 28 is blocked,
Dec 29 is the next allowed day at $100, and the January draws are
projected at Jan 2, Jan 5, Jan 9, and Jan 12. Every projected date still
has to agree with the center app's eligible date before anyone travels.

## Planner usage

Standard library only, no install needed:

```bash
# Print the anonymized worked example above
python3 planner.py example

# Check one candidate day against your past donation dates
python3 planner.py check --past 2026-12-19,2026-12-22,2026-12-26 --candidate 2026-12-28
python3 planner.py check --past 2026-12-19,2026-12-22,2026-12-26 --candidate 2026-12-29

# If the center app shows a later eligible date, pass it; it wins
python3 planner.py check --past 2026-12-19,2026-12-22,2026-12-26 --candidate 2026-12-29 --app-eligible 2026-12-30

# Project a starter schedule from a first-draw date and a pay list
python3 planner.py project --start 2026-12-19 --pay 80,100,85,100,85,100,100,150
```

`check` prints the verdict, the exact 7-day window it counted, the
donations already inside that window, the reason in plain words, and the
next eligible date.

## Before you travel: quadruple check

Do not drive to a center on one signal. All four must agree:

1. The app shows you eligible that day, questions unblocked.
2. The rolling 7-day window math from your actual donation dates allows it.
3. The center is open that day, hours confirmed from an official source.
4. The pay amount and donation number are what you expect.

## Privacy

This repository is anonymized. It contains no names, no locations, no
center or account data, and no credentials. The dates and dollar amounts
are a worked example for explaining the rule. Your own dates stay on your
own machine; the planner stores nothing.

## License

MIT. See [LICENSE](LICENSE).
