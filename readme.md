# AI Drama Ad

A production workflow for external AI agents directing multi-scene ads. Start with a locked script and approved references. The offline tools route questions, map dependencies, prepare a clip prompt and retain private feedback. The agent supplies the creative decisions and operates the production tools.

**Start here** · [Agent instructions](AGENTS.md) · [Producer decisions](docs/decisions.md) · [Source audit](docs/evidence.md) · [Build plan](docs/roadmap.md)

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

The CLI does not send a render, inspect pixels, transcribe speech, authenticate a reviewer or verify a provider's capabilities. It checks declared data. The agent and producer still need to inspect the actual media. Cloud memory and semantic search are planned.
