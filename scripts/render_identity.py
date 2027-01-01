"""Personal profile artwork, using locally vendored Devicon tech marks."""
from pathlib import Path
from html import escape
import re
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parent.parent
ICONS=ROOT/"assets"/"devicons"
GROUPS=[
 ("Languages","violet",[("java","Java"),("python","Python"),("javascript","JavaScript"),("typescript","TypeScript"),("cplusplus","C++"),("custom-db","SQL")],"Java DSA · OOP"),
 ("Interface engineering","mint",[("react","React"),("nextjs","Next.js"),("html5","HTML5"),("css3","CSS3"),("tailwindcss","Tailwind")],"Recharts · Chart.js"),
 ("Backend & API","coral",[("fastapi","FastAPI"),("flask","Flask"),("custom-code","REST APIs"),("custom-lock","Auth")],"API design · authentication flows"),
 ("Data & storage","violet",[("mongodb","MongoDB"),("postgresql","PostgreSQL"),("mysql","MySQL"),("supabase","Supabase"),("sqlite","SQLite")],"SQLAlchemy"),
 ("Applied AI & ML","mint",[("tensorflow","TensorFlow"),("keras","Keras"),("opencv","OpenCV"),("pandas","Pandas"),("numpy","NumPy")],"FinBERT · LSTM · RAG · Gemini API · MediaPipe"),
 ("Dev workflow & cloud","coral",[("git","Git"),("github","GitHub"),("vscode","VS Code"),("postman","Postman"),("azure","Azure"),("vercel","Vercel")],"Actions · Linux/WSL · Render · AWS Fundamentals"),
]
PROJECTS=[
 ("mockstar","MockStar","AI interview practice","Next.js · Gemini API", "mint", "voice"),
 ("neurotrade","NeuroTrade AI","Financial ML dashboard","React · LSTM", "violet", "chart"),
 ("fintrack","FinTrack","Finance tracking & REST API","Flask · SQLite", "coral", "ledger"),
 ("portfolio","Portfolio","Technical case studies","Frontend · Engineering", "mint", "browser"),
]
LINKS=[
 ("portfolio","Portfolio","case studies","mint","browser"),
 ("resume","Résumé","PDF","violet","document"),
 ("linkedin","LinkedIn","network","mint","people"),
 ("leetcode","LeetCode","Java DSA","coral","code"),
 ("email","Email","contact","violet","mail"),
]

def icon(name,x,y,size):
    raw=(ICONS/f"{name}.svg").read_text()
    root=ET.fromstring(raw)
    for item in root.iter():
        tag=item.tag.split("}")[-1]
        if tag in {"script","foreignObject","image"}: raise ValueError("Unexpected active content")
        for key,val in item.attrib.items():
            if key.lower().startswith("on") or (key.split("}")[-1] in {"href","src"} and not val.startswith("#")):
                raise ValueError("Unexpected external resource")
    prefix="mark-"+name+"-"
    for id_ in re.findall(r'\bid="([^"]+)"',raw):
        raw=raw.replace(f'id="{id_}"',f'id="{prefix}{id_}"').replace(f'url(#{id_})',f'url(#{prefix}{id_})').replace(f'href="#{id_}"',f'href="#{prefix}{id_}"')
    # Nested vectors are local and self-contained, no external image embeds.
    return raw.replace("<svg",f'<svg x="{x}" y="{y}" width="{size}" height="{size}"',1)

def wash(t):
    return f'''<defs>
<linearGradient id="wash" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{t["wash"]}"/><stop offset=".45" stop-color="{t["bg"]}"/><stop offset="1" stop-color="{t["wash2"]}"/></linearGradient>
<linearGradient id="accent" x1="0" y1="0" x2="1" y2="0"><stop stop-color="{t["violet"]}"/><stop offset=".5" stop-color="{t["mint"]}"/><stop offset="1" stop-color="{t["coral"]}"/></linearGradient>
</defs>'''

def glyph(kind,x,y,c,size=26):
    shapes={
      "browser":'<rect x="2" y="4" width="24" height="20" rx="3"/><path d="M2 10h24M7 7h1M11 7h1M8 17l4-3-4-3M17 17h5"/>',
      "document":'<path d="M7 3h10l5 5v17H7zM17 3v6h5M10 14h9M10 19h9"/>',
      "people":'<circle cx="10" cy="8" r="4"/><path d="M3 24v-4q0-6 7-6t7 6v4m2-19q6 0 6 4t-5 4m0 3q6 1 6 7"/>',
      "code":'<path d="M11 5L3 14l8 9m6-18 8 9-8 9M15 3l-3 22"/>',
      "db":'<ellipse cx="14" cy="6" rx="10" ry="4"/><path d="M4 6v16c0 5 20 5 20 0V6M4 14c0 5 20 5 20 0"/>',
      "lock":'<rect x="5" y="12" width="18" height="13" rx="3"/><path d="M9 12V8a5 5 0 0 1 10 0v4M14 17v4"/>',
      "mail":'<rect x="2" y="6" width="24" height="16" rx="3"/><path d="m3 7 11 9L25 7"/>',
      "voice":'<path d="M3 14h3l3-7 4 14 4-16 4 9h4"/><circle cx="14" cy="14" r="13" opacity=".35"/>',
      "chart":'<path d="M3 4v20h23M5 20l5-7 5 3 5-10 5 4"/><circle cx="20" cy="6" r="2"/>',
      "ledger":'<rect x="4" y="3" width="20" height="22" rx="3"/><path d="M8 8h12M8 12h12M8 16h5M17 16h3M8 20h5M17 20h3"/>'
    }
    return f'<g transform="translate({x} {y}) scale({size/28})" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{shapes[kind]}</g>'

