---
name: prompt
description: Prepare a single clip from a locked line ledger and a reviewed reference set.
---

**Full source pages** · [D 1–6](../../playbooks/direction-master.md#page-1) · [D 11–24](../../playbooks/direction-master.md#page-11) · [D 25–34](../../playbooks/direction-master.md#page-25) · [D 40–45](../../playbooks/direction-master.md#page-40) · [D 56–61](../../playbooks/direction-master.md#page-56) · [T 1–8](../../playbooks/prompt-templates.md#page-1) · [C 4–6](../../playbooks/color.md#page-4) · [A 28–29](../../playbooks/directing-playbook.md#page-28) · [A 35–41](../../playbooks/directing-playbook.md#page-35) · [B 27–32](../../playbooks/directors-bible.md#page-27) · [Y 12–16](../../playbooks/case-decisions.md#page-12)

# Generate the specification

Use the [direction master JSON](../../playbooks/direction-master.md#page-43) for new cards. Place wardrobe immediately after style when applicable. The examples in the template pack and production reports retain their historical key order.

Check the selected model and mode each project. Estimate dialogue at 2.5 words/s and narration at 2.2. Add non-overlapping action and natural sound at each end. Use measured performance when available. Split overloaded material at complete thought boundaries. Plan for about three seconds or more per generated shot, with short legible inserts. Do not pad an action with empty time.

Use the example director card as the input shape. Keep each prompt independent. Put wardrobe high, name every item including footwear and repeat identifying clothes per visible person per shot. Describe hair, makeup, blocking, hands and one primary action. Give each view a size, lens, angle, reason and a single camera behavior. Keep the speaker visible where possible. Distinguish narration and off-screen speech. Keep staging outside the spoken words. Use the producer's exact voice line each time.

For calm exchanges use stable eye or chest height. For fast action use close handheld coverage with restrained shake. Write the start and moving endpoint. Keep mirrors outside the composition, or place the lens at the mirror position. Keep light sources motivated and the sun out of the lens. Use concrete positive language and real-time action.

On product shots require the approved asset, physical scale, one pack, a clear front label, 35–50 mm and deep focus. Record hand, surface or placement in each visible shot. Keep it whole. Use an insert or the same plane as the face. A direct-address shot needs lens contact. Show the source of any contents before use.

Submit only after human and tool checks. Record the ordered image IDs, element IDs, exact prompt, model, parameters, duration, destination and job ID privately. Generation audio is speech and natural location sound only. Add graphics, continuous beds and score in post.

Sources — D 7–15, 17–21, 40–45, 56–61 · T 1–8 · C 4 · A 28–29 · producer decisions

## Build and read back the ordered card

Use the fictional example as a rehearsal. Run the compiler, then compare each emitted section against the actual attachments and locked script.

```sh
python -m drama prompt examples/project.json examples/dialogue.json --state examples/checkpoint.json
```

1. **Clip contract.** Read the selected duration, frame shape and intended shot count aloud. Map each time interval to one visible change. Check there is room for exact dialogue and action with strategy/timing.
2. **Image roles.** In this example the first view establishes the shop layout, the second defines Jo's current appearance, the third supplies clothes and the fourth fixes the shape of the key. Read the attachments in order. If the uploader sorts names, reconcile the numbering before submitting.
3. **Opening.** Carry the actual pose and the current hand from the checkpoint. The supplied wide maps the room. The first generated image is the requested medium close-up from the doorway. State where Jo looks and who is there.
4. **Performance.** Keep the approved low alto voice and accent instruction unchanged. Put the exhale in the performance direction. Only the four words of L2 are spoken. Describe the source of a sound, such as brass touching wood, at the corresponding action.
5. **Contact and exit.** At 4.5 seconds switch to the overhead view. Keep the right hand and the single key in frame. Specify where the key rests as the fingers lift away. End during the lift so another angle can continue the motion. Check the cuff against the outfit if visible.
6. **Readback.** Confirm each line appears once in the correct mode and language. Check the actual field ordering, reference roles, opening and last view, timings, voice, physical contact, logical sound and protected area. Use strategy/product when packaging enters any shot.

Convert vague exclusions into visible instructions. “Keep the key still on the bench while the empty hand rises” gives a model an observable endpoint. Do not add a negative-prompt block. When two incompatible directions remain, resolve the choice in a pop-up before issuing the request.

Sources — D 12–15, 19–21, 40–45, 57–61 · T 1–8
