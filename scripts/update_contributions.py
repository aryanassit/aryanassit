#!/usr/bin/env python3
"""Render a dependency-free SVG from Aryan's GitHub-visible contribution calendar."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import sys
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

USER = "aryanassit"
ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "assets" / "contributions.svg"
COLORS = ("#1c2d3c", "#1e685e", "#198c78", "#43cdb1", "#a1f8df")
QUERY = """
query($user: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $user) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def dates_for(end: dt.date) -> list[dt.date]:
    return [end - dt.timedelta(days=364-i) for i in range(365)]


def request_json(url: str, data: dict, token: str) -> dict:
    req = Request(url, data=json.dumps(data).encode("utf-8"), headers={
        "Authorization": f"Bearer {token}",
        "User-Agent": "aryanassit-public-profile",
        "Content-Type": "application/json",
        "Accept": "application/json",
    })
    with urlopen(req, timeout=25) as response:
        return json.load(response)


def from_graphql(end: dt.date) -> dict[dt.date, int]:
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("No GraphQL token")
    start = dates_for(end)[0]
    now = dt.datetime.now(dt.timezone.utc)
    payload = request_json("https://api.github.com/graphql", {
        "query": QUERY,
        "variables": {"user": USER, "from": f"{start}T00:00:00Z", "to": now.isoformat()},
    }, token)
    if payload.get("errors"):
        raise ValueError("GraphQL contribution query not available")
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    data = {}
    for week in weeks:
        for item in week["contributionDays"]:
            day = dt.date.fromisoformat(item["date"])
            count = item["contributionCount"]
            if type(count) is not int or count < 0:
                raise ValueError("Invalid contribution count")
            if day in data and count != data[day]:
                raise ValueError("Conflicting contribution counts")
            data[day] = count
    return validate(data, end)


