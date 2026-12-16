# Wondoodle Episode 5: "Toasty": design

## Intent
Episode 5 is a third new cast in a third new place, and the channel's first
fantasy character. It keeps the house style: painterly light (dusk this
time, so the fire glows), round cartoon shapes, physical comedy, no dialogue,
36 seconds, and a final gag that calls back an earlier one.

## Story (approved)
A forest campsite at dusk. Cast: **Ember**, a chubby little orange baby
dragon with tiny wings, holding a marshmallow on a stick.

| Time (s) | Beat |
|---|---|
| 0–3 | Ember sits on a log at dusk with a marshmallow on a stick. An empty, cold stone fire pit; a tent and a pine tree behind. |
| 3–8 | Try 1: big breath (belly inflates), blow: a lazy smoke ring floats out and hangs on the stick like a hoop. He blinks. |
| 8–13 | Try 2: harder, cheeks bulge: a soap bubble comes out, bonks the marshmallow gently and pops. He looks at camera, confused. |
| 13–18 | Try 3: a hiccup: one tiny spark lands on the marshmallow, *tss*, dies. He sighs, wings droop. |
| 18–24 | Wind-up: he squats, tail lashes, chest glows brighter orange, eyes squeeze shut, camera shakes, birds flee the tree. |
| 24–27 | FWOOSH: a huge fireball fills the screen, white flash. |
| 27–31 | Smoke clears: the marshmallow is perfectly golden. Ember stares, then a huge grin. |
| 31–36 | Pull back: the tent is a charred frame, the pine is a smoking black stick, his tail tip is on fire. He takes a happy bite, notices his tail, puffs at it: another useless smoke ring. |

## Goals
- 36 s, 24 fps, **Shorts/Reels 9:16 only** (the user asked for no YouTube version).
- Music, sound effects and the Wondoodle watermark.
- Captions and a Shorts thumbnail.
- Every beat reads without words, on a phone.

## Non-goals
- A 16:9 version. Reusing any earlier cast or set. Speech. A title card.

## Anti-goals (a failure even if it renders)
- Ember floating above or sinking into the log; the stick leaving his hand.
- Pose or rotation snaps (the same tests as Episodes 3–4 guard them).
- Ember looking like any existing film's dragon. The design is our own.
- A muddy reveal: golden marshmallow, burnt tent, burnt tree and burning
  tail must each be clearly framed.
- Real-looking or scary fire: it stays cartoon and cheerful.

## Approaches
1. **New cast-and-set module plus episode file** (picked).
   `bvid/campsite.py` holds Ember and the campsite set;
   `animations/toasty.py` holds the story, reusing the Episode 1 helpers.
   Fire, smoke, bubble and sparks are hand-keyed glowing toon shapes.
2. **Blender fire/smoke simulation.** Realistic but slow, unpredictable
   headless, and off-style next to the cartoon episodes.
3. **Everything in one file.** Faster to start, long and not reusable.

## How it's made (my calls)
- **Ember:** egg-shaped orange body with a cream belly (scales on a pivot so
  it can inflate), big round head with a short snout, two nostrils, nubby
  horns, big eyes with lids and brows, cheeks that bulge, a mouth that opens
  (blow, grin, bite), tiny bat wings on pivots (droop / flap), stubby arms
  holding the stick, a tail of a few segments ending in a spade tip. Seated
  height about 0.8. A chest glow (emissive sphere inside the belly) for the
  wind-up.
- **Props:** a stick with a marshmallow (white, then keyed to golden brown),
  a log seat, a stone ring fire pit, a tent (cloth + a charred version that
  swaps in), a pine tree (green + a black burnt version), a few birds.
- **Effects:** smoke ring (torus, drifts and settles on the stick), soap
  bubble (glossy transparent sphere, pops into droplets), spark (tiny
  emissive blob that fizzles), fireball (layered emissive blobs scaling out
  to fill the frame), white flash, smoke puffs clearing, tail-tip flame,
  rising smoke from the burnt tree.
- **Look:** dusk sky (deeper orange/purple), warmer key light, a firelight
  point light that flares during the fireball.
- **Animation:** every part keyed per frame from functions of time.
- **Sound:** `scripts/toasty_audio.py` with the existing synth helpers: a
  gentle campfire tune; sounds: inhale, puff, bubble blip and pop, hiccup,
  spark tss, sigh, rumble build, FWOOSH, crackle, ding of the golden
  marshmallow, crunch/munch, final puff.
- **Tests:** frames, Ember seated on the log, stick in hand, no rotation
  snaps, no pose pops, story checks (marshmallow white before the fireball,
  golden after; tent/tree swap only after the fireball; smoke ring at the
  start and end), audio length/level.
- **Delivery:** preview-quality reels render, mux audio, watermark,
  thumbnail, captions. Outputs `shorts/toasty/toasty*.mp4`.

## Left to the builder
- Exact shot list and timings inside each beat.
- Proportions and colours, within "round, readable, original".
- The melody.
