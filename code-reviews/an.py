import duckdb
c=duckdb.connect(); q=lambda s:c.execute(s).fetchall()
def show(h,s): print("\n##",h); [print("  ",*r,sep=" | ") for r in q(s)]
c.execute("""create macro ai(u,ut) as ut='Bot' and regexp_matches(lower(u),'copilot|coderabbit|codex|gemini|cursor|cubic|devin|greptile|claude|sourcery|ellipsis|qodo|codium|graphite-app|korbit|bito|kilo');
create view r as select * from 'aidev/w_pr_reviews.parquet'; create view i as select * from 'aidev/w_pr_review_comments.parquet'; create view m as select * from 'aidev/w_pr_comments.parquet'; create view p as select * from 'aidev/w_pull_request.parquet';""")
show("1 inline comments that start a thread: who, n, median visible words, median all words, p90","select case when ai(u,ut) then 'AI' when ut='User' then 'human acct' else 'other bot' end k,count(*),median(vw),median(aw),quantile_cont(vw,.9) from i where parent is null and vw>0 group by 1")
show("1b by AI reviewer","select u,count(*),median(vw),median(aw) from i where parent is null and vw>0 and ai(u,ut) group by 1 having count(*)>500 order by 2 desc")
show("2 same reviewer over time (quarter, reviewer, n, inline median, )","select date_trunc('quarter',cast(ts as timestamp))::date,u,count(*),median(vw),median(aw) from i where parent is null and vw>0 and u in ('Copilot','coderabbitai[bot]','cursor[bot]','gemini-code-assist[bot]','greptile-apps[bot]','chatgpt-codex-connector[bot]') group by 1,2 having count(*)>200 order by 2,1")
show("2b humans over time","select date_trunc('quarter',cast(ts as timestamp))::date,count(*),median(vw),avg(vw) from i where parent is null and vw>0 and ut='User' group by 1 having count(*)>200 order by 1")
show("2c PR description by agent, quarter","select agent,date_trunc('quarter',cast(ts as timestamp))::date,count(*),median(vw),median(aw) from p group by 1,2 having count(*)>500 order by 1,2")
c.execute("""create table rr as with w as (select rid,sum(vw) iv,count(*) n from i group by 1)
select r.pr_id,r.u,ai(r.u,r.ut) a,r.ut,r.ts,r.vw+coalesce(w.iv,0) tot,coalesce(w.n,0) n,row_number() over(partition by r.pr_id,r.u order by r.ts) rd,count(*) over(partition by r.pr_id,r.u) mx from r left join w on w.rid=r.rid where r.vw+coalesce(w.iv,0)>0""")
show("3 rounds: same AI reviewer, same PR, exactly those with >=5 rounds: round,n,median words,mean,mean findings","select rd,count(*),median(tot),round(avg(tot)),round(avg(n),2) from rr where a and mx>=5 and rd<=5 group by 1 order by 1")
show("3b by reviewer","select u,rd,count(*),median(tot),round(avg(tot)) from rr where a and mx>=5 and rd in (1,2,3,5) group by 1,2 having count(*)>150 order by 1,2")
show("4 inline replies: replier -> thread starter, n, median words of reply","select case when ai(x.u,x.ut) then 'AI' when x.ut='User' then 'human acct' else 'bot' end||' -> '||case when ai(y.u,y.ut) then 'AI' when y.ut='User' then 'human acct' else 'bot' end k,count(*),median(x.vw),median(y.vw) from i x join i y on x.parent=y.id where x.vw>0 group by 1 order by 2 desc")
show("4b AI answering a different AI","select x.u,y.u,count(*),median(x.vw) from i x join i y on x.parent=y.id where ai(x.u,x.ut) and ai(y.u,y.ut) and x.u<>y.u group by 1,2 order by 3 desc limit 10")
show("5 per PR with any AI review: PRs, median words in all discussion, AI share of words, share PRs with no human-account words",
"""with d as (select pr_id,ai(u,ut) a,ut,vw from m union all select pr_id,a,ut,tot from rr), g as (select pr_id,sum(vw) t,sum(vw) filter(a) av,coalesce(sum(vw) filter(ut='User'),0) h from d group by 1)
select count(*),median(t),sum(av)/sum(t),avg((h=0)::int),quantile_cont(t,.9),max(t) from g where av>0""")
