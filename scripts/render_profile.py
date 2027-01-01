#!/usr/bin/env python3
"""Original theme-aware profile cards; generated from verified public snapshots."""
from __future__ import annotations

import collections
import datetime as dt
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

from update_activity import PROJECTS, fetch, write_if_changed
from render_dimension import dimension_header, landscape, shade
from render_identity import generate

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "profile"
NS = {"s": "http://www.w3.org/2000/svg"}
THEMES = {
    "dark": dict(bg="#101421", surface="#191e30", fg="#f3f3fb", muted="#aeb8cf",
                 border="#30394f", violet="#b6a8ff", mint="#77e4cb", coral="#f8a295",
                 empty="#273043", heat=("#363b65","#585aa1","#927bdc","#b8a5ff"),
                 wash="#252445", wash2="#153a39"),
    "light": dict(bg="#f8f8ff", surface="#eeeff9", fg="#20223a", muted="#535d74",
                  border="#d1d5e7", violet="#5c48b9", mint="#087d70", coral="#a74c45",
                  empty="#e4e4ee", heat=("#ded7fb","#b5a6ea","#8970d0","#6241b3"),
                  wash="#e6e0fc", wash2="#d4f3ea"),
}
STACK = [
    ("Languages", "violet", ["Java · Python · JavaScript", "TypeScript · C++ · SQL"]),
    ("Frontend", "mint", ["React · Next.js · HTML5 · CSS3", "Tailwind CSS · Recharts · Chart.js"]),
    ("Backend & APIs", "coral", ["FastAPI · Flask", "REST APIs · Authentication"]),
    ("Data & storage", "violet", ["MongoDB · PostgreSQL · MySQL", "Supabase · SQLite · SQLAlchemy"]),
    ("Applied AI / ML", "mint", ["TensorFlow · Keras · FinBERT · LSTM", "RAG · Gemini API · OpenCV", "MediaPipe · Pandas · NumPy"]),
    ("Developer tooling & cloud", "coral", ["Git · GitHub · GitHub Actions", "Linux / WSL · Postman · VS Code", "Vercel · Render · Azure · AWS Fundamentals"]),
]
LANG_COLORS = {"JavaScript":"#e5bb49","TypeScript":"#438ad9","HTML":"#e77655",
               "CSS":"#a780da","Python":"#4aa8a1","Java":"#d18a51",
               "Jupyter Notebook":"#cc755b","Shell":"#84a65c"}

