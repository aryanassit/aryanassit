# Profile activity generator

The profile uses a repository-owned, dependency-free SVG generator. It reads the public GitHub REST metadata for the four projects named in `PROJECTS`, sorts them by latest repository push date (UTC), and renders their primary language and ownership context. These dates reflect repository activity, including collaborators and automated pushes—not Aryan's personal contribution counts. It never reads private repositories, commits, email addresses, or credentials.

Run locally:

```bash
python -m unittest discover -s scripts -p 'test_*.py'
python scripts/update_activity.py
```

The optional `GITHUB_TOKEN` environment variable is used only for GitHub API authentication. On request failure the previous card is preserved. The SVG is rewritten only if the underlying display data changes, avoiding timestamp-only commits. The scheduled workflow, if enabled, runs daily and may also be dispatched manually. GitHub can delay or disable schedules for inactive public repositories.

The banner is an original local SVG with a short, reduced-motion-aware status pulse. No third-party stats-card host or visitor tracker is required.
