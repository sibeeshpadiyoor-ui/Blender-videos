# "Bubble Trouble" (Wondoodle Ep 7) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A 36 s wordless cartoon short in a living room: Pounce the cat
tries three times to catch Bloop the goldfish (paw, feather toy, drinking
the bowl) and Bloop beats him each time with a bubble, then catches the
leaping cat in one giant bubble that floats him up and out of the window.
Delivered as a 9:16 Short with sound, watermark, caption and thumbnail.

**Architecture:**
- Cast and set in a new module `bvid/livingroom.py` (pattern of
  `bvid/jungle.py`), Episode 1 style: smooth shapes, painted markings via
  `T.toon(stripes=…)`, modest eyes.
- Story in `animations/bubble_trouble.py`: every part keyed per frame from
  functions of time, reusing `animations.waterhole_ep1` helpers and the
  quadruped leg logic from `animations/tiny_roar.py`.
- Soundtrack synthesised by `scripts/bubble_trouble_audio.py`, reusing
  helpers (`_resonate`, `_smooth_noise`, `_ha`) from `tiny_roar_audio.py`
  and the shared synth helpers, with a new instrument set.

**Tech Stack:** Blender 5.3 bpy (EEVEE, headless via `xvfb-run -a`), numpy,
ffmpeg, PIL, pytest.

**Spec:** `docs/superpowers/specs/2026-12-18-bubble-trouble-design.md`

## Global Constraints
- `SECONDS = 36.0`; `--fps 24` (864 frames); format `reels` only, preview quality.
- No dialogue, no title card, no earlier cast or set; original designs.
- Episode 1 style: no plush details, modest side-set eyes (radius ≤ 0.3 of
  head half-width), markings painted into the material.
- Audio 44.1 kHz stereo; music bed RMS at least 5 dB under the effects.
- Deliverables: `shorts/bubble_trouble/bubble_trouble.mp4`,
  `shorts/bubble_trouble/bubble_trouble_wondoodle.mp4`; thumbnail
  `branding/wondoodle/thumbnails/bubble_trouble_shorts.jpg`; an
  "Episode 7: Bubble Trouble" section in `branding/wondoodle/captions.md`.
- Renders run detached with a `run_in_background` keep-awake watcher,
  `send_later` check-ins and `--resume` after any restart.

## Review Focus
1. **Grounded:** Pounce's feet on the floor (root z within ±0.03 of 0)
   except during the leap and while in the bubble. Test `test_grounded`.
2. **Fish in the bowl:** Bloop's centre stays inside the bowl water sphere
   (distance to `BOWL` < `BOWL_R - 0.06`) every frame. Test `test_fish_in_bowl`.
3. **Story state:** the cat is inside the giant bubble (centre distance <
   bubble radius - 0.15) from `T_CATCH + 0.2` on; the bubble is above the
   lamp top by 31 s and beyond the window plane by 35.5 s. Test `test_story_state`.
4. **Snaps and pops:** no root rotation jump ≥ 1 rad per frame; pose part
   jumps under limits. Tests `test_no_rotation_snaps`, `test_no_pose_pops`.
5. **Readable gags:** each bubble is in frame and the cat-in-bubble is
   clearly framed. Checked in Task 3 stills.

---

### Task 1: Living room cast and set (`bvid/livingroom.py`)

**Files:** Create `bvid/livingroom.py`; Test `tests/test_livingroom.py`.

