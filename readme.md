# AI Drama Ad

Plan multi-scene ads from a locked script, track approved takes and assemble a review cut. The tools run locally. Your production agent submits authorized renders, and the producer approves the results.

## Try it locally

Run from the repository root with Python 3.10 or newer. The six-clip example needs no database or generation credits.

```sh
python -m drama plan examples/project.json
python -m drama prompt examples/project.json examples/dialogue.json --state examples/checkpoint.json
```

Clips **1.1** and **4** can start together. The sample checkpoint approves the opening take and supplies the handoff needed for **1.2**.

With FFmpeg and ffprobe installed, rehearse a rejected take, a targeted repair and a 15-second export with captions and a manifest. Choose a new output folder on repeat runs.

```sh
python -m drama doctor
python -m drama.pilot --keep private/demo-rehearsal
```

## Guides

| Task | Start here |
| --- | --- |
| Direct an agent | [Agent instructions](AGENTS.md) · [Producer decisions](docs/decisions.md) · [Source audit](docs/evidence.md) |
| Prepare a brief and director cards | [Input formats and checkpoints](docs/inputs.md) |
| Review, repair, export and learn from takes | [Production workflow](docs/production.md) |
| Set up PostgreSQL, pgvector, MCP and backups | [Local setup](docs/local.md) |

Use `python -m drama --help` for commands and `python -m drama routes` for the topic index. Keep client files, media, credentials and production history outside Git. Cloud access requires explicit authorization.
