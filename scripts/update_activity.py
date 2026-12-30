#!/usr/bin/env python3
"""Generate the selected-project card from public GitHub REST metadata."""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

PROJECTS = (
    ("MockStar", "aryanassit/MOCKSTAR", "Owned · team project"),
    ("NeuroTrade AI", "aryanassit/NeuroTrade_AI", "Owned · team project"),
    ("FinTrack", "aryanassit/FINTRACK_PROJECT", "Owned repository"),
    ("Portfolio", "aryanassit/Portfolio", "Owned repository"),
)
ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "assets" / "project-activity.svg"


def fetch(repo: str) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "aryanassit-profile-activity",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(f"https://api.github.com/repos/{repo}", headers=headers)
    with urlopen(req, timeout=20) as response:
        data = json.load(response)
    if not isinstance(data, dict):
        raise ValueError(f"Unexpected metadata: {repo}")
    return data


def normalized(repo: str, data: dict) -> tuple[str, str]:
    """Never render a private repository or unknown/malformed timestamps."""
    if data.get("private") is not False:
        raise ValueError(f"Not confirmed public: {repo}")
    pushed = data.get("pushed_at")
    if not isinstance(pushed, str):
        raise ValueError(f"Missing push date: {repo}")
    instant = dt.datetime.fromisoformat(pushed.replace("Z", "+00:00"))
    if instant.tzinfo is None:
        raise ValueError(f"Missing time zone: {repo}")
    language = data.get("language") or "Not classified"
    if not isinstance(language, str) or len(language) > 30:
        raise ValueError(f"Unexpected language: {repo}")
    date = instant.astimezone(dt.timezone.utc).strftime("%Y-%m-%d")
    return language, date


def render(metadata: dict[str, dict]) -> str:
    rows: list[str] = []
    accessible: list[str] = []
    parsed = []
    for title, repo, kind in PROJECTS:
        lang, date = normalized(repo, metadata[repo])
        parsed.append((title, kind, lang, date))
    parsed.sort(key=lambda row: row[3], reverse=True)
    for i, (title, kind, language, date) in enumerate(parsed):
        y = 118 + i * 45
        lang = escape(language)
        title = escape(title)
        kind = escape(kind)
        rows.append(f"""  <rect x="25" y="{y-27}" width="910" height="40" rx="7" fill="{'#162434' if i % 2 == 0 else '#111d2a'}"/>
  <circle cx="44" cy="{y-7}" r="4" fill="#74dfcb"/>
  <text x="57" y="{y-3}" class="project">{title}</text>
  <text x="340" y="{y-3}" class="label">{kind}</text>
  <text x="612" y="{y-3}" class="label">{lang}</text>
  <text x="915" y="{y-3}" text-anchor="end" class="date">{date}</text>""")
        accessible.append(f"{title}: {kind}, {lang}, last push {date}")
    desc = "; ".join(accessible)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="960" height="306" viewBox="0 0 960 306" role="img" aria-labelledby="title desc">
  <title id="title">Selected project repository activity</title>
  <desc id="desc">{desc}. Dates in UTC; repository activity includes collaborators and automation.</desc>
  <style>
    text {{font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Arial, sans-serif;}}
    .project {{fill:#f0f6fc;font-size:17px;font-weight:650;}}
    .label {{fill:#c0cfdf;font-size:14px;}}
    .date {{fill:#9eead7;font-family:ui-monospace,Consolas,monospace;font-size:14px;}}
    .head {{fill:#9fb3c8;font-size:12px;font-weight:600;}}
  </style>
  <rect x="1" y="1" width="958" height="304" rx="18" fill="#101925" stroke="#31465a" stroke-width="2"/>
  <text x="27" y="37" font-size="22" font-weight="700" fill="#f0f6fc">Selected project activity</text>
  <text x="27" y="61" font-size="13" fill="#b0c2d4">Public repository metadata · GitHub REST API · latest push date (UTC)</text>
  <text x="57" y="84" class="head">PROJECT</text>
  <text x="340" y="84" class="head">REPOSITORY</text>
  <text x="612" y="84" class="head">PRIMARY LANGUAGE</text>
  <text x="915" y="84" class="head" text-anchor="end">LAST PUSH</text>
{chr(10).join(rows)}
  <path d="M25 271H935" stroke="#304456"/>
  <text x="27" y="290" font-size="12" fill="#b0c2d4">Repository pushes are not personal contribution counts. Includes team and automated changes.</text>
</svg>
"""


def write_if_changed(path: Path, content: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".svg.tmp")
    tmp.write_text(content, encoding="utf-8")
    tmp.replace(path)
    return True


def main() -> int:
    try:
        metadata = {repo: fetch(repo) for _, repo, _ in PROJECTS}
        updated = write_if_changed(OUTPUT, render(metadata))
    except (OSError, ValueError, KeyError) as exc:
        print(f"Refresh failed; preserving previous card: {exc}", file=sys.stderr)
        return 1
    print("Activity card updated." if updated else "No repository metadata changes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
