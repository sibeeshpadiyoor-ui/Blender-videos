# Wondoodle Episode 4: "Gnome Alone": design

## Intent
Episode 4 is a second new cast in a second new place, proving Wondoodle is a
collection of different funny wordless shorts. It keeps the house style:
painterly golden-hour light, round cartoon shapes, physical comedy, no
dialogue, 36 seconds, and a deadpan look to camera at the end.

## Story (approved)
A sunny vegetable garden in the late afternoon.
Cast:
- **Grumble**, a proud garden gnome with a tiny shovel and a tall pointy hat.
- **Dig**, a cheeky mole.

| Time (s) | Beat |
|---|---|
| 0–3 | Wide: garden, picket fence, carrot rows, one giant shiny tomato on a stake with a "1st PRIZE" ribbon. Grumble polishes it proudly. |
| 3–7 | The soil bulges and Dig pops up beside the tomato, sniffs it, licks his lips. Grumble whirls round; Dig ducks back. Grumble glares at the hole. |
| 7–16 | Whack-a-mole escalation. Dig pops from hole after hole, Grumble swings (bonk, miss, dirt flying), holes multiply, Grumble spins faster. Dig pops up behind him and taps his shoulder; Grumble's swing bonks his own hat over his eyes. Dig blows a raspberry. |
| 16–20 | Grumble stands over one hole, shovel raised, waiting. Silence, a bead of sweat. Behind him the tomato wobbles. |
| 20–24 | Shloop! The tomato sinks straight into the ground. Grumble slowly turns to an empty stake; his jaw drops. |
| 24–30 | He digs frantically in a fountain of dirt until he is buried up to his hat. Nothing there. |
| 30–36 | Across the garden a tomato plant shoots up out of Dig's hole, loaded with tomatoes, Dig lounging on top munching. Dig tosses Grumble one cherry tomato; it lands on his hat. Grumble stares deadpan at the camera. |

## Goals
- 36 s, 24 fps, Shorts/Reels 9:16 and YouTube 16:9.
- Both versions have music, sound effects and the Wondoodle watermark.
- Captions and two thumbnails.
- Every beat reads without words, on a phone.

## Non-goals
- Reusing any earlier cast or set. Speech. A title card.

## Anti-goals (a failure even if it renders)
- Characters passing through each other, the fence, or the ground where they
  should stand on it. Dig must visibly come out of a hole, never out of flat soil.
- Pose or rotation snaps (Episode 3 needed a polish pass for these; the
  same tests guard them from the start).
- Grumble looking like any existing film's gnome. The design is our own.
- An unreadable twist: the tomato's sink and its reappearance on Dig's plant
  must both be framed clearly.

## Approaches
1. **New cast-and-set module plus episode file** (picked).
   `bvid/garden.py` holds Grumble, Dig, the tomato plant and the garden set;
   `animations/gnome_alone.py` holds the story, reusing the Episode 1 helpers
   (painterly look, camera, timing, keying, particles, shake).
2. **Everything in one file.** Faster to start but very long and not reusable.
3. **Re-dress the savanna or ice set.** Doesn't fit a garden; reads as a reskin.

## How it's made (my calls)
- **Grumble:** pear body, white beard, round nose, rosy cheeks, belt, boots,
  tall red pointy hat on a pivot (so it can be knocked over his eyes), arms on
  pivots, a tiny shovel in his right hand, eyes and brows for glare and shock,
  a jaw that can drop. Height about 0.8.
- **Dig:** velvety dark-grey mole, pink star-ish nose, big pink digging paws,
  small eyes, a mouth that can open (lick, raspberry, munch). Animated mostly
  rising out of and sinking into holes.
- **Holes:** dark discs with a dirt-ring lip that appear (scale up) when first
  used; dirt clods fly out with the `fly` helper.
- **Tomato:** a glossy red slightly squashed sphere with a green star top, on a
  stake with a ribbon rosette. The twist plant is a vine that grows (scale up
  with overshoot) carrying several tomatoes, from the last hole.
- **Set:** flat grassy-soil ground, a dirt bed with carrot tops, a white picket
  fence behind, a shed silhouette or hedges, trees and hills far back, the
  same golden sky and lights.
- **Animation:** every part keyed per frame from functions of time, as Episode 3.
- **Effects:** dirt clods on pops and digs, a dust puff on the bonk, stars
  circling after the self-bonk, a sweat drop, camera shake on the shloop.
- **Sound:** `scripts/gnome_alone_audio.py` with the Episode 1–3 synth helpers:
  a plucky tune that speeds up in the chase, then cuts for the waiting beat;
  sounds: pop, bonk, whoosh, raspberry, shloop, frantic digging, sprout,
  plop on hat, ding.
- **Tests:** frames, contact (feet on ground, no body overlap), no rotation
  snaps, no pose pops, story checks (tomato on stake then gone then on the
  plant; cherry tomato ends on Grumble's hat), audio length/level.
- **Delivery:** preview-quality render, mux audio, watermark, thumbnails with
  `wondoodle_thumbnails.py`, captions in `captions.md`.
  Outputs `shorts/gnome_alone/gnome_alone*.mp4`.

## Left to the builder
- Exact shot list and timings inside each beat; number of holes (about five).
- Proportions and colours, within "round, readable, original".
- The melody.
