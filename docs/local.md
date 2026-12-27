# Local production memory

PostgreSQL is the primary store once configured. One instance holds checkpoint revisions, clip dependencies, feedback, preferences, decisions, full-text indexes and optional 384-dimensional vectors. Media stays on disk. No Supabase account or remote API key is needed.

## Start on Windows

Use an isolated Python 3.12 environment and Docker Desktop with Linux containers and Compose v2 running. From the repository root in PowerShell, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-local.txt -r requirements-search.txt
.\.venv\Scripts\python.exe -m drama local up
.\.venv\Scripts\python.exe -m drama local status
```

For subsequent commands, use the same interpreter wherever the instructions say `python`. On macOS or Linux use `python3.12 -m venv .venv` and `.venv/bin/python`. The search dependencies are optional for keyword-only work.

Startup creates random credentials in ignored `private/local.env`, starts PostgreSQL on 127.0.0.1 port 55432, applies [the local schema](../local/schema.sql) and starts backups. Status should show drama_app, a pgvector version and drama.runs. Use `python -m drama local stop` to stop both services without deleting the volume. Run `local up` again to resume. Keep the same checkout and credentials. The Compose project name is ai-drama-ad, shared by checkouts on the same Docker host.

This setup assumes one trusted local operator. The app uses a restricted database role and transaction-scoped profile filters. A person with the shared database credentials can select another profile. Separate untrusted users at the OS and database level. Never commit configuration, private logs, dumps, model weights or media.

## Existing work

Before setup, commands use local SQLite and JSONL. After setup, a connection failure stops the command. There is no automatic fallback or dual writing. To import an existing file profile once, before creating any PostgreSQL records for it, run

```sh
python -m drama import-files myprofile
```

This reads the profile's experiences, decisions and SQLite revisions in one transaction. The PostgreSQL profile must be empty. The old files remain in place. Check the latest revision and evidence counts before continuing. Set DRAMA_BACKEND to files only when deliberately working with that separate file history. Supabase operations still require an explicit cloud flag.

## Try a fictional project

Use a fresh profile for this example. Save revision one and record the trial only once.

```sh
python -m drama save demo spare-key examples/project.json examples/checkpoint.json --revision 1
python -m drama record demo examples/experience.json
python -m drama preference demo examples/preference.json
python -m drama graph demo spare-key 1.2
python -m drama context demo spare-key demo "window" --clip 1.2 --budget 2400
python -m drama search demo spare-key demo "the character suddenly looks much older" --vectors
python -m drama metrics demo spare-key demo
```

The graph shows the required handoff from 1.1 to 1.2 and the next handoff to 2. A null take means a dependency has no recorded borrowed take. The window query should surface the fictional producer's lighting preference. The semantic example should retrieve repair/identity. The first vector request downloads the BGE model if needed. Set DRAMA_MODEL_CACHE to a private persistent directory. After caching, set HF_HUB_OFFLINE to 1 for offline use. Omit `--vectors` to skip the model entirely.

## Personalization and learning

- Use the [preference example](../examples/preference.json) for an explicit producer choice. Project scope is the default. Personal scope carries the preference across that profile's projects for the same model. Keep client details in project scope. Use the same ID, scope and model for revisions. Record a revoke decision to withdraw the preference. Previous versions remain in the event log.
- Treat preferences and approved lessons as guidance. Keep the locked script, mandatory rules and current brief in force. If instructions conflict, ask the producer in a pop-up before applying the affected rule.
- Log one experience per attempt, including failures. Use [lesson review](production.md#approve-or-revoke-a-lesson) to validate, approve or withdraw a lesson.
- Use `python -m drama search demo spare-key demo "wardrobe drift" --limit 3` for keyword search. An exact route key returns its full text. Other queries return up to ten 600-character excerpts. Consult the full source before using a result.
- File mode rebuilds a SQLite FTS5 index per query. PostgreSQL keeps an index per profile, project and model. Changes to guides and relevant records trigger a refresh that reuses unchanged vectors. To rebuild, run `python -m drama reindex demo spare-key demo --vectors`.
- Hybrid search combines up to 40 keyword and 40 matching-encoder cosine results by adding `1 / (60 + rank)` for each match. Keyword parsing differs between engines.
- Context selects up to ten search hits, prioritizing relevant preferences, reviewed lessons, guides and then raw evidence. Clip edges come first except for exact route lookups. The budget limits serialized characters, including metadata, from 512 to 12000. The omitted count covers rows left out of this shortlist. Retrieve the full guide separately. Context is advisory and may be incomplete.

## Connect an agent over stdio

Launch the server from the repository root with the virtual environment's Python. Configure the MCP client to use the full executable path, working directory and arguments below, substituting your own profile, project and model. Use an absolute path for the working directory. No HTTP listener is needed.

```json
{
  "mcpServers": {
    "drama": {
      "command": "C:/path/to/ai_drama_ad/.venv/Scripts/python.exe",
      "cwd": "C:/path/to/ai_drama_ad",
      "args": ["-m", "drama.mcp_server", "demo", "spare-key", "demo"]
    }
  }
}
```

Append `--vectors` to enable semantic retrieval. The server offers context, guide, outcomes, progress, handoff and advice. Use the exact production model name to retrieve a managed run. The process arguments fix its scope. It can refresh a disposable index but has no tools for approving work, editing evidence, rendering or running arbitrary SQL. A connected agent may transmit returned context to its model provider. Only connect a client authorized for that data.

## Backup and recovery

The backup service writes a private PostgreSQL archive on startup and every 24 hours while running. It excludes rebuildable search data. Monitor free space and keep a separate protected copy of the archives, credentials and media. The service never prunes backups. Inspect the backup container logs for failures. To create a backup immediately and test a trusted archive, substitute its printed filename below.

```sh
python -m drama local backup
python -m drama local recover drama-YYYYMMDDTHHMMSSZ-XXXXXXXX.dump
```

Recovery creates a separate database and prints its name. It never replaces the live database. In PowerShell set `$env:DRAMA_DATABASE` to that name, then run status, restore and search to verify the recovered records. The first search rebuilds the index. Remove the override with `Remove-Item Env:DRAMA_DATABASE`. Scheduled backups always target the original drama database. Only restore archives you trust.

## Native PostgreSQL and tests

For a dedicated local PostgreSQL 17 cluster with pgvector installed, create a database named drama. Set DRAMA_PASSWORD to a fresh strong password and apply `psql -X -d drama -f local/schema.sql` as the cluster administrator. This creates or updates the drama_app role and its password. Set DRAMA_BACKEND to postgres and DRAMA_PORT to the local port. The client always connects to loopback. Docker lifecycle commands are for the Compose installation only. For native backups use PostgreSQL's pg_dump and pg_restore or run [backup.sh](../local/backup.sh) with BACKUP_DIR and the PostgreSQL connection environment configured.

Run `python -m unittest discover -s tests` for file mode. On a disposable local database, set DRAMA_TEST_POSTGRES to 1 to also exercise app permissions, profile isolation, legacy import, context, vector reuse, learning and a real MCP client. These tests write fictional data under unique profiles.

## Optional Supabase adapter

Skip this section for local production. To test the [migration](../supabase/migrations/202612270001_drama_memory.sql) offline after installing dependencies, use Node.js and npm. These checks run PostgreSQL and pgvector in PGlite with simulated Auth roles.

```sh
npm ci --ignore-scripts --prefix tests/postgres
node tests/postgres/check.mjs
```

For a real embedding check, install the search dependencies, create the ignored `private` directory and choose a new filename.

```sh
python tests/postgres/fixture.py private/demo-vectors.json
node tests/postgres/check.mjs private/demo-vectors.json
```

Only deploy with explicit authorization. Review the migration against a clean staging project with Auth and pgvector. Apply it once and keep `drama_private` outside exposed schemas. Verify login, token expiry, REST access, user isolation and backup recovery before using client data.

Use `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` and a signed-in user's `SUPABASE_ACCESS_TOKEN`. Keep privileged keys out of the CLI. Check both the authenticated cloud identity and local profile before uploading.

- `save --cloud` sends the full project, script and state. `restore --cloud` reads the independent cloud revision history.
- `python -m drama reindex demo spare-key demo --cloud --vectors` replaces the scoped cloud index with guide text, evidence excerpts, approved lessons and embeddings. Review the data first. Omit `--vectors` for keyword search.
- Add `--cloud --vectors` to search that index. Refresh after changes and revocations. The CLI hides remote lessons without matching active local decisions, but old excerpts remain in storage until the next rebuild. Keep the source journal and decisions backed up locally.
