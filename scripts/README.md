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


## Dimensional profile visuals

`render_dimension.py` draws the self-contained orbital identity and an isometric
contribution city in paired dark/light SVGs. Each of 365 buildings represents a
real dated count from the existing public contribution calendar. Empty days
have a low platform; positive counts have heights on a logarithmic scale
relative to the peak. Colors and heights never imply proficiency. A second
chart plots the exact last 14 days. The legacy calendar and monthly totals
remain available in the profile's expandable classic-calendar section.

Animation is CSS-only, supports reduced motion, and does not require scripts,
cookies, browsers or external image requests. The native GitHub contribution
calendar provides individual-day drill-down. The scheduled workflow now runs
every six hours (subject to GitHub scheduling) and still publishes only
changed data. All generated views share the existing public snapshot.


## Animated local-weather banner

`render_weather.py` fetches Open-Meteo current conditions for approximate public
coordinates of Gurugram (city center, not a home or precise location). The
weather code, day/night, cloud amount, and temperature determine a 48-frame
looping animated GIF. Night skies, drifting clouds, fog, rain, and snow have
distinct visual treatments. The observation time is displayed in IST.
A static PNG is available for reduced-motion preferences. The banner depicts a
stylized city skyline, not a photograph or live camera feed.

The dedicated workflow runs hourly and only publishes materially changed
weather or a refreshed verified observation after six hours. On network
failure, it retains the last verified timestamp and graphics; it never
invents weather. The profile uses a GIF rather than relying on JavaScript or
SVG animation support in GitHub's rendering environment. The weather model
and current weather fields are documented at https://open-meteo.com/en/docs.

Local: `python3 -m pip install Pillow`, then `python3 scripts/render_weather.py`.


## Engineering identity & toolkit

`render_identity.py` generates paired dark/light identity, skills, project
and contact artwork. The artwork uses locally vendored Devicon brand marks
(MIT license in `assets/devicons/LICENSE`); shapes and layout are original.
The profile's grouped stack remains an inventory of technologies used or
studied, not a proficiency ranking. Project details and evidence remain in
expandable native Markdown. The weather renderer also draws an original
isometric animated workstation; no external image or fonts are requested
during page rendering.