def svg(w, h, title, desc, inner, t):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>
<style>
text{{font-family:system-ui,-apple-system,'Segoe UI',Arial,sans-serif;fill:{t['fg']};}}
.muted{{fill:{t['muted']};}}
.mono{{font-family:ui-monospace,'Cascadia Code',Consolas,monospace;}}
.eyebrow{{font-size:13px;font-weight:650;letter-spacing:2px;}}
.drift{{animation:breathe 5s ease-in-out 2;}}
@keyframes breathe{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
@media(prefers-reduced-motion:reduce){{.drift{{animation:none}}}}
</style>
<defs><linearGradient id="profile-base" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t['wash']}"/><stop offset=".34" stop-color="{t['bg']}"/><stop offset=".72" stop-color="{t['bg']}"/><stop offset="1" stop-color="{t['wash2']}"/></linearGradient></defs>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="url(#profile-base)" stroke="{t['border']}" stroke-width="1.5"/>
{inner}
</svg>
'''

def txt(x,y,value,size=17,cls="",weight=500,fill=None,anchor=None):
    attrs=f' class="{cls}"' if cls else ""
    if fill: attrs+=f' style="fill:{fill}"'
    if anchor: attrs+=f' text-anchor="{anchor}"'
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}"{attrs}>{escape(str(value))}</text>'

def line(x1,y1,x2,y2,color,opacity=1):
    return f'<path d="M{x1} {y1}H{x2}" stroke="{color}" opacity="{opacity}"/>' if y1==y2 else f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" opacity="{opacity}"/>'

def header(t):
    # Custom interlaced ribbons, drawn from scratch; no external art or fonts.
    inner=f'''<defs>
      <linearGradient id="wash" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t['wash']}"/><stop offset="1" stop-color="{t['wash2']}"/></linearGradient>
      <linearGradient id="ribbon" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t['violet']}"/><stop offset=".55" stop-color="{t['mint']}"/><stop offset="1" stop-color="{t['coral']}"/></linearGradient>
      <clipPath id="bounds"><rect x="2" y="2" width="956" height="234" rx="17"/></clipPath>
      <pattern id="dotgrid" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="{t['muted']}" opacity=".14"/></pattern>
    </defs>
    <g clip-path="url(#bounds)">
      <path d="M515 0H960V238H490C590 179 546 77 515 0Z" fill="url(#wash)"/>
      <rect x="578" y="0" width="382" height="238" fill="url(#dotgrid)"/>
      <g fill="none" stroke="url(#ribbon)" stroke-linecap="round">
        <path d="M563 259C515 146 717 201 665 101S737 -26 884 24 987 168 925 244" stroke-width="1.4" opacity=".42"/>
        <path d="M595 251C548 145 747 209 701 103S763 -2 861 33 966 160 899 240" stroke-width="2.4" opacity=".68"/>
        <path d="M625 248C605 162 767 202 737 111S776 28 856 49 926 157 872 231" stroke-width="6" opacity=".82" class="drift"/>
        <path d="M654 249C630 184 790 211 772 124S796 66 842 77 889 159 847 221" stroke-width="1.5" opacity=".55"/>
      </g>
      <circle cx="701" cy="103" r="5" fill="{t['mint']}"/>
      <circle cx="884" cy="24" r="4" fill="{t['coral']}"/>
      <circle cx="872" cy="231" r="4" fill="{t['violet']}"/>
      <g transform="translate(745 86)">
       <circle cx="60" cy="39" r="57" fill="{t['bg']}" opacity=".94" stroke="{t['border']}"/>
       <path d="M27 62L50 13L73 62M36 43H64M81 25Q68 17 68 34Q68 45 83 45Q99 46 91 58Q85 65 75 61" fill="none" stroke="url(#ribbon)" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
      </g>
    </g>
    {txt(36,37,"@aryanassit",14,"mono",600,t["mint"])}
    {txt(34,101,"Aryan Sharma",54,"",750)}
    {txt(36,137,"Full-stack developer · Applied AI",25,"",550)}
    {txt(36,173,"Web systems, intelligent interfaces, and Java DSA.",18,"muted",450)}
    <path d="M37 193H496" stroke="{t['border']}"/>
    {txt(36,218,"ENGINEERING  /  LEARNING  /  CONTRIBUTING",12,"eyebrow",650,t["violet"])}
    '''
    return svg(960,238,"Aryan Sharma — full-stack developer and applied AI",
               "Web systems, intelligent interfaces and Java data structures and algorithms.",inner,t)

def stack(t):
    inner=txt(30,36,"Technology atlas",27,"",700)+txt(30,61,"Technologies I've worked with or studied, grouped by application.",15,"muted",450)
    inner+=f'<path d="M30 80H930" stroke="{t["border"]}"/>'
    # A continuous typography-led grid, with restrained colored labels.
    for i,(label,color,rows) in enumerate(STACK):
        col=i%2; row=i//2
        x=30+col*465; y=104+row*115
        inner+=f'<path d="M{x} {y-11}V{y+(77 if row<2 else 99)}" stroke="{t[color]}" stroke-width="3" stroke-linecap="round"/>'
        # Small dimensional module markers; category, not a fake proficiency score.
        icon=x+19
        c=t[color]
        inner+=f'<path d="M{icon} {y-9}l10 -5 10 5 -10 5Z" fill="{c}"/><path d="M{icon} {y-9}v11l10 5v-11Z" fill="{shade(c,.72)}"/><path d="M{icon+10} {y-4}l10 -5v11l-10 5Z" fill="{shade(c,.50)}"/>'
        inner+=txt(x+47,y+4,label,20,"",700,t[color])
        for j,entry in enumerate(rows):
            labels=entry.split(" · ")
            # Fit the row within its column, including the color marker.
            widths=[max(42,len(word)*7.6+27) for word in labels]
            scale=min(1, (418-6*(len(labels)-1))/sum(widths))
            offset=x+13
            for word,width in zip(labels,widths):
                width*=scale
                cy=y+17+j*28
                inner+=f'<rect x="{offset:.1f}" y="{cy+2}" width="{width:.1f}" height="23" rx="5" fill="{t["border"]}"/>'
                inner+=f'<rect x="{offset:.1f}" y="{cy}" width="{width:.1f}" height="23" rx="5" fill="{t['surface']}" stroke="{t['border']}" stroke-width=".7"/>' 
                inner+=f'<circle cx="{offset+9:.1f}" cy="{cy+11.5}" r="2.8" fill="{t[color]}"/>'
                inner+=txt(round(offset+16,1),cy+16,word,14,"",550)
                offset+=width+6
        if row<2: inner+=line(x,y+91,x+435,y+91,t["border"],.8)
    inner+=line(480,95,480,442,t["border"],.75)
    return svg(960,466,"Technology atlas",
               "; ".join(name+": "+", ".join(rows) for name,_,rows in STACK),inner,t)

def read_days(path):
    root=ET.parse(path).getroot()
    result={}
    for title in root.findall(".//s:rect/s:title",NS):
        match=re.fullmatch(r"(\d{4}-\d{2}-\d{2}): (\d+) contributions",title.text or "")
        if match: result[dt.date.fromisoformat(match[1])]=int(match[2])
    if len(result)!=365 or (max(result)-min(result)).days!=364:
        raise ValueError("Contribution snapshot must contain 365 consecutive days")
    return dict(sorted(result.items()))

def metrics(days):
    values=list(days.values())
    rolling=0; longest=0
    for number in values:
        rolling=rolling+1 if number else 0
        longest=max(rolling,longest)
    current=0
    tail=values if values[-1] else values[:-1] # a day still in progress isn't a broken streak
    for number in reversed(tail):
        if not number: break
        current+=1
    return sum(values),sum(n>0 for n in values),sum(values[-30:]),current,longest

def primary_mix(path):
    root=ET.parse(path).getroot()
    desc=root.find("s:desc",NS).text
    matches=re.findall(r", ([^,;]+), last push \d{4}-\d{2}-\d{2}",desc or "")
    if len(matches)!=len(PROJECTS):
        raise ValueError("Unexpected public project metadata")
    return dict(collections.Counter(matches))

def fetch_language_bytes():
    totals=collections.Counter()
    for _,repo,_ in PROJECTS:
        # Check visibility before any language data is published; never query private repos.
        if fetch(repo).get("private") is not False:
            raise ValueError("Repository is not confirmed public")
        request=Request(f"https://api.github.com/repos/{repo}/languages",headers={
            "Accept":"application/vnd.github+json","User-Agent":"aryanassit-profile",
            "X-GitHub-Api-Version":"2022-11-28",
            **({"Authorization":f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.getenv("GITHUB_TOKEN") else {})})
        with urlopen(request,timeout=15) as response:
            values=json.load(response)
        if not isinstance(values,dict) or any(not isinstance(k,str) or type(v) is not int or v<0 for k,v in values.items()):
            raise ValueError("Invalid language data")
        totals.update(values)
    if not sum(totals.values()): raise ValueError("No classified language bytes")
    return dict(totals)

def mix_data():
    # Local seed from verified metadata. Scheduled runs replace it with GitHub's byte counts.
    # On API failure retain the last successful language-byte snapshot rather than mislabel data.
    path=OUT/"language-data.json"
    if os.getenv("PROFILE_FETCH_LANGUAGES")=="1":
        try:
            data={"basis":"bytes","values":fetch_language_bytes()}
            write_if_changed(path,json.dumps(data,indent=2,sort_keys=True)+"\n")
            return data
        except (OSError,ValueError,KeyError,TypeError) as exc:
            print(f"Language endpoint unavailable: {exc}; retaining an existing safe snapshot.",file=sys.stderr)
    if path.exists():
        existing=json.loads(path.read_text())
        if existing.get("basis")=="bytes" and existing.get("values"):
            return existing
    data={"basis":"repos","values":primary_mix(ROOT/"assets"/"project-activity.svg")}
    write_if_changed(path,json.dumps(data,indent=2,sort_keys=True)+"\n")
    return data

def stats(days,mix,t):
    total,active,recent,current,longest=metrics(days)
    end=max(days)
    inner=txt(30,36,"Contribution snapshot",25,"",700)+txt(30,60,f"365-day window · through {end}",14,"muted",450)
    inner+=line(481,23,481,248,t["border"],.8)
    inner+=txt(31,126,f"{total:,}",55,"",750,t["mint"])
    inner+=txt(32,149,"GitHub-visible contributions",15,"muted",550)
    for x,v,label,color in [(31,active,"Active days","violet"),(182,recent,"Last 30 days","mint"),(331,current,"Current streak","coral")]:
        inner+=txt(x,201,str(v)+( " d" if label=="Current streak" else ""),31,"",700,t[color])+txt(x,222,label,14,"muted",500)
    inner+=txt(31,249,f"Longest streak: {longest} days",14,"muted",500)
    inner+=txt(504,36,"Codebase language mix",25,"",700)
    basis=mix["basis"]; vals=mix["values"]; total_bytes=sum(vals.values())
    caption="GitHub language bytes · 4 featured public repos" if basis=="bytes" else "Primary languages · 4 featured public repos"
    inner+=txt(504,60,caption,14,"muted",450)
    ordered=sorted(vals.items(),key=lambda item:(-item[1],item[0]))
    if len(ordered)>6: ordered=ordered[:5]+[("Other",sum(v for _,v in ordered[5:]))]
    pos=504
    for name,n in ordered:
        width=n/total_bytes*426
        color=LANG_COLORS.get(name,t["violet"])
        inner+=f'<rect x="{pos:.2f}" y="82" width="{width:.2f}" height="16" rx="2" fill="{color}"/>'
        pos+=width
    for i,(name,n) in enumerate(ordered):
        y=120+i*22; color=LANG_COLORS.get(name,t["violet"])
        inner+=f'<circle cx="510" cy="{y-5}" r="5" fill="{color}"/>'
        inner+=txt(524,y,name,16,"",550)+txt(929,y,("<0.1%" if 0<n/total_bytes<.001 else f"{n/total_bytes:.1%}"),15,"mono",650,anchor="end")
    inner+=txt(504,249,"Repository composition, not skill proficiency.",13,"muted",450)
    desc=f"{total} contributions; {active} active days; {recent} contributions in last 30 days; {current} day current streak; {longest} day longest streak. {caption}: "+", ".join(f"{n}: {v/total_bytes:.1%}" for n,v in ordered)
    return svg(960,272,"Public activity and codebase language mix",desc,inner,t)

def calendar(days,t):
    end=max(days); first=min(days)
    origin=first-dt.timedelta(days=(first.weekday()+1)%7)
    peak=max(days.values()) or 1
    inner=txt(30,37,"A year of contributions",26,"",700)+txt(930,37,str(end),14,"mono muted",500,anchor="end")
    inner+=txt(30,60,"Every square is a day. Explore the native calendar for individual activity.",15,"muted",450)
    for day,count in days.items():
        col,row=divmod((day-origin).days,7); x=75+col*15.8; y=99+row*15.8
        if day.day==1: inner+=txt(round(x,1),89,day.strftime("%b"),12,"muted",500)
        level=0 if not count else min(4,max(1,int((count/peak)*4+.999999)))
        color=t["empty"] if level==0 else t["heat"][level-1]
        pulse=' class="drift"' if count and (end-day).days<4 else ""
        inner+=f'<rect x="{x:.1f}" y="{y:.1f}" width="12.8" height="12.8" rx="2.7" fill="{color}"{pulse}><title>{day}: {count} contributions</title></rect>'
    for row,day in [(1,"Mon"),(3,"Wed"),(5,"Fri")]: inner+=txt(30,109+row*15.8,day,11,"muted",500)
    inner+=txt(30,229,"Monthly activity",15,"",650)
    inner+=txt(747,229,"Less",12,"muted",500)
    for i,color in enumerate([t["empty"],*t["heat"]]):inner+=f'<rect x="{780+i*19}" y="217" width="14" height="14" rx="3" fill="{color}"/>'
    inner+=txt(881,229,"More",12,"muted",500)
    month_counts=collections.defaultdict(int)
    for date,count in days.items(): month_counts[(date.year,date.month)]+=count
    periods=sorted(month_counts)[-12:]
    top=max(month_counts[p] for p in periods) or 1
    inner+=line(30,307,930,307,t["border"],1)
    for i,period in enumerate(periods):
        x=32+i*75; count=month_counts[period]; h=count/top*55
        if count: inner+=f'<rect x="{x+13}" y="{307-h:.1f}" width="45" height="{h:.1f}" rx="4" fill="{t["violet"] if i==11 else t["mint"]}" opacity="{1 if i==11 else .65}"><title>{dt.date(*period,1):%B %Y}: {count}</title></rect>'
        inner+=txt(x+35,300-h,count,12,"",650,anchor="middle")
        inner+=txt(x+35,325,dt.date(*period,1).strftime("%b"),12,"muted",500,anchor="middle")
    return svg(960,345,"Daily and monthly contribution calendar",f"Calendar from {first} to {end}; {sum(days.values())} GitHub-visible contributions.",inner,t)

def main():
    days=read_days(ROOT/"assets"/"contributions.svg")
    mix=mix_data()
    for mode,t in THEMES.items():
        for name,content in generate(t,svg,txt).items():
            ET.fromstring(content)
            write_if_changed(OUT/f"{name}-{mode}.svg",content)
        for name,content in (("header",dimension_header(t,svg,txt)),("stack",stack(t)),("stats",stats(days,mix,t)),("calendar",calendar(days,t)),("city",landscape(days,t,svg,txt))):
            ET.fromstring(content)
            write_if_changed(OUT/f"{name}-{mode}.svg",content)

if __name__=="__main__":
    main()
