# Build plan

| Stage | Deliverable | Acceptance test |
| --- | --- | --- |
| 1 · Knowledge and routing | Source map, producer decisions, agent entry, skills and repair routes | Every route resolves. A specific defect retrieves one section. |
| 2 · Local production pilot | Dependency map, checkpoint reader, clip prompt checks and private journal | Fictional project exercises A–D, approval, parallel work, locked speech and repeatable repairs. |
| 3 · Production verification | Immutable script versions, approved pronunciation mapping, asset lineage, job events and media review | Resume a real pilot from a clean session. Block stale frames, duplicate submissions and out-of-budget repairs. Compare actual transcript and cut evidence with producer review. |
| 4 · Local private memory | PostgreSQL, pgvector, full-text search, dependency edges and scoped MCP access | Run migrations on a test database. Verify isolation across two users, access controls, backups, index rebuild and results against explicit routes. |
| 5 · Evidence-led improvements | Scoped candidate lessons, contradiction checks, approval, versioned route changes and rollback | Replay a held-out defect. Measure first-pass approvals, credits per approved scene, repeat defects and context consumed. Verify that failed attempts and rejected lessons stay distinguishable. |

## Current status

Stages 1 and 2 work offline. Stages 3–5 have a [locally tested implementation](verification.md).

- Stage 3 checks saved state, script versions, pronunciation approvals, source takes and declared costs. FFmpeg and optional local speech recognition supply review evidence. The [managed workflow](production.md) reconciles provider receipts, verifies file hashes, checks observed state, splices repairs and exports selected takes. A synthetic two-clip rehearsal tests the handoff. Real provider submission and production sign-off stay with the operator.
- Stage 4 uses [local PostgreSQL](local.md) with pgvector, scoped preferences, context budgets, MCP and database backups. Local tests cover native PostgreSQL and recovery. The optional Supabase adapter has separate simulated Auth tests. Hosted deployment is outside the local workflow.
- Stage 5 supports scoped recommendations, conflicting evidence, producer decisions, revocation, cost and retrieval reports. Reflection, strategy benchmarks, detector calibration and retrieval replay produce evidence for private proposals. Shared procedure changes go through Git review. Measuring real approval gains, rerender rates and context savings requires production evidence.

## Data boundaries

Git stores approved general procedures, anonymized tests and versioned routes. Private storage holds original documents, script versions, audio, images, video and client-specific history. Keep media IDs and hashes alongside records in private storage. Rebuild search indexes from approved sources and authorized evidence.

For shared memory, start with owner-scoped projects, scenes, clips, dependency edges, attempts and assets. Link human reviews and corrections to the exact take. Link candidate lessons to supporting and contrary evidence. Store the route ID, source version, applicability, retrieved context size and outcome. Enforce isolation before combining keyword and vector rankings. Mandatory rules stay active regardless of similarity. Benchmark before considering a second vector provider.

## Future experiments

The production plan places multimodal neural embeddings, cross-domain transfer, contextual bandits, advanced causal inference, curriculum learning and reinforcement learning in later research stages. A real production dataset with reviewed outcomes is needed to evaluate those approaches. The current implementation stores and checks actual media files, uses text embeddings and learns through reviewed evidence and explicit rule changes.

## Pilot sign-off

Have another compatible agent start from AGENTS.md with the sample brief. It should explain the first batch, reproduce the handoff, identify an invalid product shot, retrieve a targeted fix and leave personal evidence outside Git. For the first real run, compare approved footage with that plan and use actual costs. Keep untested hypotheses out of shared rules.
