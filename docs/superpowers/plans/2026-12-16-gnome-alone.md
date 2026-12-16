# "Gnome Alone" (Wondoodle Ep 4) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A 36 s wordless cartoon short in a sunny vegetable garden. Grumble
the gnome guards a prize tomato, plays losing whack-a-mole with Dig the mole,
the tomato sinks into the ground and reappears on a vine growing out of Dig's
hole; Dig tosses Grumble a cherry tomato that lands on his hat. Delivered in
9:16 and 16:9 with sound, watermark, captions and thumbnails.

**Architecture:**
- Cast and set in a new module `bvid/garden.py` (same pattern as `bvid/arctic.py`).
- Story in `animations/gnome_alone.py`: every part keyed per frame from
  functions of time, reusing `animations.waterhole_ep1` helpers (`W.seq`,
  `W.lin`, `W.blink`, `W.during`, `W.key_obj`, `W.fly`, `W.shake`, `W.camera`,
  painterly look, sky, lights).
- Soundtrack synthesised by `scripts/gnome_alone_audio.py` with the
  `waterhole_ep1_audio` / `waterhole_ep2_audio` helpers.

**Tech Stack:** Blender 5.3 bpy (EEVEE, headless via `xvfb-run -a`), numpy,
ffmpeg, PIL, pytest.

**Spec:** `docs/superpowers/specs/2026-12-16-gnome-alone-design.md`

## Global Constraints
- `SECONDS = 36.0`; `--fps 24` (864 frames); formats `reels` and `youtube`,
  preview quality.
- No dialogue, no title card, no earlier cast or set; original character designs.
- Audio 44.1 kHz stereo; `np.clip(out, -0.98, 0.98)` before the int16 cast.
- `animations/gnome_alone.py` imports `bpy` at the top (the audio script
  imports its beat constants and needs `mathutils` available).
- Deliverables: `shorts/gnome_alone/gnome_alone.mp4`, `gnome_alone_wondoodle.mp4`,
  `gnome_alone_youtube.mp4`, `gnome_alone_youtube_wondoodle.mp4`;
  thumbnails `branding/wondoodle/thumbnails/gnome_alone_{youtube,shorts}.jpg`;
  an "Episode 4: Gnome Alone" section in `branding/wondoodle/captions.md`.
- Renders run detached with a `run_in_background` keep-awake watcher (the
  container is reclaimed when idle) and `--resume` after any restart.

## Review Focus
1. **Holes:** Dig's body is below ground (z of his head top < 0.05) whenever he
   is not at an open hole. Test `test_dig_only_at_holes`.
2. **Tomato story:** on the stake at 2 s and 18 s, below ground at 23 s, on the
   vine at 33 s; the cherry tomato within 0.12 of Grumble's hat tip at 35 s.
   Test `test_tomato_follows_story`.
3. **Grumble's feet** stay on the ground except during the dig (24–30 s) when he
   sinks deliberately. Test `test_feet_on_ground`.
4. **Snaps and pops:** no root/tomato rotation jump ≥ 1 rad per frame, no
   pose part jumps. Tests `test_no_rotation_snaps`, `test_no_pose_pops`.
5. **16:9 framing:** no off-stage character or hole-in-waiting visible. Check in
   Task 3 stills.

---

### Task 1: Garden cast and set (`bvid/garden.py`)

**Files:** Create `bvid/garden.py`; Test `tests/test_garden.py`.

**Interfaces (produces).** Builders face +X, root at feet on z=0, return dicts:
- `gnome(name="Grumble")`: `root, body, head, hat` (pivot at hat base),
  `hat_tip` (empty at the tip), `beard, nose, jaw, arms [L, R]` (shoulder
  pivots), `shovel` (parented to right hand), `shovel_tip`, `feet [L, R]`,
  `eyes [L, R]`, `brows [L, R]`. Height 0.75–0.9 including hat.
