# Wondoodle Episode 6: "Tiny Roar": design

## Intent
The user asked for a tiger in Episode 6. It is a new cast in a new place (a
jungle clearing) and keeps the house style: painterly light, round cartoon
shapes, physical comedy, no dialogue, 36 seconds, and a final gag that calls
back the running joke.

## Story (approved)
A sunny jungle clearing by a river. Cast: **Stripe**, a round orange tiger
cub with huge eyes, and **Pip**, a small green parrot on a branch.

| Time (s) | Beat |
|---|---|
| 0–3 | The clearing. Stripe marches out and plants his paws. Pip watches from a branch. |
| 3–7 | Try 1: deep breath, mouth wide for a ROAR: a tiny "mew". Pip snickers. |
| 7–12 | Try 2: he puffs his chest up like a balloon: an even smaller squeak, and the chest deflates with a raspberry. Pip falls about laughing. |
| 12–17 | Try 3: he gargles river water and comes up with a bubbly "blub-mew". Pip nearly falls off the branch laughing. |
| 17–21 | Try 4: he shouts into a hollow log; the echo comes back "mew… mew… mew". |
| 21–24 | He slumps, ears flat. Quiet music. |
| 24–26 | "Hic!" a hop. "Hic!" another. |
| 26–29 | Third hiccup: a GIANT ROAR. A shockwave ring sweeps the clearing, every tree's leaves blow off, Pip's feathers puff off. |
| 29–33 | Silence. Bare trees creak. Pip sits plucked and fluffy, holding a leaf over himself. |
| 33–36 | Pull back: Stripe clinging to the top of a bare tree, eyes huge, tail puffed. One last tiny "hic… mew". |

## Goals
- 36 s, 24 fps, **Shorts/Reels 9:16 only**, like Episode 5.
- Music, sound effects and the Wondoodle watermark.
- Captions and a Shorts thumbnail.
- Every beat reads without words, on a phone, with the sound off (the mouth
  size, Pip's reaction and the shockwave carry the joke).

## Non-goals
- A 16:9 version. Reusing earlier casts or sets. Speech. A title card.

## Anti-goals (a failure even if it renders)
- Stripe or Pip floating above or sinking into the ground or branch.
- Pose or rotation snaps (the same tests as Episodes 3–5 guard them).
- Stripe looking like any existing film's tiger. The design is our own.
- A scary tiger: he stays a cute cub, even during the big roar.
- A muddy finale: bare trees, plucked Pip and Stripe up the tree must each
  be clearly framed.

## Approaches
1. **New cast-and-set module plus episode file** (picked).
   `bvid/jungle.py` holds Stripe, Pip and the jungle set;
   `animations/tiny_roar.py` holds the story, reusing the Episode 1 helpers.
   Blown-off leaves and feathers are individual hand-keyed objects.
2. **Reuse the Waterhole savanna set.** Faster, but dry grassland not jungle,
   and the user wants new places each episode.
3. **Blender physics for the leaf blast.** More natural but hard to aim,
   can bury the characters, and adds render risk.

## How it's made (my calls)
- **Stripe:** pear-shaped orange body with a cream belly and muzzle, black
  toon stripes (flat curved strips, not a texture), big round head with
  round ears, huge eyes with brows, pink nose, a mouth that opens from small
  "mew" to huge roar, whiskers, a chest pivot that inflates, stubby legs with
  paws, a striped tail of a few segments that can puff out. Height about 0.8.
- **Pip:** round green parrot with a yellow face, curved orange beak, wings
  that flap and cover his face laughing, a tuft, and a coat of feather
  pieces that blow off to leave a fluffy pale-pink body.
- **Set:** a jungle clearing: ground, a river strip, broad-leaf trees (trunk
  plus clusters of big leaf cards), a hollow log, ferns, bushes, back trees,
  vines, a sunny sky. Leaves on the near trees are separate objects so they
  can blow away; a bare version is what is left.
- **Effects:** water spray and bubbles for the gargle, small sound-wave
  arcs for each "mew" (tiny) and a big shockwave ring for the roar, dust,
  leaf storm, feather puff, camera shake.
- **Animation:** every part keyed per frame from functions of time.
- **Sound:** `scripts/tiny_roar_audio.py` with the existing synth helpers:
  a bouncy jungle tune; sounds: inhale, mew (pitched), squeak, raspberry,
  gargle, echo mews, sigh, hiccup, giant ROAR, leaf whoosh, creak, parrot
  laugh, tiny final mew.
- **Tests:** frames, Stripe on the ground, Pip on the branch until the
  roar, no rotation snaps, no pose pops, story checks (leaves on before the
  roar and gone after; Pip feathered before and plucked after; Stripe on
  the tree at the end), audio length/level.
- **Delivery:** preview-quality reels render, mux audio, watermark,
  thumbnail, captions. Outputs `shorts/tiny_roar/tiny_roar*.mp4`.
- **Scheduling:** no Episode 6 renders while Episode 5 is still rendering.

## Left to the builder
- Exact shot list and timings inside each beat.
- Proportions and colours, within "round, readable, original, cute".
- The melody.
