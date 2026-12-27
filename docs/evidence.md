# Source map and strength of evidence

The [full Markdown collection](../playbooks/README.md) covers D, A, B, C, T, X and Y. Page numbers count from PDF page one. The original files and private identifiers stay local. P is the separate planning conversation and is excluded from the public transcription.

| ID | Pages | What it contributes |
| --- | ---: | --- |
| D • Direction and Scenes Generation | 61 | 1–11 intake and roadmaps, 12–20 speech and assets, 21–34 reference handling and connected parts, 35–39 dependencies, 40–48 prompt and review, 48–56 failure logs, 56–61 checks and templates |
| A • AI Film Directing Playbook | 50 | 1–8 story and performance, 9–18 camera, light and color, 19–27 editing, sound and conditional treatments, 28–34 production and worked examples, 35–41 planning and review, 42–50 study material and bibliography |
| B • AI Film Director’s Bible | 34 | 1–5 storytelling, 6–16 shot and design vocabulary, 17 editing, 18 blank, 19–25 audio, emotion and genre options, 26–32 format, prompts, motifs and deliverables, 33–34 glossary and bibliography |
| C • Story-Driven Color Guide | 6 | 1–3 story and palette, 3–4 motivated light and prompt fields, 4–6 continuity, grade and export |
| T • Prompt Template Pack | 8 | 1–2 fields and model example, 3 handoff, 4–6 coverage, speech and assets, 7–8 illustrative prompt and checks |
| X • First case report | 13 | 1–4 tools and method, 5–7 take ledger, 7–11 problems, 11–13 open items, captions and audio |
| Y • Second case report | 16 | 1–7 decision diagram, dependencies and comparisons, 7–12 repairs, 13–15 prompt and checks, 15–16 unresolved defects |
| P • Planning discussion | 159 | Architecture proposals, including context management and review on 146–159. The producer subsequently chose local files and manual Git updates. |

## How to read the reports

X and Y describe the same nine-scene production. Their scene counts add to 22 clips, which agrees with both reports. D 2 gives a rough figure. Use the detailed ledger for that example. The stated final edit duration is independent of the sum of raw clip durations.

- Strong recurring observation within this case — contaminated references carried old outfits into later shots. Check the visual contents of the attached asset before rewriting a prompt.
- Confounded observation — one take improved after several simultaneous changes to references, framing and lighting. The records cannot isolate a single cause.
- Partial success — more natural lighting in a later scene did not repair the mismatch with the original courtyard. Evaluate location identity and lighting separately.
- Open issues — a damaged opening view, skin tint, an untrimmed extra view, clock and seasonal accuracy, oversized background detail, an early unreviewed take, a location mismatch and uncertain pronunciations. Suggested fixes remain proposals until observed.
- D 56 also records an unresolved duplicate accessory in a different production. A count instruction needs a visual check.

Treat film examples, editing ranges and color associations as proposals. The cited works in the bibliographies were not independently audited. Historical tool names, costs and limits are observations from those projects. Recheck capabilities for each new production. A one-off success does not establish a universal rule.

## Find the relevant procedure

| Question | Route | Starting pages |
| --- | --- | --- |
| Where does the audience learn something? | strategy/reveal, strategy/acting | A 3–8, B 3–5, 21–25 |
| Which side should the camera be on? | strategy/axis, strategy/camera | A 8–13, B 6–11, 26 |
| Can these jobs overlap? | strategy/dependencies | D 25–39, Y 1–7 |
| What exactly goes in the next attachment set? | strategy/assets, strategy/linked | D 16–22, 25–34, T 3, 5–8 |
| How do I repair a borrowed view? | strategy/frame-match, repair/room | D 22–24, X 8–11, Y 8–12 |
| Will the speech and reveal fit? | strategy/timing, strategy/product | D 9–15, 18–20, T 4–8 |
| What changes across the story or cut? | strategy/palette, strategy/grade | C 1–6, A 14–18, B 12–16 |
| How should I inspect and finish a repair? | strategy/inspection, strategy/sound, strategy/captions | D 45–48, X 12–13, Y 13–16 |
| How can we keep an approved fix? | workflow/update | P 146–159 and the producer’s later simplification decision |

## Private source lookup

The task guides combine operating instructions and full linked passages. For original identifiers, page layout and graphical diagrams, use your private PDF viewer. Optionally place copies under `private/sources/` named by ID, for example `D.pdf`, `A.pdf` and `P.pdf`. This folder is ignored by Git. With Poppler’s pdftotext on PATH, run the following from the repository root.

```sh
python -m drama source D 23 24
python -m drama source C 5
```

Both endpoints are inclusive. Output stays in your terminal. Use the original viewer for layout, diagrams and scanned pages. A checkout contains no original PDFs. Treat the old planning discussion as historical context. The rehearsal uses invented fixtures and simulated receipts.
