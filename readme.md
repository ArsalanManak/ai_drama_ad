# AI Drama Ad

Plan multi-scene ads from a locked script, track approved takes and assemble a review cut. The tools run locally. Your production agent submits authorized renders, and the producer approves the results.

## Start with the full playbooks

The [seven production books](playbooks/README.md) include all 188 source pages in anonymized Markdown. Read the [direction master](playbooks/direction-master.md), the [producer decisions](docs/decisions.md) and the rest of the collection before planning a full production. The [case log](playbooks/case-production-log.md) and [repair report](playbooks/case-decisions.md) document the same 22 clips.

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
| Review, repair and export | [Production workflow](docs/production.md) |
| Look up a technique or fix | [Strategies](routing/strategy.json) · [Repairs](routing/repair.json) |
| Add a rule or preference on request | [Manual updates](skills/update/SKILL.md) · [Preferences](preferences/README.md) |

Production, strategy and repair guides include the supporting pages by default. Use `--brief` for a short refresher. The books work without PDFs or extra packages. The [source map](docs/evidence.md) explains optional private PDF lookup.

```sh
python -m drama routes
python -m drama guide full/D
python -m drama guide production/continuity
python -m drama guide strategy/frame-match
python -m drama guide repair/wardrobe
```

## What stays local

The planner needs only Python’s standard library. Production state lives in numbered JSON files under `private/<owner>/<project>/`. Keep media, scripts, PDFs, credentials and client notes out of Git. Back up the private folder and any linked assets separately. An agent changes shared guidance through a reviewed Git change when you ask.

**Upgrading an older checkout** — Back up any old data first. This version does not import or delete historical databases. To inspect old records, use the previous version at `dc1595e` in a separate checkout with its original setup. Finish active jobs there before starting a fresh project here.
