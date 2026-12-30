# Is "say so and stop" a rubber stamp? Swap the two questions on the same drafts, and plant errors to see if it still catches them.
import sys; sys.argv=["first_test.py","none"]
import re,pathlib
src=pathlib.Path("first_test.py").read_text(); exec(src[:src.index('smoke=sys.argv')])
import json
g=lambda n:json.loads((OUT/(n+".json")).read_text())["text"]
WORD,TYPO,STAT="customer","custoner","40"   # change these: a lowercase term in your article, a misspelling of it, and a percentage it uses (raised by 100 to plant an error)
assert TYPO.lower()!=WORD.lower()
def last_draft(x):
    fs=sorted(OUT.glob(f"maystop_run{x}_r*_revise.json")); return json.loads(fs[-1].read_text())["text"] if fs else fixed
jobs=[]
for x in (1,2,3):
    for r in (1,2,5,9):
        if (OUT/f"normal_run{x}_r{r:02d}_revise.json").exists(): jobs.append((f"swap_stop_on_normal_run{x}_after{r}",STOP,g(f"normal_run{x}_r{r:02d}_revise")))
    d=last_draft(x)   # the draft the AI approved, if this loop ended
    for k in (1,2): jobs.append((f"swap_ask_on_maystop_run{x}_{k}",ASK,d))
    n=d.lower().count(WORD); bad=re.sub(WORD,TYPO,d,flags=re.I)
    a,b=re.subn(rf"\b{STAT}( percent|%)",f"1{STAT}\\1",bad); assert n,f"'{WORD}' is not in this draft; pick another WORD"; print("run",x,"planted typos",n,f"planted 1{STAT}%",b)
    for k in (1,2): jobs.append((f"planted_run{x}_{k}",STOP,a))
    jobs.append((f"stop_on_asis_{x}",STOP,asis))
def go(j):
    t,v=feedback(*j); return j[0],v,words(t),TYPO in t.lower(),"1"+STAT in t,t[:230].replace("\n"," ")
with ThreadPoolExecutor(14) as ex:
    for r in ex.map(go,jobs): print(*r,sep=" | ")
print(f"${st['spent']:.2f}")
