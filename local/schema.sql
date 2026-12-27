-- Run as database administrator through psql in a dedicated local database.
\set ON_ERROR_STOP on
\getenv app_password DRAMA_PASSWORD
begin;
create extension if not exists vector;
select 'create role drama_app login' where not exists
    (select from pg_roles where rolname='drama_app') \gexec
alter role drama_app password :'app_password';
revoke create on schema public from public;
create schema if not exists drama;
grant usage on schema drama to drama_app;

create table if not exists drama.runs (
    owner text not null, project text not null, revision integer not null check (revision > 0),
    payload jsonb not null, saved_at timestamptz default now(),
    primary key (owner,project,revision)
);
create table if not exists drama.edges (
    owner text not null, project text not null, revision integer not null,
    clip text not null, source text not null, asset text not null, take text,
    primary key (owner,project,revision,clip,source,asset),
    foreign key (owner,project,revision) references drama.runs
);
create table if not exists drama.events (
    seq bigint generated always as identity primary key,
    owner text not null, kind text not null check (kind in ('experience','decision','preference')),
    data jsonb not null, saved_at timestamptz default now()
);
create unique index if not exists experience_id on drama.events(owner,(data->>'id'))
    where kind='experience';
create index if not exists event_scope on drama.events
    (owner,kind,(data->>'model'),(data->>'project'),(data->>'problem'));
create table if not exists drama.documents (
    owner text not null, project text not null, model text not null,
    kind text not null, id text not null, version text not null, body text not null,
    encoder text, embedding vector(384),
    terms tsvector generated always as (to_tsvector('english'::regconfig,body)) stored,
    primary key(owner,project,model,kind,id)
);
create index if not exists local_terms on drama.documents using gin(terms);
create table if not exists drama.index_state (
    owner text not null, project text not null, model text not null,
    generation text not null, encoder text,
    primary key(owner,project,model)
);
do $$
declare t text;
begin
    foreach t in array array['events','runs','edges','documents','index_state'] loop
        execute format('alter table drama.%I enable row level security', t);
        execute format('drop policy if exists own_rows on drama.%I', t);
        execute format('create policy own_rows on drama.%I to drama_app
            using (owner = current_setting(''drama.owner'',true))
            with check (owner = current_setting(''drama.owner'',true))', t);
    end loop;
end $$;
grant select,insert on drama.events,drama.runs,drama.edges to drama_app;
grant select,insert,update,delete on drama.documents,drama.index_state to drama_app;
commit;
