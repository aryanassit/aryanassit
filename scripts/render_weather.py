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
W,H=960,246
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
    return (s["weather_code"],s["is_day"],s["cloud_cover"]//20)

def select_snapshot(old,new):
    if not old: return new
    age=dt.datetime.fromisoformat(new["observed_local"])-dt.datetime.fromisoformat(old["observed_local"])
    if age.total_seconds()<0: return old
    if important(old)!=important(new): return new
    return old

def font(size,bold=False,mono=False):
    name="DejaVuSansMono.ttf" if mono else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")
    try: return ImageFont.truetype(FONT+name,size)
    except OSError: return ImageFont.load_default(size=size)

def blend(a,b,t):
    return tuple(round(x+(y-x)*t) for x,y in zip(a,b))

def ambient_palette(s):
    """Weather controls a subdued ambient color palette, never visible labels."""
    rain=condition(s["weather_code"]) in ("Rain","Drizzle","Thunderstorm","Snow")
    if s["is_day"]:
        return ((17,31,55),(37,72,99),(32,92,104)) if not rain else ((17,24,45),(37,46,73),(46,65,89))
    if rain: return ((9,15,32),(28,34,66),(29,66,87))
    if s["weather_code"] in (45,48) or s["cloud_cover"]>=60:
        return ((10,16,29),(31,39,66),(20,58,68))
    return ((8,15,30),(32,30,68),(13,65,69))

def atmosphere(s,theta):
    top,center,edge=ambient_palette(s)
    img=Image.new("RGB",(W//4,(H+3)//4))
    # Rounded, moving pools of light; no pictorial moon, skyline, weather badge or timestamp.
    px=img.load()
    x0=740
    y0=100
    for j in range(img.height):
        for i in range(img.width):
            x,y=i*4,j*4
            g=math.exp(-(((x-x0)/278)**2+((y-y0)/154)**2))
            h=.68*math.exp(-(((x-960)/208)**2+((y-231)/133)**2))
            c=blend(blend(top,center,g),edge,h)
            px[i,j]=c
    return img.resize((W,H),Image.Resampling.BICUBIC).convert("RGBA")

def rotate(p,ax,ay,az):
    x,y,z=p
    y,z=y*math.cos(ax)-z*math.sin(ax), y*math.sin(ax)+z*math.cos(ax)
    x,z=x*math.cos(ay)+z*math.sin(ay), -x*math.sin(ay)+z*math.cos(ay)
    return x*math.cos(az)-y*math.sin(az),x*math.sin(az)+y*math.cos(az),z

def sculpture(img,theta):
    # Procedural true 3D torus: projected and depth sorted on each animation frame.
    # The broad ribbon catches a moving highlight; no imported or copied artwork.
    cx,cy=780,132
    ss=2
    x0,y0=568,-2
    layer=Image.new("RGBA",(390*ss,268*ss))
    d=ImageDraw.Draw(layer)
    outer,minor=86,28
    U,V=64,16
    ax=.75+.37*math.sin(theta)
    ay=.30+.68*math.cos(theta)
    az=-.26+.24*math.sin(theta+.7)
    def point(u,v):
        p=((outer+minor*math.cos(v))*math.cos(u),
           (outer+minor*math.cos(v))*math.sin(u),
           minor*math.sin(v))
        return rotate(p,ax,ay,az)
    def project(p):
        x,y,z=p
        k=420/(420-z)
        return ((cx+x*k-x0)*ss,(cy+y*k-y0)*ss)
    mesh=[[point(i*2*math.pi/U,j*2*math.pi/V) for j in range(V)] for i in range(U)]
    faces=[]
    for i in range(U):
        for j in range(V):
            u=(i+.5)*2*math.pi/U; v=(j+.5)*2*math.pi/V
            points=[mesh[i][j],mesh[(i+1)%U][j],mesh[(i+1)%U][(j+1)%V],mesh[i][(j+1)%V]]
            depth=sum(p[2] for p in points)/4
            n=rotate((math.cos(u)*math.cos(v),math.sin(u)*math.cos(v),math.sin(v)),ax,ay,az)
            diffuse=max(0,min(1,.42*n[0]-.60*n[1]+.68*n[2]))
            wave=.5+.5*math.sin(u-theta+.8)
            base=blend((91,87,220),(51,219,196),wave)
            tone=blend((22,32,71),base,.22+.78*diffuse)
            glint=max(0,n[2]*.73-n[1]*.63+n[0]*.25)**9
            tone=blend(tone,(226,250,252),min(.78,glint*.67))
            faces.append((depth,[project(p) for p in points],tone))
    # Subtle glow trails behind the form.
    halo=Image.new("RGBA",layer.size); hd=ImageDraw.Draw(halo)
    for depth,pts,c in sorted(faces,key=lambda f:f[0]):
        hd.polygon(pts,fill=(*c,75))
    img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(20)).resize((390,268),Image.Resampling.LANCZOS),(x0,0))
    # Orbit curves are original decoration, animated by an obvious travelling highlight.
    orbit=[]
    for k in range(161):
        a=2*math.pi*k/160
        ox=144*math.cos(a); oy=57*math.sin(a)
        x=ox*math.cos(-.30)-oy*math.sin(-.30)
        y=ox*math.sin(-.30)+oy*math.cos(-.30)
        orbit.append(((cx+x-x0)*ss,(cy+y-y0)*ss))
    d.line(orbit,fill=(112,177,202,76),width=ss)
    for depth,pts,c in sorted(faces,key=lambda f:f[0]):
        d.polygon(pts,fill=(*c,255))
        # fine structural edges, deliberately different from the reference's pixel grid.
        d.line([pts[0],pts[1]],fill=(*blend(c,(175,219,239),.23),255),width=1)
    i=round(theta/(2*math.pi)*160)%160
    for q in range(15,0,-1):
        x,y=orbit[(i-q)%160]
        r=max(1,4-q*.20)*ss
        d.ellipse((x-r,y-r,x+r,y+r),fill=(133,237,217,round(14+12*(15-q))))
    x,y=orbit[i];r=4*ss
    d.ellipse((x-r,y-r,x+r,y+r),fill=(204,255,244,255))
    img.alpha_composite(layer.resize((390,268),Image.Resampling.LANCZOS),(x0,0))

def render_frame(s,index):
    theta=2*math.pi*index/FRAMES
    img=atmosphere(s,theta)
    # Atmospheric weather texture is abstract and subtle. Nothing here reads as a forecast.
    tint=Image.new("RGBA",(W,H))
    td=ImageDraw.Draw(tint)
    rng=random.Random(219)
    density=16+s["cloud_cover"]//9
    wet=condition(s["weather_code"]) in ("Rain","Drizzle","Thunderstorm")
    for i in range(density):
        bx=rng.randint(605,949); by=rng.randint(8,H-10)
        offset=8*math.sin(theta+i*.8)
        brightness=round(18+32*(.5+.5*math.sin(theta+i)))
        if wet:
            td.line((bx+offset,by,bx+offset-4,by+12),fill=(153,208,234,brightness),width=1)
        else:
            td.ellipse((bx+offset,by,bx+offset+1.8,by+1.8),fill=(155,218,229,brightness))
    img.alpha_composite(tint)
    sculpture(img,theta)
    # Clean left-side typography: one title and one informative developer positioning line.
    d=ImageDraw.Draw(img)
    d.text((35,39),"@aryanassit",font=font(15,mono=True),fill=(145,203,207))
    # A luminance sweep through actual text pixels; the name is always fully readable.
    mask=Image.new("L",(W,H));md=ImageDraw.Draw(mask)
    md.text((32,70),"Aryan Sharma",font=font(57,True),fill=255)
    paint=Image.new("RGB",(W,H));pd=ImageDraw.Draw(paint)
    sweep=33+480*(.5+.5*math.sin(theta))
    for x in range(W):
        highlight=math.exp(-((x-sweep)/75)**2)
        c=blend((238,242,251),(148,248,221),highlight*.80)
        pd.line((x,0,x,H),fill=c)
    img.paste(paint,(0,0),mask)
    d=ImageDraw.Draw(img)
    d.text((36,151),"Full-stack developer  ·  Applied AI  ·  Java DSA",font=font(19,True),fill=(207,221,235))
    # Single kinetic accent beneath the name. No status badges or filler.
    d.line((36,204,542,204),fill=(59,77,99),width=1)
    travel=36+355*(.5+.5*math.sin(theta))
    for i in range(115):
        t=i/114
        c=blend((139,121,240),(102,230,204),t)
        d.line((travel+i,204,travel+i,205),fill=c,width=2)
    # Crisp corners and a fine frame integrate with the profile's existing artwork.
    d.rounded_rectangle((0,0,W-1,H-1),radius=17,outline=(52,70,87),width=1)
    return img.convert("RGB")

def render(snapshot):
    frames=[render_frame(snapshot,i) for i in range(FRAMES)]
    OUT.mkdir(parents=True,exist_ok=True)
    # Global palette sampled across the loop, with no dithering to avoid noisy deltas.
    palette=Image.new("RGB",(W,H*4))
    for i,idx in enumerate((0,12,24,36)): palette.paste(frames[idx],(0,i*H))
    palette=palette.quantize(colors=144,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    indexed=[f.quantize(palette=palette,dither=Image.Dither.NONE) for f in frames]
    target=OUT/"weather-banner.gif"; tmp=OUT/"weather-banner.tmp.gif"
    indexed[0].save(tmp,save_all=True,append_images=indexed[1:],duration=120,loop=0,optimize=True,disposal=1)
    tmp.replace(target)
    still=OUT/"weather-banner.png"
    frames[0].save(still,optimize=True)
    with Image.open(target) as test:
        if test.n_frames!=FRAMES or test.info.get("loop")!=0: raise ValueError("Incomplete animation")
    print(f"Ambient identity animation: {FRAMES} frames; {target.stat().st_size:,} bytes; {condition(snapshot['weather_code'])} {snapshot['temperature_c']} C")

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
