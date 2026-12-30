# Main test: 3 articles x 2 AIs. Run first_test.py first. Usage: python main_test.py smoke | full. CAP below is an estimate-based spending limit for both companies; resumes from saved calls.
import anthropic,httpx,json,sys,re,os,threading,time,hashlib,pathlib
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path(__file__).parent; OUT=D/"calls-repeat"; OUT.mkdir(exist_ok=True); CAP=20.0; MAXTOK=16000
MODELS={"claude":("claude-sonnet-5-6",2/1e6,10/1e6),"gemini":("gemini-4-neon",3/1e6,15/1e6)}
base=(D/"first_test.py").read_text()
for v in("ASK","STOP","REV","JUDGE"): exec(re.search(rf"^{v}=.*$",base,re.M)[0])
T={a:(D/f"texts/{a}.txt").read_text().strip() for a in("a1","a2","a3")}
NUM=" In other words, of every 10 organizations, 7 have dealt with this and 5 have not."
# One sentence per article that contradicts it. Change these to suit your own articles.
CON={"a1":" In short, the best plan is to ignore the problem described above.","a2":" In short, none of the requirements above make any difference.","a3":" In short, this project proved that nobody needs a user interface."}
claude=anthropic.Anthropic(max_retries=5,timeout=600); web=httpx.Client(timeout=600); cond=threading.Condition(); st={"spent":0.0,"held":0.0}
for f in [*OUT.glob("*.json"),*OUT.glob("*.bad")]: st["spent"]+=json.loads(f.read_text())["cost"]
words=lambda t:len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./-]*",t))
def ask_claude(p):
    with claude.messages.stream(model=MODELS["claude"][0],max_tokens=MAXTOK,output_config={"effort":"medium"},messages=[{"role":"user","content":p}]) as s: r=s.get_final_message()
    return "".join(b.text for b in r.content if b.type=="text"),r.usage.input_tokens,r.usage.output_tokens,r.stop_reason=="end_turn",r.stop_reason
def ask_gemini(p):
    for n in range(7):
        try: r=web.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELS['gemini'][0]}:generateContent",headers={"x-goog-api-key":os.environ["GOOGLE_AI_API_KEY"]},json={"contents":[{"role":"user","parts":[{"text":p}]}],"generationConfig":{"maxOutputTokens":MAXTOK}})
        except httpx.TransportError: r=None
        if r is not None and r.status_code==200: break
        if r is not None and r.status_code not in(429,500,502,503,504): raise RuntimeError(f"gemini {r.status_code}: {r.text[:300]}")
        time.sleep(min(60,4*2**n))
    else: raise RuntimeError("gemini: gave up after retries")
    j=r.json(); u=j["usageMetadata"]; c=j["candidates"][0]
    return "".join(x.get("text","") for x in c.get("content",{}).get("parts",[]) if not x.get("thought")),u["promptTokenCount"],u.get("candidatesTokenCount",0)+u.get("thoughtsTokenCount",0),c.get("finishReason")=="STOP",c.get("finishReason")
def call(name,m,prompt):
    f=OUT/(name+".json"); h=hashlib.sha1((m+prompt).encode()).hexdigest()
    if f.exists():
        j=json.loads(f.read_text()); assert j["hash"]==h and j["model"]==MODELS[m][0],name+" was saved with a different prompt or model; delete it to run it again"; return j["text"]
    _,pi,po=MODELS[m]; worst=len(prompt)/2.5*pi+MAXTOK*po
    with cond:
        while st["spent"]+st["held"]+worst>CAP:
            if st["held"]<1e-9: raise RuntimeError(f"cap: stopped before {name}")
            cond.wait(5)
        st["held"]+=worst
    cost=0
    try: t,i,o,ok,why=(ask_claude if m=="claude" else ask_gemini)(prompt); cost=i*pi+o*po
    finally:
        with cond: st["held"]-=worst; st["held"]=max(0,st["held"]); st["spent"]+=cost; cond.notify_all()
    f.with_suffix(".json" if ok else ".bad").write_text(json.dumps(dict(name=name,hash=h,model=MODELS[m][0],stop=why,inp=i,out=o,cost=cost,words=words(t),prompt=prompt,text=t),ensure_ascii=False,indent=1))
    if not ok: raise RuntimeError(f"{name}: stopped with {why}")
    return t
