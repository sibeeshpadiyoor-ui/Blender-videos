"""Cartoon savanna animals built from toon parts.

Each builder returns a dict of the objects to animate.  All animals are
built facing +X; turn their "root" to face elsewhere.
"""
import math

from bvid import toon as T


# ------------------------------------------------------------------ giraffe

GIRAFFE_LEG = 1.45
GIRAFFE_NECK = [0.42, 0.42, 0.40, 0.38]


def giraffe(name="Giraffe"):
    skin = T.toon(name + "Skin", (1.0, 0.76, 0.28),
                  patches=((0.66, 0.34, 0.10), 3.2))
    plain = T.toon(name + "Plain", (1.0, 0.78, 0.32))
    dark = T.toon(name + "Dark", (0.42, 0.22, 0.10))
    cream = T.toon(name + "Muzzle", (1.0, 0.90, 0.68))
    tongue_m = T.toon(name + "Tongue", (0.50, 0.28, 0.62))

    root = T.pivot(name)
    body = T.ellipsoid(name + "Body", (0.82, 0.42, 0.48), skin, root,
                       loc=(0, 0, GIRAFFE_LEG + 0.22))
    # back slopes down to the tail like a real giraffe
    body.rotation_euler = (0, 0.12, 0)

    legs = {}
    for key, x, y in (("FL", 0.5, -0.2), ("FR", 0.5, 0.2),
                      ("BL", -0.52, -0.2), ("BR", -0.52, 0.2)):
        leg = T.limb(name + "Leg" + key, 0.11, 0.075, GIRAFFE_LEG - 0.08,
                     plain, root, loc=(x, y, GIRAFFE_LEG))
        T.ellipsoid(name + "Knee" + key, (0.09, 0.09, 0.09), plain, leg,
                    loc=(0, 0, -0.78))
        T.ellipsoid(name + "Hoof" + key, (0.1, 0.085, 0.07), dark, leg,
                    loc=(0.015, 0, -GIRAFFE_LEG + 0.07))
        legs[key] = leg

    # neck: a chain of segments, each pivoting at its base (bend about Y)
    neck = []
    parent, base = body, (0.62, 0, 0.18)
    r = 0.2
    for i, ln in enumerate(GIRAFFE_NECK):
        seg = T.pivot(f"{name}Neck{i}", parent, loc=base)
        r1 = r - 0.025
        T.limb(f"{name}NeckSkin{i}", r, r1, ln, skin, seg, axis="Z")
        T.ellipsoid(f"{name}Mane{i}", (0.05, 0.035, ln * 0.55), dark, seg,
                    loc=(-r * 0.92, 0, ln * 0.5))
        neck.append(seg)
        parent, base, r = seg, (0, 0, ln), r1
    neck[0].rotation_euler = (0, 0.38, 0)

    head = T.pivot(name + "Head", neck[-1], loc=(0, 0, GIRAFFE_NECK[-1] + 0.04))
    T.ellipsoid(name + "Skull", (0.3, 0.19, 0.2), plain, head,
                loc=(0.1, 0, 0.08))
    T.ellipsoid(name + "Snout", (0.2, 0.155, 0.15), cream, head,
                loc=(0.36, 0, 0.0))
    for s in (-1, 1):
        T.ellipsoid(name + "Nostril", (0.03, 0.02, 0.012), dark, head,
                    loc=(0.53, 0.07 * s, 0.08), outline=False)
        horn = T.limb(name + "Ossicone", 0.035, 0.03, 0.17, plain, head,
                      loc=(-0.02, 0.08 * s, 0.24), rot=(0.25 * s, -0.25, 0),
                      axis="Z", outline=0.015)
        T.ellipsoid(name + "Knob", (0.055, 0.055, 0.055), dark, horn,
                    loc=(0, 0, 0.18), outline=0.012)
        T.ellipsoid(name + "Ear", (0.13, 0.035, 0.055), plain, head,
                    loc=(-0.12, 0.2 * s, 0.17), rot=(0, -0.3, 0.5 * s))
    eyes = [T.eye(name + "Eye" + side, head, (0.17, 0.15 * s, 0.2), 0.095,
                  toward=(0.6, 0.75 * s, 0.1))
            for side, s in (("L", -1), ("R", 1))]
    mouth = T.ellipsoid(name + "Mouth", (0.13, 0.13, 0.012), dark, head,
                        loc=(0.44, 0, -0.07), outline=False)
    tongue = T.limb(name + "Tongue", 0.045, 0.05, 0.22, tongue_m, head,
                    loc=(0.5, 0, -0.06), rot=(0, math.radians(100), 0),
                    axis="Z", outline=0.012)
    tongue.scale = (1, 1, 0.01)

    tail = T.limb(name + "Tail", 0.035, 0.025, 0.7, plain, body,
                  loc=(-0.78, 0, 0.12), rot=(0, 0.35, 0))
    T.ellipsoid(name + "Tuft", (0.07, 0.07, 0.13), dark, tail,
                loc=(0, 0, -0.75))

    return dict(root=root, body=body, legs=legs, neck=neck, head=head,
                eyes=eyes, tongue=tongue, tail=tail, mouth=mouth,
                mats=dict(skin=skin, plain=plain))