- `mole(name="Dig")`: `root, body, head, nose, mouth` (pivot), `paws [L, R]`,
  `eyes [L, R]`, `head_top` (empty). Height 0.35–0.5 when fully out.
- `hole(name, xy)`: object at (x, y, 0.002) with dark disc and dirt-ring lip,
  radius `HOLE_R = 0.22`.
- `tomato(name="Tomato", r=0.22)`: glossy red squashed sphere plus green star
  calyx, origin at centre. `cherry()` = `tomato("Cherry", r=0.06)`.
- `vine(name="Vine")`: root at base; stem about 1.2 tall with leaves and 5
  child tomatoes; key `top` (empty where Dig lounges).
- `garden_set(scene, rng)`: painterly look, sky, lights; soil/grass ground at
  z=0, dirt bed with carrot tops, picket fence along y=`FENCE_Y = 3.0`, hedges,
  trees, hills; prize stake with rosette at `STAKE = (0.6, 0.3)` holding the
  tomato at `TOMATO_Z = 0.55`. Returns `dict(stake=obj, ground=obj)`.
- Constants: `HOLES = [(1.3, -0.2), (-0.2, -0.6), (1.6, 0.9), (0.0, 0.9),
  (-1.0, 0.2)]`, `PLANT_HOLE = (-2.2, 1.2)`.

