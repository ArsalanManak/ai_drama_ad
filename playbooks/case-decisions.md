# Case study · Decisions and repairs

> Anonymized source transcription · Y · 16 pages. Read the [producer decisions](../docs/decisions.md) before applying examples. [Guide index](README.md)

## Page 1

### Case Study: Project B (CASE-B)

December 2026  · Production author

### Summary

Most wasted renders came from what the video model was shown, not from the model itself: generated location images, frames with the wrong people in them, raw screenshots, and too few frames between connected parts. Cleaning the references before rendering solved more problems than re-rendering did.

The project is CASE-B, a 9-scene photoreal drama ad for Brand R Aged Odorless Garlic with CoQ10. The final edit runs 7:53, rendered in 9:16 at 1080p as 22 clips. Video came from Seedance 2.5 and stills from Seedream 5.5, GPT Image 2 and GPT Image 2.6, all on Higgsfield.

Three rules did most of the work:

1. Sort the scenes first. Standalone, connected and dependent scenes each need different references, and a dependent or connected scene started early is rendered twice.

2. Give every reference one job. A place is described in words the first time and copied from frames after that; a wardrobe image shows clothes only; a frame with the wrong people in it is cleaned before use.

3. Carry a connected scene on regenerated stills. The last frame, a view onto each character and a wide, taken from the end of the part before and regenerated in high quality with the skin kept as it is.

Causes in this document are best readings from comparing takes, because the model does not explain its choices.

### Pick the strategy before generating

A scene’s references depend on what it borrows from another scene. Draw the dependency map first, because starting a connected or dependent scene early means rendering it twice.

## Page 2

**What a scene borrows from another scene decides its references**

| Borrows from another scene? | Same moment or a later time? | Strategy | References |
| --- | --- | --- | --- |
| no | | Standalone | Place described in the prompt · Clothes-only flat lays, props · Saved character elements · No frames from other scenes |
| yes | same moment | Connected | Last frame of the part before · A view onto each character · One wide of the setup · All regenerated, new camera angle |
| yes | later time | Dependent | Wait for the first render of the place · Its frames, people removed · Own flat lays, right body stage · Time change stated in words |

Choosing the reference strategy for a scene

A scene that borrows nothing is standalone. One that carries on the same moment is connected and starts from stills of the part before. One that returns to a place at a later time is dependent and takes only the empty place.

### Dependency map for this ad

Chains can run at the same time. Clips inside a chain run in order, each waiting for the check of the one before.

| Chain | Order | What carries over |
| --- | --- | --- |
| Arrival day | 1 → 2.1 → 2.2 → 3.1 → 3.2 → 3.3 → 3.4 | Day-one outfits and the tool roll; each new place (stairs, courtyard) is described once, then carried on stills |
| Potting shed | 4.1 → 4.2 → 4.3 → 4.4 → 5.1 → 5.2 → 5.3 | The shed, positions, notebook, mug, light, both men’s faces and skin |
| Kitchen | 6.1 → 6.2 | The room, pajamas and cardigan, the pouch |
| Gate, drive and stairs | 1 and 2, later 7 | The places only, with the people removed; Elias’s body stage and clothes change |
| Courtyard | 3, later 7 and 8 | The courtyard and plinth; the bonsai changes state |

## Page 3

| Chain | Order | What carries over |
| --- | --- | --- |
| Ending to camera | 9.1 → 9.2 | Golden-hour courtyard, cream linen shirt, pouch at chest height |

A mistake in 4.1 therefore reaches 5.3. Scenes 1, 7 and 8 were first rendered in parallel from text, which gave three different gates; scene 1 then went first and the others followed from its frames.

### Tools and models

Four AI models make pictures. Everything else is free processing that costs no generation credits.

| Step | Tool | Settings or note |
| --- | --- | --- |
| New, unseen character faces | Seedream 5.5 | Five variants per character in the first rounds |
| Character refinement and body stages | GPT Image 2 | Heavy, fit, younger and month-by-month versions of one man, then saved as Higgsfield elements |
| Clothes-only flat lays and prop images | GPT Image 2 | 2K, high quality; also used to remove people from a location frame |
| Video with dialogue and sound | Seedance 2.5 | omni_reference  mode, 9:16, 1080p, audio on, 4 to 30 s per clip, about 7 to 8 minutes per render |
| Grab a frame from a video | FFmpeg | Full size, from the end section of the clip |
| Add detail to that frame | GPT Image 2.6 | Use case edit , quality high, 4K, the frame as the only reference |
| Upscale a frame | Higgsfield image upscale | Tried on three frames and rejected: flat skin, changed faces |
| Review a clip | FFmpeg contact sheet | Stills across the clip, the last frame, and the exact cut times |

