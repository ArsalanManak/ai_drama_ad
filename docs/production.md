# Run a production

Use a fresh project ID for each locked production. The same event commands work with local files and [local PostgreSQL](local.md). The external agent directs, submits authorized jobs and reports provider receipts. This CLI never contacts a generation service. It verifies the operator's inputs and keeps the history.

## Rehearse without a database

Install Python 3.10+ and FFmpeg with ffprobe, H.264 and AAC. Run these commands from the project root.

```sh
python -m drama doctor
python -m drama.pilot --keep private/demo-rehearsal
```

Choose a new directory for each rehearsal. Omit `--keep` for a disposable run. The pilot creates silent test patterns, synthetic reviews and fictional charges. Its numbered JSON files are working event examples. The simulated first clip passes review. The second clip needs a hand repair in shot 2. The tool splices just that interval, records the replacement and writes a 15-second assembly, SRT captions and a manifest under output. No client assets or API access are needed. This tests mechanics only.

## Start a real run

1. Read the whole brief, [producer decisions](decisions.md) and [input guide](inputs.md). Confirm actual model limits, assets, voice permissions, timeline and budget with the producer. Resolve conflicts in a pop-up. Keep media and JSON files private.
2. Create an event JSON with `"action": "begin"` and `"project"` containing the full project object. Include a nonnegative `credit_budget` in the project. Use the exact model name in learning commands. The numbered files from the rehearsal show the complete shapes.
3. Use one event per revision. The first operation creates the production. Increment the revision for each subsequent successful event. Failed validation does not advance it.

```sh
python -m drama event myprofile film private/begin.json --revision 1
python -m drama status myprofile film --audit
python -m drama restore myprofile film --revision 1
```

Status lists ready, waiting, reserved, running, review, repair, report and approval states. It separates actual spend from outstanding reservations. The optional audit recomputes file hashes. Restore reads a complete revision, including observed state, cards, prompts and job history. Keep this output private. Never resubmit a job because a terminal session was lost. Check its request and provider ID first. The raw save command is a separate workflow and cannot replace a managed run.

## Event reference

| Action | Fields and checks |
| --- | --- |
| begin | Supply the project object once. Save changes to the locked script as a new production. |
| asset | Use a unique id, role, file path and approval reference. Register each image and saved element before reserving. Use role element for an element's approved local reference file. Reference an exact reviewed source with `"source": {"request":"one","second":1.2}` for borrowed material. Inspect the actual corrected frame yourself. |
| reserve | Provide a unique request, the complete director card, quoted credits and authorization reference. Optionally include the actual context object. The job reserves capacity and returns the prompt package. Check its warnings. Issue a single authorized request through the external tool. |
| void | Use request, never_submitted set to true and a confirmation reason only after verifying the reservation never became a provider job. |
| sync | Record request, provider_job and phase. Use running for an active provider job. Use succeeded with actual charged credits, a unique take name and the local file. Use cancelled or failed with actual charged credits and a reason. A provider overrun remains in the ledger and blocks further reservations over budget. |
| review | Use request, exact take, reviewer, evidence and a sorted list of failed shot numbers starting at 1. Optional words supplies word timings. The tool analyzes the local file. Watch it in full and record manual findings. For a usable take supply an empty failed array and observed state. |
| approve | Record clip, take and reviewer only for a producer-approved selection. A chain's first reviewed take must be approved before part 2. |
| reject | Record clip, take, reviewer, reason and failed shot numbers. The system blocks replacing a source already borrowed downstream. Preserve the old project and replan affected work in a new run if required. |
| retain | After two unsuccessful repairs, choose a previously reviewed rejected take using the review fields, empty failed list and explicit unresolved defects. Ready assets and producer approval still need independent review. If no usable take exists, report the block. |
| relink | Supply assets keyed by asset ID and/or takes keyed by take ID. Values are replacement paths for the same bytes. Paths can change across computers. Edited media needs its own ID and review. |

File paths resolve from the process working directory. Use absolute paths for stable storage. Store producer decisions, media permissions and provider receipts privately. The application records these assertions and cannot authenticate them.

## Preserve the scene

On successful review, observed holds the actual end, last_view, setting, lighting, color, outfits, ready list and a nonempty world object. Track the people, stage, positions, screen direction, hands, product orientation, location details and changes needed by the next shot. For instance, a world might contain

```json
{
  "Jo": {"position": "bench left", "right_hand": "key", "expression": "relieved"},
  "door": {"open": true},
  "key": {"count": 1, "owner": "Jo"}
}
```

For a linked clip copy the reviewed world to start_world on the director card. The declared start must match the preceding end. The system checks setup and room source IDs and the hashes of borrowed material. Dialogue can retain an accurate earlier setup. Action needs a corrected setup from the preceding take. Verify the picture and voice by eye and ear.

```sh
python -m drama compare-frames private/original.mp4 private/corrected.png --start 1.2
```

This diagnostic measures RGB shifts and pixel differences at two timestamps on 64 by 64 samples. Use corresponding views only. It cannot establish identity, packaging accuracy or lip sync.

## Inspect a render

Use the actual project and card for the clip. The following commands assume a local take and word timings for the fictional dialogue example. Choose a new JPEG path for the 12-frame contact sheet.

```sh
python -m drama evaluate examples/project.json examples/dialogue.json private/demo/take.mp4 --sheet private/demo/check.jpg
python -m drama evaluate examples/project.json examples/dialogue.json private/demo/take.mp4 --words private/demo/words.json
```

