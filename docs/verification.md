# Verification and memory

Start with [Local production memory](local.md) for PostgreSQL, pgvector, backups and MCP. Run commands from the repository root. These examples use the fictional spare-key project. Keep scripts, access tokens, media, checkpoints, private indexes and evidence outside Git. Use an access-controlled workspace and back up the private folder separately. Each local owner folder assumes one trusted writer.

## Save and resume

```sh
python -m drama save demo spare-key examples/project.json examples/checkpoint.json --revision 1
python -m drama restore demo spare-key
python -m drama restore demo spare-key --revision 1
```

The first command saves the project and state in local PostgreSQL when configured. In file mode it uses `private/demo/runs.sqlite`. Increment the revision by one per save. A stale revision fails. Restore prints the selected revision without overwriting files. Use its `payload.project` and `payload.state` as the two inputs to resume. Reconcile jobs with the provider first.

- Use a new project ID for a changed script ledger, including approved pronunciation fields.
- Include `"borrowed": {"1.1": "demo-a"}` on a started 1.2 to identify the selected source take. Include every dependency from the plan. Keep asset IDs and frame hashes in the private register. The check compares take IDs only.
- Keep repair entries in order and retain their original values. A running job must be reconciled before replacing it. Never resubmit from an old snapshot.
- Optional project field `credit_budget` requires nonnegative `credits` on every listed state entry and each repair. Enter the original cost or reservation on the clip and incremental costs on repairs. A snapshot above budget fails. This checks recorded totals only. Reconcile charges separately before spending.

## Inspect a render

Install FFmpeg with ffprobe on PATH. Use a trusted local clip. Omit both speech options for a technical scan.

```sh
python -m drama evaluate examples/project.json examples/dialogue.json private/demo/take.mp4 --sheet private/demo/check.jpg
python -m drama evaluate examples/project.json examples/dialogue.json private/demo/take.mp4 --words private/demo/words.json
```

The sheet is a new JPEG with 12 samples in reading order. The report gives duration, orientation, aspect warnings, audio peak, likely cuts, black intervals and static starts. Check differences against the intended edit. Camera motion and deliberate holds can mislead the detectors.

Supply a JSON array of word times in seconds, for example `[{"word":"You","start":1.2,"end":1.45}]`. Include all words. The comparator ignores case and punctuation, checks order against canonical or approved spoken text and flags speech inside either one-second margin. A tail under 1.5 seconds gets an advisory if the minimum is met.

For local automatic transcription use a Python environment and a local faster-whisper CTranslate2 model directory with its tokenizer and weights.

```sh
python -m pip install -r requirements-speech.txt
python -m drama evaluate examples/project.json examples/dialogue.json private/demo/take.mp4 --whisper private/models/whisper
```

Check the full take at normal speed. Confirm word timing, natural sound, pronunciation, lip sync, identity, hands, product details, color and continuity. Findings cannot approve a take, spend credits or modify a checkpoint.

## Find relevant context

```sh
python -m drama search demo spare-key demo repair/identity
python -m drama search demo spare-key demo "wardrobe drift" --limit 3
python -m pip install -r requirements-search.txt
python -m drama search demo spare-key demo "the character suddenly looks much older" --vectors
```

Exact keys return the full local route. In file mode keyword search uses SQLite FTS5 in memory. The optional vector path downloads BAAI/bge-small-en-v1.5 on first use and embeds locally. Set DRAMA_MODEL_CACHE to choose its cache directory. File mode rebuilds this small corpus per call. Local PostgreSQL keeps a persistent index. PostgreSQL uses English full-text search and pgvector. Both combine up to 40 results per ranking using reciprocal rank fusion, adding 1 / (60 + rank) for each match. Only the selected encoder participates in cosine ranking. Keyword parsing and ordering can differ between engines.

Search returns up to ten excerpts of 600 characters each. Consult the full source before applying advice. Keep mandatory rules active. Experiences include failures and unreviewed observations. Personal evidence can appear in other projects of the same owner and model.

## Learn from outcomes