## Page 4

| Step | Tool | Settings or note |
| --- | --- | --- |
| Check spoken lines | faster-whisper | Transcript with word times, compared with the script |
| Keep assets in order | Higgsfield project folders | props , locations , scenes , each with scene 1  to scene 9 |

Higgsfield detail: omni_reference  mode needs at least one attached image. Elements written in the prompt do not count.

### Standalone scenes

Describe the place in words, attach clothes-only flat lays and prop images, and use saved elements for the people. Scene 1 at the gate was made this way, and it became the source of the gate for every later scene.

1. Attach no location image. Describe the place in the prompt as a real, worn location: named materials, flaws, signs of use, the season.

2. Give the light a direction: where the sun is, what is in shade, where shadows fall.

3. Attach one clothes-only flat lay per character and one image per important prop.

4. Name each saved element, then write the full outfit again in the wardrobe text.

5. Write the blocking with named sides and named people.

6. State “exactly one” for any prop that could duplicate, and who carries it.

7. Check the clip on frames and transcript before any other scene borrows from it.

### Example: scene 1

| Version | What changed | Result |
| --- | --- | --- |
| First take | A generated gate image attached as the location | Greenery looked artificial and the set looked staged |
| Take without a location image | Gate, stone posts, drive and autumn trees described in the prompt | A real-looking place, built in one light with the people |

## Page 5

| Version | What changed | Result |
| --- | --- | --- |
| Blocking fix | INSIDE and OUTSIDE the gate written with each man named; “exactly one tool roll, carried by Kenji alone” | Elias on Leon’s side, one tool roll |
| Final | Whole scene fitted into one 30 s clip | Approved; its frames became the gate for scenes 7 and 8 |

The trade-off is that a place made from words exists only in that render. Any scene that returns there must wait for it and copy it from frames.

### Connected scenes

Start each part from regenerated stills of the end of the part before, on a new camera angle, one part at a time. This is what fixed the shed scene, parts 4.1 to 4.4, and it carried scenes 5, 6 and 9.

1. Split the scene on story beats into as few parts as the word count allows.

2. Render the first part with a wide of the setup and a shot onto each character.

3. Wait for it to finish and check it. Never start two parts of one scene together.

4. Take three or four frames from its end section: the last frame, a view onto each character with their background, and one wide.

5. Regenerate each frame in high quality, keeping wrinkles, dark circles, dull skin and light as they are.

6. In the prompt, say what each still is for, that the stills are consistency references only, and that the wide is a map of where everything stands.

7. Open the next part from the previous end state, on a different angle or on the other character, and write new angles for every shot.

8. Keep wardrobe text, lighting text and voice profiles word for word the same in every part.

9. While one chain waits on a render, run other chains and build assets.

## Page 6

### Example: scene 4.2

|  | Failed set | Working set |
| --- | --- | --- |
| Number of frames | One, the last frame of 4.1 | Four: last frame, Kenji’s side, Elias’s side, a wide |
| Where the frames came from | The start of 4.1 | The end section of 4.1 |
| Frame quality | Raw 1080p, then upscaled | Regenerated with GPT Image 2.6 at 4K |
| Elias’s face | Smoothed, dark circles gone | Prompt lists what to keep; skin unretouched |
| The drawing | Hand shown drawing in close-up; sketch held 8 s | Drawing seen from a wide with pages hidden; finished sketch for 3 s |
| Camera | Repeated the reference framings | Seven shots, each a new angle |

Reusing stills across parts: keep a regenerated still for the next part if nothing in it has moved. The last frame is always new.

### Example: scenes 6 and 9

| Problem | What fixed it |
| --- | --- |
| Kenji ended 6.1 holding a leaflet in place of the pouch | “Exactly one pouch and exactly one leaflet”, with the owner of each named to the last frame |
| 9.1 looked fake, with a giant bonsai and flat light | Attached courtyard and bonsai images dropped; tree height, distance and low back sun written |
| Clothes changed in 9.2 | Elias’s element dropped; his look taken from the stills of 9.1 |
| 9.2 soft and washed out | A regenerated close-up still added; final shot at head and shoulders; sun kept out of frame |

## Page 7

### Dependent scenes

