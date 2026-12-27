# Case study · Production log

> Anonymized source transcription · X · 13 pages. Read the [producer decisions](../docs/decisions.md) before applying examples. [Guide index](README.md)

## Page 1

### Case Study: Project B (CASE-B)

December 2026  · Production author

All nine scenes of the Brand R aged-garlic mini-movie were generated as 22 final clips, and most of the lost time came from five causes: generated location images, references that showed the wrong people or clothes, raw screenshots used as references, connected parts built from too few or wrong frames, and details left to the video model instead of made as props. This file records what went wrong, what fixed it, and the strategy used for each kind of scene.

### The project at a glance

| Item | Detail |
| --- | --- |
| Brief | CASE-B, “Project B”, cinematic realistic drama mini-movie, top of funnel |
| Product | Brand R aged odorless garlic softgels with CoQ10 |
| Story | A sick, wealthy man lets a 91-year-old gardener in at his gate. The gardener explains his arteries with a branch, tells of his grandfather’s aged garlic, and over six months the man and his father’s bonsai recover |
| Cast | Elias in five body stages (before, month 1, month 3, month 6, after), plus Elias’s father and younger Elias; Kenji; Leon; a doctor |
| Locations | Front gate and drive, stone stairs, courtyard with the bonsai, potting shed, kitchen, doctor’s office, courtyard at golden hour |
| Format | 9:16 render with a 4:5 safe area, 1080p, dialogue and natural sound generated with the picture |
| Output | 9 scenes, 22 final clips of 20 to 30 seconds, final edit 7 min 53 s |
| Fixed rules from the producer | Script locked word for word; the pouch element is the correct label; all voices American; AI-only footage |

## Page 2

### Tools and what each was used for

| Job | Tool | How it was used | Verdict |
| --- | --- | --- | --- |
| Video | Seedance 2.5 on Higgsfield | Reference mode with image references and saved elements, audio on, 4 to 30 s clips; about 7 to 8 minutes per render | Used for every clip |
| New faces | Seedream 5.5 | Five variants per character in the first rounds | Good for unseen faces |
| Face and body refinement | GPT Image 2 | Heavy, fit, younger and month-by-month versions of Elias; the father; then saved as character elements | Best control over one person’s body stages |
| Props and wardrobe | GPT Image 2 at 2K | Clothes-only flat lays, notebook sketches in three states, bonsai in three states, tool roll, removing people from location frames | Used throughout |
| Screenshot regeneration | GPT Image 2.6 at 4K, high quality | A video frame in, the same picture out sharp; also the clay jar of black garlic and cleaned empty locations | The method that kept quality from part to part |
| Upscaler | Higgsfield image upscale | Tried on three frames | Rejected: flat skin, changed faces |

## Page 3

| Job | Tool | How it was used | Verdict |
| --- | --- | --- | --- |
| Checking renders | Higgsfield cloud sandbox with ffmpeg and speech-to-text | Contact sheets, last-frame grabs, scene-cut detection, word-level transcripts | Every clip was checked this way before the next was built |
| Organisation | Higgsfield project folders | props , locations , scenes , each with scene 1  to scene 9 | Every generation filed when created |

### Strategy by scene type

Every scene fell into one of three types, and each type had its own method.

| Type | Meaning | Scenes on this project | What the scene starts from |
| --- | --- | --- | --- |
| Standalone | A place and moment that borrows nothing from another scene | Scene 1 (gate), scene 6 opening (kitchen), the doctor’s office in scene 7 | Words for the location, flat lays, props, elements |
| Connected | One unbroken moment split into parts, or scenes that run into each other in the same place | Scene 2 (2 parts), scene 3 (4 parts), scenes 4 and 5 (7 parts in the shed), scene 6 (2 parts), scene 9 (2 parts) | Regenerated stills from the end of the part before |
| Dependent | A scene that returns to a place first shown in another scene, at a different time | Scene 7 (gate, drive and stairs from scenes 1 and 2), scene 8 (gate and courtyard) | Cleaned, empty location stills from the first render of that place |

