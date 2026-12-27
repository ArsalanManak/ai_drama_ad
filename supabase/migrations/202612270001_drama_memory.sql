-- Apply once to a Supabase project. No users, sample data or keys are seeded.
begin;
create schema if not exists extensions;
create extension if not exists vector with schema extensions;
grant usage on schema extensions to authenticated;
set local search_path = pg_catalog, extensions, public;
create schema drama_private;
revoke all on schema drama_private from public, anon;
grant usage on schema drama_private to authenticated;

-- Append-only, versioned project snapshots. Large media stays in object storage.
create table drama_private.checkpoints (
    owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
    project text not null check (length(trim(project)) > 0),
    revision integer not null check (revision > 0),
    payload jsonb not null check (jsonb_typeof(payload) = 'object'),
    saved_at timestamptz not null default now(),
    primary key (owner_id, project, revision)
);
alter table drama_private.checkpoints enable row level security;
create policy checkpoint_owner on drama_private.checkpoints to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
revoke all on drama_private.checkpoints from public, anon, authenticated;
grant select, insert on drama_private.checkpoints to authenticated;

-- Separate source evidence from its disposable retrieval index.
create table drama_private.documents (
    owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
    project text not null check (length(trim(project)) > 0),
    kind text not null check (kind in ('guide','experience','lesson')),
    model text not null check (length(trim(model)) > 0),
    doc_id text not null check (length(trim(doc_id)) > 0),
    source_version text not null,
    body text not null check (length(trim(body)) > 0),
    encoder text,
    embedding vector(384),
    terms tsvector generated always as (to_tsvector('english'::regconfig,body)) stored,
    check ((embedding is null) = (encoder is null)),
    primary key (owner_id,project,model,kind,doc_id)
);
alter table drama_private.documents enable row level security;
create policy document_owner on drama_private.documents to authenticated
    using (owner_id = (select auth.uid())) with check (owner_id = (select auth.uid()));
revoke all on drama_private.documents from public, anon, authenticated;
grant select, insert, delete on drama_private.documents to authenticated;
create index drama_terms on drama_private.documents using gin(terms);

create function public.drama_checkpoint(p_project text, p_revision integer, p_payload jsonb)
returns integer language plpgsql security invoker set search_path = '' as $$
begin
    if p_revision <> 1 + coalesce((select max(revision) from drama_private.checkpoints
          where project = p_project and owner_id = auth.uid()), 0) then
        raise exception 'Stale checkpoint revision';
    end if;
    if nullif(p_payload->>'script_version','') is null or
       (p_revision > 1 and p_payload->>'script_version' is distinct from
           (select payload->>'script_version' from drama_private.checkpoints
            where owner_id = auth.uid() and project = p_project and revision = p_revision-1)) then
        raise exception 'Missing or changed script version';
    end if;
    insert into drama_private.checkpoints(project,revision,payload)
        values(p_project,p_revision,p_payload);
    return p_revision;
end $$;

create function public.drama_restore(p_project text, p_revision integer default null)
returns jsonb language sql stable security invoker set search_path = '' as $$
    select jsonb_build_object('revision',revision,'payload',payload)
    from drama_private.checkpoints where owner_id = auth.uid() and project = p_project
      and (p_revision is null or revision = p_revision)
    order by revision desc limit 1
$$;

-- Replace precisely one owner's project/model index atomically, including retired lessons.
create function public.drama_reindex(p_project text, p_model text, p_docs jsonb)
returns integer language plpgsql security invoker set search_path = pg_catalog, extensions, public as $$
declare n integer;
begin
    if jsonb_typeof(p_docs) is distinct from 'array' or jsonb_array_length(p_docs) = 0 then
        raise exception 'Expected nonempty index';
    end if;
    perform pg_advisory_xact_lock(hashtextextended(auth.uid()::text || p_project || p_model, 0));
    delete from drama_private.documents
    where owner_id = auth.uid() and project = p_project and model = p_model;
    insert into drama_private.documents(project,model,kind,doc_id,source_version,body,encoder,embedding)
    select p_project,p_model,d->>'kind',d->>'id',d->>'version',d->>'body',
           d->>'encoder',(d->>'embedding')::vector(384)
    from jsonb_array_elements(p_docs) d;
    get diagnostics n = row_count;
    return n;
end $$;

-- Exact cosine distance over the scoped corpus keeps recall predictable on small accounts.
create function public.drama_search(p_project text, p_model text, p_query text,
    p_vector jsonb default null, p_encoder text default null, p_limit integer default 5)
returns table(kind text, id text, version text, body text, score double precision)
language sql stable security invoker set search_path = pg_catalog, extensions, public as $$
    with candidates as not materialized (
        select d.* from drama_private.documents d
        where d.owner_id = auth.uid() and d.project = p_project and d.model = p_model
    ), lexical as (
        select c.kind, c.doc_id,
            row_number() over (order by ts_rank_cd(c.terms,q) desc,c.kind,c.doc_id) r
        from candidates c, websearch_to_tsquery('english', p_query) q
        where c.terms @@ q order by r limit 40
    ), semantic as (
        select c.kind, c.doc_id,
            row_number() over (order by c.embedding <=> (p_vector::text)::vector(384),c.kind,c.doc_id) r
        from candidates c
        where p_vector is not null and c.encoder = p_encoder and c.embedding is not null
        order by r limit 40
    )
    select c.kind,c.doc_id,c.source_version,c.body,
        coalesce(1.0::float8/(60+l.r),0) + coalesce(1.0::float8/(60+s.r),0) as score
    from candidates c
    left join lexical l using(kind, doc_id)
    left join semantic s using(kind, doc_id)
    where l.r is not null or s.r is not null
    order by score desc, c.kind, c.doc_id limit greatest(1,least(coalesce(p_limit,5),10))
$$;

revoke execute on function public.drama_checkpoint(text,integer,jsonb),
    public.drama_restore(text,integer), public.drama_reindex(text,text,jsonb),
    public.drama_search(text,text,text,jsonb,text,integer) from public, anon;
grant execute on function public.drama_checkpoint(text,integer,jsonb),
    public.drama_restore(text,integer), public.drama_reindex(text,text,jsonb),
    public.drama_search(text,text,text,jsonb,text,integer) to authenticated;
commit;
