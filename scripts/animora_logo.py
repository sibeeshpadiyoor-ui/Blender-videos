"""Animora channel logo: a chunky 3D "A" monogram (profile picture) and an
"Animora" wordmark (banners, end cards), in the golden-hour painterly style.

The letters are rendered in EEVEE on a transparent film; the twilight sky,
sun glow, hills and drop shadow are painted with numpy and composited here.

    xvfb-run -a python scripts/animora_logo.py [outdir]
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter

FONT = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
OUT = sys.argv[1] if len(sys.argv) > 1 else "branding/animora"

FACE_TOP = (1.0, 0.88, 0.42)
FACE_BOTTOM = (1.0, 0.42, 0.08)
SIDE = (0.85, 0.27, 0.10)


# ------------------------------------------------------------ 3D letters

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 64
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "Medium High Contrast"
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.20, 0.14, 0.30, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    scene.world = world
    return scene


def face_mat():
    m = bpy.data.materials.new("Face")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs["From Min"].default_value = -0.38
    rng.inputs["From Max"].default_value = 0.38
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], rng.inputs["Value"])
    nt.links.new(rng.outputs[0], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (*FACE_BOTTOM, 1)
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[1].color = (*FACE_TOP, 1)
    nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Coat Weight"].default_value = 0.6
    bsdf.inputs["Coat Roughness"].default_value = 0.15
    bsdf.inputs["Sheen Weight"].default_value = 0.3
    return m


def side_mat():
    m = bpy.data.materials.new("Side")
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*SIDE, 1)
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Coat Weight"].default_value = 0.4
    return m


def text3d(body, size, extrude, bevel, spacing=1.0):
    cu = bpy.data.curves.new("T", "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(FONT)
    cu.size = size
    cu.space_character = spacing
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 5
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new("Text", cu)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob = bpy.context.active_object
    ob.data.materials.append(face_mat())
    ob.data.materials.append(side_mat())
    for p in ob.data.polygons:
        p.material_index = 0 if p.normal.z > 0.55 else 1
        p.use_smooth = True
    return ob


def lights():
    def area(name, loc, energy, color, size):
        d = bpy.data.lights.new(name, "AREA")
        d.energy, d.color, d.size = energy, color, size
        ob = bpy.data.objects.new(name, d)
        bpy.context.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    area("Key", (-4, -3, 7), 420, (1.0, 0.95, 0.88), 4)
    area("Rim", (5, 4, 2.5), 900, (1.0, 0.55, 0.25), 2)
    area("Fill", (-3, -6, -1), 120, (0.55, 0.6, 1.0), 5)


def render_letters(body, w, h, size, ortho, tilt, path, extrude=0.28,
                   bevel=0.05, spacing=1.0):
    scene = reset()
    scene.render.resolution_x, scene.render.resolution_y = w, h
    ob = text3d(body, size, extrude, bevel, spacing)
    ob.rotation_euler = tilt
    lights()
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = ortho
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    cam.location = (0, 0, 10)
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return Image.open(path).convert("RGBA")


# ------------------------------------------------------------ painted backdrop

def backdrop(w, h, sun=(0.5, 0.56), hills=True, seed=3):
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / w, y / h
    top = np.array([0.10, 0.08, 0.24])
    mid = np.array([0.50, 0.20, 0.42])
    low = np.array([1.00, 0.55, 0.30])
    t = np.clip(v / 0.75, 0, 1)[..., None]
    sky = np.where(t < 0.55, top + (mid - top) * (t / 0.55),
                   mid + (low - mid) * ((t - 0.55) / 0.45))
    aspect = w / h
    d = np.sqrt(((u - sun[0]) * aspect) ** 2 + (v - sun[1]) ** 2)
    glow = np.exp(-(d / 0.20) ** 2)[..., None]
    halo = np.exp(-(d / 0.45) ** 2)[..., None]
    sky = sky + glow * np.array([1.0, 0.75, 0.45]) * 0.75 \
        + halo * np.array([0.9, 0.45, 0.30]) * 0.35
    disc = np.clip((0.085 - d) / 0.006, 0, 1)[..., None]
    sky = sky * (1 - disc) + np.array([1.0, 0.93, 0.75]) * disc
    # soft painterly clouds
    for _ in range(5):
        cx, cy = rng.uniform(0.05, 0.95), rng.uniform(0.12, 0.38)
        cl = np.exp(-(((u - cx) * aspect / 0.16) ** 2 + ((v - cy) / 0.025) ** 2))
        sky = sky + cl[..., None] * np.array([1.0, 0.65, 0.55]) * 0.22
    if hills:
        layers = [(0.80, 0.045, (0.36, 0.16, 0.34)),
                  (0.86, 0.035, (0.22, 0.10, 0.24)),
                  (0.93, 0.03, (0.13, 0.06, 0.15))]
        for i, (base, amp, col) in enumerate(layers):
            ph = rng.uniform(0, 6.28, 3)
            edge = base - amp * (np.sin(u * 5.0 + ph[0])
                                 + 0.5 * np.sin(u * 11.0 + ph[1])
                                 + 0.25 * np.sin(u * 23.0 + ph[2]))
            m = np.clip((v - edge) * h / 2.0, 0, 1)[..., None]
            sky = sky * (1 - m) + np.array(col) * m
    grain = rng.normal(0, 0.012, (h, w, 1))
    sky = np.clip(sky + grain, 0, 1)
    return Image.fromarray((sky * 255).astype(np.uint8), "RGB").convert("RGBA")


def composite(bg, letters, offset=(0, 0), shadow=(14, 22), blur=18):
    a = letters.split()[3]
    sh = Image.new("RGBA", letters.size, (25, 8, 30, 0))
    sh.putalpha(a.point(lambda p: int(p * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    glow = Image.new("RGBA", letters.size, (255, 190, 110, 0))
    glow.putalpha(a.point(lambda p: int(p * 0.45)))
    glow = glow.filter(ImageFilter.GaussianBlur(blur * 2.2))
    out = bg.copy()
    out.alpha_composite(glow, (offset[0], offset[1]))
    out.alpha_composite(sh, (offset[0] + shadow[0], offset[1] + shadow[1]))
    out.alpha_composite(letters, offset)
    return out


def circle_preview(img, size=320):
    im = img.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    out = Image.new("RGBA", (size, size), (16, 18, 24, 255))
    out.paste(im, (0, 0), mask)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, "_tmp")
    os.makedirs(tmp, exist_ok=True)

    # profile picture: big "A" monogram
    S = 1080
    a = render_letters("A", S, S, 1.0, 1.22, (0.26, -0.22, 0.04),
                       os.path.abspath(os.path.join(tmp, "a.png")),
                       extrude=0.16, bevel=0.035)
    icon = composite(backdrop(S, S, sun=(0.5, 0.46)), a, shadow=(16, 26))
    icon.convert("RGB").save(os.path.join(OUT, "animora_profile_1080.png"))

    # wordmark banner
    W, H = 1920, 1080
    wm = render_letters("Animora", W, H, 1.0, 5.4, (0.22, -0.12, 0.0),
                        os.path.abspath(os.path.join(tmp, "wm.png")),
                        extrude=0.14, bevel=0.03, spacing=1.02)
    banner = composite(backdrop(W, H, sun=(0.5, 0.50), seed=7), wm,
                       shadow=(14, 22), blur=14)
    banner.convert("RGB").save(os.path.join(OUT, "animora_wordmark_1920x1080.png"))
    wm.save(os.path.join(OUT, "animora_wordmark_transparent.png"))

    # how the profile picture looks as Instagram's circle, big and small
    sheet = Image.new("RGBA", (820, 400), (16, 18, 24, 255))
    sheet.alpha_composite(circle_preview(icon, 320), (40, 40))
    sheet.alpha_composite(circle_preview(icon, 150), (420, 40))
    sheet.alpha_composite(circle_preview(icon, 56), (620, 40))
    sheet.convert("RGB").save(os.path.join(OUT, "animora_profile_preview.png"))
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)


if __name__ == "__main__":
    main()