### Standalone scenes

Method that worked

1. No location image. The place is described in the video prompt as a real, worn, lived-in location, with the light given a direction.

2. One clothes-only flat lay per character and one prop image per important object.

## Page 4

3. Character elements named in the prompt, with the full outfit written out again.

4. Blocking written with named sides and each person named.

5. The clip is checked on frames and transcript, then used as the source of location stills for any later scene in that place.

What it looked like on scene 1. The first attempt used a generated gate image and the greenery looked artificial. The scene was rendered again with the gate, the stone posts, the drive and the autumn trees described in words, and it came out as a real location. Two blocking errors were fixed in words: Elias had to stand on Leon’s side of the gate, and the tool roll had to be “exactly one, carried by Kenji alone”. The whole scene was fitted into one 30-second clip.

### Connected scenes

Method that worked

1. Split the scene into parts on story beats, as few as the word count allows.

2. Render the first part with a wide of the setup and a shot onto each character.

3. Wait for it. Review it.

4. Take three or four frames from its end section: the last frame, a view onto each character with their background, and a wide.

5. Regenerate each frame with GPT Image 2.6 at 4K, keeping wrinkles, dark circles, dull skin and the light exactly as they are.

6. Write the next part: it opens from the previous end state, on a different camera angle or on the other character, with new angles in every shot.

7. Tell the model what each still is for, that the stills are consistency references only, and that the wide is a map.

8. Render, review, repeat. One part at a time; other scenes run in parallel while this one waits.

What it looked like on scene 4. The shed scene is where this method was worked out, one correction at a time. Part 4.2 was rendered several times: first with the hand shown drawing (wrong), then with one reference only (composition drifted), then with frames from the start of 4.1 (positions changed), then with raw frames (quality fell), then with upscaled frames (rejected), then with regenerated frames that smoothed Elias’s face (dark circles lost), then with the notebook held too long on screen. The final 4.2 used four regenerated end-section stills, seven shots and a 3-second look at the finished sketch. Parts 4.3, 4.4 and all of scene 5 then followed the same method with far fewer re-renders.

## Page 5

### Dependent scenes

Method that worked

1. The scene that shows the place first is rendered and reviewed first.

2. Frames of the place are cut from it.

3. If the frames show people whose clothes, body stage or presence differ from the new scene, the people are removed with GPT Image and the empty place is regenerated in high quality.

4. The new scene attaches the empty location stills, its own flat lays and the element for the right body stage.

5. The time change is stated in words in the prompt.

What it looked like on scene 7. Scene 7 returns to the gate, the drive and the stairs one month and three months later, with Elias at a lighter body stage and in different clothes. Cleaned, empty stills of the gate, the drive and the stairs were made from scenes 1 and 2 and used as the location references, with a new outdoor flat lay for Elias and the month-1 and month-3 elements. The scene was made as three clips, one per time card.

Where the method was not followed. Scene 3.1 used a courtyard frame from an early scene 8 take that still had both men in it, and their scene 8 clothes appeared. Scene 9 was described fresh in words to fix its light, so its courtyard does not match scene 8.

### Scene-by-scene log

| Scene | Place | Type | Final clips | What it was built from | Main problems | State of the final take |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Front gate | Standalone | 1 (30 s) | Location in words, flat lays, tool roll prop, elements | Fake greenery from a location image; Elias on the wrong side of the gate; scene had to fit 30 s | Approved by the producer |
| 2 | Stone stairs | Connected, 2 parts; same day and outfits as scene 1 | 2 | 2.2 from the last frame of 2.1 on a different angle | 2.1 has a defect in its opening wide | Usable; opening wide flagged |

## Page 6

