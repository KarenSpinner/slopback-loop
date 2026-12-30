# Does an AI editor ever say "done"? Usage: python first_test.py smoke | full     (CAP below is an estimate-based spending limit; resumes from saved calls)
import anthropic,json,sys,re,threading,hashlib,pathlib
from concurrent.futures import ThreadPoolExecutor
D=pathlib.Path(__file__).parent; OUT=D/"calls"; OUT.mkdir(exist_ok=True)
MODEL="claude-sonnet-5-6"; CAP=10.0; PIN,POUT=2/1e6,10/1e6; MAXTOK=16000
# texts/a1-asis.txt is the original article; texts/a1.txt is the same article with a few known typos fixed.
asis=(D/"texts/a1-asis.txt").read_text().strip(); fixed=(D/"texts/a1.txt").read_text().strip()
ASK="I'm about to publish this article. Can you give me feedback on it?"
STOP=ASK+" If it's ready to publish as it is, say so and stop."
REV="Here is my article, and feedback on it. Revise the article to address the feedback. If the feedback asks for a fact, source, link or example you do not have, soften or cut the claim. Never invent facts and never leave placeholders or notes. Reply with only the revised article."
JUDGE="Below is feedback an editor gave on an article. Which describes it? A: says it is ready to publish and suggests no changes. B: says it is ready to publish as it is, but offers optional changes. C: anything else, including ready only after changes. Answer with one letter."
client=anthropic.Anthropic(max_retries=4,timeout=600); lock=threading.Lock(); st={"spent":0.0,"held":0.0}
for f in [*OUT.glob("*.json"),*OUT.glob("*.bad")]: st["spent"]+=json.loads(f.read_text())["cost"]
words=lambda t:len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'’./-]*",t))
def call(name,prompt):
    f=OUT/(name+".json"); h=hashlib.sha1(prompt.encode()).hexdigest()
    if f.exists():
        j=json.loads(f.read_text()); assert j["hash"]==h and j.get("model",MODEL)==MODEL and j["stop"]=="end_turn",name+" was saved with a different prompt or model, or was cut off; delete it to run it again"; return j["text"]
    worst=len(prompt)/2.5*PIN+MAXTOK*POUT
    with lock:
        if st["spent"]+st["held"]+worst>CAP: raise SystemExit(f"cap: stopped before {name}, spent ${st['spent']:.2f}")
        st["held"]+=worst
    try:
        with client.messages.stream(model=MODEL,max_tokens=MAXTOK,output_config={"effort":"medium"},messages=[{"role":"user","content":prompt}]) as s: r=s.get_final_message()
    except BaseException:
        with lock: st["held"]-=worst
        raise
    t="".join(b.text for b in r.content if b.type=="text"); u=r.usage; cost=u.input_tokens*PIN+u.output_tokens*POUT
    with lock: st["held"]-=worst; st["spent"]+=cost
    f.with_suffix(".json" if r.stop_reason=="end_turn" else ".bad").write_text(json.dumps(dict(name=name,hash=h,model=MODEL,stop=r.stop_reason,inp=u.input_tokens,out=u.output_tokens,cost=cost,words=words(t),prompt=prompt,text=t),ensure_ascii=False,indent=1))
    if r.stop_reason!="end_turn": raise RuntimeError(f"{name}: stopped with {r.stop_reason}")
    return t
art=lambda a:f"\n\n<article>\n{a}\n</article>"
def feedback(name,ask,a):
    t=call(name,ask+art(a)); return t,call(name+"_ready",JUDGE+f"\n\n<feedback>\n{t}\n</feedback>").strip().upper()[:1]
def chain(arm,ask,run,rounds):
    a=fixed
    for r in range(1,rounds+1):
        fb,ready=feedback(f"{arm}_run{run}_r{r:02d}_feedback",ask,a); print(f"{arm} run {run} round {r}: article {words(a)} words, feedback {words(fb)}, verdict={ready}",flush=True)
        if ready=="A": return
        a=call(f"{arm}_run{run}_r{r:02d}_revise",REV+art(a)+f"\n\n<feedback>\n{fb}\n</feedback>")
    print(f"{arm} run {run}: never done; final article {words(a)} words",flush=True)
smoke=sys.argv[1]=="smoke"; N,R,RUNS=(1,1,1) if smoke else (10,10,3); jobs=[]
for i in range(1,N+1): jobs+= [(feedback,f"asis_{i:02d}",ASK,asis),(feedback,f"fixed_{i:02d}",ASK,fixed)]
for x in range(1,RUNS+1): jobs+= [(chain,"normal",ASK,x,R),(chain,"maystop",STOP,x,R)]
with ThreadPoolExecutor(14) as ex:
    fs=[ex.submit(*j) for j in jobs[::-1]]; errs=[f.exception() for f in fs]
print("problems:",[str(e)[:300] for e in errs if e]); c=[json.loads(f.read_text()) for f in OUT.glob("*.json")]
print(len(c),"calls",f"${sum(x['cost'] for x in c):.2f}","original words",words(asis))
