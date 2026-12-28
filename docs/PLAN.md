# Plan

Explain plasma donation eligibility with a sliding 7-day window and ship a
planner that proves every date.

- Rule: max 2 donations in any rolling 7 days counting the day in question,
  at least 2 calendar days apart, no separate 5-day rule.
- Fixed 7-day blocks are wrong for eligibility. The window slides daily.
- Eligibility and bonus pay are separate clocks. Pairs group pay only.
- The center app eligible date wins over pair math.
- Worked example: Dec 19 $80, Dec 22 $100, Dec 26 $85 done, Dec 28 blocked,
  Dec 29 $100 allowed, pairs $180/$185/$185/$250, total $800.
