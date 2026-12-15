# Wondoodle Episode 3: "The Last Fish": design

## Intent
Wondoodle should feel like a collection of different funny wordless shorts,
not a show about one set of animals. Episode 3 is the first episode
with a new cast and a new place. It keeps the house style of Episodes 1
and 2: painterly golden-hour light, cartoon shapes with outlines, physical
comedy, no dialogue, 36 seconds, and a deadpan look to camera at the end.

## Story (approved)
Icy shoreline at golden hour.
Cast:
- **Pip**, a small round penguin.
- **Gulliver**, a cocky seagull.
- **Bruno**, a huge sleepy walrus.

| Time (s) | Beat |
|---|---|
| 0–8 | Pip fishes at a hole in the ice and catches one tiny fish. Pip shows it off proudly. |
| 8–18 | Gulliver swoops in and grabs the fish. A tug-of-war across the ice: slipping, sliding, spinning. |
| 18–22 | The two of them crash into Bruno, who is asleep on the ice. He wakes up grumpy. |
| 22–27 | Bruno belly-flops into the sea. A giant splash launches Pip and Gulliver into the air. |
| 27–30 | The fish flies up and drops into Bruno's open mouth. Gulp. |
| 30–36 | Bruno burps the fish back out onto Pip's head. Pip stares at the camera, deadpan. |

## Goals
- 36 s, 24 fps.
- Delivered as:
  - Shorts/Reels 9:16
  - YouTube 16:9
- Both versions have a soundtrack (music and sound effects) and the Wondoodle watermark.
- Also captions and two thumbnails.
- Every beat must read without words.

## Non-goals
- Any reuse of the giraffe, hippo or elephant, or of the savanna set.
- Speech.
- A title card.

## Anti-goals (a failure even if it renders)
- Characters passing through each other, the ice or the water. Episode 2
  needed several fixes for this, so every contact gets checked in stills.
- An unreadable gag. The fish is tiny, so close-ups must show it clearly
  in the beak, in the mouth and on the head.
- Looking like any existing film's penguins or walrus. These designs are
  our own.

## Approaches
1. **A new episode file plus a new shared module for the cast and set**
   (picked).
   - `bvid/arctic.py` holds the three characters and the ice-shore set.
   - `animations/last_fish.py` holds the story, reusing the episode 1
     helpers: painterly look, camera, timing functions, keying,
     particles and shake.
   - Future episodes can reuse the cast.
2. **Everything in one episode file.** Faster to start, but the cast
   can't be reused and the file becomes about 1,500 lines.
3. **Re-dress the savanna set with snow.** Cheapest, but the pond
   bowl doesn't fit a sea edge, and it would look like a reskin.

## How it's made (my calls)
- **Characters** are built from the existing toon parts (ellipsoid, limb,
  eye, pivot), facing +X, and return dicts of parts to animate, like
  `bvid/animals.py`.
  - **Pip:** egg body, belly patch, flipper pivots, orange feet, beak with
    upper and lower parts so it can grip the fish.
  - **Gulliver:** body, wing pivots with two segments for flaps, a
    hooked beak that can open, thin legs.
  - **Bruno:** big blob body, front flippers, tail flippers, tusks,
    whisker pad, eyelids for the sleepy and grumpy looks, a mouth that
    opens wide.
  - **Fish:** a small toon fish, keyed separately.
- **Set:**
  - Flat ice shelf with a soft edge, and a fishing hole.
  - Dark glossy sea beyond the shelf.
  - A few ice floes and snow mounds.
  - Snowy hills and the same golden sky and lights as Episode 1.
  - Ice is a pale blue toon material with a warm sun sheen.
- **Animation:** every part is keyed per frame from functions of time,
  the same as Episode 2.
- **Effects:**
  - Splash: droplet particles using the existing `fly` helper, plus
    water sheets.
  - Snow puffs on the slides.
  - Camera shake on the belly-flop.
  - A small burp puff.
- **Sound:** `scripts/last_fish_audio.py` uses the Episode 1/2 synth
  helpers.
  - Playful music in a new key.
  - Sound effects: plop, flap, squawk, slide, thud, snore, grumble, big
    splash, gulp, burp, ding.
- **Delivery:** the same pipeline as Episode 2:
  - preview-quality render
  - add the audio
  - watermark
  - thumbnails with `wondoodle_thumbnails.py`
  - new captions in `captions.md`
- **Output names:** `shorts/last_fish/last_fish_*.mp4`. Episode 3 isn't
  part of the Waterhole series.

## Left to the builder
- Exact shot list and timings within each beat.
- Character proportions and colours, within "round, readable, original".
- The music melody.