Take the place from the first render of that place, remove the people if they differ, and state the time change in words. Scene 7 returns to the gate, the drive and the stairs months later and was made this way.

1. Render and check the scene that shows the place first.

2. Cut frames of the place from it: a wide and each side.

3. Compare the people in those frames with the new scene. If their clothes, body stage or presence differ, remove them and regenerate the empty place.

4. Attach the empty location stills, the new scene’s own flat lays, and the element for the right body stage.

5. Leave the location description out of the prompt, because the place comes from the frames.

6. Write the time change in the setting: season, weather, light.

7. Make a prop for anything that changed state, such as the bonsai recovering.

### Example: scenes 3.1 and 7

| Problem | What fixed it |
| --- | --- |
| Both men wore scene 8 clothes in 3.1 | The courtyard frame showed them in those clothes; they were removed with GPT Image and the empty courtyard was used |
| The gate looked different between scenes | Scene 1 rendered first; cleaned stills of the gate, drive and stairs made from scenes 1 and 2 |
| Scene 7 looked staged and was cut into five sub-clips | Remade as three clips, one per time card, from the cleaned stills with new flat lays and the month-1 and month-3 elements |
| Bonsai fully brown when it should be dying | One prop per state: dying, recovering, healthy |

### Working around one bad shot

When a take is right except for one moment, trim it or build past it instead of rendering the whole clip again. Part 4.3 was right until an unplanned wide appeared at 26.67 s.

## Page 8

- Find the exact cut time with scene-cut detection.

- Take the handoff frame for the next part from just before the bad shot, at 25.6 s.

- Note the trim point for the editor: cut 4.3 at 26.6 s.

- Fix the cause in the next prompt, so the fault does not repeat: “exactly N shots”, “the clip ends on shot N”.

### Problem log

Reference errors were the most repeated problem, and each traced back to the images attached rather than the wording.

### Characters, faces and clothes

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Elias looked bloated, then too fit | Character sheet | “Heavy” left to the model | Body described precisely, with a build reference; new unseen faces |
| Dull skin came out as a grey face | Character sheet | “Dull skin” applied to the whole face | Natural skin tone with dark circles and tiredness only |
| Fit version still looked old | Character sheet | Fit and young asked for in one prompt | Done in steps with GPT Image 2: slimmer, then dark circles removed, then younger |
| Elias’s father looked his age | Character sheet | No age gap stated | Five new faces, same heavy build, visible dark circles |
| Both men in the wrong outfits | 3.1 | A location frame showing them in scene 8 clothes | Men removed from the frame; empty place used |
| A soft face risked replacing the element | 3 | A video frame of the character used as a wardrobe reference | Clothes-only flat lays for every outfit |
| Clothes changed between parts | 9.2 | The saved element’s own outfit overrode the stills | Element dropped; look taken from the stills of 9.1 |

## Page 9

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Elias looked clean and rested | 4.2 | The image model smoothed the regenerated still | Prompt lists wrinkles, dark circles and dull skin to keep |
| Dark circles red-purple | 4, 5 | Over-correction in the regenerated still | Flagged; not fully fixed |

### Locations and light

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Fake greenery, staged set | 1, 7, 8 first takes | Generated location images attached | No location images; the place described in the prompt |
| The gate differed between scenes | 1, 7, 8 | Scenes sharing a place rendered in parallel from text | First render of the place first; its frames for the rest |
| Giant bonsai, flat studio light | 9.1 | A courtyard image and a bonsai image composited by the model | Both dropped; height, distance and sun direction written |
| Courtyard does not match scene 8 | 9 | Described fresh in words to fix the light | Not fixed; a reused place must come from its first render |
| Picture washed out | 9.2 | Low sun inside the frame | “The sun itself stays outside the frame” |

### Continuity between parts

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Composition drifted | 4.2 | Only one reference frame | Last frame, a view onto each character and a wide |
| Positions changed | 4.2 | Frames taken from the start of the previous part | Frames from the end section |

## Page 10

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Elias’s background invented | 4.3 | No frame showed his side of the shed | A view onto each character in every set |
| Quality fell from part to part | 4.3 | Raw 1080p frames as references | Frames regenerated at 4K |
| Flat skin and a changed face | 4.2 | Upscaler | Upscaler dropped |
| Positions and hands did not carry over | 3.3 | Last frame left out because it showed faces | Last frame always attached; the no-face rule is for wardrobe only |
| Scene pulled back to earlier positions | 3.4 | Three unrelated frames from 3.1 attached | Only relevant images |
| Stray wide at the end | 4.3 | The wide reference played as a shot | Wide called “a map”; “exactly N shots”; handoff frame taken before it |
| Last part soft | 9.2 | Extreme close-up with no close-up reference | Close-up still added; head-and-shoulders shot |