# -------------------------------------------------------------------- hippo

def hippo(name="Hippo"):
    """Built facing -Y (towards the camera).  Origin at the belly."""
    skin = T.toon(name + "Skin", (0.58, 0.52, 0.72))
    pink = T.toon(name + "Pink", (0.98, 0.66, 0.74))
    dark = T.toon(name + "Dark", (0.25, 0.18, 0.28))
    tooth = T.toon(name + "Tooth", (1.0, 0.98, 0.9))

    root = T.pivot(name)
    body = T.ellipsoid(name + "Body", (0.95, 1.0, 0.7), skin, root,
                       loc=(0, 0.25, 0.7))
    for x, y in ((-0.55, -0.35), (0.55, -0.35), (-0.55, 0.75), (0.55, 0.75)):
        T.limb(name + "Leg", 0.22, 0.2, 0.32, skin, body,
               loc=(x, y - 0.25, -0.3))
    head = T.pivot(name + "Head", body, loc=(0, -0.85, 0.25))
    T.ellipsoid(name + "Skull", (0.62, 0.55, 0.45), skin, head,
                loc=(0, 0, 0.12))
    snout = T.ellipsoid(name + "Snout", (0.7, 0.42, 0.36), skin, head,
                        loc=(0, -0.42, -0.08))
    T.ellipsoid(name + "Chin", (0.55, 0.3, 0.18), pink, head,
                loc=(0, -0.48, -0.3))
    for s in (-1, 1):
        T.ellipsoid(name + "Nostril", (0.07, 0.04, 0.035), dark, snout,
                    loc=(0.22 * s, -0.27, 0.26), outline=False)
        T.ellipsoid(name + "NoseBump", (0.17, 0.16, 0.12), skin, snout,
                    loc=(0.22 * s, -0.2, 0.22))
        T.limb(name + "Tooth", 0.045, 0.03, 0.1, tooth, head,
               loc=(0.32 * s, -0.78, -0.2), axis="Z", outline=0.01)
        T.ellipsoid(name + "Brow", (0.17, 0.17, 0.14), skin, head,
                    loc=(0.27 * s, -0.12, 0.5))
        T.ellipsoid(name + "Ear", (0.07, 0.04, 0.11), skin, head,
                    loc=(0.4 * s, 0.12, 0.62), rot=(0, 0.4 * s, 0))
        T.ellipsoid(name + "EarIn", (0.045, 0.02, 0.07), pink, head,
                    loc=(0.4 * s, 0.09, 0.62), rot=(0, 0.4 * s, 0),
                    outline=False)
    eyes = [T.eye(name + "Eye" + side, head, (0.27 * s, -0.2, 0.62), 0.11,
                  toward=(0.15 * s, -1, 0.25))
            for side, s in (("L", -1), ("R", 1))]
    smile = T.ellipsoid(name + "Smile", (0.45, 0.02, 0.015), dark, head,
                        loc=(0, -0.79, -0.13), outline=False)
    return dict(root=root, body=body, head=head, eyes=eyes, smile=smile)


