"""Original dimensional graphics from the same public contribution snapshot."""
from __future__ import annotations

import datetime as dt
import math
from html import escape


def shade(hexcolor, factor):
    return "#" + "".join(f"{max(0,min(255,round(int(hexcolor[i:i+2],16)*factor))):02x}" for i in (1,3,5))


def poly(points, color, extra=""):
    coords=" ".join(f"{x:.2f},{y:.2f}" for x,y in points)
    return f'<polygon points="{coords}" fill="{color}" {extra}/>'


def prism(x,y,w,d,h,top,left,right):
    # Projection: A-B-C-D is the tile plane; elevation is the contribution count.
    a=(x,y-h); b=(x+w,y-h-1.25); c=(x+w+d,y-h+6.7); dd=(x+d,y-h+7.95)
    b0=(b[0],b[1]+h); c0=(c[0],c[1]+h); d0=(dd[0],dd[1]+h)
    return poly([dd,c,c0,d0],left)+poly([b,c,c0,b0],right)+poly([a,b,c,dd],top)


def dimension_header(t, svg, txt):
    """Layered sphere, original monogram and CSS-only orbital highlights."""
    inner=f'''<defs>
    <linearGradient id="space" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t['wash']}"/><stop offset=".55" stop-color="{t['bg']}"/><stop offset="1" stop-color="{t['wash2']}"/></linearGradient>
    <radialGradient id="planet" cx=".32" cy=".24" r=".78"><stop stop-color="{t['violet']}" stop-opacity=".85"/><stop offset=".48" stop-color="{t['wash']}"/><stop offset="1" stop-color="{t['bg']}"/></radialGradient>
    <radialGradient id="glow"><stop stop-color="{t['mint']}" stop-opacity=".27"/><stop offset="1" stop-color="{t['mint']}" stop-opacity="0"/></radialGradient>
    <linearGradient id="orbit" x1="0" y1="1" x2="1" y2="0"><stop stop-color="{t['violet']}"/><stop offset=".55" stop-color="{t['mint']}"/><stop offset="1" stop-color="{t['coral']}"/></linearGradient>
    <clipPath id="bounds"><rect x="2" y="2" width="956" height="260" rx="17"/></clipPath>
    <clipPath id="disc"><circle cx="765" cy="130" r="81"/></clipPath>
    <pattern id="dots" width="25" height="25" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".8" fill="{t['muted']}" opacity=".2"/></pattern>
    </defs>
    <style>
      .orbit-beacon{{animation:orbit-spin 12s linear infinite;transform-box:view-box;transform-origin:765px 130px;}}
      .star{{animation:starshine 3.8s ease-in-out infinite alternate;}}
      @keyframes orbit-spin{{from{{transform:rotate(0deg)}}to{{transform:rotate(360deg)}}}}
      @keyframes starshine{{0%{{opacity:.24}}100%{{opacity:1}}}}
      @media(prefers-reduced-motion:reduce){{.orbit-beacon,.star{{animation:none}}}}
    </style>
    <g clip-path="url(#bounds)">
      <rect x="2" y="2" width="956" height="260" fill="url(#space)"/>
      <path d="M555 2H958V262H480C548 210 615 85 555 2Z" fill="url(#dots)"/>
      <circle cx="765" cy="130" r="145" fill="url(#glow)"/>
      <ellipse cx="765" cy="130" rx="151" ry="53" transform="rotate(-24 765 130)" fill="none" stroke="url(#orbit)" stroke-width="1.4" opacity=".48"/>
      <ellipse cx="765" cy="130" rx="126" ry="102" transform="rotate(35 765 130)" fill="none" stroke="{t['violet']}" stroke-width="1" opacity=".25"/>
      <circle cx="765" cy="130" r="84" fill="none" stroke="{t['mint']}" stroke-width="1" opacity=".55"/>
      <circle cx="765" cy="130" r="81" fill="url(#planet)" stroke="{t['border']}"/>
      <g clip-path="url(#disc)" fill="none" stroke="{t['violet']}" stroke-width=".75" opacity=".26">
        <ellipse cx="765" cy="130" rx="32" ry="81"/><ellipse cx="765" cy="130" rx="60" ry="81"/>
        <ellipse cx="765" cy="130" rx="81" ry="26"/><ellipse cx="765" cy="130" rx="81" ry="51"/>
        <path d="M684 130H846M765 49V211"/>
      </g>
      <ellipse cx="744" cy="92" rx="43" ry="20" transform="rotate(-35 744 92)" fill="{t['fg']}" opacity=".065"/>
      <path d="M721 161L746 103L771 161M731 141H761M798 114Q784 101 774 113Q765 130 790 134Q809 139 803 151Q796 165 778 156" fill="none" stroke="{t['bg']}" opacity=".65" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round" transform="translate(2 3)"/>
      <path d="M721 161L746 103L771 161M731 141H761M798 114Q784 101 774 113Q765 130 790 134Q809 139 803 151Q796 165 778 156" fill="none" stroke="url(#orbit)" stroke-width="5.4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M627 191A151 53 -24 0 0 903 69" fill="none" stroke="url(#orbit)" stroke-width="2.8" opacity=".8"/>
      <circle cx="765" cy="34" r="4.4" fill="{t['mint']}" class="orbit-beacon"/>
      <g stroke="{t['fg']}" stroke-linecap="round">
      <path d="M606 63v10m-5-5h10" class="star" style="animation-delay:-1.2s" opacity=".7"/>
      <path d="M912 191v12m-6-6h12" class="star" style="animation-delay:-2.1s" opacity=".8"/>
      <path d="M879 30v8m-4-4h8" class="star" opacity=".65"/>
      </g>
      <circle cx="634" cy="214" r="2.6" fill="{t['coral']}" class="star"/>
      <circle cx="916" cy="108" r="2.4" fill="{t['violet']}" class="star" style="animation-delay:-.8s"/>
      <circle cx="655" cy="37" r="1.8" fill="{t['mint']}"/>
    </g>
    {txt(36,43,"@aryanassit",14,"mono",650,t["mint"])}
    {txt(34,112,"Aryan Sharma",54,"",750)}
    {txt(36,153,"Full-stack developer · Applied AI",24,"",550)}
    {txt(36,187,"Web systems, intelligent interfaces, and Java DSA.",17.5,"muted",450)}
    <path d="M36 211H505" stroke="{t['border']}"/>
    {txt(36,237,"ENGINEERING  /  LEARNING  /  CONTRIBUTING",12,"eyebrow",650,t["violet"])}
    '''
    return svg(960,264,"Aryan Sharma — full-stack developer and applied AI",
               "Original dimensional orbital AS identity. Web systems, intelligent interfaces, and Java data structures and algorithms.",inner,t)