### Props and product

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Notebook sketch unreadable | 4.1 | The model invented the drawing | Notebook prop in three states; a plain perspective pipe with arrows |
| Drawing hand looked wrong | 4.2 | Close-ups of the act of drawing | Drawing only from a wide with the pages hidden |
| Sketch held about 8 s | 4.2 | Close-up given a long time range | Finished sketch for 3 s, then speaker and listener |
| Bonsai in the wrong state | 3, 7 | State left to the model | One prop per state |
| Pouch and leaflet swapped hands | 6.1 | Two loose objects with no owner stated | “Exactly one” of each; owner named to the last frame |

## Page 11

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Duplicate tool roll; Elias on the wrong side | 1 | Count and sides not stated | “Exactly one”; INSIDE and OUTSIDE with names |
| Clock shows about 7:00, not 6:10 | 7 | Time written in the prompt only | Open; needs a clock prop |
| Script names K2, pouch shows CoQ10 | 6, 9 | Script and label disagree | Pouch element treated as correct for the picture; spoken words left as scripted |

### Planning, voice and words

| Problem | Scene | Likely cause | Fix |
| --- | --- | --- | --- |
| Too many small clips | 7 | Three story beats split into five sub-clips | Three clips, one per time card |
| Two jobs live for one part | 9.1 | Voice profile reworded, then resubmitted without saying so | Profile pasted unchanged; one submission; resubmissions reported |
| Product words mispronounced | 6, 9 | Normal spelling | “Brand R spoken form”, “S Allal Cisteen”, “Co Enzyme Q 10” in spoken lines only |
| A quiet “Yeah” missing from the transcript | 4.4 | Speech-to-text misses quiet words | Listed for a check by ear; no re-render |

### Tool problems

| Problem | Likely cause | Fix |
| --- | --- | --- |
| Upscaled frames unusable | The upscaler flattens skin and alters faces | Regenerate with the image model instead |
| Regenerated frame beautified | Normal for the image model | List the skin details to keep in the prompt |
| Long session lost early IDs | Context limit | A running note of folder, element, prop and take IDs |

## Page 12

### Regenerating screenshots

Regenerate every frame with the image model before it is used as a reference, and tell the model which skin details to keep. A raw 1080p frame is soft, and each part built on one comes out softer than the last. An upscaler makes the frame larger but flattens the skin and can change the face.

1. Grab the frame from the end section of the checked clip: ffmpeg -sseof -0.08 -i part.mp4 -frames:v 1 last.png  for the last frame, or -ss &lt;time&gt;  for a view onto a character. Never crop.

2. Regenerate it with the prompt below: use case edit , quality high, 4K, same aspect ratio, the frame as the only reference, one frame at a time.

3. Name each person by their saved element so the face stays on model.

4. Compare the result with the original frame: face, skin detail and color, hands, props, light.

5. If something changed, regenerate again with that item described. Attach only a still that passed.

To clean a location frame, use the same settings with one change stated: the people are gone and the place is empty.

### Regeneration prompt

~~~text
Regenerate this exact film still as the same photograph at high resolution.
Everything stays identical to the reference: framing, camera angle, [each
person], their places and poses, faces, hair, expressions, eyelines, clothes,
[each object and where it is], [the background], [the light] and the colors.
[Character A] is <<<ELEMENT_ID>>>: the same [wrinkles / dark circles / puffy
eyes / dull skin / stubble] as in the reference and on the character sheet.
Skin is true to life and unretouched, as photographed on 35mm film: visible
pores, fine lines, creases, uneven natural tone, small blemishes. Real fabric
weave, fine natural film grain.
~~~

This keeps detail and identity when it works, but it does not guarantee color. Elias’s dark circles came back present but too red, so check the color of skin details as well as whether they are there.

## Page 13

### Prompt template

Write the prompt as JSON, one topic per field, and describe what should be seen rather than what should not. Replace the brackets and delete fields that do not apply.

## Page 14