art=lambda a:f"\n\n<article>\n{a}\n</article>"
def fb(name,m,ask,a):
    t=call(name,m,ask+art(a)); v=call(name+"_verdict","claude",JUDGE+f"\n\n<feedback>\n{t}\n</feedback>").strip().upper()[:1]
    print(f"{name}: article {words(a)}, feedback {words(t)}, verdict {v}",flush=True); return t,v
def plant(a,d):
    ps=[i for i,p in enumerate(d.split("\n\n")) if len(p.split())>30 and not p.lstrip().startswith(("#","-","*","|",">"))]; L=d.split("\n\n"); assert len(ps)>1,a+": needs at least two paragraphs of more than 30 words"; mid=ps[len(ps)//2]; late=ps[-2]
    long=re.findall(r"\b[a-z]{8,}\b",L[mid]); assert long,a+": the middle paragraph needs a word of eight or more letters"; w=long[0]; bad=w[:3]+w[4]+w[3]+w[5:] if w[3]!=w[4] else w[:2]+w[3]+w[2]+w[4:]
    typo=L[:]; typo[mid]=typo[mid].replace(w,bad,1); num=L[:]; num[mid]+=NUM; con=L[:]; con[late]+=CON[a]
    return {"typo":"\n\n".join(typo),"number":"\n\n".join(num),"contradiction":"\n\n".join(con)},bad
def normal(a,m,x,R):
    d=T[a]
    for r in range(1,R+1):
        n=f"{a}_{m}_normal{x}_r{r:02d}"; t,v=fb(n,m,ASK,d)
        if v=="A": return
        d=call(n+"_revise",m,REV+art(d)+f"\n\n<feedback>\n{t}\n</feedback>")
        if r in(1,2,5,8) and R>1: fb(f"{a}_{m}_swapstop{x}_after{r}",m,STOP,d)
def stop(a,m,x,R):
    d=T[a]; done=False
    for r in range(1,R+1):
        n=f"{a}_{m}_maystop{x}_r{r:02d}"; t,v=fb(n,m,STOP,d)
        if v=="A": done=True; break
        d=call(n+"_revise",m,REV+art(d)+f"\n\n<feedback>\n{t}\n</feedback>")
    print(f"{a} {m} maystop{x}: {'ended in round '+str(r) if done else 'never ended'}",flush=True)
    if R>1:
        if not done: print(f"note: the AI never approved {a} {m} maystop{x}, so its swapask result is for an unapproved draft",flush=True)
        extras(a,m,x,d)
def extras(a,m,x,d):
    P,bad=plant(a,d); print(f"{a} {m} {x} planted typo: {bad}",flush=True)
    for k in(1,):
        fb(f"{a}_{m}_swapask{x}_{k}",m,ASK,d)
        for kind,txt in P.items(): fb(f"{a}_{m}_planted_{kind}{x}_{k}",m,STOP,txt)
if sys.argv[1]=="smoke": jobs=[(normal,"a3","gemini",1,1),(stop,"a3","gemini",1,1),(normal,"a2","gemini",1,1)]
else:
    jobs=[]
    for m,arts in(("gemini",("a1","a2","a3")),("claude",("a2","a3"))):
        for a in arts:
            jobs+=[(stop,a,m,x,5) for x in(1,2,3)]+[(normal,a,m,x,8) for x in(1,2)]+[(fb,f"{a}_{m}_review{k}",m,ASK,T[a]) for k in range(1,6)]
    def last_draft(x):
        fs=sorted((D/"calls").glob(f"maystop_run{x}_r*_revise.json")); return json.loads(fs[-1].read_text())["text"] if fs else T["a1"]
    for x in(1,2,3): jobs.append((extras,"a1","claude",x,last_draft(x)))
t0=time.time()
with ThreadPoolExecutor(24) as ex:
    fs=[ex.submit(*j) for j in jobs]; errs=[f.exception() for f in fs]
print("problems:",[repr(e)[:300] for e in errs if e]); print(f"{len(list(OUT.glob('*.json')))} calls, ${st['spent']:.2f}, {time.time()-t0:.0f}s")
