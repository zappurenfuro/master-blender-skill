"""Demo scene for the PS2 look: four faceless low-poly stand-ins on a couch in a dim purple room, one warm lamp, slow push-in.
  blender -b --factory-startup --python demo_scene.py -- <outdir>      -> <outdir>/scene.blend (1080x1920, 48 frames @ 24 fps)
Use it as a model: replace the stand-ins with the user's character models."""
import bpy, sys, math, os
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]; os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = 24
sc.frame_start, sc.frame_end = 1, 48
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.03, 0.09, 1)


def mat(col, rough=0.9, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m


def fin(ob, col, **k):
    ob.data.materials.append(mat(col, **k)); return ob


def box(c, s, col, **k):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = s; return fin(o, col, **k)


def cyl(c, r, h, col, verts=10, **k):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=c); return fin(bpy.context.object, col, **k)


def ball(c, s, col, seg=10, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=6, radius=1, location=c); o = bpy.context.object; o.scale = s; return fin(o, col, **k)


# room: wall colours are the mood
box((0, -3, -0.05), (7, 14, 0.1), (0.2, 0.11, 0.07))                    # floor
box((0, 1.35, 1.4), (7, 0.1, 3), (0.3, 0.17, 0.46)); box((0, -0.5, 2.95), (7, 6, 0.1), (0.12, 0.08, 0.2))                    # back wall
box((-3.2, -0.5, 1.4), (0.1, 6, 3), (0.26, 0.14, 0.4)); box((3.2, -0.5, 1.4), (0.1, 6, 3), (0.26, 0.14, 0.4))
# couch
couch = (0.16, 0.2, 0.14)
box((0, 0.6, 0.25), (3.4, 0.95, 0.5), couch); box((0, 1.05, 0.8), (3.4, 0.3, 0.9), couch)
box((-1.75, 0.6, 0.45), (0.3, 0.95, 0.9), couch); box((1.75, 0.6, 0.45), (0.3, 0.95, 0.9), couch)


def person(x, shirt, skin, hair, cap=None):
    box((x, 0.62, 1.0), (0.62, 0.34, 0.8), shirt)                                  # torso
    ball((x, 0.6, 1.62), (0.27, 0.27, 0.3), skin)                                  # head: no face
    ball((x, 0.64, 1.72), (0.29, 0.29, 0.22), hair)
    if cap: cyl((x, 0.5, 1.82), 0.3, 0.1, cap, verts=8)
    for s in (-1, 1):
        box((x + s * 0.4, 0.5, 0.95), (0.18, 0.2, 0.7), shirt)                      # arms
        box((x + s * 0.17, 0.15, 0.58), (0.24, 0.7, 0.24), (0.1, 0.13, 0.22))        # thighs
        box((x + s * 0.17, -0.2, 0.28), (0.22, 0.24, 0.56), (0.1, 0.13, 0.22))      # shins


person(-1.15, (0.45, 0.4, 0.3), (0.85, 0.65, 0.5), (0.6, 0.5, 0.3))
person(-0.4, (0.9, 0.7, 0.1), (0.55, 0.35, 0.25), (0.05, 0.04, 0.04), cap=(0.7, 0.1, 0.1))
person(0.4, (0.12, 0.2, 0.12), (0.8, 0.6, 0.48), (0.2, 0.12, 0.08))
person(1.2, (0.55, 0.55, 0.62), (0.85, 0.65, 0.5), (0.15, 0.1, 0.08))
# coffee table, pizza box, bottle
box((0, -0.9, 0.22), (1.6, 0.7, 0.44), (0.14, 0.09, 0.06)); box((-0.2, -0.9, 0.47), (0.7, 0.7, 0.06), (0.55, 0.4, 0.25))
cyl((0.55, -0.9, 0.62), 0.06, 0.3, (0.1, 0.35, 0.15), verts=8, rough=0.3)
# lamp
cyl((-2.0, 0.9, 0.05), 0.18, 0.1, (0.1, 0.07, 0.05)); cyl((-2.0, 0.9, 0.7), 0.03, 1.3, (0.1, 0.07, 0.05), verts=6)
bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.32, radius2=0.2, depth=0.4, location=(-2.0, 0.9, 1.5)); fin(bpy.context.object, (1, 0.55, 0.2), emit=8.0)
bpy.ops.object.light_add(type="POINT", location=(-1.9, 0.8, 1.45)); L = bpy.context.object; L.data.energy = 1500; L.data.color = (1, 0.55, 0.22); L.data.shadow_soft_size = 0.2
bpy.ops.object.light_add(type="AREA", location=(2.4, -2, 2.2)); F = bpy.context.object; F.data.energy = 110; F.data.color = (0.55, 0.45, 1); F.data.size = 2
F.rotation_euler = (Vector((0, 0.3, 0.9)) - F.location).to_track_quat("-Z", "Y").to_euler()
# camera: eye height, slow push-in
bpy.ops.object.camera_add(location=(0.1, -7.6, 1.15)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
tgt = Vector((-0.1, 0.5, 1.05)); aim = lambda: setattr(cam, "rotation_euler", (tgt - cam.location).to_track_quat("-Z", "Y").to_euler())
aim(); cam.keyframe_insert("location", frame=1); cam.keyframe_insert("rotation_euler", frame=1)
cam.location = (-0.1, -6.5, 1.1); aim(); cam.keyframe_insert("location", frame=48); cam.keyframe_insert("rotation_euler", frame=48)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "scene.blend")); print("saved", out)
