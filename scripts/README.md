# Profile activity generator

The profile uses a repository-owned, dependency-free SVG generator. It reads the public GitHub REST metadata for the four projects named in `PROJECTS`, sorts them by latest repository push date (UTC), and renders their primary language and ownership context. These dates reflect repository activity, including collaborators and automated pushes—not Aryan's personal contribution counts. It never reads private repositories, commits, email addresses, or credentials.

Run locally:

```bash
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/update_activity.py
```

The optional `GITHUB_TOKEN` environment variable is used only for GitHub API authentication. On request failure the previous card is preserved. The SVG is rewritten only if the underlying display data changes, avoiding timestamp-only commits. The scheduled workflow, if enabled, runs daily and may also be dispatched manually. GitHub can delay or disable schedules for inactive public repositories.

The banner is an original local SVG with a short, reduced-motion-aware status pulse. No third-party stats-card host or visitor tracker is required.

## Contribution dashboard

`update_contributions.py` reads the anonymous public GitHub contribution calendar, falling back to GitHub GraphQL if the public page is unavailable. It accepts exactly 365 complete daily counts, calculates total contributions, active days, a trailing 30-day total, longest streak, and monthly counts, and renders a dependency-free SVG. It never makes up counts or exposes tokens. On request or validation failure the last known snapshot remains intact. GitHub Actions refreshes daily, and commits only when meaningful data changes (not a refresh timestamp alone). The graph links to GitHub's native clickable calendar.

```bash
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 scripts/update_contributions.py
```

`FORCE_RENDER=1` regenerates a snapshot after styling changes. The initial card was seeded from the signed-out public contribution calendar on 2026-12-30; its daily counts matched the public total (314). Subsequent snapshots follow GitHub's public-visible contribution rules.

## Theme-aware visual profile

`render_profile.py` creates original paired dark/light SVGs in `assets/profile/`.
The identity header and technology atlas are self-contained. The contribution cards
derive statistics from the 365 day-level counts already rendered by
`update_contributions.py`; the calendar and summary share the same source.
The current streak permits today's incomplete day, but not gaps before today.
The language card aggregates GitHub-classified bytes from the four selected public
repositories (including team code). When byte counts are unavailable, it preserves
the last valid byte snapshot, or uses a clearly labeled primary-language distribution
from the public repository activity snapshot. It is not a proficiency score.
The workflow enables language API refresh through `PROFILE_FETCH_LANGUAGES=1`;
local rendering without that variable does not require network access.
Run `python3 scripts/render_profile.py` to regenerate the cards, and
`python3 -m unittest discover -s scripts -p 'test_*.py'` to test generators.
