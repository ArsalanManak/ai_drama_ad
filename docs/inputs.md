# Input guide

Use UTF-8 JSON. Run from the repository root. Invalid inputs exit with code 2. The example files form a complete offline exercise.

## Project

Supply the chosen model name, mode, verified duration range in seconds, image limit and supported ratios. Record the source and date in `verified`. The agent checks actual tool availability, resolution, audio and saved-element support before execution. For other ratios supply `safe_height` as top and bottom percentages. The example limits are invented.

The script array is the canonical line ledger for the CLI. Each unique ID has a speaker, exact text, optional mode (dialogue, narration, offscreen) and optional measured `performed_s`. The voices map stores the fixed voice descriptions. Verify against the original private script and separately review approved pronunciation exceptions. For an approved exception, add a field such as `"pronunciations": {"Jo": {"spelling": "Joe", "approval": "demo-review-1"}}` on the line containing that exact word. The replacement applies only to speech. Use original text for captions and print. The approval field records a reference supplied by the operator. Review it independently.

List clips in story order, with unique IDs, place IDs and line IDs, including empty arrays for silence. A place ID denotes the same physical layout across visits. Use `continues` and `kind` for dialogue or action carrying over from an earlier clip. Disconnected returns automatically borrow empty views from the first registered visit. A time-card montage can borrow multiple places. For a same-day change supply `same_day` with source, reason and either `reuse-assets` or `borrow-look`. See [the example](../examples/project.json).

## Checkpoint

For a real production prefer the [managed event workflow](production.md). It creates these checkpoints from operations and verifies registered media. The following describes the raw checkpoint files used by the standalone planner and legacy imports.

Maintain a JSON object keyed by clip ID. A missing entry is pending. Keep a separate versioned register of asset IDs, source frames, actual jobs, authorized charges and takes. Update the checkpoint from that register. Remove stale descendants and approvals from the active checkpoint when a take changes, preserving the audit history separately.

| Status | Required action |
| --- | --- |
| pending | Check dependencies before preparing the prompt. |
| running | Record a single active job ID in `job`. Reconcile it before resubmission. |
| repair | Remove the completed job field. Record each attempted repair as a `shot` and `reason` in `repairs`. At two, the planner reports the limit. |
| reviewed | Supply `take`, `evidence`, observed `end`, and `last_view`. For continuations save matching `setting`, `lighting`, `color` and `outfits`. Set `approval` only to the producer-approved opener's take ID. |

A reviewed clip can supply several checked assets. Add `handoff`, `empty:PLACE` or `look` to its `ready` array only after the relevant material passes. Keep approval separate from a room review. A take with a transcript doubt can still have a usable room. A wrong room needs repair before reuse. At the retry limit identify the best take, remaining defects and any references that still cannot be used.

## Director card

Provide one [card](../examples/dialogue.json) for one ready clip. Enter consecutive shot end times relative to clip start. The first shot starts at zero. Include a shot's visible cast, single camera behavior, angle and size in view, lens in mm, action and ordered line IDs. Use explicit product placement for each shot showing a pack, plus the card's product description and product image. Insert actions should name any sleeves and hands the framing reveals.

Images are supplied in attachment order. Each needs a unique ID, role, checked flag and job. Room, setup and face stills need full_frame and corrected. A room also needs empty and a place ID in for. An action setup needs last_usable. Face, hair and outfit use a character name in for. Outfit needs clothes_only. Use a cast element or one face still per person. A linked element requires new_look. Record a visible change_reason for a changed outfit. Review unchanged reference IDs yourself.

The output wrapper contains the actual `prompt` plus attachment IDs and planning metadata. Only the prompt object goes to the selected model after review. Slot text, declared assets, ordering, basic word timing and the selected handoff are checked. The tool cannot tell if an asset is genuinely sharp, a direction has several actions, an omitted product is visible or timing is physically plausible. Check those manually against the brief and take.

## Private evidence

```sh
python -m drama record demo examples/experience.json
python -m drama recall demo spare-key demo blocking
```

With PostgreSQL configured, these commands use the [local event journal](local.md). In file mode the first command appends once under `private/demo/experiences.jsonl`. Repeating the same ID fails. Use a different owner folder for actual work. The second retrieves up to five recent matching observations, including failed attempts. Project scope stays with the project. Personal scope applies across that owner's projects. This journal is for a single trusted local operator. Folder names provide organization only. Use private storage with appropriate access controls. Do not use it as a shared service.


See [Verification and memory](verification.md) for versioned snapshots, source take IDs, budget fields, media checks and evidence decisions.
