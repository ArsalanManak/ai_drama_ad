# Build plan

| Stage | Deliverable | Acceptance test |
| --- | --- | --- |
| 1 · Knowledge and routing | Source map, producer decisions, agent entry, skills and repair routes | Every route resolves. A specific defect retrieves one section. |
| 2 · Local production pilot | Dependency map, checkpoint reader, clip prompt checks and private journal | Fictional project exercises A–D, approval, parallel work, locked speech and repeatable repairs. |
| 3 · Production verification | Immutable script versions, approved pronunciation mapping, asset lineage, job events and media review | Resume a real pilot from a clean session. Block stale frames, duplicate submissions and out-of-budget repairs. Compare actual transcript and cut evidence with producer review. |
| 4 · Shared private memory | Supabase PostgreSQL, pgvector and full-text search behind a provider interface | Run migrations on a test database. Verify isolation across two users, access controls, backups, index rebuild and results against explicit routes. |
| 5 · Evidence-led improvements | Scoped candidate lessons, contradiction checks, approval, versioned route changes and rollback | Replay a held-out defect. Measure first-pass approvals, credits per approved scene, repeat defects and context consumed. Verify that failed attempts and rejected lessons stay distinguishable. |

Stages 1 and 2 are available for offline evaluation. No project data has been imported into a cloud database. The pilot is a structured exercise, not a live render benchmark.

## Data boundaries

Git stores approved general procedures, anonymized tests and versioned routes. Private storage holds original documents, script versions, audio, images, video and client-specific history. Keep media IDs and hashes alongside records in the eventual database. Rebuild search indexes from approved sources and authorized evidence.

For shared memory, start with owner-scoped projects, scenes, clips, dependency edges, attempts and assets. Link human reviews and corrections to the exact take. Link candidate lessons to supporting and contrary evidence. Store the route ID, source version, applicability, retrieved context size and outcome. Enforce isolation before combining keyword and vector rankings. Mandatory rules stay active regardless of similarity. Benchmark before considering a second vector provider.

## Pilot sign-off

Have another compatible agent start from AGENTS.md with the sample brief. It should explain the first batch, reproduce the handoff, identify an invalid product shot, retrieve a targeted fix and leave personal evidence outside Git. For the first real run, compare approved footage with that plan and use actual costs. Keep untested hypotheses out of shared rules.
