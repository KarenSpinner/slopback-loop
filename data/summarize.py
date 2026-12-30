"""Recompute the article's numbers from replies.csv and draft-lengths.csv. Usage: python3 summarize.py"""
import csv,os,statistics as st
here=os.path.dirname(os.path.abspath(__file__)); rd=lambda n:list(csv.DictReader(open(f"{here}/{n}")))
R=rd("replies.csv"); D=rd("draft-lengths.csv"); n=lambda rs,v:sum(r["verdict"]==v for r in rs)
plain=[r for r in R if r["request"]=="plain"]
print("Plain requests:",len(plain),"| no changes suggested:",n(plain,"A"))
for ai in("Claude","Gemini"):
    x=[r for r in plain if r["ai"]==ai]; print(f"  {ai}: {len(x)} replies, {sum(r['clearly_ready']=='yes' for r in x)} clearly said ready but suggested changes anyway (Claude's looser sort: {n(x,'B')}), median {st.median(int(r['reply_words']) for r in x):g} words")
def loops(req):
    L={}
    for r in R:
        if r["check"]=="loop" and r["request"]==req: L.setdefault((r["test"],r["article"],r["ai"],r["loop"]),[]).append((int(r["round"]),r["verdict"],int(r["reply_words"])))
    return {k:sorted(v) for k,v in L.items()}
P,S=loops("plain"),loops("permission")
print("Plain loops:",len(P),"| ended:",sum(v[-1][1]=="A" for v in P.values()))
end=[v[-1][0] if v[-1][1]=="A" else 99 for v in S.values()]
print("Loops with permission to stop:",len(S),"| still running after rounds 1 to 5:",[sum(e>k for e in end) for k in range(1,6)])
for name in("approved draft, plain request","plain-loop draft, permission added"):
    x=[r for r in R if r["check"]==name]; print(f"{name}: {n(x,'A')} of {len(x)} called ready with no changes")
x=[r for r in R if r["check"].startswith("plain-loop") and r["verdict"]!="A"]; print("  not called ready, by rounds completed:",sorted(int(r["round"]) for r in x))
x=[r for r in R if r["planted_error"]]; print("Planted errors caught:",sum(r["error_caught"]=="yes" for r in x),"of",len(x))
for ai in("Claude","Gemini"): print(f"Words of feedback in the first eight rounds, {ai}:",sorted(sum(w for r,_,w in v if r<=8) for k,v in P.items() if k[2]==ai))
for a in("business article","white paper","essay"):
    g={}
    for d in D:
        if d["article"]==a and d["request"]=="plain": g.setdefault((d["test"],d["ai"],d["loop"]),{})[int(d["rounds_completed"])]=int(d["draft_words"])
    print(f"{a}: {next(iter(g.values()))[0]} words at the start, {sorted(v[8] for v in g.values())} after eight rounds")