def landscape(days,t,svg,txt):
    days=dict(sorted(days.items()))
    first,end=min(days),max(days)
    base=first-dt.timedelta(days=(first.weekday()+1)%7)
    peak=max(days.values()) or 1
    counts=list(days.values())
    actual_peak=max(counts)
    # All day counts include zero. Use a log scale so low-volume days stay visible.
    cells=[]
    for day,count in days.items():
        week,weekday=divmod((day-base).days,7)
        x=39+15.25*week+8.3*weekday
        y=250-1.32*week+9.25*weekday
        h=1.8 if not count else 5+59*math.log1p(count)/math.log1p(peak)
        level=min(3,max(0,math.ceil(count/peak*4)-1))
        color=t['empty'] if not count else t['heat'][level]
        cells.append((y,week,weekday,day,count,x,h,color))
    # Stable painter's ordering, farthest visible face first.
    inner=f'''<defs><linearGradient id="ground" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t['wash']}"/><stop offset="1" stop-color="{t['wash2']}"/></linearGradient>
    <linearGradient id="pulsebar" x1="0" y1="1" x2="0" y2="0"><stop stop-color="{t['violet']}"/><stop offset="1" stop-color="{t['mint']}"/></linearGradient></defs>
    <style>.recent{{animation:signal-flicker 3.4s ease-in-out infinite alternate;}}@keyframes signal-flicker{{from{{opacity:.66}}to{{opacity:1}}}}@media(prefers-reduced-motion:reduce){{.recent{{animation:none}}}}</style>
    {txt(30,37,"Contribution city",28,"",750)}
    {txt(30,62,"365 days · every block is a day of GitHub-visible activity",15,"muted",500)}
    <circle cx="791" cy="31" r="4" fill="{t['mint']}" class="recent"/>
    {txt(930,36,"AUTO-REFRESHED",11,"mono",650,t['mint'],anchor="end")}
    {txt(930,58,str(end),13,"mono muted",500,anchor="end")}
    <path d="M27 255L844 183L917 253L100 328Z" fill="url(#ground)" opacity=".7" stroke="{t['border']}" stroke-width="1"/>
    '''
    for _,week,weekday,day,count,x,h,color in sorted(cells):
        y=250-1.32*week+9.25*weekday
        cls=' class="recent"' if count and (end-day).days<3 else ""
        inner+=f'<g{cls}><title>{day.isoformat()}: {count} contributions</title>'
        inner+=prism(x,y,12.3,7.2,h,color,shade(color,.73),shade(color,.53))
        inner+='</g>'
    # Place labels just below the front edge, using the first day of each month.
    for day in days:
        if day.day==1:
            week=(day-base).days//7
            x=39+15.25*week+8.3*6+5
            y=250-1.32*week+9.25*6+31
            inner+=txt(round(x,1),round(y,1),day.strftime("%b"),11,"muted",600,anchor="middle")
    # Unobtrusive legend and scale. Heights log-scaled, actual daily counts preserved.
    inner+=txt(30,354,"Height = daily contributions (log scale)",13,"muted",500)
    inner+=txt(646,354,"0",12,"muted",600)
    for i,c in enumerate([t['empty'],*t['heat']]):
        inner+=f'<rect x="{666+24*i}" y="341" width="18" height="14" rx="3" fill="{c}"/>'
    inner+=txt(796,354,f"{actual_peak} peak/day",12,"muted",600)
    inner+=f'<path d="M30 375H930" stroke="{t["border"]}"/>'
    # Recent daily activity is a fully data-driven miniature timeline, not simulated.
    recent=list(days.items())[-14:]
    total=sum(n for _,n in recent)
    current_week=sum(n for _,n in recent[-7:])
    inner+=txt(30,410,"Recent activity",25,"",700)
    inner+=txt(30,434,"Last 14 days",14,"muted",500)
    inner+=txt(30,490,str(total),45,"",750,t["mint"])
    inner+=txt(30,512,"contributions",14,"muted",500)
    inner+=txt(30,543,f"Last 7 days: {current_week}",15,"",650,t['violet'])
    recent_peak=max(n for _,n in recent) or 1
    start_x=245
    inner+=f'<path d="M{start_x} 519H930" stroke="{t["border"]}"/>'
    for i,(day,n) in enumerate(recent):
        x=start_x+i*49
        height=max(2,n/recent_peak*86)
        color=t['mint'] if i>=7 else t['violet']
        inner+=f'<rect x="{x+8}" y="{519-height:.1f}" width="33" height="{height:.1f}" rx="4" fill="{color}" opacity="{.92 if n else .14}"><title>{day.isoformat()}: {n} contributions</title></rect>'
        inner+=txt(x+24.5,511-height if n else 512,n,12,"",650,anchor="middle")
        inner+=txt(x+24.5,537,day.strftime("%d"),11,"muted",550,anchor="middle")
    inner+=txt(930,559,"Day of month · click to explore native GitHub history",12,"muted",500,anchor="end")
    desc=f"{first} through {end}: {sum(counts)} contributions; each isometric block represents one real day. Peak: {actual_peak} contributions in one day; last 14 days: {total}; last 7 days: {current_week}."
    return svg(960,580,"Isometric GitHub contribution city and recent activity",desc,inner,t)
