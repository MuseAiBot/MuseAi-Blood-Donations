# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-28

### Added

- `planner.py`: sliding-window eligibility planner (standard library only)
  with `example`, `check`, `next`, and `project` commands.
- The rule, stated plainly: never more than 2 donations in any rolling
  7 days, at least 2 calendar days apart, no separate 5-day rule, and the
  center app's eligible date wins over the math.
- Anonymized worked example: Dec 19 $80, Dec 22 $100, Dec 26 $85 done;
  Dec 28 blocked (window Dec 22-28); Dec 29 $100 allowed (window
  Dec 23-29); pay pairs 180 / 185 / 185 / 250; $800 total.
- README with locally generated images (`images/hero.png`,
  `images/sliding-window.png`) showing the sliding window.
- Static page (`index.html`) for GitHub Pages.
- Tests for the window math, the app-date override, and the example.
