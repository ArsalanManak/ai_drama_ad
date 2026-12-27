# Reference preparation and scheduling

## Decide which jobs can overlap

**Full source pages** · [D 3–11](../playbooks/direction-master.md#page-3) · [D 25–40](../playbooks/direction-master.md#page-25) · [Y 1–7](../playbooks/case-decisions.md#page-1) · [X 3–7](../playbooks/case-production-log.md#page-3)

For each clip list every input that must be observed in a previous result. Give it a source clip, a specific asset and a reason. If a reference is already approved, name its existing ID. If the scene requires a change created on screen, say exactly where the change becomes visible. Check dependency readiness separately from model capacity, producer approval and permission to spend.

Run the six-clip example with an empty state, then with `--state examples/checkpoint.json`. Predict the outcome before reading the plan.

| Clip | Decision | Evidence needed |
| --- | --- | --- |
| 1.1 | Start the shop chain | Approved look, flat lay, prop and a written shop |
| 1.2 | Continue the exchange | Reviewed 1.1 handoff and approval for its selected take |
| 2 | Continue the movement | Actual end of 1.2, including where the key landed |
| 3 | Move outside the same day | Oil on the sleeve first seen in 2 |
| 4 | Street cutaway | Existing asset and a new street described in words |
| 5 | Revisit the shop | Corrected empty shop from 1.1 |

Initially 1.1 and 4 are available. Once the supplied example state exists, 1.2, 4 and 5 can begin if unstarted. The later return does not depend on finishing the conversation. If the room view has a damaged wall, withhold that room even if the actor's face is acceptable. If approval is pending, the chain pauses before 1.2. Keep unrelated jobs moving.

For a new same-day location, imagine the earlier clip changed. Would that force a visible correction here? A matching stock coat alone can come from the wardrobe register. A specific tear acquired while climbing a fence needs a reviewed look. A staircase already visible through the shop door constrains the next room. Record the physical connection even when the place ID changes. Collect each required view for a montage. If the current card cannot express a dependency, hold the job manually until checked.

Sources — D 7–11, 25–39 · Y 1–7 · producer decisions

## Build a reference register

**Full source pages** · [D 16–24](../playbooks/direction-master.md#page-16) · [D 28–34](../playbooks/direction-master.md#page-28) · [D 56–61](../playbooks/direction-master.md#page-56) · [T 3–6](../playbooks/prompt-templates.md#page-3) · [X 7–11](../playbooks/case-production-log.md#page-7) · [Y 5–10](../playbooks/case-decisions.md#page-5)

Prepare a contact sheet grouped by identity, stage, clothing, location and object. Assign every asset a stable ID and one job. Record approval, version, where it came from, what it establishes and when it expires. Inspect each actual image. A filename describing an empty shop can hide a person behind a counter.

- Identity. For each visible role choose the correct age and body stage. Anchor face shape, hairline, skin texture, build and any permanent feature. Keep temporary makeup or dirt separately. For a first appearance use the approved element. If a new appearance needs a hair view, show only the relevant hair information. Once a corrected face still establishes it, remove competing sources.
- Clothing. Lay the full outfit overhead on a plain surface, clothes only. Include footwear and authorized accessories. Identify fabric, cut, wear, exact colors and layering. A denim strap crossing an ivory sleeve is useful evidence on a hand insert. A model wearing the outfit introduces another identity. Save separate approved versions for actual changes.
- First visit. Describe wall material, floor, door, window, fixed furniture, signs of use, time and weather. Give each landmark a relation to another. Once reviewed, register the wide view and any reverse that exposes necessary unseen surfaces. For a later visit use corrected empty views from that first master. Inspect shadows and reflections after cleaning.
- Objects. Separate a closed box, an opened box and its contents when their appearance matters. Give each state a count, size reference and owner. Mark which state is valid at the beginning and end of each shot.

Count attachments against the verified mode. Two faces, two flat lays, one setup and one key use six image slots. If a seventh view is essential, split the coverage at a complete beat or choose a supported mode with the producer. Never silently drop a required garment or merge incompatible states. Reconcile attachment order with every numbered prompt reference before sending.

Sources — D 16–22, 28–34, 56–61 · T 3–6 · X 7–11 · Y 5–10

## Handoff a linked part

**Full source pages** · [D 21–34](../playbooks/direction-master.md#page-21) · [D 39–46](../playbooks/direction-master.md#page-39) · [D 59–61](../playbooks/direction-master.md#page-59) · [T 3](../playbooks/prompt-templates.md#page-3) · [T 7–8](../playbooks/prompt-templates.md#page-7) · [X 8–10](../playbooks/case-production-log.md#page-8) · [Y 5–12](../playbooks/case-decisions.md#page-5)

Stop at the last usable frame. An unplanned ending, distorted face or damaged transition can make the actual file end a poor source. Record the take ID, exact second, last accepted shot size and direction, left and right positions, distance, stance, gaze, occupied hands, objects, changes to clothing and any motion still underway. Describe what you can see. Leave obscured details uncertain until another frame resolves them.

For continuing dialogue, check the corrected setup against that record. If people remain at the bench, keep it for geography. Retain one checked face view per person while the appearance is accurate, plus each clothes-only flat lay. If Jo sits down, replace the obsolete standing setup. If only a cuff changes, repair the relevant look and keep unrelated face anchors. Copy stable setting, wardrobe, lighting, color and voice wording exactly. Brief the new view as the first requested shot. An attached wide exists to define positions. Replaying it would add an unwanted establishing shot.

For continuing physical action use a corrected view of the preceding last usable moment. If Jo is halfway through pushing the door, specify the hinge side, the distance open, which hand presses the panel, direction of travel and which foot carries weight. Pick up the movement from a fresh angle. Carry wet hair, oil marks or debris into later material until a visible event removes them. A clean identity view remains useful only if it describes the current stage.

Before release, play the adjoining second from both clips in sequence. Watch the point of contact at normal speed, then step through the cut. A repeated reach or already open door means the action has advanced twice. Recheck the handoff whenever a source take changes. Obtain the producer's approval of the selected chain opener before submitting part two.

Sources — D 21–34, 39–46 · T 3, 7–8 · X 8–10 · Y 5–12 · producer decisions

## Match a regenerated frame

**Full source pages** · [D 22–24](../playbooks/direction-master.md#page-22) · [D 29–32](../playbooks/direction-master.md#page-29) · [D 53](../playbooks/direction-master.md#page-53) · [D 59](../playbooks/direction-master.md#page-59) · [C 4–6](../playbooks/color.md#page-4) · [X 10–11](../playbooks/case-production-log.md#page-10) · [Y 8–14](../playbooks/case-decisions.md#page-8)

Use this for the same composition and content. Pick a sharp reviewed moment at the scale needed. Export a full-resolution PNG, for example `ffmpeg -n -ss 5.2 -i private/take.mp4 -frames:v 1 private/frame.png`. Check the actual frame for motion smear and blink. Regenerate one frame at a time at high quality, targeting 4K at the original aspect. Preserve framing, gaze, hairline, real skin texture, hands, seams and set geometry. Upscaling alone cannot supply missing detail.

Before color transfer, put both images side by side. If facial structure, expression, hand count, crop or object position changed, reject that still. Use the following optional OpenCV procedure only for matching content. Keep the original, regenerated and corrected files separate.

1. Resize the original to the regenerated width W and height with cubic interpolation. Save the coordinates of a face box that excludes background. Choose an additional neutral patch.
2. Work on grayscale copies resized by s = 540 / W. Estimate an affine transform with the original as template and the regeneration as input. Initialize the 2 × 3 matrix to identity. Use ECC, up to 200 iterations, epsilon 0.000001 and smoothing size 5. On nonconvergence or a score below 0.95, reject the match and inspect framing.
3. Divide both translation terms by s. Warp the full regeneration back onto the original grid with inverse mapping, cubic interpolation and replicated borders. Inspect edges at eyes, fingers and lettering. Double contours indicate a local mismatch even with a good global score.
4. Compute in floating point. Let soft be a Gaussian blur with sigma 0.006 × W pixels, 12.96 at width 2160. For each channel compute `aligned - soft(aligned) + soft(resized_original)`. Clip to 0–255 before returning to unsigned eight-bit pixels. This keeps fine detail while restoring broad light and color.
5. Measure the same face rectangle on all three in OpenCV eight-bit Lab. Check mean L within two points of the original. Inspect a and b for tint. A brightness change from 71 to 96 and back to 71 can still leave red skin. Check the neutral patch, hair, texture and the actual adjoining cut by eye.

Never transfer the original person's color or shadow into an emptied room. Exclude intentionally changed areas or do a separate manual match on unchanged surfaces. The CLI's compare-frames gives a coarse RGB diagnostic only. These thresholds are checks from the source workflow, never proof of identity.

Sources — D 22–24, 29–32, 53 · C 4–6 · X 10–11 · Y 8–12