| Scene | Place | Type | Final clips | What it was built from | Main problems | State of the final take |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | Courtyard, bonsai | Connected, 4 parts | 4 | Flat lays shared with scenes 1 and 2; bonsai prop (dying) | 3.1 wrong outfits from a frame with people in it; a face frame used as a wardrobe reference; 3.3 missing the last frame; 3.4 too many references | Done |
| 4 | Potting shed | Connected, 4 parts | 4 (27 to 30 s) | End-section stills regenerated at 4K; notebook prop in three states | The whole chain method was worked out here (see errors) | Words correct; 4.3 has a stray wide from 26.67 s (trim at 26.6 s); Elias’s eye circles red-purple in close-ups |
| 5 | Potting shed, same moment | Connected, continues scene 4’s chain, 3 parts | 3 (21 to 28 s) | Shed stills from scene 4; clay jar of black garlic prop | None serious | Words correct; jar insert matches the prop |
| 6 | Kitchen | Connected, 2 parts | 2 (27 and 28 s) | Pouch element, flat lays (pajamas, cardigan), kitchen stills from 6.1 | Kenji ended holding a leaflet in place of the pouch; two pronunciation re-renders | Done; pouch in the right hands |
| 7 | Bedroom, gate, drive, stairs, courtyard, doctor’s office | Dependent on scenes 1 and 2 for locations; three clips, one per time card | 3 (26, 27, 20 s) | Cleaned empty stills of gate, drive and stairs; month-1 and month-3 elements; new flat lays; bonsai recovering and healthy props | First version split into too many sub-clips and looked staged; redone as three realistic clips | Lines correct; clock reads about 7:00 where 6:10 was wanted; trees still autumnal; bonsai large in the three-month clip |
| 8 | Gate and courtyard | Dependent | 1 (30 s) | An early take | Never redone with the final method | Old take; no verdict from the producer |

## Page 7

| Scene | Place | Type | Final clips | What it was built from | Main problems | State of the final take |
| --- | --- | --- | --- | --- | --- | --- |
| 9 | Courtyard at golden hour, to camera | Connected, 2 parts | 2 (30 and 29 s) | 9.1 from words; 9.2 from three regenerated stills of 9.1 | 9.1 fake look and giant bonsai; two jobs running for 9.1; 9.2 clothes changed, then low quality | Realistic and consistent between parts; courtyard does not match scene 8 |

Total: 22 final clips. Superseded takes were left in their scene folders.

### Errors and fixes

One cause sits behind most of them: the video model copies whatever it is shown and cannot tell which part of a reference was meant.

### Characters (before any scene)

| Problem | Cause | Fix |
| --- | --- | --- |
| Leon did not look like a serious security man | Generic prompt | New faces: Black, big, serious, with no scar or wound |
| Elias looked bloated, “pregnant-like”, then too fit | “Heavy” left to the model | Body described precisely; new unseen faces; a reference image for the build |
| Dull skin came out as a grey face | “Dull skin” over-applied | Regenerated with natural skin tone, dark circles and tiredness only |
| Fit version still looked old | One prompt asked for fit and young together | Done in steps with GPT Image 2: slimmer body and face, then dark circles removed, then younger |
| Elias’s father looked the same age as Elias | No age gap stated | Five new faces with GPT Image 2, same heavy build, visible dark circles |

## Page 8

| Problem | Cause | Fix |
| --- | --- | --- |
| Body stages had to stay one person | Separate generations drift | Every stage made from the approved fit image and saved as its own element |

### Locations

| Problem | Cause | Fix |
| --- | --- | --- |
| Greenery and sets looked fake (scenes 7 and 8, first takes) | Location plates generated as images and attached | No location images; the place described in the video prompt |
| The gate differed between scenes | Scenes sharing the gate rendered in parallel from text | Scene 1 first; its frames became the gate for later scenes |
| Giant bonsai, flat studio light (9.1) | A courtyard image and a bonsai image composited by the model | Both images dropped; height, distance and sun direction written |
| Scene 9 courtyard does not match scene 8 | Scene 9 described fresh to fix its light | Not fixed; a reused place must come from its first render |