class CalendarParser(HTMLParser):
    """Read dates and their accessible counts from GitHub's public calendar HTML."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells: dict[str, dt.date] = {}
        self.tips: dict[str, str] = {}
        self.current: str | None = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element_id = attrs.get("id", "")
        date = attrs.get("data-date")
        if date and element_id.startswith("contribution-day-component"):
            self.cells[element_id] = dt.date.fromisoformat(date)
        if tag == "tool-tip" and attrs.get("for", "").startswith("contribution-day-component"):
            self.current = attrs["for"]
            self.tips[self.current] = ""

    def handle_data(self, data):
        if self.current:
            self.tips[self.current] += data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.current = None

    def counts(self) -> dict[dt.date, int]:
        result = {}
        for element_id, day in self.cells.items():
            tip = self.tips.get(element_id, "").strip()
            match = re.match(r"^(No|[\d,]+) contributions?\b", tip)
            if match:
                value = match.group(1)
                count = 0 if value == "No" else int(value.replace(",", ""))
                if day in result and result[day] != count:
                    raise ValueError("Conflicting public calendar counts")
                result[day] = count
        return result


def from_public_page(end: dt.date) -> dict[dt.date, int]:
    """Anonymous fallback; never transmit the Actions credential to the website."""
    query = urlencode({"from": dates_for(end)[0].isoformat(), "to": end.isoformat()})
    url = f"https://github.com/users/{USER}/contributions?{query}"
    req = Request(url, headers={"User-Agent": "aryanassit-public-profile", "Accept": "text/html"})
    with urlopen(req, timeout=25) as response:
        html = response.read().decode("utf-8")
    parser = CalendarParser()
    parser.feed(html)
    return validate(parser.counts(), end)


def validate(data: dict[dt.date, int], end: dt.date) -> dict[dt.date, int]:
    expected = dates_for(end)
    if any(day not in data for day in expected):
        raise ValueError("Incomplete calendar: previous snapshot preserved")
    if any(type(data[day]) is not int or data[day] < 0 for day in expected):
        raise ValueError("Invalid calendar counts")
    return {day: data[day] for day in expected}


def load_calendar(end: dt.date) -> dict[dt.date, int]:
    # The anonymous page is preferred: it reproduces the public-visible calendar
    # and cannot access private repository information.
    try:
        return from_public_page(end)
    except (OSError, ValueError, KeyError, TypeError):
        print("Public calendar unavailable; trying GitHub GraphQL.")
    return from_graphql(end)


def metrics(days: dict[dt.date, int]) -> tuple[int, int, int, int]:
    values = [days[d] for d in sorted(days)]
    streak = longest = 0
    for value in values:
        streak = streak + 1 if value else 0
        longest = max(longest, streak)
    return sum(values), sum(value > 0 for value in values), sum(values[-30:]), longest


def fingerprint(days: dict[dt.date, int]) -> str:
    # Do not create a bot commit just because the calendar date advanced.
    # Only actual count changes, including expiry from rolling windows, publish.
    values = [(day.isoformat(), count) for day, count in sorted(days.items()) if count]
    return hashlib.sha256(json.dumps([values, metrics(days)], separators=(",", ":")).encode()).hexdigest()


def render(days: dict[dt.date, int]) -> str:
    end = max(days)
    days = validate(days, end)
    first = min(days)
    total, active, recent, longest = metrics(days)
    peak = max(days.values(), default=0)
    origin = first - dt.timedelta(days=(first.weekday()+1)%7)
    step = 15.8
    left = 77
    cells = []
    labels = []
    seen_month = None
    for day, count in days.items():
        index = (day-origin).days
        col, row = divmod(index, 7)
        x, y = left + col*step, 174 + row*step
        if count == 0:
            level = 0
        elif count <= max(1, peak*.2):
            level = 1
        elif count <= peak*.45:
            level = 2
        elif count <= peak*.7:
            level = 3
        else:
            level = 4
        pulse = ' class="pulse"' if count > 0 and (end-day).days < 5 else ""
        cells.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="12.4" height="12.4" rx="2.4" fill="{COLORS[level]}"{pulse}><title>{day}: {count} contributions</title></rect>')
        month = (day.year, day.month)
        if day.day == 1 and month != seen_month:
            labels.append(f'<text x="{x:.1f}" y="164" class="month">{day.strftime("%b")}</text>')
            seen_month = month
    # Month totals for the 12 months ending on the displayed snapshot date.
    periods = []
    y, m = end.year, end.month
    for _ in range(12):
        periods.append((y,m))
        m -= 1
        if m == 0:
            y -= 1
            m = 12
    periods.reverse()
    monthly = [sum(count for day,count in days.items() if (day.year,day.month)==period) for period in periods]
    maximum = max(monthly) or 1
    bars = []
    for i, ((y,m), count) in enumerate(zip(periods, monthly)):
        x = 36 + i*75
        height = count/maximum*51
        fill = "#63e5cd" if i == 11 else "#328d87"
        bars.append(f'<rect x="{x}" y="{365-height:.1f}" width="42" height="{height:.1f}" rx="4" fill="{fill}"><title>{dt.date(y,m,1):%b %Y}: {count} contributions</title></rect>')
        bars.append(f'<text x="{x+21}" y="{359-height:.1f}" text-anchor="middle" class="value">{count}</text>')
        bars.append(f'<text x="{x+21}" y="383" text-anchor="middle" class="month">{dt.date(y,m,1):%b}</text>')
    tile = []
    for i,(value,label) in enumerate([(total,"Contributions · 365 days"),(active,"Active days"),(recent,"Contributions · 30 days"),(longest,"Longest streak · days")]):
        x = 24 + i*231
        tile.append(f'<rect x="{x}" y="69" width="219" height="71" rx="10" fill="#142536" stroke="#2a4456"/><text x="{x+14}" y="102" class="metric">{value:,}</text><text x="{x+14}" y="125" class="small">{label}</text>')
    lines = lambda xs: "\n".join(xs)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="422" viewBox="0 0 960 422" role="img" aria-labelledby="title desc">
<!-- contribution-fingerprint: {fingerprint(days)} -->
<title id="title">Aryan Sharma's GitHub contribution dashboard</title>
<desc id="desc">{total} contributions over 365 days; {active} active days; {recent} contributions in the last 30 days; longest streak {longest} days. Calendar and monthly totals through {end}.</desc>
<style>
text{{font-family: ui-sans-serif,system-ui,-apple-system,"Segoe UI",Arial,sans-serif;fill:#d2e2ee;}}
.metric{{font:700 27px ui-monospace,Consolas,monospace;fill:#9ff5df;}}
.small{{font-size:13px;fill:#bacee0;}}
.month{{font-size:11px;fill:#adc0d2;}}
.value{{font-size:11px;font-weight:600;fill:#d4f2ec;}}
.pulse{{animation:signal 2.6s ease-in-out 3;transform-box:fill-box;}}
@keyframes signal{{0%,100%{{opacity:1}}50%{{opacity:.5}}}}
@media (prefers-reduced-motion:reduce){{.pulse{{animation:none}}}}
</style>
<rect x="1" y="1" width="958" height="420" rx="17" fill="#101925" stroke="#365063" stroke-width="2"/>
<circle cx="27" cy="26" r="4" fill="#68e5ca"/>
<text x="39" y="31" font-size="13" font-weight="600" fill="#a4f1df">GITHUB CONTRIBUTION SIGNAL</text>
<text x="936" y="31" text-anchor="end" class="small">Public-visible snapshot · {end}</text>
<text x="24" y="54" font-size="15" fill="#a9c6da">Calendar activity · past 365 days</text>
{lines(tile)}
{lines(labels)}
<text x="25" y="202" class="month">Mon</text><text x="25" y="234" class="month">Wed</text><text x="25" y="265" class="month">Fri</text>
{lines(cells)}
<text x="25" y="297" class="small">Latest 12 calendar months</text>
<text x="776" y="297" class="month">Less</text>
{lines([f'<rect x="{809+i*17}" y="285" width="13" height="13" rx="2" fill="{col}"/>' for i,col in enumerate(COLORS)])}
<text x="901" y="297" class="month">More</text>
<path d="M25 365H935" stroke="#2b4657" stroke-width="1"/>
{lines(bars)}
<path d="M25 392H935" stroke="#304456"/>
<text x="25" y="409" font-size="12" fill="#9fb6c7">GitHub contribution rules • includes public-visible activity, not lines of code or proficiency.</text>
</svg>
'''


def publish(days: dict[dt.date, int], output: Path = OUTPUT) -> bool:
    svg = render(days)
    if output.exists():
        old = output.read_text(encoding="utf-8")
        marker = f"<!-- contribution-fingerprint: {fingerprint(days)} -->"
        if marker in old and os.getenv("FORCE_RENDER") != "1":
            return False
        if old == svg:
            return False
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_suffix(".svg.tmp")
    temp.write_text(svg, encoding="utf-8")
    temp.replace(output)
    return True


def main() -> int:
    try:
        end = dt.datetime.now(dt.timezone.utc).date()
        changed = publish(load_calendar(end))
        print("Contribution dashboard updated." if changed else "Contribution metrics unchanged.")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Could not refresh contribution calendar; retained previous snapshot: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
