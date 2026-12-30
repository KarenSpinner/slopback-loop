"""Build the four Slopback Loop charts as PNGs. Usage: python3 build.py   (needs Google Chrome and Pillow)"""
import os,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
here=os.path.dirname(os.path.abspath(__file__)); TEAL,GRAY="#5BA3A8","#54534e"
CSS=open(f"{here}/style.css").read()
CSS+="""body{margin:0;background:#fcfcfb;color:var(--ink);font-family:var(--sans)}figure{margin:0;padding:40px 48px 30px;width:1200px;box-sizing:border-box}
.k{font-size:15px;font-weight:600;letter-spacing:.08em;color:var(--ink-3);margin:0 0 10px}h2{font-family:var(--serif);font-weight:600;font-size:34px;line-height:1.2;margin:0 0 8px}
.s{font-size:20px;line-height:1.4;color:var(--ink-2);margin:0 0 16px;max-width:1010px}.l{display:flex;gap:26px;font-size:18px;color:var(--ink-2);margin:0 0 14px}.l span{display:flex;align-items:center;gap:9px}
.l i{width:14px;height:14px;border-radius:3px}.l i.n{width:22px;height:4px}.f{font-size:16px;line-height:1.4;color:var(--ink-3);margin:16px 0 0;max-width:1010px}svg{display:block}svg text{font-family:var(--sans);font-size:17px;fill:#52514e}svg .b{font-weight:600;fill:#0b0b0b;font-size:18px}"""
T=lambda x,y,s,c="",a="start",e="":f'<text x="{x}" y="{y}" class="{c}" text-anchor="{a}" {e}>{s}</text>'
Ln=lambda x1,y1,x2,y2,c="#e6e5df":f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}"/>'
def bar(x,y,w,h,c,first=True,last=True):
    r=4 if last else 0
    return f'<path fill="{c}" d="M{x} {y}h{w-r}q{r} 0 {r} {r}v{h-2*r}q0 {r} {-r} {r}h{-(w-r)}z"/>'
def line(p,c): return f'<polyline points="{" ".join(f"{a:.1f},{b:.1f}" for a,b in p)}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
dot=lambda x,y,c:f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{c}" stroke="#fcfcfb" stroke-width="2"/>'
def leg(items,n=""): return '<div class="l">'+"".join(f'<span><i class="{n}" style="background:{c}"></i>{t}</span>' for c,t in items)+"</div>"
def fig(k,h,s,l,svg,H,f): return f'<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@500;600&display=swap"><style>{CSS}</style><figure><p class="k">FINDING {k}</p><h2>{h}</h2><p class="s">{s}</p>{l}<svg width="1104" height="{H}">{svg}</svg><p class="f">{f}</p></figure>'
C={}
# 1: replies to a plain request
v="";y=8
for name,a,b,n in(("Claude",107,0,107),("Gemini",63,9,72)):
    v+=T(0,y+16,name,"b")+T(0,y+37,f"{n} replies"); W=960; wa=W*a/n-(2 if b else 0)
    v+=bar(130,y,wa,40,GRAY,last=not b)+T(146,y+26,f"{a}","b",e='style="fill:#fff"')
    if b: v+=bar(130+wa+2,y,W*b/n,40,TEAL)+T(130+wa+18,y+26,f"{b}","b")
    y+=72