### Wardrobe and references

| Problem | Cause | Fix |
| --- | --- | --- |
| Wrong outfits in 3.1 | A location frame with two men in other clothes | Men removed with GPT Image; empty place used |
| A face frame used to show a jacket | Video frame as wardrobe reference | Clothes-only flat lays for every outfit |
| Last frame left out of 3.3 | The no-face rule applied to continuity frames too | Last frame always attached; no-face rule is for wardrobe only |
| Four references on 3.4, three irrelevant | Frames from 3.1 attached “for safety” | Only relevant images |

## Page 9

| Problem | Cause | Fix |
| --- | --- | --- |
| Clothes changed in 9.2 | The saved element’s own outfit overrode the stills | Element dropped; look taken from the stills of 9.1 |

### Props

| Problem | Cause | Fix |
| --- | --- | --- |
| Notebook sketch unreadable (4.1) | The model invented the drawing | Notebook prop in three states; a plain perspective pipe with arrows |
| Drawing hand looked wrong; sketch on screen 8 s (4.2) | Close-ups of the act of drawing | Drawing only from a wide with pages hidden; finished sketch for 3 s |
| Bonsai fully brown | State left to the model | One prop per state: dying, recovering, healthy |
| Pouch and leaflet swapped hands (6.1) | Two loose objects, no owner stated | “Exactly one pouch and exactly one leaflet”, owner per shot |
| Duplicate tool roll (scene 1) | Count not stated | “Exactly one tool roll, carried by Kenji alone” |
| Clock shows the wrong time (scene 7) | Time written in the prompt only | Not fixed; needs a clock prop |

### Connected parts and quality

| Problem | Cause | Fix |
| --- | --- | --- |
| Composition drifted (4.2) | One reference frame | Last frame + a view onto each character + a wide |
| Positions changed between parts | Frames taken from the start of the previous part | Frames from the end section |
| Elias’s background invented | No frame of his side of the shed | A view onto each character in every set |

## Page 10

| Problem | Cause | Fix |
| --- | --- | --- |
| Quality fell part to part | Raw 1080p frames as references | Frames regenerated with GPT Image 2.6 at 4K |
| Flat skin, changed face | Upscaler | Upscaler dropped |
| Dark circles and wrinkles removed | Image model beautifies | Prompt lists what to keep; unretouched skin |
| Dark circles too red | Over-correction in the regenerated still | Flagged; not fully fixed |
| Stray wide at the end of 4.3 | The wide reference played as a shot | Wide called “a map”; “exactly N shots”; handoff frame taken before the stray cut |
| 9.2 soft and washed out | Extreme close-up, sun in frame, no close-up reference | Close-up still added; head-and-shoulders shot; sun out of frame |

### Planning, voice and words

| Problem | Cause | Fix |
| --- | --- | --- |
| Scene 7 in five sub-clips | Over-splitting | Three clips, one per time card |
| Two jobs live for 9.1 | Voice profile reworded, then resubmitted silently | Profile pasted unchanged; one submission; resubmissions reported |
| “Brand R”, “S-allyl cysteine”, “CoQ10” mispronounced | Model reads the spelling | “Brand R spoken form”, “S Allal Cisteen”, “Co Enzyme Q 10” in spoken lines only |
| Script names K2, the pouch shows CoQ10 | Script and label disagree | Pouch element treated as correct for the picture; spoken words left as scripted |

## Page 11

### Difficulties

- Render time sets the pace. Each clip took 7 to 8 minutes, and a connected part cannot start until the one before it is finished and checked. The shed chain (scenes 4 and 5, seven parts) was the slowest stretch of the project.

- A defect spreads down a chain. A soft face, a changed outfit or a wrong position in one part is copied into every part after it, so each part had to be checked on frames before the next was written.

- The model has no sense of which part of a reference matters. Every image had to be cleaned to carry one message, and every still had to be explained in the prompt.

