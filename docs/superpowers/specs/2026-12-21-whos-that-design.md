# Wondoodle Episode 9: "Who's That?!": design

## Intent
A young lion is scared of his own reflection in a pond and finally works
out that it is himself (the user's own story, approved 2026-12-21). It
is a one-character comedy, where the reflection acts as the second
character. It has no dialogue, lasts 36 seconds and ends on a laugh.

## Story (approved)
| Time (s) | Beat |
|---|---|
| 0–4 | A young lion with a fluffy half-grown mane trots proudly up to a still pond on a hot savanna afternoon. He's thirsty. |
| 4–8 | He leans down to drink and sees a lion staring up at him. He jumps back, his fur puffs out and his eyes go huge. |
| 8–13 | He creeps back and peeks over the edge, and the other lion peeks too. He narrows his eyes and the other lion narrows its eyes. He ducks behind a rock. |
| 13–19 | He tries to be scary. He does a crouching sneak and a big chest-out pose, then his biggest ROAR. The other lion does all of it right back, and the roar echoes. He bolts behind the rock with his tail trembling. |
| 19–25 | He slowly reaches one paw towards the water, and the other lion's paw meets his. When they touch, the water ripples and the face wobbles away. He stares, confused, until the water settles and the face comes back. |
| 25–31 | He tests it. He tilts his head, sticks out his tongue and waves a paw, and the other lion copies each move perfectly. Then he figures it out: "...it's ME!" |
| 31–36 | Delighted, he poses and admires himself, fluffs his mane and winks. He leans in too far, falls in with a SPLASH, and pops up soaked with a flat mane and a sheepish grin. |

## Goals
- 36 s, 24 fps, **Shorts/Reels 9:16 only**.
- **The reflection is real:** a mirror-still pond that reflects the lion in Cycles. Because it is a true reflection it copies every move, and it wobbles when the water ripples.
- **Faces act:**
  - thirsty and proud;
  - shocked, suspicious and fierce;
  - terrified;
  - curious and confused;
  - realising ("it's me!");
  - delighted and vain;
  - sheepish.
- **Its own music,** different from earlier episodes: a light, sneaky African-flavoured groove with marimba, kalimba and shaker. It drops out for the scares and blooms for the realisation.
- **Sound effects:**
  - paw steps on dry ground;
  - a lapping tongue;
  - a cartoon gasp and a fur "poof";
  - a growl;
  - a cub-sized ROAR with a cave-like echo from the pond;
  - a water "plink" and ripple;
  - a triumphant "ah-ha" sting;
  - a big SPLASH, then drips.
- **Finishing:** the Wondoodle watermark, captions and a Shorts thumbnail.
- Every beat reads on a phone with the sound off.

## Non-goals
- A 16:9 version.
- Other characters.
- Speech.
- A title card.

## Anti-goals
- A stiff or robotic body. He must crouch, stretch, flinch and bounce.
- A blank face.
- The reflection not matching him. It must be a real reflection, never a second model.
- The lion floating above or sinking into the ground.
- Pose snaps.
- Looking like any existing film's lion cub.

## Approaches
1. **Furry film style in free Blender, like Night Owl** (my call, stated in the story message the user approved).
   - Real strand fur (particle hair), Cycles, warm golden light, depth of field.
   - The pond is a glossy water surface, so the reflection is real.
   - The ripples are an animated wave displacement.
   - Cost: about 12 hours of render.
2. Smooth, painted Episode 1 style. Faster to render (EEVEE), but the user has since preferred the furry look. EEVEE reflections are also screen-space only, so the reflection would break whenever the lion leaves the frame.
3. AI video. Dropped in Episode 8: the user stopped it, and clips can't keep the same lion across 36 s.

## How it's made (my calls)
**Cast and set**
- **`bvid/savanna.py`** builds the lion and the set.
- **Lion body:**
  - a young lion with golden tan fur;
  - a fluffy, scruffy half-grown mane in darker amber;
  - a cream muzzle and belly, big paws, and a tail with a dark tuft.
- **Lion face:**
  - expressive eyes with lids and brows;
  - pupils that grow and shrink;
  - a jaw that opens for the roar, with a tongue;
  - ears that flick and flatten.
- **Lion rig:** parts on pivots (body, chest, head, jaw, ears, 4 legs, tail), so he can crouch, stretch, flinch and puff up.
- **Mane states:** "fluffed" (scale up), "puffed in fright", and "soaked flat". The soaked mane is drawn with shorter, clumped hair at the end.
- **Set:**
  - a small round pond with a reed edge and a big rock to hide behind;
  - dry golden grass, an acacia tree, and a warm hazy sky backdrop.

**Animation and sound**
- **`animations/whos_that.py`** holds the story. Every part is keyed per frame from functions of time; the face uses a mood table.
- **Ripples:**
  - an expanding ring ripple at the paw touch (20.5 s), fading out by 23.5 s;
  - a big splash with droplets at 33.5 s.
- **Shots:**
  - many of them look over his shoulder or low across the water, so both the lion and the reflection are in frame;
  - each reaction gets a close-up.
- **`scripts/whos_that_audio.py`** makes the soundtrack.

**Delivery**
- Preview-quality reels render, then mux, watermark and thumbnail ("IT'S ME?!" on the touch or realise frame), plus captions.
- Outputs `shorts/whos_that/whos_that*.mp4`.

## Style change (after the first look tests)

The furry Cycles lion was dropped at the user's request ("Go to blender free
style", "Similar to ep 1"; and not like the Ep 7 cat). Leo is now built like
the Episode 1 giraffe/elephant and the Ep 6 tiger: simple outlined toon
shapes, painterly EEVEE, Episode 1's savanna set. The pond's reflection is a
flipped copy of the lion and set under see-through water (EEVEE's own
reflections do not work in the software renderer).
