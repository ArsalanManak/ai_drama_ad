# AI Drama Ad

A production workflow for external AI agents directing multi-scene ads. Start with a locked script and approved references. Local tools route questions, map dependencies, prepare clip prompts, inspect takes and retain private feedback. The agent supplies the creative decisions and operates the production tools.

**Start here** · [Agent instructions](AGENTS.md) · [Producer decisions](docs/decisions.md) · [Source audit](docs/evidence.md) · [Build plan](docs/roadmap.md) · [Verification and memory](docs/verification.md)

## Rehearse a complete production

Use Python and FFmpeg with ffprobe. No database, generation account or credits are needed for the rehearsal.

```sh
python -m drama doctor
python -m drama.pilot --keep private/demo-rehearsal
```

This creates a fictional two-clip production with one rejected take, a targeted repair, a 15-second test-pattern export, captions, a manifest and numbered event examples. Choose a new folder on repeat runs. See [Run a production](docs/production.md) to use a real brief and review actual renders.

## Start local production memory

Use [the local setup guide](docs/local.md) for Windows, macOS or Linux. It covers Docker Compose, native PostgreSQL, file imports, personal preferences, the MCP server and backup recovery. With an active virtual environment and Docker running, use

```sh
python -m pip install -r requirements-local.txt -r requirements-search.txt
python -m drama local up
python -m drama local status
```

PostgreSQL and pgvector run locally. No hosted database is required. The smaller file workflow remains available before setup.

## Try the six-clip example

Use Python 3.10 or newer in the repository root. The commands use the standard library and spend no credits.

```sh
python -m drama routes
python -m drama guide repair/identity
python -m drama plan examples/project.json
python -m drama plan examples/project.json --state examples/checkpoint.json
python -m drama prompt examples/project.json examples/dialogue.json --state examples/checkpoint.json
python -m unittest discover -s tests
```

Initially clips **1.1** and **4** can start together. The fictional checkpoint records a reviewed opening, approval for that take, a handoff and a cleaned shop view. Now **1.2**, **4** and **5** can start together. Clip **2** still needs the end of **1.2**. Clip **3** needs the oil splash created in **2**.

The example line “You never stopped looking.” remains intact. The word “never” in a camera direction would fail the positive-wording check. Run the prompt command without the checkpoint to see a blocked continuation.

## Use it with a real brief

Keep source PDFs, scripts, media, credentials and logs outside Git. Copy the [project](examples/project.json), [checkpoint](examples/checkpoint.json) and [director card](examples/dialogue.json) shapes into a private workspace. Replace the synthetic data before any real job. The CLI takes structured JSON, so the external agent first maps the script and assets. See the [input guide](docs/inputs.md).

| Command | Result |
| --- | --- |
| `routes` and `guide` | Direct lookup of one skill or repair section |
| `plan` | A/B/C/D classification, source dependencies, approval and retry status |
| `prompt` | Ordered video prompt, image order, duration and timing warnings |
| `record` and `recall` | Local evidence by owner, project, model and problem |
| `event` and `status` | Managed asset versions, reservations, provider receipts, reviews, approvals and credit totals |
| `compare-frames`, `splice` and `deliver` | Visual differences, targeted replacement, MP4 assembly, SRT captions and audit manifest |
| `reflect`, `benchmark`, `replay` and `propose` | Conflict escalation, measured outcomes, route regressions and private change proposals |
| `save` and `restore` | Versioned project checkpoints with script, source take and repair checks |
| `evaluate` | Local video and audio checks, optional speech comparison and a contact sheet |
| `search` and `reindex` | Scoped local search with optional BGE vectors and an opt-in Supabase adapter |
| `context` and `graph` | Bounded retrieval and adjacent clip dependencies |
| `preference` | Producer choices by profile, project and model |
| `learn`, `decide` and `metrics` | Private lessons, counterexamples, producer decisions, costs and retrieval feedback |

## Next steps

Run `python -m drama search demo spare-key demo "wardrobe drift"` to find a guide. See [Verification and memory](docs/verification.md) for the local database test, optional dependencies and future deployment steps. All production commands default to local storage. Cloud access requires an explicit flag.

The CLI never submits renders or grants approval. Check provider capabilities and review the actual take with the producer. Automated checks can miss visual errors and mishear words.
