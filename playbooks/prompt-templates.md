# Prompt Template Pack for AI Drama Ads

> Anonymized source transcription · T · 8 pages. Read the [producer decisions](../docs/decisions.md) before applying examples. [Guide index](README.md)

## Page 1

### Prompt Template Pack for AI Drama Ads

Paste-ready prompt templates for an LLM producing cinematic drama ads and mini-movies with GPT Image 2 and Seedance 2.5 in Higgsfield

Purpose. The production playbook explains the rules. This pack gives the exact wording to start from, so every prompt has the same structure and nothing is forgotten. Feed it to the LLM together with the playbook and the script.

How to use it. Text in [SQUARE BRACKETS] is a slot to fill. Text without brackets is fixed wording: paste it unchanged. @image1, @image2 ... refer to the reference images in the order they are attached. A character element is written as &lt;&lt;&lt;ELEMENT_ID&gt;&gt;&gt;. Spoken words go inside double quotes.

### Rules that apply to every template

- Positive phrasing only outside the quoted dialogue. Remove 'no', 'not', 'never', 'without', 'don't', 'avoid' and say what is present instead.

- Spoken words are copied from the script exactly, with the agreed pronunciation spellings.

- Count the words (about 2.5 per second on camera, 2.2 for narration) and make the shot times add up to the clip length.

- Name the outfit inside each shot as well as in the wardrobe block.

- Connected parts: the lighting, color, wardrobe, setting, blocking and voice text are copied word for word into every part.

### 1. Fixed blocks (paste unchanged into every video prompt)

~~~text
"style": "Photorealistic live-action drama, filmed on 35mm film, cinematic, rich and true-to-life,
          the look of a theatrical feature."

"motion_quality": "Smooth, natural real-time motion at a steady cinematic 24 frames per second,
          steady camera. Every person keeps breathing, blinking, shifting weight and reacting
          naturally through the very last frame of the clip; the action stays alive to the
          final frame."

"framing": "Vertical 9:16. Faces, hands and key action sit between 15% and 85% of frame height."

"silence_rule": "The first full second and the last full second of the clip carry only natural
          sound. All spoken words sit inside the seconds between them."

"camera_rule": "Every shot is steady with level framing unless a move is described. Each shot
          uses a fresh angle as described. People are large in frame: each figure fills at
          least half of the frame height. Only the quoted words are spoken."

"performance_rule" (opening): "Each character speaks exactly the words in quotes, word for word,
          and stays silent otherwise. Every scripted line is spoken exactly once. Every
          character's face, hair and build match their element and the reference images
          exactly. "
~~~

### Voice profile (write once per character, then paste unchanged in every clip)

~~~text
[NAME] voice: [pitch and texture: e.g. deep, gravelly baritone / warm, husky alto / light tenor]
with a [accent]; [ethnicity and nationality] [man/woman/boy/girl] of about [age]; [two or three
words of manner: slow, proud, plain-spoken].
~~~

## Page 2

### 2. Master video prompt

> **Source order preserved.** For production, follow the [master JSON order](direction-master.md#page-43) and the [producer decisions](../docs/decisions.md).

One JSON object per clip. Keep the keys in this order.

~~~text
{
 "style": [fixed block],
 "reference_images": "[see section 3]",
 "elements": "<<<ID_A>>> is [NAME A]: take only [his/her] face, build and hair from the element;
        [his/her] clothing is the outfit in [his/her] wardrobe image. <<<ID_B>>> is [NAME B]: ...",
 "wardrobe": "[NAME A], the same outfit in every shot, [garment] as the only top layer: [full
        outfit head to boots, hat, grooming]. [NAME B]: [full outfit].",
 "setting": "[Place], [time of day]: [the fixed set pieces and where they are].",
 "blocking": "[Who stands where; who is on the left and right in any wide shot; what is behind
        each person; who moves and when.]",
 "prop_states": "[Each prop: where it is at the start, every change with the shot number, where
        it is at the end.]",
 "lighting": "[Source] from [direction], [hard/soft], [temperature]; [sky]; natural believable
        skin tones; the same in every shot.",
 "color": "[Main color 1 as an object], [main color 2 as an object], [accent]; [overall feeling].",
 "camera_rule": [fixed block],
 "motion_quality": [fixed block],
 "framing": [fixed block],
 "silence_rule": [fixed block],
 "eyeline_rule": "[NAME A] and [NAME B] look at each other whenever they speak or listen, and each
        visibly reacts to the other's words. All eyes stay inside the scene.",
 "performance_rule": [fixed opening] + "[NAME A]: [emotional note]. [NAME B]: [emotional note].",
 "shots": [ "Shot 1 (0-[t]s): ...", "Shot 2 ([t]-[t]s): ...", ... ],
 "audio": "Dialogue and natural sound only: [three or four specific location sounds].
        [voice profile A] [voice profile B]"
}
~~~

