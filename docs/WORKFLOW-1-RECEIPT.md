# Workflow 1 receipt: MuseAi-Blood-Donations

Built 2026-12-28 on MuseAiBot GitHub, Workflow 1, 29 steps, images first, issues last.
No badges, no capsule-render banners. README images are real committed PNGs.
Planner tests: 23 run, OK. Pages and both images verified HTTP 200 live.

| Step | Name | Status | Evidence |
|---|---|---|---|
| 1 | Add images to the readme | pass | hero.png + sliding-window.png committed before README (1280x640 real PNGs, verified locally, no badges/banners) |
| 2 | Create the repo | pass | GET repo full_name=MuseAiBot/MuseAi-Blood-Donations private=False url=https://github.com/MuseAiBot/MuseAi-Blood-Donations (existence 404/404 then created 201 by worker 1) |
| 3 | Build readme/html/images locally first | pass | README, index.html, images, planner built locally first in hidden_files/repo, privacy scan clean, 23 planner tests pass |
| 4 | Add a description | pass | PATCH 200; read-back description/homepage match=True/True |
| 5 | Add tags | pass | PUT topics 200; read-back ['blood-donation', 'eligibility', 'museai', 'planner', 'plasma', 'python', 'receipts', 'sliding-window'] |
| 6 | Add readme.md with images | pass | README PUT 201; GET /readme 200 |
| 7 | Add eye catching html | pass | index.html on main GET 200 size=30381 |
| 8 | Turn on github pages | pass | fresh GET /pages status=built url=https://museaibot.github.io/MuseAi-Blood-Donations/ |
| 9 | Add LICENSE | pass | GET /license 200 spdx=MIT |
| 10 | Add CHANGELOG | pass | CHANGELOG.md GET 200 size=1063 |
| 11 | Add CONTRIBUTING | pass | CONTRIBUTING.md GET 200 size=1580 |
| 12 | Add CITATION.cff | pass | CITATION.cff GET 200 size=799 |
| 13 | Pull requests | pass | PATCH 200; squash=True delete_branch_on_merge=True |
| 14 | Always create at least one pull request | pass | PR #1 https://github.com/MuseAiBot/MuseAi-Blood-Donations/pull/1 merged=True merged_at=2026-12-28T13:12:05Z |
| 15 | Releases | pass | release https://github.com/MuseAiBot/MuseAi-Blood-Donations/releases/tag/v0.1.0 draft=False |
| 16 | Security policy | pass | SECURITY.md at root and .github/; GraphQL securityPolicyUrl=https://github.com/MuseAiBot/MuseAi-Blood-Donations/security/policy |
| 17 | Security advisories | pass | fresh GET /security-advisories list=True count=0 |
| 18 | Private vulnerability reporting | pass | fresh GET read-back enabled=True |
| 19 | Dependabot alerts | pass | vulnerability-alerts GET 204 (204=on); automated-security-fixes enabled=True; .github/dependabot.yml committed |
| 20 | Code scanning alerts | pass | fresh read-back: state=configured languages=['python'] analysis id=2500346022 category=/language:python error='' results=0 |
| 21 | Secret scanning alerts | pass | secret_scanning=enabled push_protection=enabled alerts GET 200 count=0 |
| 22 | Discussion, create a discussion | pass | has_discussions=True discussion=https://github.com/MuseAiBot/MuseAi-Blood-Donations/discussions/2 |
| 23 | Sponsorship box then .github/FUNDING.yml | manual | hasSponsorshipsEnabled=True (set via GraphQL), FUNDING.yml committed with github: [MuseAiBot], but fundingLinks still empty on read-back; sponsor onboarding/propagation needs Git-FED confirmation |
| 24 | Rulesets, tag rules if needed | pass | rulesets read-back ['Protect release tags'] |
| 25 | Interaction limits | pass | PUT 200; read-back limit=collaborators_only expires_at=2027-01-04T13:48:31Z |
| 26 | Packages page if needed | na | No package manifest or publishable artifact in repo tree; release v0.1.0 is the distribution artifact; no dummy package created |
| 27 | Verify the repo is done | pass | verify gate: advisories list=True PVR enabled=True code-scanning ok=True; failing steps=[]; manual=['23'] na=['26'] |
| 28 | Add labels | pass | labels read-back ['accessibility', 'bug', 'documentation', 'donation', 'duplicate', 'eligibility', 'enhancement', 'good first issue', 'help wanted', 'invalid', 'question', 'receipt', 'schedule', 'wontfix', 'workflow-1'] |
| 29 | Issues | pass | issue #3 https://github.com/MuseAiBot/MuseAi-Blood-Donations/issues/3 created after labels |

Links:
- Repository: https://github.com/MuseAiBot/MuseAi-Blood-Donations
- Pages: https://museaibot.github.io/MuseAi-Blood-Donations/ (HTTP 200, 30381 bytes)
- Hero image: https://museaibot.github.io/MuseAi-Blood-Donations/images/hero.png (HTTP 200, 56323 bytes)
- Sliding window image: https://museaibot.github.io/MuseAi-Blood-Donations/images/sliding-window.png (HTTP 200, 71847 bytes)
- Pull request: https://github.com/MuseAiBot/MuseAi-Blood-Donations/pull/1
- Release: https://github.com/MuseAiBot/MuseAi-Blood-Donations/releases/tag/v0.1.0
- Discussion: https://github.com/MuseAiBot/MuseAi-Blood-Donations/discussions/2
- Issue: https://github.com/MuseAiBot/MuseAi-Blood-Donations/issues/3
