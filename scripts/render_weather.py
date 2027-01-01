#!/usr/bin/env python3
"""Render a real animated weather banner using a city-level Open-Meteo snapshot."""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import random
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/"assets"/"profile"
DATA=OUT/"weather-data.json"
W,H=960,264
FRAMES=48
# Approximate public city center, not personal GPS or a street address.
LAT,LON=28.46,77.03
FONT="/usr/share/fonts/truetype/dejavu/"
API="https://api.open-meteo.com/v1/forecast"

def condition(code):
    if code==0: return "Clear"
    if code==1: return "Mostly clear"
    if code==2: return "Partly cloudy"
    if code==3: return "Overcast"
    if code in (45,48): return "Fog"
    if code in (51,53,55,56,57): return "Drizzle"
    if code in (61,63,65,66,67,80,81,82): return "Rain"
    if code in (71,73,75,77,85,86): return "Snow"
    if code in (95,96,99): return "Thunderstorm"
    return "Unknown"

def normalize(raw):
    c=raw["current"]
    date=dt.datetime.fromisoformat(c["time"])
    if date.tzinfo is not None: raise ValueError("Expected local model time")
    code=int(c["weather_code"])
    temp=float(c["temperature_2m"])
    cloud=float(c["cloud_cover"])
    wind=float(c["wind_speed_10m"])
    day=int(c["is_day"])
    if condition(code)=="Unknown" or not -80<=temp<=70 or not 0<=cloud<=100 or not 0<=wind<=250 or day not in (0,1):
        raise ValueError("Invalid weather fields")
    return {"city":"Gurugram","source":"Open-Meteo","timezone":"Asia/Kolkata",
            "observed_local":date.isoformat(timespec="minutes"),"temperature_c":round(temp,1),
            "weather_code":code,"is_day":bool(day),"cloud_cover":round(cloud),
            "wind_kmh":round(wind,1)}

def fetch_weather():
    args={"latitude":LAT,"longitude":LON,"timezone":"Asia/Kolkata",
          "current":"temperature_2m,weather_code,is_day,cloud_cover,wind_speed_10m"}
    req=Request(API+"?"+urlencode(args),headers={"User-Agent":"aryanassit-weather-profile"})
    with urlopen(req,timeout=20) as response:
        return normalize(json.load(response))