# ----------------------------------------------------------------- elephant

ELEPHANT_LEG = 0.95
TRUNK = [0.26, 0.25, 0.24, 0.23, 0.22, 0.21, 0.2, 0.19]


def elephant(name="Elephant"):
    skin = T.toon(name + "Skin", (0.62, 0.66, 0.72))
    ear_in = T.toon(name + "EarIn", (0.92, 0.68, 0.72))
    nail = T.toon(name + "Nail", (0.96, 0.93, 0.82))

    root = T.pivot(name)
    body = T.ellipsoid(name + "Body", (1.1, 0.85, 0.85), skin, root,
                       loc=(0, 0, ELEPHANT_LEG + 0.55))
    legs = {}
    for key, x, y in (("FL", 0.6, -0.42), ("FR", 0.6, 0.42),
                      ("BL", -0.6, -0.42), ("BR", -0.6, 0.42)):
        leg = T.limb(name + "Leg" + key, 0.26, 0.27, ELEPHANT_LEG - 0.27,
                     skin, root, loc=(x, y, ELEPHANT_LEG))
        for k in (-1, 0, 1):
            T.ellipsoid(name + "Nail", (0.07, 0.05, 0.05), nail, leg,
                        loc=(0.2, 0.11 * k, -ELEPHANT_LEG + 0.07),
                        outline=False)
        legs[key] = leg

    head = T.pivot(name + "Head", body, loc=(0.95, 0, 0.35))
    T.ellipsoid(name + "Skull", (0.6, 0.6, 0.62), skin, head, loc=(0.1, 0, 0.1))
    T.ellipsoid(name + "Forehead", (0.38, 0.5, 0.4), skin, head,
                loc=(0.32, 0, 0.32))
    ears = []
    for s in (-1, 1):
        ear = T.pivot(name + "EarPivot", head, loc=(-0.12, 0.5 * s, 0.22),
                      rot=(0, 0, -0.5 * s))
        T.ellipsoid(name + "Ear", (0.5, 0.07, 0.62), skin, ear,
                    loc=(-0.3, 0.12 * s, -0.12))
        T.ellipsoid(name + "EarIn", (0.38, 0.03, 0.48), ear_in, ear,
                    loc=(-0.28, 0.17 * s, -0.12), outline=False)
        ears.append(ear)
        T.limb(name + "Tusk", 0.06, 0.03, 0.32, nail, head,
               loc=(0.48, 0.22 * s, -0.25), rot=(0, 1.9, 0.15 * s),
               axis="Z", outline=0.012)
    # trunk hangs down from the face: chain of segments along -Z
    trunk = []
    parent, base, r = head, (0.62, 0, -0.05), 0.24
    for i, ln in enumerate(TRUNK):
        seg = T.pivot(f"{name}Trunk{i}", parent, loc=base)
        r1 = r * 0.88
        T.limb(f"{name}TrunkSkin{i}", r, r1, ln, skin, seg, axis="-Z")
        trunk.append(seg)
        parent, base, r = seg, (0, 0, -ln), r1
    tip = T.pivot(name + "TrunkTip", trunk[-1], loc=(0, 0, -0.12))
    eyes = [T.eye(name + "Eye" + side, head, (0.5, 0.36 * s, 0.32), 0.1,
                  toward=(0.55, 0.8 * s, 0.1))
            for side, s in (("L", -1), ("R", 1))]
    tail = T.limb(name + "Tail", 0.04, 0.03, 0.55, skin, body,
                  loc=(-1.05, 0, 0.2), rot=(0, 0.3, 0))
    cheeks = [T.ellipsoid(name + "Cheek", (0.22, 0.12, 0.2), skin, head,
                          loc=(0.35, 0.42 * s, -0.1)) for s in (-1, 1)]
    for c in cheeks:
        c.scale = (0.01, 0.01, 0.01)
    return dict(root=root, body=body, legs=legs, head=head, ears=ears,
                trunk=trunk, tip=tip, eyes=eyes, tail=tail, cheeks=cheeks)
