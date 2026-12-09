"""Captions fixed to the screen: outlined text, close to the lens."""
import math

import bpy

from bvid import scene as S


def screen_text(scene, fmt, text, x, y, size, color, backing=True):
    """Caption fixed to the screen, close to the lens so nothing covers it."""
    cam, depth = scene.camera, 0.12
    if cam.data.sensor_fit == "VERTICAL":
        tan_v = cam.data.sensor_height / 2 / cam.data.lens
        tan_h = tan_v * fmt.aspect
    else:
        tan_h = cam.data.sensor_width / 2 / cam.data.lens
        tan_v = tan_h / fmt.aspect
    bpy.ops.object.text_add()
    obj = bpy.context.object
    obj.data.body = text
    obj.data.font = S.maths_font() or obj.data.font
    obj.data.align_x = obj.data.align_y = "CENTER"
    obj.data.size = size * 2 * tan_h * depth
    obj.data.materials.append(S.emissive("Caption", color, 1.0))
    obj.parent = cam
    obj.location = (x * tan_h * depth, y * tan_v * depth, -depth)
    parts = [obj]
    if backing:     # a dark outline keeps the words readable, hiding nothing
        h = obj.data.size
        dark = S.emissive("CaptionEdge", (0.005, 0.006, 0.01))
        data = obj.data.copy()
        data.materials.clear()
        data.materials.append(dark)
        for i in range(8):      # eight shifted dark copies make the outline
            a = math.tau * i / 8
            edge = bpy.data.objects.new("CaptionEdge", data)
            scene.collection.objects.link(edge)
            edge.parent = obj
            edge.location = (0.055 * h * math.cos(a), 0.055 * h * math.sin(a),
                             -h * 0.03)
            parts.append(edge)
    for part in parts:
        part.visible_shadow = part.visible_diffuse = part.visible_glossy = False
    return obj