def brief(t,svg,txt):
    inner=wash(t)+f'<rect x="2" y="2" width="956" height="158" rx="16" fill="url(#wash)"/>'
    inner+=txt(27,35,"From interfaces to intelligent systems.",25,"",750)+txt(27,61,"I build React interfaces, connect APIs, and explore applied machine learning.",15,"muted",500)
    inner+=f'<path d="M28 78H930" stroke="{t["border"]}"/><path d="M28 78H208" stroke="url(#accent)" stroke-width="2"/>'
    fields=[(28,"EDUCATION","B.Tech · Computer Science","K.R. Mangalam University","violet"),(350,"ENGINEERING FOCUS","Full-stack + applied AI","Web systems · ML · backend","mint"),(674,"CREDENTIAL","Microsoft AZ-900","Azure Fundamentals certified","coral")]
    for i,(x,label,a,b,c) in enumerate(fields):
        if i:inner+=f'<path d="M{x-19} 91V145" stroke="{t["border"]}"/>'
        inner+=txt(x,99,label,10.5,"eyebrow",650,t[c])+txt(x,122,a,17,"",700)+txt(x,144,b,13,"muted",500)
    return svg(960,162,"Engineering profile", "B.Tech Computer Science at K.R. Mangalam University. Full-stack and applied AI. Microsoft Azure Fundamentals certified.",inner,t)

def atlas(t,svg,txt):
    inner=wash(t)+f'<rect x="2" y="2" width="956" height="533" rx="16" fill="url(#wash)"/>'
    inner+='''<style>
.mark-enter{animation:tool-rise .7s ease-out both;transform-box:fill-box;transform-origin:center;}
@keyframes tool-rise{from{opacity:.24;transform:translateY(8px)}to{opacity:1;transform:translateY(0)}}
@media(prefers-reduced-motion:reduce){.mark-enter{animation:none}}
</style>'''
    inner+=txt(28,36,"Engineering toolkit",27,"",750)+txt(28,59,"Languages, frameworks, and tooling used or studied.",15,"muted",500)
    inner+=txt(932,35,"TECH STACK",11,"eyebrow",650,t["mint"],anchor="end")
    inner+=f'<path d="M28 77H932" stroke="{t["border"]}"/><path d="M28 77H215" stroke="url(#accent)" stroke-width="2"/>'
    for i,(label,color,marks,extra) in enumerate(GROUPS):
        col=i%2; row=i//2; x=28+col*464; y=99+row*147
        if col:inner+=f'<path d="M481 {y-12}V{y+129}" stroke="{t["border"]}"/>'
        c=t[color]
        inner+=f'<circle cx="{x+7}" cy="{y-3}" r="5" fill="{c}"/>'+txt(x+20,y+3,label,19,"",700,c)
        count=len(marks)
        for j,(name,title) in enumerate(marks):
            cx=x+(35 if count==6 else 43)+j*(73 if count==6 else 88); cy=y+49
            inner+=f'<g class="mark-enter" style="animation-delay:{(i*4+j)*.055:.2f}s">'
            # Pale round background makes actual brand marks legible in both themes.
            inner+=f'<circle cx="{cx}" cy="{cy+2}" r="23" fill="{t["border"]}"/><circle cx="{cx}" cy="{cy}" r="22" fill="#edf2fa" stroke="{t["border"]}"/>'
            inner+=glyph(name.removeprefix("custom-"),cx-15,cy-15,"#215e70",30) if name.startswith("custom-") else icon(name,cx-15,cy-15,30)
            inner+=txt(cx,cy+36,title,12,"",650,anchor="middle")+'</g>'
        inner+=txt(x+4,y+111,extra,13,"muted",500)
        if row<2:inner+=f'<path d="M{x} {y+130}H{x+438}" stroke="{t["border"]}" opacity=".8"/>'
    desc="; ".join(label+": "+", ".join(title for _,title in marks)+", "+extra for label,_,marks,extra in GROUPS)
    return svg(960,537,"Engineering toolkit",desc,inner,t)

def project(t,svg,txt,entry):
    slug,name,desc,tech,color,kind=entry;c=t[color]
    inner=wash(t)+f'<rect x="2" y="2" width="474" height="108" rx="15" fill="url(#wash)"/>'
    inner+=f'<rect x="16" y="15" width="68" height="81" rx="12" fill="{t["surface"]}" stroke="{t["border"]}"/><path d="M26 86L74 26" stroke="{c}" opacity=".2"/>'
    inner+=glyph(kind,31,36,c,38)
    inner+=txt(99,34,name,23,"",750)+txt(99,57,desc,15,"muted",500)+txt(99,84,tech,13,"mono",600,c)
    inner+=f'<path d="M441 23h14v14m0-14-16 16" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round"/>'
    return svg(478,112,name,f"{name}: {desc}. {tech}. Open the repository.",inner,t)

def link(t,svg,txt,entry):
    slug,name,sub,color,kind=entry;c=t[color]
    inner=wash(t)+f'<rect x="2" y="2" width="185" height="61" rx="12" fill="url(#wash)"/>'
    inner+=glyph(kind,11,18,c,27)+txt(48,27,name,17,"",700)+txt(48,45,sub,12,"muted",500)
    inner+=f'<path d="M166 12h11v11m0-11-12 12" fill="none" stroke="{c}" stroke-width="1.7" stroke-linecap="round"/>'
    return svg(189,65,name,f"{name}: {sub}",inner,t)

def generate(t,svg,txt):
    out={"brief":brief(t,svg,txt),"atlas":atlas(t,svg,txt)}
    for project_entry in PROJECTS: out["build-"+project_entry[0]]=project(t,svg,txt,project_entry)
    for link_entry in LINKS: out["contact-"+link_entry[0]]=link(t,svg,txt,link_entry)
    return out
