# Reference checks

## Face or age drift

**Full source pages** · [D 21–24](../playbooks/direction-master.md#page-21) · [D 28–33](../playbooks/direction-master.md#page-28) · [D 54–55](../playbooks/direction-master.md#page-54) · [D 59–60](../playbooks/direction-master.md#page-59) · [X 7–10](../playbooks/case-production-log.md#page-7) · [Y 8–10](../playbooks/case-decisions.md#page-8)

Identify the earliest mismatched frame. Compare to the approved identity and body stage at a similar scale. Check whether the wrong stage, a second face source or a beautified still entered the reference set. Use a sharp full frame where the person already occupies the desired size. Take positions from the accepted handoff and identity from an earlier clean moment if necessary. Preserve skin texture, makeup, age cues and complexion. Validate in a close view and in the next cut. Retain a changed look only when the story creates it.

Sources — D 21–23, 28–33, 54–55 · X 7–10 · Y 8–10

## Regenerated still is brighter

**Full source pages** · [D 22–24](../playbooks/direction-master.md#page-22) · [D 29](../playbooks/direction-master.md#page-29) · [D 53](../playbooks/direction-master.md#page-53) · [D 59](../playbooks/direction-master.md#page-59) · [C 4–6](../playbooks/color.md#page-4) · [X 10–11](../playbooks/case-production-log.md#page-10) · [Y 9–12](../playbooks/case-decisions.md#page-9)

Compare to the original reviewed frame, at matching aspect and framing. Inspect identity, expression, hands, skin detail and prop geometry. A color operation cannot recover identity. Reject changed geometry. For matching frames the master proposes affine ECC alignment, then the regenerated fine detail over the original low-frequency color and light, using Gaussian sigma 0.006 times output width. Inspect the same face region in both images.

The source's working checks are alignment at least 0.95 and mean brightness within two points in OpenCV 8-bit Lab lightness. Treat them as project diagnostics. A good brightness match can still leave a red tint. Inspect side by side and review the next cut. Do not transfer the original people into an intentionally emptied plate.

Sources — D 22–24, 29, 53 · C 4–6 · X 10–11 · Y 9, 12

## Positions jump

**Full source pages** · [D 21–22](../playbooks/direction-master.md#page-21) · [D 25–33](../playbooks/direction-master.md#page-25) · [D 46](../playbooks/direction-master.md#page-46) · [A 8–11](../playbooks/directing-playbook.md#page-8) · [B 11](../playbooks/directors-bible.md#page-11) · [T 3](../playbooks/prompt-templates.md#page-3) · [T 8](../playbooks/prompt-templates.md#page-8) · [Y 9–10](../playbooks/case-decisions.md#page-9)

Compare the last usable moment to the first second of the continuation. Record left/right, foreground/background, intervening furniture, hands, eyelines, door states, hair and changes such as spilled material. Correct the start description to match the observed pose. Use the setup view for geometry and make each new shot explicit. Open from a different angle or on the listener. Compare the cut at normal speed with the sound muted before accepting it.

Sources — D 21–22, 25–33, 46 · A 8–11 · B 11 · T 3, 8 · Y 9–10

## Old outfit returns

**Full source pages** · [D 16–18](../playbooks/direction-master.md#page-16) · [D 21–22](../playbooks/direction-master.md#page-21) · [D 28–34](../playbooks/direction-master.md#page-28) · [D 48–55](../playbooks/direction-master.md#page-48) · [X 7–10](../playbooks/case-production-log.md#page-7) · [Y 8–10](../playbooks/case-decisions.md#page-8)

Find the first frame of the wrong garment. Is it already there before the person moves, or does it appear when the view changes? Compare every visible cuff, strap, collar and shoe in the face still, setup, outfit image and room master. A correct flat lay cannot cancel a full old costume in the attached reverse.

For an apron that reappears after a time jump, inspect the empty room for a figure at the counter. If present, follow repair/room. If the face view includes the old apron, prepare a corrected full view at the right stage. Keep one face source and the new clothes-only overhead lay. Repeat the exact material, cut and color in each visible shot. Record the reason for the change. Check the shoulder in the close-up, sleeves in the insert and feet at the exit.

For a continuous moment preserve the old garment until the approved change actually happens. Replacing it early creates the opposite error. If the sleeve gained a stain during the action, carry the observed mark forward along with the garment description.

Sources — D 16–17, 21–22, 28–34, 48–55 · X 7–10 · Y 8–10

## Return to a contaminated room

**Full source pages** · [D 16](../playbooks/direction-master.md#page-16) · [D 21–24](../playbooks/direction-master.md#page-21) · [D 35–40](../playbooks/direction-master.md#page-35) · [D 48–55](../playbooks/direction-master.md#page-48) · [D 59](../playbooks/direction-master.md#page-59) · [X 8–11](../playbooks/case-production-log.md#page-8) · [Y 2–12](../playbooks/case-decisions.md#page-2)

Compare fixed landmarks first. If the door, counter and window have changed places, locate the first reviewed wide of that room. Do not keep inheriting later approximations. Check whether a reverse was ever seen. If the new composition exposes an unknown wall, flag the gap and plan a compatible view from known geometry.

For a later visit, regenerate an empty full-size plate from the approved master. Remove former occupants, their shadows, reflections, temporary accessories and any object state that no longer applies. Keep permanent furniture, worn edges and scale. Zoom into newly exposed surfaces. A missing chair leg, second doorway or reflection of the former actor can survive a convincing first impression. Match lighting on unchanged surfaces. Avoid copying a low-frequency silhouette back into the cleaned area.

Reintroduce today's cast, approved clothes and required props through their own assets. Check a side-by-side with the first scene for architectural identity. Compare the time and weather separately. If location identity still fails, withhold the room. For an immediate continuation retain people in the setup and use strategy/linked instead.

Sources — D 16, 21–24, 35–40, 48–55 · X 8–11 · Y 2–12

## Stage or complexion changes

**Full source pages** · [D 21–24](../playbooks/direction-master.md#page-21) · [D 31–34](../playbooks/direction-master.md#page-31) · [D 53–55](../playbooks/direction-master.md#page-53) · [C 4–6](../playbooks/color.md#page-4) · [X 9–11](../playbooks/case-production-log.md#page-9) · [Y 8–12](../playbooks/case-decisions.md#page-8)

Place two sharp views of the same person at similar scale side by side. Check bone structure, apparent age, build, hairline, makeup, distinctive marks and the approved body stage before comparing brightness. A physically different stage needs the correct approved source. Avoid disguising it with a grade.

If the identity matches, compare a cheek, the white of the eye, a neutral surface and clothing. A red face against a stable neutral wall suggests a local tint issue. A cast across all four suggests a broader balance shift. Compare light direction and sky before changing color. If a package of new assets, camera positions and lighting choices fixed a previous attempt, the case does not tell you which individual change worked.

Check the corrected reference at full size and in motion beside the previous shot. Use strategy/frame-match for identical compositions, strategy/grade for the actual timeline. If the mark or age change belongs to the story, record its onset and preserve it across angles until its scripted end.

Sources — D 21–24, 31–34, 53–55 · C 4–6 · X 9–11 · Y 8–12
