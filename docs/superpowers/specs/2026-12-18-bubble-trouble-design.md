# Wondoodle Episode 7: "Bubble Trouble": design

## Intent
A new cast in a new place (a cosy living room), in the **Episode 1 style**
the user asked for: simple smooth shapes with markings painted into the
skin (like the giraffe, the elephant and the rebuilt tiger), painterly
light, physical comedy, no dialogue, 36 seconds, a clear visual finale.

## Story (approved)
Cast: **Pounce**, an orange tabby house cat, and **Bloop**, a round
goldfish in a glass bowl on a side table.

| Time (s) | Beat |
|---|---|
| 0–3 | The living room, the bowl on a side table. Two cat eyes rise slowly over the sofa back. |
| 3–8 | Try 1: Pounce tiptoes over and dips a paw in. Bloop blows a bubble onto the paw tip: pop! Pounce shakes his wet paw; Bloop giggles in little bubbles. |
| 8–14 | Try 2: Pounce dangles a feather toy on a stick into the water. Bloop wraps the feather in a bubble and it floats away out of reach. |
| 14–20 | Try 3: Pounce leans in to drink the bowl dry. Bloop blows a bubble up his nose: he sneezes and his fur puffs up, soaked. |
| 20–24 | Pounce sulks, then crouches for a giant pounce, bottom wiggling. |
| 24–28 | He leaps. Bloop takes a huge breath, cheeks puffed, and blows one giant bubble; Pounce lands inside it. |
| 28–33 | The bubble floats up past the lamp toward the ceiling, Pounce paddling helplessly inside. |
| 33–36 | Bloop waves a fin: bye-bye. The bubble drifts out of the open window. A tiny last pop. |

## Goals
- 36 s, 24 fps, **Shorts/Reels 9:16 only**.
- Its own music (not the shared pluck bed), its own sound effects and a
  goldfish giggle that clearly teases the cat; music sits well under the
  effects (the user found Episode 6's first mix too loud).
- Wondoodle watermark, captions, a Shorts thumbnail.
- Every beat reads on a phone with the sound off.

## Non-goals
- A 16:9 version. Reusing earlier casts or sets. Speech. A title card.

## Anti-goals (a failure even if it renders)
- Plush/toy look, oversized eyes or stuck-on stripes: the user rejected
  these on the first tiger. Eyes stay modest, like the giraffe's.
- Pounce floating above or sinking into the floor, sofa or table.
- Bloop leaving the water (except bubbles) or clipping through the glass.
- Pose or rotation snaps.
- Looking like any existing film's cat or fish.
- A muddy finale: the cat-in-bubble must be clearly framed and readable.

## Approaches
1. **New cast-and-set module plus episode file, Episode 1 style** (picked).
   `bvid/livingroom.py` holds Pounce, Bloop, bubbles and the room;
   `animations/bubble_trouble.py` holds the story, reusing the Episode 1
   and Episode 6 helpers (toon stripes option, painterly look).
2. **Chunkier cartoon style like Toasty.** More exaggerated, but further
   from the look the user prefers. Rejected by the user.

## How it's made (my calls)
- **Pounce:** quadruped built like the rebuilt tiger: ellipsoid body with
  painted tabby stripes (`toon(stripes=…)`), plain tube legs with small
  paws, cream muzzle and chest, triangular ears, modest side-set eyes,
  long tail. Pivots for the paw dip, crouch, butt wiggle, leap, paddling.
  Fur "puff" = body and tail scale up. Wet = a darker, glossier coat blend.
- **Bloop:** round gold body, flowing translucent tail and fins, big lips
  that pucker to blow, cheeks that puff, a fin that waves.
- **Bowl:** clear glass sphere with water inside (transparent material in
  EEVEE), gravel and a little plant.
- **Bubbles:** shiny see-through spheres with a highlight; the giant one
  is ~0.9 m and contains the cat.
- **Room:** floor, rug, sofa, side table, lamp, a window with curtains
  that is open to a bright sky, a few wall pictures, warm painterly light.
- **Effects:** splash droplets, bubble pops (a ring of droplets), sneeze
  spray, little giggle bubbles.
- **Animation:** every part keyed per frame from functions of time.
- **Sound:** `scripts/bubble_trouble_audio.py`: a playful living-room tune
  (e.g. pizzicato strings and celesta, new for this episode); bubble
  blows, pops, splash, paw shake, sneeze, cat grumble, cat yowl in the
  leap, goldfish giggle, wind out the window, final tiny pop.
- **Tests:** frames; Pounce on the floor/sofa when not leaping; Bloop
  inside the bowl; no rotation snaps; no pose pops; story checks (the cat
  inside the giant bubble after the catch, the bubble above the lamp by 31 s
  and out of the window at the end); audio length and level.
- **Delivery:** preview-quality reels render, mux, watermark, thumbnail,
  captions. Outputs `shorts/bubble_trouble/bubble_trouble*.mp4`.
