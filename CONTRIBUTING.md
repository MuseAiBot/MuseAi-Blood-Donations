# Contributing

Thanks for helping make donation eligibility easier to understand.

## Ground rules

- **No personal data, ever.** Do not commit names, locations, center or
  account details, screenshots of apps, or credentials. Examples must stay
  anonymized: dates and dollar amounts only.
- **The sliding window is the model.** Eligibility is counted back 7 days
  from the day in question. Do not reintroduce fixed calendar blocks.
- **Eligibility and pay stay separate.** Pairs are pay bookkeeping; they
  never change whether a day is allowed.
- **The app date wins.** Any change that lets local math override a center
  app's eligible date will not be merged.
- **Plain words.** Explanations should be readable by someone seeing the
  rule for the first time. Say what the window is, what is inside it, and
  why the day is allowed or blocked.

## Making a change

1. Fork the repository and create a branch.
2. Keep `planner.py` standard-library only; no new dependencies without
   discussion in an issue first.
3. Add or update tests in `tests/` for any behavior change, especially
   window edges (the day a donation slides out) and the app-date override.
4. Run the tests:

   ```bash
   python3 -m pytest tests/
   ```

5. Update `CHANGELOG.md` under `[Unreleased]`.
6. Open a pull request describing the change and the reasoning, with the
   exact window math for any eligibility example you touch.

## Reporting a problem

Open an issue with the past donation dates, the candidate date, what the
planner said, and what you expected. Anonymized dates only, please.
