import duckdb
c=duckdb.connect(); q=lambda s:c.execute(s).fetchall()
def show(h,s): print("\n##",h); [print("  ",*r,sep=" | ") for r in q(s)]
c.execute(r"""create table z as with b as (select distinct id,pr_id,"user" u,submitted_at ts,body from 'aidev/pr_reviews.parquet' where "user" in ('copilot-pull-request-reviewer[bot]','coderabbitai[bot]','cursor[bot]'))
select *,case when u like 'copilot%' then case when regexp_matches(body,'generated no (new )?comments') then 0 else try_cast(regexp_extract(body,'generated (\d+) (new )?comments?',1) as int) end
 when u like 'coderabbit%' then try_cast(regexp_extract(body,'Actionable comments posted: ?(\d+)',1) as int)
 else case when regexp_matches(body,'found no (new )?issues') then 0 else try_cast(regexp_extract(body,'found (\d+) (new |potential |total )*issue',1) as int) end end n from b""")
show("coverage: reviews, with a stated count, zero share, median","select u,count(*),count(n),avg((n=0)::int),median(n) from z group by 1")
for r in q("select u,left(regexp_replace(body,'\\s+',' ','g'),160),count(*) from z where n is null and length(body)>0 group by 1,2 qualify row_number() over(partition by u order by count(*) desc)<=4"): print("  uncounted",*r,sep=" | ")
c.execute("create table k as select *,row_number() over(partition by pr_id,u order by ts,id) rd,count(*) over(partition by pr_id,u) mx from z where n is not null")
show("zero share by round, all PRs","select u,least(rd,6) r,count(*),round(avg((n=0)::int),3),round(avg(n),2) from k group by 1,2 order by 1,2")
show("same PRs with >=5 counted rounds","select u,rd,count(*),round(avg((n=0)::int),3),round(avg(n),2) from k where mx>=5 and rd<=5 group by 1,2 order by 1,2")
show("PRs with >=5 rounds: share that never got a clean review","select u,count(*),avg((mn>0)::int) from (select u,pr_id,min(n) mn from k where mx>=5 group by 1,2) group by 1")
show("round right after a clean review: found something again?","select u,count(*),avg((nx>0)::int) from (select u,n,lead(n) over(partition by pr_id,u order by rd) nx from k) where n=0 and nx is not null group by 1")