Check duration, aspect, orientation, audio peak, likely cuts, black intervals and static frames against the intended edit. Camera motion and deliberate holds can mislead detectors.

For speech checks, supply all words with timestamps in seconds, for example `[{"word":"You","start":1.2,"end":1.45}]`. The comparator checks word order against the script and approved spellings, ignoring case and punctuation. It flags speech within one second of either end and advises a 1.5-second tail.

Alternatively, install the speech dependencies and point the tool at a local faster-whisper CTranslate2 model with its tokenizer and weights.

```sh
python -m pip install -r requirements-speech.txt
python -m drama evaluate examples/project.json examples/dialogue.json private/demo/take.mp4 --whisper private/models/whisper
```

Watch the take at normal speed. Confirm voice, pronunciation, lip sync, identity, wardrobe, hands, product details, motion and continuity. Findings alone cannot approve a take or trigger a paid repair.

## Repair and deliver

For a retry supply a fresh request and the full revised card with `shots` on the reserve event set to exactly the failed shot numbers. Preserve other shots and cut times. The returned package contains the targeted shot text, original windows, required usable duration and base take. Respect the provider's minimum duration and trim extra handles. Provider failures with no usable base require a new complete result. Every submitted repair counts against the two-retry cap, including failed provider attempts.

When a base take exists, create the repaired composite before syncing the new take. The replacement map is keyed by shot number. Each entry gives the replacement file and usable interval in seconds. On a successful sync, supply the complete patched clip. Review it again.

```sh
python -m drama splice myprofile film repair-request private/patch.json private/patched.mp4
python -m drama deliver myprofile film private/edit.json private/delivery-v1
```

Use the rehearsal's patch.json and edit.json as templates. Include the editor and every selected clip. Each clip entry gives the exact take, usable interval and ordered line IDs with in/out times relative to the original take. Times must fit the trim. Caption text comes from the original script. The tool conforms video and audio together on straight cuts using the first source's frame rate, H.264, stereo AAC and a separate SRT when dialogue exists. Use matching frame sizes and audio streams. It refuses stale takes, missing approvals, changed files and existing outputs. The manifest records source hashes, trims, ignored takes, spend, findings and unresolved issues.

Inspect the export with sound, muted and audio alone. Complete any requested grade, creative transitions, branded captions and sound design in the editor. Verify the destination aspect, protected area, levels, label legibility, caption timing and intended ending. Export does not grant sign-off or publish anything.

## Learn from the run

Record each attempt once in order with a unique ID. For a managed run, add the settled request ID to the [experience record](../examples/experience.json). The tool fills clip, model, charge, take, media hash and findings where available. Keep the observed result separate from the producer verdict. The fictional record below has no verdict. Skip the first command if you already recorded it during local setup.

```sh
python -m drama record demo examples/experience.json
python -m drama recall demo spare-key demo blocking
python -m drama learn demo spare-key demo blocking
python -m drama metrics demo spare-key demo
python -m drama reflect demo spare-key demo blocking
python -m drama benchmark demo spare-key demo
python -m drama replay demo spare-key demo examples/regression.json
```

File mode stores evidence in `private/demo/experiences.jsonl`. Recall returns up to five recent matches for the same model and problem. Project evidence stays in that project. Personal evidence applies across the owner's projects.

- Metrics exclude unknown first verdicts from the approval rate. Costs include failed attempts. Supply `credits` and `tokens` when known. Optional retrieval feedback uses the returned source ID and version, for example `"retrieval": [{"id":"repair/hands","version":"demo-v1","verdict":"irrelevant"}]`. Choose helpful, irrelevant, missing or unknown. Linked requests check feedback against saved context.
- Reflect distinguishes gaps, conflicting evidence, unsuccessful approaches and approved lessons. The optional changes array flags attempts that changed more than one thing. Treat results as observations. Check possible causes before reusing them.
- Benchmark groups attempts by optional strategy and scene fields. Scene defaults to clip. Use comparable groups, complete histories and the same test cases. The first-pass rate uses the first recorded verdict for each observed clip. Cost, context characters, tokens and elapsed_s include retries. Missing measurements stay unknown. For calibration record one detector outcome per attempt, for example `"evaluation": {"flagged": true, "human": "clear"}`. Other human values are defect and unknown. The report counts misses and false alarms.
- Replay checks where expected guides appear in the top five. Use independent cases from outside the learning journal. Add `--vectors` for semantic search. Supplied examples are regression fixtures and cannot establish real performance gains.

### Approve or revoke a lesson

Run `learn` for the exact problem and inspect the supporting and contrary records for each attempted fix. Resolve conflicts with the producer in a pop-up. Replay the defect. Only after explicit approval, prepare a private decision file with the actual evidence version, reviewer and regression result. Include the producer's resolution when evidence conflicts.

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

Run `python -m drama decide demo private/demo/decision.json`. The operator verifies the reviewer and test result. Decisions append to PostgreSQL or the profile's `decisions.jsonl`. New evidence for an approach suspends its approval until fresh review. To withdraw it, use `"decision": "revoke"` with the same scope, problem, attempt and route, plus reviewer and reason. The evidence remains available.

### Propose a shared change

Use an active lesson version from `decide` and passing retrieval cases covering its route.

```sh
python -m drama propose demo spare-key demo APPROVED_LESSON_VERSION examples/regression.json
```

The output is a private draft with source and evidence versions. Anonymize it, reproduce the defect and add a behavioral regression test. Review contrary evidence with the producer. After approval, submit the route and tests together through Git. Revert that commit to undo the shared change. Local indexes refresh on the next search.
