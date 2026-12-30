# Run order: download pr_reviews, pr_review_comments, pr_comments, pull_request (.parquet) from
# https://huggingface.co/datasets/hao-li/AIDev into ./aidev (we used version 5, from the main branch in December 2026), pip install duckdb, prep.py once per table, then an.py, an2.py, zero.py
import duckdb,sys
t=sys.argv[1]; c=duckdb.connect(); c.execute("set threads=4; set memory_limit='5GB'")
R=lambda x,p,r=" ":f"regexp_replace({x},'{p}','{r}','gs')"
base=R(R("coalesce(body,'')","<!--.*?-->"),"```.*?```")
strip=lambda x:R(R(R(x,"<[^>]*>"),"\\]\\([^)]*\\)","] "),"https?://\\S+")
W=lambda x:f"len(regexp_extract_all({x},'[A-Za-z0-9][A-Za-z0-9''_./-]*'))"
allw=W(strip(base)); vis=W(strip(R(R(base,"<details[^>]*>.*</details>"),"<details.*$")))
extra={"pr_reviews":'pr_id,pull_request_review_id rid,"user" u,user_type ut,state,submitted_at ts,id',
"pr_review_comments":'pull_request_review_id rid,"user" u,user_type ut,created_at ts,id,try_cast(in_reply_to_id as bigint) parent,pull_request_url url,path',
"pr_comments":'pr_id,"user" u,user_type ut,created_at ts,id',"pull_request":'id pr_id,"user" u,agent,created_at ts,merged_at,repo_url,html_url'}[t]
c.execute(f"copy (select distinct {extra},{vis} vw,{allw} aw,length(body) ch from 'aidev/{t}.parquet') to 'aidev/w_{t}.parquet'")
print(t,c.execute(f"select count(*),median(vw),median(aw) from 'aidev/w_{t}.parquet'").fetchall())