def important(s):
    # Keep the same banner unless the visible weather varies materially.
    return (s["weather_code"],s["is_day"],round(s["temperature_c"]),
            s["cloud_cover"]//20)

def select_snapshot(old,new):
    if not old: return new
    age=dt.datetime.fromisoformat(new["observed_local"])-dt.datetime.fromisoformat(old["observed_local"])
    if age.total_seconds()<0: return old
    if important(old)!=important(new) or age>=dt.timedelta(hours=6): return new
    return old

def font(size,bold=False,mono=False):
    name="DejaVuSansMono.ttf" if mono else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    try: return ImageFont.truetype(FONT+name,size)
    except OSError: return ImageFont.load_default(size=size)

def blend(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def colors(s):
    day=s["is_day"]; code=s["weather_code"]
    if not day:
        return ([(14,23,50),(38,45,85),(71,80,102)] if code<45 else [(14,22,38),(37,48,64),(66,78,92)])
    if code<=2: return [(27,89,148),(95,160,196),(221,193,155)]
    if code==3 or code in (45,48): return [(67,94,115),(107,137,150),(196,181,160)]
    return [(31,51,77),(70,94,111),(125,140,149)]

def sky(s):
    img=Image.new("RGB",(W,H))
    d=ImageDraw.Draw(img); top,mid,lower=colors(s)
    for y in range(H):
        q=y/(H-1)
        c=blend(top,mid,q*2) if q<.5 else blend(mid,lower,(q-.5)*2)
        d.line((0,y,W,y),fill=c)
    return img.convert("RGBA")

def cloud_sprite(size,night):
    w,h=size
    layer=Image.new("RGBA",(w,h))
    d=ImageDraw.Draw(layer)
    col=(150,160,183,85) if night else (246,243,232,155)
    for x,y,r in [(.21,.61,.14),(.36,.43,.17),(.55,.39,.18),(.73,.55,.15),(.46,.62,.23)]:
        d.ellipse((w*(x-r),h*(y-r*.92),w*(x+r),h*(y+r*.92)),fill=col)
    return layer.filter(ImageFilter.GaussianBlur(7))

def layer_clouds(img,s,t):
    if s["weather_code"]==0 and s["cloud_cover"]<18: return
    night=not s["is_day"]
    for i,(x,y,w,h) in enumerate([(497,40,260,66),(700,79,298,82),(530,135,275,63),(810,20,170,49)]):
        # Two oscillating layers have different phases, creating continuous obvious drift.
        if i>=2 and s["cloud_cover"]<45: continue
        offset=75*math.sin(t+i*1.8)
        sprite=cloud_sprite((w,h),night)
        img.alpha_composite(sprite,(round(x+offset),round(y+5*math.cos(t+i))))
    if s["weather_code"] in (45,48):
        fog=Image.new("RGBA",(W,H))
        d=ImageDraw.Draw(fog)
        for i in range(5):
            yy=153+i*22
            x=35*math.sin(t+i)
            d.ellipse((x-50,yy-12,W+80,yy+20),fill=(213,224,231,28))
        img.alpha_composite(fog.filter(ImageFilter.GaussianBlur(12)))

def render_frame(s,index):
    theta=2*math.pi*index/FRAMES
    img=sky(s)
    d=ImageDraw.Draw(img)
    night=not s["is_day"]; code=s["weather_code"]
    # Visible twinkling stars plus one moving comet on night profiles.
    if night and code<=2:
        rng=random.Random(118)
        for i in range(38):
            x=rng.randint(560,948); y=rng.randint(12,166)
            r=1+(i%7==0)
            glow=.50+.5*math.sin(theta+i*1.19)
            c=blend((87,105,143),(232,235,245),glow)
            d.ellipse((x-r,y-r,x+r,y+r),fill=c)
        x=642+210*(.5+.5*math.sin(theta))
        y=35+23*math.cos(theta)
        d.line((x-22,y+8,x,y),fill=(140,177,224),width=2)
        d.ellipse((x-2,y-2,x+2,y+2),fill=(236,250,255))
    # Shaded celestial sphere with animated orbit.
    cx,cy=853,83
    glow=Image.new("RGBA",(W,H))
    gd=ImageDraw.Draw(glow)
    for r in range(85,30,-5):
        gd.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(161,189,255,9) if night else (255,209,126,14))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(17)))
    d=ImageDraw.Draw(img)
    moon=((154,168,186) if code>=3 else (229,230,218)) if night else ((214,194,159) if code>=3 else (255,218,123))
    for r in range(42,0,-1):
        c=blend((115,144,184) if night else (231,139,76),moon,1-r/52)
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=c)
    if night and code<=2:
        d.ellipse((832,61,846,73),fill=(176,192,209))
        d.ellipse((874,98,884,106),fill=(169,187,208))
        d.ellipse((837,98,849,109),fill=(184,197,210))
    # Orbit paths are intentionally high contrast and visibly animate.
    overlay=Image.new("RGBA",(W,H)); od=ImageDraw.Draw(overlay)
    pts=[(cx+105*math.cos(a)*.92-41*math.sin(a)*.39,
          cy+105*math.cos(a)*.39+41*math.sin(a)*.92) for a in [i*2*math.pi/120 for i in range(121)]]
    od.line(pts,fill=(180,224,237,116),width=2)
    bx,by=pts[index*120//FRAMES]
    od.ellipse((bx-9,by-9,bx+9,by+9),fill=(126,237,224,60))
    od.ellipse((bx-4,by-4,bx+4,by+4),fill=(202,255,244,255))
    img.alpha_composite(overlay)
    layer_clouds(img,s,theta)
    # Rain, snow and storm conditions change the background motion itself.
    precipitation=code in (51,53,55,56,57,61,63,65,66,67,80,81,82,95,96,99,71,73,75,77,85,86)
    if precipitation:
        particles=Image.new("RGBA",(W,H)); pd=ImageDraw.Draw(particles); rng=random.Random(701)
        snow=condition(code)=="Snow"
        for i in range(65 if snow else 110):
            x=520+rng.randrange(440); yy=rng.randrange(H)
            y=(yy+index*(5 if snow else 19))%H
            if snow: pd.ellipse((x-2,y-2,x+2,y+2),fill=(247,249,255,145))
            else: pd.line((x,y,x-7,y+16),fill=(181,220,240,110),width=2)
        img.alpha_composite(particles)
    # Original abstract skyline, not a reproduction of any specific building.
    d=ImageDraw.Draw(img)
    rng=random.Random(85)
    for i in range(20):
        x=490+i*25; bh=rng.randint(15,48)
        d.rectangle((x,H-bh,x+rng.randint(16,23),H),fill=(16,25,41))
        if night and i%3!=0:
            for j in range(1,3):
                d.rectangle((x+5,H-bh+6+j*7,x+8,H-bh+9+j*7),fill=(190,163,96))
    # Original isometric engineering workstation in the foreground.
    # The screen is a tilted plane with a real moving typing/terminal sequence.
    platform=Image.new("RGBA",(W,H)); pd=ImageDraw.Draw(platform)
    pd.polygon([(674,225),(790,183),(916,218),(799,259)],fill=(36,52,76,235))
    pd.polygon([(674,225),(799,259),(799,263),(674,237)],fill=(15,24,42,255))
    pd.polygon([(799,259),(916,218),(916,231),(799,263)],fill=(25,42,61,255))
    pd.line([(674,225),(790,183),(916,218),(799,259),(674,225)],fill=(119,180,202,190),width=2)
    # Laptop base, slanted keyboard, and dimensional screen bezel.
    pd.polygon([(705,204),(832,176),(884,207),(757,239)],fill=(18,28,45,255))
    pd.polygon([(705,204),(757,239),(884,207),(884,213),(757,246),(705,211)],fill=(10,18,32,255))
    pd.polygon([(704,201),(831,174),(884,205),(757,237)],fill=(70,91,111,255))
    pd.polygon([(718,204),(826,180),(858,200),(750,226)],fill=(30,43,63,255))
    for row in range(3):
        for col in range(8):
            x=727+col*12+row*9; y=204-col*2.6+row*7
            pd.polygon([(x,y),(x+8,y-2),(x+13,y+1),(x+5,y+3)],fill=(118,157,176,170))
    pd.polygon([(706,204),(701,130),(829,103),(832,176)],fill=(12,20,35,255))
    pd.polygon([(710,196),(706,134),(825,109),(828,171)],fill=(22,49,64,255))
    pd.line([(706,134),(825,109),(828,171),(710,196),(706,134)],fill=(143,224,214,225),width=2)
    # Visible looping code reveal. The lines are abstract decoration, not pretend metrics.
    for j,ln in enumerate((71,44,81,55,62)):
        ox=716+(j%2)*7; oy=144+j*9
        progress=.5+.5*math.sin(theta+j*.9)
        length=max(7,int(ln*(.4+.6*progress)))
        pd.line((ox,oy,ox+length,oy-length*.21),fill=((119,231,206,255) if j%2==0 else (181,163,255,255)),width=2)
    cursor_x=717+int(70*(.5+.5*math.sin(theta)))
    cursor_y=180-(cursor_x-717)*.21
    pd.line((cursor_x,cursor_y-4,cursor_x,cursor_y+3),fill=(236,255,247,255),width=2)
    img.alpha_composite(platform)
    # Entire banner has a true weather sky; the translucent scrim keeps text legible.
    mask=Image.new("RGBA",(W,H))
    md=ImageDraw.Draw(mask)
    for x in range(W):
        alpha=238 if x<400 else max(0,round(238*(1-(x-400)/280)))
        md.line((x,0,x,H),fill=(12,19,34,alpha))
    img.alpha_composite(mask)
    d=ImageDraw.Draw(img)
    d.text((34,22),"@aryanassit  /  ENGINEERING",font=font(14,mono=True),fill=(126,238,212))
    d.text((31,48),"Aryan Sharma",font=font(50,True),fill=(246,249,255),stroke_width=0)
    d.text((34,114),"Full-stack developer · Applied AI",font=font(23,True),fill=(235,242,250))
    d.text((35,153),"Web systems, intelligent interfaces, and Java DSA.",font=font(16),fill=(188,206,224))
    d.line((35,192,525,192),fill=(101,128,153),width=1)
    # Flowing accent along the divider, visible even when reduced weather animation.
    travel=int(145*(1+math.sin(theta)))
    for i in range(126):
        q=i/125
        color=blend((172,151,245),(101,235,206),q)
        d.line((35+travel+i,192,35+travel+i,193),fill=color,width=2)
    d.rounded_rectangle((34,211,529,249),radius=10,fill=(26,46,62),outline=(88,139,158),width=1)
    d.ellipse((47,224,57,234),fill=(119,237,205))
    temp=round(s["temperature_c"])
    d.text((67,219),f"Gurugram  ·  {temp}°C  ·  {condition(code)}",font=font(16,True),fill=(220,246,246))
    observed=dt.datetime.fromisoformat(s["observed_local"])
    stamp=observed.strftime("%d %b · %H:%M IST")
    d.rounded_rectangle((745,12,951,60),radius=9,fill=(17,31,47),outline=(76,115,140))
    d.text((940,24),stamp,font=font(12,mono=True),fill=(232,244,252),anchor="ra")
    d.text((940,45),"Open-Meteo",font=font(11),fill=(215,237,247),anchor="ra")
    # rounded mask not required: animated GIF supports reliable full-frame playback.
    return img.convert("RGB")

def render(snapshot):
    frames=[render_frame(snapshot,i) for i in range(FRAMES)]
    OUT.mkdir(parents=True,exist_ok=True)
    # Global palette sampled across the loop, with no dithering to avoid noisy deltas.
    palette=Image.new("RGB",(W,H*4))
    for i,idx in enumerate((0,12,24,36)): palette.paste(frames[idx],(0,i*H))
    palette=palette.quantize(colors=128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    indexed=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    target=OUT/"weather-banner.gif"; tmp=OUT/"weather-banner.tmp.gif"
    indexed[0].save(tmp,save_all=True,append_images=indexed[1:],duration=120,loop=0,optimize=True,disposal=1)
    tmp.replace(target)
    still=OUT/"weather-banner.png"
    frames[0].save(still,optimize=True)
    with Image.open(target) as test:
        if test.n_frames!=FRAMES or test.info.get("loop")!=0: raise ValueError("Incomplete animation")
    print(f"Weather animation: {FRAMES} frames; {target.stat().st_size:,} bytes; {condition(snapshot['weather_code'])} {snapshot['temperature_c']} C")

def main():
    old=json.loads(DATA.read_text()) if DATA.exists() else None
    try:
        current=fetch_weather()
        snapshot=select_snapshot(old,current)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        if not old: raise
        print("Weather fetch unavailable; retaining last verified snapshot:",exc)
        snapshot=old
    # If newly confirmed weather did not materially change, avoid meaningless bot commits.
    if old==snapshot and (OUT/"weather-banner.gif").exists() and (OUT/"weather-banner.png").exists() and os.getenv("FORCE_WEATHER_RENDER")!="1":
        print("Weather scene unchanged");return
    render(snapshot)
    DATA.write_text(json.dumps(snapshot,indent=2,sort_keys=True)+"\n")

if __name__=="__main__": main()