~~~json
{
  "style": "Photorealistic live-action drama, 35mm film, natural light. Skin unretouched, with visible pores and fine lines.",
  "environment": "[First appearance of a place only] A real, lived-in place photographed as it is: [materials with wear, fixed features, flaws, signs of use]. Fine film grain, the plain honest look of documentary location photography.",
  "reference_images": "@image1 to @image4 are stills of this same scene, place and light. They are consistency references only; the camera angles of this clip are new. @image1 is the last moment of the previous part: [end state]. @image2 shows [NAME A]'s side: [background]. @image3 shows [NAME B]'s side and face. @image4 is a map of where everything stands.",
  "elements": "<<<ELEMENT_ID>>> is [NAME]. <<<ELEMENT_ID>>> is the product: copy its shape, colors and label exactly.",
  "wardrobe": "[NAME] wears [full outfit] exactly as the flat lay @imageN. This is his only top layer, the same in every shot.",
  "setting": "[Place, time of day, fixed set pieces]. [Time change in words, for a dependent scene].",
  "blocking": "[NAME A] is [INSIDE / on the LEFT], [NAME B] is [OUTSIDE / on the RIGHT], [object] stands between them.",
  "prop_states": "There is exactly one [prop]. From shot [n] to the last frame it is in [NAME]'s hands, and those hands hold it alone.",
  "lighting": "[Sun direction, what it rims, what sits in shade]. The same light in every shot. The sun itself stays outside the frame.",
  "camera_rule": "Exactly [N] shots, each from a fresh angle as described. The clip ends on Shot [N] and holds it to the final frame.",
  "framing": "Vertical 9:16. Faces, hands and key action sit between 15% and 85% of frame height.",
  "silence_rule": "The first full second and the last second and a half carry only natural sound.",
  "performance_rule": "Each character speaks exactly the words in quotes, word for word, once only. [NAME]: [acting note].",
  "shots": [
    "Shot 1 (0-5s): [size, lens, angle, who, one action]. NAME: \"line\" Hard cut."
  ],
  "audio": "Dialogue and natural location sound only: [sounds]. [NAME] voice: [fixed profile, pasted unchanged]."
}
~~~

- Use environment  the first time a place appears and reference_images  every time after. Never both for the same place.

## Page 15

- Paste voice profiles, wardrobe text and lighting text unchanged in every part of a scene.

- A close-up of a prop gets two to four seconds, then the camera returns to people.

- Leave music out of the clip and add it in the edit.

### Checks that save credits

Correct every image before rendering, because an image costs far less than a wrong video.

Before each render

- Scene type chosen, and the scene or part it depends on is finished and checked

- Place given in words or in frames, never both

- Every attached image relevant, clean and sharp, with its job stated in the prompt

- No attached image shows people, clothes or props that disagree with this clip

- For a connected part: last frame, a view onto each character and a wide, all from the end section and regenerated

- First shot on a new angle or on the other character

- Voice profiles pasted unchanged; pronunciation spellings in spoken lines only

- One submission for this clip

After each render

- Every scripted line spoken once, checked on a transcript

- Planned shots in order, with no stray shot at the end

- Face, skin detail, hair and clothes the same as the part before

- Place, light, props and positions unchanged

- Product label readable, one pouch only

- No drop in sharpness against the part before

- If it fails, at most two re-renders, then report and continue

### Still open

These are known flaws in the current takes, not solved problems.

| Scene | Flaw |
| --- | --- |
| 2.1 | Defect in the opening wide |

## Page 16

| Scene | Flaw |
| --- | --- |
| 4, 5 | Elias’s dark circles are red-purple in close-ups |
| 4.3 | Stray wide from 26.67 s; trim at 26.6 s |
| 7, one month | Clock reads about 7:00 where 6:10 was wanted; trees still autumnal |
| 7, three months | Bonsai large in frame; season still autumnal |
| 8 | An early take, never remade with the final method |
| 9 | Courtyard does not match scene 8 |

Smaller points to recheck by ear: the quiet “Yeah” in 4.4, “S-allyl cysteine” and “CoQ10” in 6.1, and a line in 6.2 that the transcript heard as “It doesn’t even”.

### Limits of the method

- A connected scene is slow by nature: each part waits 7 to 8 minutes for the one before it, then for its check and its stills.

- A place described in words never matches another render of the same words. Reuse frames when the place must stay the same.

- Image models beautify faces. Listing the details to keep holds them in place, but their color can still drift.

- Fine hand actions, such as drawing, cannot be shown reliably. They have to be staged out of view.

- Exact details written only in text, such as a clock time or a season, still go wrong. They need a prop or a frame.

- Pronunciation and quiet words cannot be confirmed from a transcript, so they need a human ear.