- Image models beautify faces. Keeping Elias sick-looking through regeneration needed the skin details listed every time, and the color still drifted.

- Fine hand actions cannot be generated reliably. Drawing, and handing objects between two people, had to be staged around instead of shown.

- Speech-to-text is an imperfect checker. It missed a quiet “Yeah” and misheard “Elias”, so a few words could only be confirmed by ear.

- A long session loses its early context. Folder IDs, element IDs and chosen takes had to be kept in a running note to carry on.

- The method was learned during the project, not before it. Most re-renders of scene 4 were spent discovering rules that are now written down.

### What is still unresolved

| Item | Where | Suggested action |
| --- | --- | --- |
| Scene 8 is an early take made before the final method | Scene 8 | Redo it from scene 9’s courtyard stills, or from the scene 3 courtyard, so the two match |
| Scene 9’s courtyard differs from scene 8’s | Scenes 8 and 9 | Solved by redoing scene 8 |
| Elias’s dark circles are red-purple in shed close-ups | Scenes 4 and 5 | Color-correct in the grade, or regenerate the stills with the color described |
| Stray wide shot at the end of 4.3 | 4.3, from 26.67 s | Trim at 26.6 s in the edit |

## Page 12

| Item | Where | Suggested action |
| --- | --- | --- |
| Clock reads about 7:00 | Scene 7, one month | Clock prop and one re-render, or cover with an insert |
| Trees still autumnal after months have passed | Scene 7 | State the season in the prompt and re-render, or accept |
| Bonsai large in frame | Scene 7, three months | State its height and distance |
| Defect in the opening wide | 2.1 | Trim the opening or re-render |

### What to do differently next time

1. Ask which video model to use, then read its limits, before planning anything.

2. Map every scene as standalone, connected or dependent before the first generation, with what each takes and what it waits for.

3. Build all flat lays and props first, including a prop for every clock, screen, drawing and changing object.

4. Describe a place in words the first time and reuse it only from frames of that first render.

5. Use the regenerated-stills method from the first connected part, not after the fourth re-render.

6. Never build on a clip that has not been checked on frames and transcript.

7. Paste voice profiles unchanged, submit one job per clip, and report any resubmission at once.

8. Stop at two re-renders, report the defect, and move on.

These are written up in full in the master file, AI Mini-Movie Master File: Direction and Scenes Generation.

### After the scenes: captions and music

Caption layer. A green-screen caption layer was built for the final edit: 186 captions, wording from the script, timing from the audio.

## Page 13

| Problem | Cause | Fix |
| --- | --- | --- |
| The usual speech-to-text model could not be downloaded | Its host was blocked in the workspace | A Parakeet speech model from GitHub, run locally, gave word-level timings |
| Captions stayed on screen after the b-roll changed | The transcript stretched the last word of each sentence into the silence, so the end-on-cut rule did not fire | Real word ends estimated from word start and length; captions end exactly on the cut |
| Captions blinked off and on between lines | Every caption ended shortly after its last word | When the pause is 0.75 s or less, the caption holds until the next one replaces it |
| Captions jumped up and down | Each caption was moved to avoid mouths and the pouch | One fixed position for the whole video |
| Positions were off on the real timeline | The layer was built and checked on a 1:1 export, but the edit is 9:16 and framed differently shot by shot | Layer rebuilt at 1080x1920; positions should be checked against the 9:16 edit |
| Font | Proxima Nova Semibold was not supplied | Metropolis SemiBold used as the stated fallback |

Music. Prompts were written for instrumental tracks that follow the story: a problem theme in D minor, an explanation track for the shed, a memory theme for the grandfather’s story, a transformation track with three lifts for one, three and six months, and a closing track in D major for the message to camera. All share one felt-piano four-note motif, with a koto-like plucked string from the gardener’s explanation onward. The general method is in the Background Music File for Mini-Movies.