**Interfaces (produces).** Builders face +X, root at floor contact (fish:
root at body centre), return dicts:
- `cat(name="Pounce")`: `root, body, chest, head, muzzle, jaw, ears [L, R],
  eyes [L, R], brows [L, R], nose, whiskers, legs [FL, FR, BL, BR], paws,
  tail` (segment pivots), `fur` (list of coat materials' objects to puff).
  Shoulder height 0.3–0.4, `LEG_LEN`, `HIPS`, `SHOULDER_X` constants like
  the tiger. Orange tabby (0.95, 0.55, 0.2) with darker painted stripes
  (0.55, 0.25, 0.08), cream muzzle/chest/paws tips, green eyes.
- `goldfish(name="Bloop")`: `root, body, lips` (pucker pivot), `cheeks`
  (scale pivots), `tail, fins [L, R, top]`, `eyes [L, R]`. Length ≈ 0.12.
- `bubble(name, r)`: see-through glossy sphere with a highlight; returns the object.
- `room_set(scene, rng)`: painterly warm interior; floor, rug, sofa
  (back top at `SOFA_TOP`), side table with top at `TABLE_Z`, the glass
  bowl centred at `BOWL` radius `BOWL_R` with water, gravel and a plant,
  floor lamp with top at `LAMP_TOP`, open window centred at `WINDOW`
  (wall plane x or y given by `WINDOW_PLANE`) with curtains and bright sky
  outside, wall pictures. Returns `dict(bowl, water, table, sofa, lamp, window)`.
- Constants: `TABLE = (0.55, 0.25)`, `TABLE_Z = 0.5`, `BOWL_R = 0.17`,
  `BOWL = (0.55, 0.25, TABLE_Z + BOWL_R)`, `SOFA_TOP`, `LAMP_TOP`, `WINDOW`,
  `WINDOW_PLANE` (my choice in the build, recorded in the ledger).

- [ ] **Step 1: failing tests**: `test_builders_return_parts`, `test_heights`
  (cat shoulder 0.3–0.4, fish length 0.09–0.15), `test_constants`,
  `test_eyes_modest` (cat eye radius ≤ 0.3 × head half-width).
- [ ] **Step 2:** run → FAIL. **Step 3:** implement. **Step 4:** run → PASS.
- [ ] **Step 5:** lineup still next to the Episode 1 animals; iterate on
  style; send the user the lineup. **Step 6:** commit.

### Task 2: Story animation (`animations/bubble_trouble.py`)

**Files:** Create `animations/bubble_trouble.py`; Test `tests/test_bubble_trouble.py`.

**Interfaces.** Produces `SECONDS = 36.0`, `build(scene, fmt, **_) ->
dict(cat, fish, R)` with `R[key][frame]` for `root`, `fish`, `big_bubble`
(centre, radius), `big_bubble_r`.

Beat constants: `T_PEEK = (0.6, 2.6)`, `T_TRY1 = 3.0`, `T_DIP = 4.8`,
`T_POP1 = 5.5`, `T_TRY2 = 8.0`, `T_DANGLE = 9.4`, `T_WRAP = 10.8`,
`T_TRY3 = 14.0`, `T_SIP = 15.3`, `T_NOSE = 16.4`, `T_SNEEZE = 17.2`,
`T_SULK = 20.0`, `T_CROUCH = 22.0`, `T_BLOW = 24.2`, `T_LEAP = (24.6, 25.6)`,
`T_CATCH = 25.6`, `T_RISE = (26.8, 33.0)`, `T_WAVE = 33.0`,
`T_EXIT = (33.4, 35.6)`, `T_POP = 35.6`.

Pounce reaches the bowl standing on his hind legs at the table edge, front
paws on the table top (a natural cat pose), so no furniture climbing.

- [ ] **Step 1: failing tests**: `test_frames` (864), `test_grounded`,
  `test_fish_in_bowl`, `test_story_state`, `test_no_rotation_snaps`,
  `test_no_pose_pops` (body rot 0.2, head rot 0.3, jaw 0.25, ear 0.3,
  fish fin 0.6, eye scale 0.25).
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3:** implement `pose_cat`, `pose_fish`, effects
  `small_bubble(t0, path)`, `pop(t0, at)`, `giggle_bubbles(t0)`,
  `feather_toy`, `sneeze_spray`, `splash`, `big_bubble`, and `shoot()`
  (eyes over the sofa; two-shot at the table for each try; close on the
  nose bubble; low angle for the crouch; wide for the leap and catch;
  tilt up with the rising bubble; Bloop's wave and the window exit).
- [ ] **Step 4:** run → PASS. **Step 5:** commit.

### Task 3: Visual check
- [ ] Stills at 1.5, 5.5, 6.2, 10.9, 12.5, 16.5, 17.3, 21, 23, 25.2, 26.5,
  29, 31.5, 33.2, 35.
- [ ] Check every gag reads, no intersections, glass and water look right,
  the cat-in-bubble is clearly framed. Fix, rerun tests, commit, send the
  user a contact sheet.

### Task 4: Soundtrack (`scripts/bubble_trouble_audio.py`)
- [ ] Test `tests/test_bubble_trouble_audio.py::test_audio_safe`: 2
  channels, 36.0 ± 0.02 s, peak ≤ 0.98, max jump < 30000, RMS -22…-12
  dBFS; music-only bed at least 5 dB under the full mix in the try sections.
- [ ] Run → FAIL; implement: a new instrument set (pizzicato strings,
  celesta/glockenspiel, soft brushed drum) at ~112 bpm, a sulky slow
  section, a tense build for the crouch, a floaty waltz for the rise;
  sounds: tiptoe, bubble blow, pop, splash, paw shake, feather swish,
  lap/slurp, sneeze, cat grumble, cat yowl in the leap, goldfish giggle
  (teasing, bubbly), muffled cat inside the bubble, wind at the window,
  tiny final pop. Run → PASS; commit.

### Task 5: Render, finish, deliver
- [ ] Render reels detached with a watcher and check-ins.
- [ ] Mux, watermark, verify 1080x1920 / 36 s / audio; thumbnail
  ("BLOOP!" or "POP!" `--vertical`) from the cat-in-bubble; captions;
  commit, push, send.