### Generation settings

| Setting | Value |
| --- | --- |
| Model / mode | Seedance 2.5, reference mode with image references (at least one reference image is required) |
| Resolution / aspect | 1080p, 9:16 |
| Duration | Chosen from the word count and action; at most 30 s |
| Audio | On |
| Destination | The scene's own folder (the shared folder for connected scenes) |
| Reference order | Continuity frames first, then wardrobe images, then props. Number them @image1, @image2 ... in that order. |

## Page 3

### 3. reference_images wording

### Standalone scene

~~~text
"@image1 is the location: copy this exact place, its set pieces and its light. @image2 is
[NAME A]'s wardrobe for this scene. @image3 is [NAME B]'s wardrobe for this scene. @image4 is
[the prop]: copy it exactly."
~~~

### Next part of a continuous scene (strict chain)

~~~text
"@image1 is the last frame of the previous part of this same scene: this clip starts from
exactly this moment, with the same place, light, clothes, positions and the same objects in the
same hands. @image2 [and @image3] are further frames from the previous part: copy the place and
the light from them. @image[n] is [NAME A]'s wardrobe. @image[n] is [NAME B]'s wardrobe. Every
camera angle in this clip is new, as described in the shots."
~~~

### Later part of a discussion scene (three fixed screenshots plus the last frame)

~~~text
"@image1 is the last frame of the previous part: this clip starts from exactly this moment,
with the same objects in the same hands and the same positions. @image2, @image3 and @image4 are
the fixed composition references for this whole conversation: @image2 is the wide view with
[NAME A] on the left and [NAME B] on the right; @image3 is the view onto [NAME A] with [A's
background] behind [him/her]; @image4 is the view onto [NAME B] with [B's background] behind
[him/her]. Copy the place, the light, the sky and each person's own background exactly as these
show. @image5 is [NAME A]'s wardrobe. @image6 is [NAME B]'s wardrobe. Every camera angle in this
clip is new, as described in the shots."
~~~

### 4. Handoff blocks (every connected part)

Put the start state as the first sentence of blocking and the end state as the last sentence of the final shot. The end state of part N is pasted, word for word, as the start state of part N+1.

~~~text
START STATE: "At the first frame [NAME A] stands [position], [pose], holding [object] in
[his/her] [left/right] hand, [other hand: empty / resting on ...], wearing [hat]. [NAME B] stands
[position], [pose], [hands]. [Prop X] is [where]. [Prop Y] is [where]."

END STATE:   "At the last frame [NAME A] stands [position], [pose], holding [object] in
[his/her] [left/right] hand ... [NAME B] ... [Prop X] is [where]. [Prop Y] is [where]."
~~~

### prop_states patterns

~~~text
Stays put:      "[Prop] stays [where] for the whole clip."
Stays in hand:  "[Prop] stays in [NAME]'s [left/right] hand for the whole clip."
Changes once:   "[Prop] is [state 1] until Shot [n], when [NAME] [action]; from then on it is
                 [state 2]."
Changes hands:  "In Shot [n] [NAME A] hands [prop] to [NAME B]; from then on [NAME B] holds it in
                 [his/her] [left/right] hand."
Hidden:         "[Prop] stays below the bottom edge of the frame until Shot [n]."
Product:        "[Product] is a full-size [pack type] about [height] tall and [width] wide, clearly
                 larger than [NAME]'s hand; its printed front label faces the camera, large and
                 sharp."
Set down:       "In Shot [n] [NAME] sets [prop] down on [surface]; it stays there, untouched, to the
                 end of the clip."
~~~

## Page 4

### 5. Shot wording bank

Each shot sentence: number and time range, shot type and lens, where, who (with outfit), action, eyeline, then the line.

~~~text
Single on speaker:
 "Shot [n] ([t]-[t]s): Medium close-up on [NAME A], 50mm, [background behind A], in [his/her]
  [outfit], [his/her] eyes on [NAME B], [small action]. [NAME A]: \"[line]\" Hard cut."

Single on listener (reaction):
 "Shot [n] ([t]-[t]s): Close-up on [NAME B], 85mm, [background behind B], listening, [reaction that
  fits the line]. [NAME A], heard from beside the camera: \"[line]\" Hard cut."

