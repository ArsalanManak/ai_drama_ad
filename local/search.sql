with eligible as not materialized (
    select * from drama.documents
    where owner=%(owner)s and project=%(project)s and model=%(model)s
), words as (
    select kind,id,row_number() over (order by ts_rank_cd(terms,q) desc,kind,id) as position
    from eligible, websearch_to_tsquery('english',%(query)s) q
    where terms @@ q order by position limit 40
), vectors as (
    select kind,id,row_number() over (order by embedding <=> %(vector)s::vector,kind,id) as position
    from eligible where encoder=%(encoder)s and embedding is not null
    order by position limit 40
), ranks as (
    select * from words union all select * from vectors
)
select d.kind,d.id,d.version,left(d.body,600) as body,r.score
from (select kind,id,sum(1.0::float8/(60+position)) as score from ranks group by kind,id) r
join eligible d using(kind,id)
order by r.score desc, d.kind,d.id limit %(limit)s