C["chart-1-never-done"]=fig(1,"No reply ever came back without changes","I asked two AIs for feedback on drafts of three articles, 179 times in all. Every reply suggested changes, even when it called the draft ready to publish.",leg([(GRAY,"Asked for changes"),(TEAL,"Called it ready, then suggested changes anyway")]),v,140,"Claude Sonnet 5.6 and Gemini 4 Neon, December 2026. Bars show each AI’s replies as a share of its total. “Ready” means the reply clearly said the draft could be published, not that it was close.")
# 2: loops still running
X=lambda r:60+r*110; Y=lambda p:20+(100-p)*3.0; v=""
for p in(0,25,50,75,100): v+=Ln(60,Y(p),940,Y(p),"#d7d6cf" if p==0 else "#e6e5df")+T(48,Y(p)+6,f"{p}%",a="end")
for r in range(9): v+=T(X(r),Y(0)+28,"Start" if r==0 else r,a="middle")
g=[(X(r),Y(100)) for r in range(9)]; t=[(X(r),Y(100*n/18)) for r,n in enumerate((18,18,12,4,1,1))]
v+=line(g,GRAY)+line(t,TEAL)+"".join(dot(*p,GRAY) for p in g[2:])+"".join(dot(*p,TEAL) for p in t[1:])
v+=T(X(8)+16,Y(100)-2,"Plain request","b")+T(X(8)+16,Y(100)+20,"13 of 13")
v+=T(X(2)+14,Y(66.7)+2,"12 of 18","b")+T(X(3)+12,Y(22.2)-10,"4 of 18","b")+T(X(5)+14,Y(5.6)-12,"Told it could stop: 1 of 18","b")+T(X(4),Y(0)+56,"Rounds of feedback",a="middle")
C["chart-2-permission"]=fig(2,"One sentence ended almost every loop","Share of feedback loops still running after each round. The added sentence was “If it’s ready to publish as it is, say so and stop.”",leg([(GRAY,"Plain request for feedback"),(TEAL,"Same request, plus permission to stop")],"n"),v,390,"Both AIs, three articles. Plain loops: 13. Loops with permission to stop: 18, limited to five rounds (15 loops) or 10 (three). A loop ended when the AI said the draft was ready and suggested no changes.")
# 3: words per draft
S=[("Old business article","1,617 words at the start","1,100 to 1,250 after eight rounds",[(GRAY,[1617,1180,1168,1169,1163,1126,1217,1260,1250]),(GRAY,[1617,1190,1149,1100,1140,1183,1166,1176,1179]),(TEAL,[1617,1030,758,773,853,1013,1114,1018,1109]),(TEAL,[1617,1014,1057,910,995,1099,1135,1192,1193]),(TEAL,[1617,1006,1002,876,941,934,1069,1101,1100])]),
("White paper","1,681 words at the start","2,262 to 2,619 after eight rounds",[(GRAY,[1681,1407,1441,1578,1731,1939,2219,2335,2312]),(GRAY,[1681,1520,1460,1612,1838,2036,2196,2183,2262]),(TEAL,[1681,1188,1359,1449,1559,1887,2158,2447,2619]),(TEAL,[1681,1206,1644,1930,2135,2392,2372,2312,2419])]),
("Newsletter essay","1,864 words at the start","1,030 to 1,307 after eight rounds",[(GRAY,[1864,1675,1358,1229,1221,1201,1204,1188,1219]),(GRAY,[1864,1630,1476,1357,1331,1331,1329,1295,1307]),(TEAL,[1864,1184,1011,1135,1074,1082,1054,985,1030]),(TEAL,[1864,1319,1173,1240,1386,1219,1167,1139,1238])])]
v="";Y=lambda w:90+(3000-w)*.105
for i,(n,a,b,ls) in enumerate(S):
    x0=62+i*355; v+=T(x0,18,n,"b")+T(x0,42,a)+T(x0,64,b)
    for w in(0,1000,2000,3000): v+=Ln(x0,Y(w),x0+300,Y(w),"#d7d6cf" if w==0 else "#e6e5df")+(T(x0-10,Y(w)+6,f"{w:,}",a="end") if i==0 else "")
    for r in(0,2,4,6,8): v+=T(x0+r*37.5,Y(0)+26,"Start" if r==0 else r,a="middle")
    for c,l in ls: p=[(x0+r*37.5,Y(w)) for r,w in enumerate(l)]; v+=line(p,c)+dot(*p[-1],c)
C["chart-3-length"]=fig(3,"The AIs cut every article, then built one back up","Words in the article after each round of plain feedback and revision. Each line is one loop.",leg([(TEAL,"Claude"),(GRAY,"Gemini")],"n"),v,445,"The horizontal axis shows rounds of feedback. The three Claude loops on the old business article ran for 10 rounds; the first eight are shown.")
# 4: code review
v="";y=0
for h,rs in(("Pull requests reviewed five or more times that never got a clean review",(("Copilot",54.2,"54%"),("CodeRabbit",48.8,"49%"))),("Clean reviews followed by another review, where the bot then found something",(("Copilot",59.9,"60%"),("CodeRabbit",54.0,"54%")))):
    v+=T(0,y+20,h,"b"); y+=38
    for n,p,l in rs: v+=T(0,y+17,n)+bar(130,y,p*8.6,24,TEAL)+T(130+p*8.6+12,y+18,l,"b"); y+=36
    y+=20
C["chart-4-code-review"]=fig(4,"AI code reviewers keep finding something, too","How often two review bots reported at least one issue on GitHub pull requests written by AI. A clean review is one where the bot reported none.","",v,y-14,"Never clean: 513 pull requests for Copilot and 929 for CodeRabbit. Followed by another review: 743 and 2,026. Counts only reviews that state a number of issues. The code may have changed between reviews. Source: AIDev dataset, pull requests through March 2026.")
def shoot(n):
    h=f"{here}/{n}.html"; os.makedirs(f"{here}/png",exist_ok=True); o=f"{here}/png/{n}.png"; open(h,"w").write(C[n])
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2","--window-size=1200,1100","--virtual-time-budget=6000",f"--user-data-dir={tempfile.gettempdir()}/slopback-chrome-{n}",f"--screenshot={o}","file://"+h.replace(" ","%20")],check=True,capture_output=True,timeout=60)
    os.remove(h); im=Image.open(o).convert("RGB"); bg=im.getpixel((2,im.height-2)); px=im.load(); b=im.height-1
    while all(px[x,b]==bg for x in range(0,im.width,7)): b-=1
    im=im.crop((0,0,im.width,min(im.height,b+60))); im.save(o,optimize=True); return n,im.size,os.path.getsize(o)
with ThreadPoolExecutor(4) as ex: print(*ex.map(shoot,C),sep="\n")