Over-the-shoulder:
 "Shot [n] ([t]-[t]s): Over-the-shoulder shot, 50mm, from behind [NAME A]'s shoulder onto [NAME B],
  who [reaction]. [NAME A], [his/her] back to the camera: \"[line]\" Hard cut."

Tight two-shot:
 "Shot [n] ([t]-[t]s): Tight profile two-shot, 50mm, from the chest up, [NAME A] on the left and
  [NAME B] on the right, face to face. [NAME A]: \"[line]\" [NAME B] [reaction]. Hard cut."

Wide (establishing or master):
 "Shot [n] ([t]-[t]s): Wide shot, 28mm, [camera position]: both figures full height, [NAME A] on
  the left with [A's background], [NAME B] on the right with [B's background], [action].
  Only [location] sound. Hard cut."

Insert on hands or prop:
 "Shot [n] ([t]-[t]s): Close shot, 50mm, on [the prop / hands]: [precise action, which hand].
  Only [location] sound. Hard cut."

Tracking:
 "Shot [n] ([t]-[t]s): Lateral tracking shot, 35mm, chest height, moving beside [NAME] in
  [outfit]: [he/she] [walks/strides] [from where to where], eyes [where]. Hard cut."

Vehicle arrival:
 "Shot [n] ([t]-[t]s): Wide shot, 28mm: [the vehicle] drives in from [direction], slows and
  stops at [exact place]; the engine cuts out; [NAME] opens the door and steps down."

Product reveal:
 "Shot [n] ([t]-[t]s): Close shot, 85mm: [NAME] lifts the full-size [product] up into frame beside
  [his/her] face, its printed front label square to the camera, large and sharp, fingers
  gripping only its lower edge, [his/her] face soft behind it. [NAME]: \"[line]\""

Aerial:
 "Shot [n] ([t]-[t]s): Aerial shot drifting slowly forward over [place]: [what is happening
  below]. Only [location] sound. Hard cut."
~~~

## Page 5

### 6. Dialogue, narration and silence wording

~~~text
First line of the clip (creates the 1 s head):
 "... After one second of [location] sound, [NAME]: \"[line]\""
 Stronger version when speech keeps starting early:
 "... [NAME] [one-second action: looks up / takes a breath / sets the cup down], then:
  [NAME]: \"[line]\""

Last line of the clip (creates the 1 s tail and a living ending):
 "[NAME]: \"[line]\" [He/She] finishes by second [clip length minus 1.5]; in the final second
  and a half [he/she] [small action] and [the other person] [small reaction]."

Wordless shot:
 "... Only [location] sound."

Narration over picture:
 "[NAME], heard as narration: \"[line]\""
 plus in performance_rule: "[NAME]'s mouth stays shut and still whenever [his/her] narration is
 heard; [his/her] voice is laid over the picture."

Narration across several shots:
 "narration": "[NAME], heard as one continuous narration from second [t] to second [t], calm and
 clear, every word spoken once and exactly as written: \"[full text]\""

Off-screen voice:
 "[NAME], heard from off screen: \"[line]\""