```sh
python -m drama record demo examples/experience.json
python -m drama recall demo spare-key demo blocking
python -m drama learn demo spare-key demo blocking
python -m drama metrics demo spare-key demo
```

Record each attempt once in production order with a unique ID. The example has unknown feedback and cannot support approval. Record actual human feedback separately from the observed result. Optional fields include `credits`, `tokens` and a list such as `"retrieval": [{"id":"repair/hands","version":"demo-v1","verdict":"irrelevant"}]`. Use the returned source version and one verdict per source version. Choose helpful, irrelevant, missing or unknown.

Metrics use the first recorded review status per clip and exclude unknown first statuses from the rate. Cost per approved clip includes failed attempts. Missing cost data yields null. Reports flag missing context and sources with more irrelevant than helpful votes. Compare comparable productions before changing retrieval settings.

Lessons group exact problem and attempt text by scope and model. Inspect support and contrary IDs in the private journal. Replay the defect and record the regression result. Ask the producer in a pop-up about conflicts. Only after an explicit decision, prepare a private JSON record using actual values in place of these placeholders.

```json
{
  "project": "spare-key", "model": "demo", "problem": "blocking",
  "attempt": "Name the hand and use the reviewed pose in the next opening.",
  "route": "repair/blocking", "decision": "approve",
  "evidence_version": "<from learn>", "reviewer": "<producer reference>",
  "reason": "<why this applies>", "regression": "<test and outcome>",
  "resolution": "<producer limits if evidence conflicts>"
}
```

Run `python -m drama decide demo private/demo/decision.json`. The operator is responsible for verifying the reviewer and the test result. Decisions append to the PostgreSQL journal or, in file mode, to `decisions.jsonl`. A new record for the same approach suspends the lesson until fresh review. Use `"decision": "revoke"` with the same project, model, problem and attempt plus reviewer, reason and route to withdraw it. Evidence stays available. Shared rules and model weights never change automatically.

## Test the migration locally

Use Node.js with npm. The test runs a disposable PGlite PostgreSQL database with pgvector. It supplies fixture roles and a test identity function. No Supabase connection is used.

```sh
python -m unittest discover -s tests
npm ci --ignore-scripts --prefix tests/postgres
node tests/postgres/check.mjs
```

For the optional real embedding check, install the search dependencies above. Choose a new output filename under the ignored private directory.

```sh
mkdir -p private
python tests/postgres/fixture.py private/demo-vectors.json
node tests/postgres/check.mjs private/demo-vectors.json
```

## Optional Supabase deployment

Keep this section for a separately authorized deployment. Review the [migration](../supabase/migrations/202612270001_drama_memory.sql) against a clean staging project with Auth and pgvector available. Check for existing names and extension schema. Apply it once through the project's migration process. Keep drama_private outside exposed schemas. Verify user isolation and restore from backup before introducing real data.

Use environment variables SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY and SUPABASE_ACCESS_TOKEN. The last value must be a signed-in user's access token. Keep privileged keys out of the CLI. Cloud ownership comes from the authenticated user. The local owner argument selects the journal to read. Verify both identities before uploading.

- Adding `--cloud` to save sends the full project and state including the script. Restore reads from the same cloud project ID. Cloud revisions are independent of SQLite.
- `python -m drama reindex demo spare-key demo --cloud --vectors` replaces one user, project and model index with guide text, scoped evidence excerpts, approved lessons and embeddings. Omit `--vectors` for a text-only index. Review all included evidence before sharing it with a hosted service.
- Add `--cloud --vectors` to a search to query that index. Rebuild after guide or journal changes, including revocations. The CLI filters out remote lessons without a matching active local decision. Old excerpts can remain in storage until the next rebuild.
- The database enforces owner isolation and the checkpoint RPC checks revision and script version. The CLI checks workflow history. Local evidence and decision logs remain the source of truth. Media, model files and provider jobs are never synchronized.

The local tests exercise SQL and mocked client behavior. A staging exercise is still needed for hosted login, token expiry, REST transport and backup recovery.