- [ ] **Step 1: failing tests**: `test_builders_return_parts` (key sets
  above), `test_heights` (gnome bbox top 0.75–0.9, mole 0.35–0.5, min z within
  ±0.03), `test_shovel_in_hand` (shovel bbox overlaps the right arm's bbox),
  `test_garden_set` (constants equal the values above; stake exists).
- [ ] **Step 2:** `xvfb-run -a python3 -m pytest tests/test_garden.py -q` → FAIL.
- [ ] **Step 3:** implement with `T.toon`, `T.ellipsoid`, `T.limb`, `T.eye`,
  `T.pivot`, `T.glossy`. Colours: gnome coat blue (0.18, 0.35, 0.7), hat red
  (0.8, 0.12, 0.1), beard white, skin (0.95, 0.72, 0.6), boots brown; mole
  dark grey (0.25, 0.24, 0.27) with pink (0.95, 0.55, 0.6) nose and paws;
  soil (0.42, 0.28, 0.17); grass (0.42, 0.62, 0.28); fence off-white.
- [ ] **Step 4:** run tests → PASS.
- [ ] **Step 5:** lineup still (scratchpad script, set plus both characters
  and the tomato); judge readability and originality; iterate.
- [ ] **Step 6:** commit.

### Task 2: Story animation (`animations/gnome_alone.py`)

**Files:** Create `animations/gnome_alone.py`; Test `tests/test_gnome_alone.py`.

**Interfaces.** Consumes Task 1 and the W helpers. Produces `SECONDS = 36.0`,
`build(scene, fmt, **_) -> dict(gnome, mole, tomato, cherry, vine, R)` where
`R[key][frame]` holds recorded world data for keys `tomato`, `cherry`,
`hat_tip`, `gnome_feet`, `gnome_body`, `mole_head_top`, `mole_xy_hole`
(index of the open hole Dig is at, or -1), `vine_top`.

Beat constants: `T_POP1 = 3.6`, `T_WHACK = (7.0, 16.0)`, `T_SELF_BONK = 14.2`,
`T_RASP = 15.0`, `T_WAIT = (16.0, 20.0)`, `T_SINK = 20.3`, `T_NOTICE = 21.6`,
`T_DIG = (24.0, 30.0)`, `T_SPROUT = 30.4`, `T_TOSS = 33.0`, `T_LAND_HAT = 34.0`,
`T_STARE = 34.4`. Pop schedule `POPS = [(t_up, t_down, hole_index), ...]`
covering `T_WHACK`, about eight pops, getting faster; each hole's lip scales in
at its first pop.

- [ ] **Step 1: failing tests** (module fixture builds once in reels;
  `f(t) = 1 + round(t*24)`):
  - `test_frames`: `frame_end == 864`.
  - `test_tomato_follows_story`: tomato within 0.05 of
    `(STAKE[0], STAKE[1], TOMATO_Z)` at 2.0 and 18.0; tomato z < -0.2 at 23.0;
    tomato within 0.3 of `vine_top` at 33.0; cherry within 0.12 of `hat_tip`
    at 35.0.
  - `test_dig_only_at_holes`: every frame, if `mole_xy_hole == -1` then
    `mole_head_top.z < 0.05`; if ≥ 0, the mole root xy is within `HOLE_R` of
    that hole (or `PLANT_HOLE` after `T_SPROUT`).
  - `test_feet_on_ground`: `gnome_feet.z` within ±0.03 outside `T_DIG`, and
    ≥ -0.75 within it.
  - `test_no_rotation_snaps`: gnome root, tomato, cherry: < 1 rad per frame
    (q / -q handled, skip invisible frames).
  - `test_no_pose_pops`: per-frame change limits: gnome body rot 0.2, arm R
    rot 0.9 (swings are fast), hat rot 0.35, jaw rot 0.2, eye scale 0.2, mole
    body z 0.12.
- [ ] **Step 2:** run → FAIL.
- [ ] **Step 3:** implement pose functions `pose_gnome`, `pose_mole`,
  `key_tomato`, `key_cherry`, `key_vine`, effects `dirt_burst(t, xy)`,
  `bonk_puff`, `dizzy_stars`, `sweat_drop`, and `shoot()` (shot list: wide
  establish; medium on pop1; wider whack-a-mole; close on self-bonk and
  raspberry; medium two-shot waiting with tomato visible behind; close on the
  empty stake; wide dig; wide-to-plant reveal; close deadpan stare). Camera
  shake on the sink.
- [ ] **Step 4:** run → PASS. **Step 5:** commit.

### Task 3: Visual check in both formats
- [ ] Render draft stills with scratchpad `tstills.py` for both formats at
  1, 3.8, 5.5, 8, 11, 14.3, 15.2, 18, 20.5, 22, 25, 28, 31, 33.2, 34.2, 35.5.
- [ ] Check: every gag reads, Dig only ever appears out of a hole, nothing
  intersects, no off-stage characters in 16:9. Fix, rerun tests, commit, and
  send the user a contact sheet.

### Task 4: Soundtrack (`scripts/gnome_alone_audio.py`)
- [ ] Test `tests/test_gnome_alone_audio.py::test_audio_safe`: same checks as
  Episode 3 (2 channels, 36.0 ± 0.02 s, peak ≤ 0.98, max jump < 30000, RMS
  -22…-12 dBFS) on `output/audio/gnome_alone.wav`.
- [ ] Run → FAIL; implement: plucky tune in G at 112 bpm, speeding to 140 bpm
  through `T_WHACK`, silent during `T_WAIT` except a ticking clock and a
  gulp, shloop at `T_SINK`, frantic dig scrape loop over `T_DIG`, sprout
  whoosh-boing at `T_SPROUT`, plop at `T_LAND_HAT`, reprise and ding at
  `T_STARE`; pops, bonks, whooshes and raspberry on their beats. Run → PASS;
  commit.

### Task 5: Render, finish, deliver
- [ ] Render reels then youtube detached, with keep-awake watcher and
  `send_later` fallback; resume with `--resume` after restarts.
- [ ] Reels: mux WAV, watermark, verify 1080x1920 / 36 s / audio; commit, push, send.
- [ ] YouTube: re-encode from frames at 1920x1080 with WAV, watermark
  `--width 1920`, verify; commit, push, send.
- [ ] Thumbnails from final-quality stills of the stare with the cherry on his
  hat, text "MY TOMATO!?" (16:9 and `--vertical`); captions section; commit,
  push, send.