Shout across distance:
 "[NAME], shouting toward [where]: \"[line]\""

Quiet line:
 "[NAME], low: \"[line]\""

Listener reactions to choose from (always match the line being heard):
 frowns / tilts head / looks down at own hands and back up / jaw tightens / slow nod /
 half laugh / eyebrows lift / folds arms / shoulders drop / swallows / glances away and back
~~~

### 7. Image prompts (GPT Image 2 unless stated)

### Wardrobe reference (one per character per scene)

~~~text
Photorealistic full-body wardrobe reference photo on a plain light-grey studio background, head
to [boots/shoes/feet], standing straight, [expression]. <<<ELEMENT_ID>>> [NAME], [age and build,
grooming for this scene]. Outfit for [the scene's situation]: [garment by garment, with colors
and wear], [hat from the reference image if any], [hand prop if any].
~~~

### Location plate, step 1 (cinematic locations model)

~~~text
[Camera position and height] view of [place] in [region], [time of day and weather]: [every
set piece the scene needs, with its position], [ground], [background], empty of people,
photorealistic, cinematic 35mm film look.
~~~

### Location plate, step 2 (enhance in GPT Image 2, with the step 1 image attached)

~~~text
Enhance this exact [place] into a sharp, photorealistic cinematic film still, keeping the same
layout and camera angle: [list what must stay]. Add [missing set pieces and where]. [Light:
source, direction, quality]. [Realistic signage or lettering: exact text]. Empty of people. Fine
film grain, rich true-to-life colour.
~~~

### Single prop

## Page 6

~~~text
Photorealistic product-style photo of [prop] on a plain light-grey studio background, sharp and
fully visible: [material, color, wear], [label or lettering: exact text], [size cue].
~~~

### Prop sheet

~~~text
Photorealistic prop reference sheet on a plain light-grey studio background, [number] separate
objects laid out with space between them, each sharp and fully visible: 1) [prop with label
text]; 2) [prop with label text]; 3) ...
~~~

### Character variant (grooming or body stage)

~~~text
Photorealistic full-body reference photo on a plain light-grey studio background. <<<ELEMENT_ID>>>
[NAME], the same face and build, now with [the change: neatly trimmed short beard / light
stubble / slimmer waist], [outfit for the scenes where this applies].
~~~

### 8. Filled example: part 3 of a discussion scene

Names, place and lines are invented for illustration. Clip length 22 s; 36 spoken words.

## Page 7

