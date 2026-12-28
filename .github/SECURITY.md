# Security Policy

## Supported versions

| Version | Supported |
| --- | --- |
| 0.1.x | Yes |

## Scope

This project is a local, standard-library-only planner plus a static page.
It has no server, no accounts, no network calls, and it stores no personal
data. Donation dates you pass on the command line stay on your machine.

The main safety rule of the project itself: **the center app's eligible
date wins over this planner's math.** If the planner and the app disagree,
follow the app and report the disagreement as a bug.

## Reporting a vulnerability or a wrong answer

- For a security issue (for example, anything that could leak data or run
  unintended code), please use GitHub's private vulnerability reporting on
  this repository if available, or open an issue that describes the problem
  without including exploit details or personal data.
- For a wrong eligibility answer, open a regular issue with anonymized
  dates: past donations, candidate date, planner output, expected output.

Please do not include names, locations, center or account details, or
credentials in any report. Dates and dollar amounts are enough.

## Response

Reports are reviewed on a best-effort basis. Fixes land with a test that
reproduces the problem and a `CHANGELOG.md` entry.
