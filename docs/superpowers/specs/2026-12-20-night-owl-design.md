# Wondoodle Episode 8: "Night Owl": design

## Intent
A new cast in a new place (one big tree in a sunny forest), in the
**Episode 1 style**: simple smooth shapes with markings painted into the
skin, painterly light, physical comedy, no dialogue, 36 seconds, a clear
twist ending. Built on what the user taught us in Episode 7: soft,
flexible bodies (never stiff or robotic) and faces that clearly act out
every feeling.

## Story (picked by the user: "Owl")
Cast: **Hoot**, a round, fluffy brown owl who works nights, and
**Rat-a-tat**, a small, hyper red-capped woodpecker.

| Time (s) | Beat |
|---|---|
| 0–4 | Morning in the forest. Hoot shuffles into the hollow of a big oak, yawns hugely, fluffs up and closes his eyes. Peace. |
| 4–8 | RAT-A-TAT-TAT! A woodpecker lands on the trunk just above and drums. Hoot's eyes snap wide open, feathers sticking out. |
| 8–13 | Try 1: Hoot pulls two big leaves over his ears like earmuffs. The drumming gets louder; the leaves flap off. |
| 13–19 | Try 2: Hoot waddles out to the far end of a branch and settles down. The woodpecker hops along after him and drums right next to his head. |
| 19–25 | Try 3: Hoot glares, puffs up to twice his size and lets out a huge "HOOO!". The woodpecker just blinks, then drums a cheerful reply. Hoot droops. |
| 25–30 | Hoot gives up, slumps on the branch and falls asleep anyway, exhausted. A giant snore: ZZZZ-HONK! The whole tree shakes; leaves rain down. |
| 30–36 | Each snore knocks the woodpecker off his perch. Last shot: the woodpecker clings to the trunk, eyes twitching, wide awake, while Hoot smiles in his sleep. |

## Goals
- 36 s, 24 fps, **Shorts/Reels 9:16 only**.
- Its own music (not reused from earlier episodes): a lazy, sleepy tune
  that the drumming keeps interrupting. Music sits well under the effects.
- Sound effects that feel real: woodpecker drumming, birdsong, rustling
  leaves, a sleepy yawn, a big owl hoot, a cheerful chirp, a giant comic
  snore, leaves falling.
- Wondoodle watermark, captions, a Shorts thumbnail.
- Every beat reads on a phone with the sound off.

## Non-goals
- A 16:9 version. Reusing earlier casts or sets. Speech. A title card.

## Anti-goals (a failure even if it renders)
- Stiff, robotic bodies: both birds stay soft (one smooth skin) and bend.
- Blank faces: both birds must show their feelings (sleepy, shocked,
  annoyed, furious, defeated, blissful; cheeky, puzzled, frazzled).
- Plush look or oversized cartoon eyes on the woodpecker. The owl's big
  eyes are natural for an owl but stay in proportion.
- Birds floating off or sinking into the branch or trunk.
- Pose or rotation snaps.
- Looking like any existing film's owl or woodpecker.

## Approaches
0. **Feathered film style in Blender** (picked by the user on 2026-12-20:
   "Use blender free style", after trying AI video and stopping before any
   generation). The look follows the user's reference video and the
   approved Canva character pictures (Hoot: round brown owl, cream speckled
   belly, pale heart-shaped face disc, big amber eyes with heavy lids,
   small ear tufts; Rat-a-tat: red cap, white face and belly, black back
   with white bars, long grey beak, stiff tail). Real strand feathers
   (particle hair), Cycles, warm golden-hour light, depth of field, a
   textured mossy oak. Measured in a test: about 68 s per 540x960 frame
   at 32 samples, so the full render takes roughly 16–20 hours.
   This replaces the smooth painted Episode 1 look below.
   (Tried and dropped: AI video clips from
   `shorts/night_owl/ai_video_prompts.md`.)
1. **New cast-and-set module plus episode file, Episode 1 style**. `bvid/forest.py` holds Hoot, Rat-a-tat and the oak;
   `animations/night_owl.py` holds the story. It reuses the Episode 7
   tricks: metaball soft skin, a mood table for the face, fast lights.
2. **Chunkier cartoon style like Toasty.** More exaggerated, but further
   from the look the user prefers.

## How it's made (my calls)
- **Hoot:** a soft egg-shaped body (metaball skin) with a cream face disc
  and belly painted in, small ear tufts, a short hooked beak, wings that
  fold and lift, small feet that grip the branch. The body can squash,
  stretch and puff up to twice its size (feathers out).
- **Hoot's face:** big amber eyes with eyelids that droop, close and
  tilt; brow feathers that tilt for angry or worried; pupils that grow
  and shrink; a beak that opens for yawns, hoots and snores.
- **Rat-a-tat:** small slim body, red cap, black-and-white wings, a long
  pointed beak, a stiff tail that braces against the trunk. The head and
  neck snap back and forth fast to drum. Eyelids and pupils for cheeky,
  puzzled and frazzled (twitching) looks.
- **Set:** one big oak in the middle with a hollow, a long branch, leafy
  canopy, forest background with soft morning light, grass below.
- **Effects:** wood chips flying when he drums, leaves falling, the two
  earmuff leaves, Zzz shapes, a shake of the whole tree on each snore.
- **Animation:** every part keyed per frame from functions of time.
- **Sound:** `scripts/night_owl_audio.py`: a sleepy tune (e.g. soft music
  box and bassoon); the effects above.
- **Tests:** frames; both birds on the branch or trunk when perched; no
  rotation snaps; no pose pops; faces change with the story; the tree
  shakes on snores; audio length and level.
- **Delivery:** preview-quality reels render, mux, watermark, thumbnail,
  captions. Outputs `shorts/night_owl/night_owl*.mp4`.