~~~json
{
  "style": "Photorealistic live-action drama, filmed on 35mm film, cinematic, rich and true-to-life, the look of a theatrical feature.",
  "reference_images": "@image1 is the last frame of the previous part: this clip starts from exactly this moment, with the same objects in the same hands and the same positions. @image2, @image3 and @image4 are the fixed composition references for this whole conversation: @image2 is the wide view with Maya on the left and Tom on the right; @image3 is the view onto Maya with the bakery window behind her; @image4 is the view onto Tom with the delivery van behind him. Copy the place, the light, the sky and each person's own background exactly as these show. @image5 is Maya's wardrobe. @image6 is Tom's wardrobe. Every camera angle in this clip is new, as described in the shots.",
  "elements": "<<<ID_MAYA>>> is Maya: take only her face, build and hair from the element; her clothing is the outfit in her wardrobe image. <<<ID_TOM>>> is Tom: take only his face, build and hair from the element; his clothing is the outfit in his wardrobe image.",
  "wardrobe": "MAYA, the same outfit in every shot: a flour-dusted navy apron over a cream long-sleeve top, hair tied back. TOM, the same outfit in every shot, a grey hoodie as his only top layer: grey hoodie, dark jeans, a red cap.",
  "setting": "The pavement outside a small corner bakery just after sunrise: the bakery window with gold lettering on the left, a white delivery van at the kerb on the right, a wooden crate of bread between them.",
  "blocking": "At the first frame Maya stands on the left by the bakery door holding a paper order slip in her right hand, her left hand on her hip. Tom stands on the right by the van's open side door, both hands empty at his sides. The bread crate sits on the pavement between them.",
  "prop_states": "The order slip stays in Maya's right hand until Shot 3, when she holds it out and Tom takes it in his left hand; from then on Tom holds it in his left hand. The bread crate stays on the pavement for the whole clip.",
  "lighting": "Low warm sunrise from behind the van, long soft shadows toward the bakery, one pale apricot sky, the same in every direction and every shot, natural believable skin tones.",
  "color": "Warm gold of the bakery lettering, the navy of Maya's apron, the red of Tom's cap, the white van; a fresh, hopeful early morning.",
  "camera_rule": "Every shot is steady with level framing unless a move is described. Each shot uses a fresh angle as described. People are large in frame: each figure fills at least half of the frame height. Only the quoted words are spoken.",
  "motion_quality": "Smooth, natural real-time motion at a steady cinematic 24 frames per second, steady camera. Every person keeps breathing, blinking, shifting weight and reacting naturally through the very last frame of the clip; the action stays alive to the final frame.",
  "framing": "Vertical 9:16. Faces, hands and key action sit between 15% and 85% of frame height.",
  "silence_rule": "The first full second and the last full second of the clip carry only natural sound. All spoken words sit inside the seconds between them.",
  "eyeline_rule": "Maya and Tom look at each other whenever they speak or listen, and each visibly reacts to the other's words. All eyes stay inside the scene.",
  "performance_rule": "Each character speaks exactly the words in quotes, word for word, and stays silent otherwise. Every scripted line is spoken exactly once. Every character's face, hair and build match their element and the reference images exactly. Maya: firm, tired, fair. Tom: defensive, then sheepish.",
  "shots": [
    "Shot 1 (0-7.5s): Medium close-up on Tom, 50mm, the white van behind him, grey hoodie and red cap, his eyes on Maya; he rubs the back of his neck. After one second of street sound, TOM: \"I know I was late yesterday. The van would not start, and I had no way to call you.\" Hard cut.",
    "Shot 2 (7.5-14s): Close-up on Maya, 85mm, the bakery window behind her, navy apron, the order slip in her right hand, her eyes on Tom; a slow breath. MAYA: \"Forty loaves went stale, Tom. I need to know you will be here.\" Hard cut.",
    "Shot 3 (14-22s): Tight profile two-shot, 50mm, from the chest up, Maya on the left and Tom on the right: she holds the order slip out with her right hand and he takes it in his left hand. TOM: \"Six o'clock. Every day.\" He finishes by second 20.5; in the final second and a half he folds the slip once and Maya gives a small nod. At the last frame Maya stands on the left with both hands empty, Tom stands on the right holding the folded slip in his left hand, and the bread crate sits on the pavement between them."
  ],
  "audio": "Dialogue and natural sound only: early traffic far off, a shop bell, paper rustling. MAYA voice: warm, low alto with a soft northern English accent; woman of about forty-five; steady and direct. TOM voice: light tenor with a soft northern English accent; man in his mid-twenties; quick and apologetic."
}
~~~

## Page 8

The end state in Shot 3 is the start state of part 4: 'At the first frame Maya stands on the left with both hands empty, Tom stands on the right holding the folded slip in his left hand ...'. Part 4 opens on a new angle or on Maya, because part 3 ended on the two-shot favouring Tom's line.

### 9. Before submitting any prompt

- Slots all filled; no square brackets left.

- Spoken words identical to the script; pronunciation spellings applied; each line appears once.

- Word count fits the clip; shot times are continuous and end at the clip length.

- First line starts after one second; last line finishes at least 1.5 seconds before the end, followed by a small action.

- Positive-phrasing scan passed outside the quotes.

- Outfit named in the wardrobe block and inside each shot.

- Every prop has a state for the whole clip; product size and facing stated.

- For a connected part: last frame attached as @image1; start state copied from the previous part's end state; end state written; first shot is a different angle or character from the previous part's last shot; original location plate left out.

- For a discussion: the three fixed screenshots attached and described; sky and light wording identical to earlier parts.

- Lighting, color, wardrobe, setting and voice text copied word for word from the earlier parts of the same scene.
