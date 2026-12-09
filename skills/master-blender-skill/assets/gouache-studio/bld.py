"""Example scenes for the gouache look: a pocket watch, a mannequin and a rocket, camera auto-fitted to the top-left of the frame.
  blender -b --factory-startup --python bld.py -- <watch|mannequin|rocket> <outdir>
Writes <outdir>/scene.blend. Then: blender -b <outdir>/scene.blend --python render_passes.py -- <outdir>
Use the builders as a model for your own subject: every part gets cid (paint class); wire proxies get wire=1."""
import bpy, sys, math, json, os
from mathutils import Vector, Euler

shot, out = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1800, 1080
sc.view_settings.view_transform = "Standard"

def quat_to(d):
    return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())


class Builder:
    def __init__(self, low):
        self.low = low; self.parts = []; self.k = 1.0
        self.root = bpy.data.objects.new("root", None); sc.collection.objects.link(self.root)

    def _fin(self, ob, cid, smooth=True):
        ob["cid"] = cid; ob["wire"] = int(self.low); ob.parent = self.root
        if smooth and not self.low:
            for p in ob.data.polygons: p.use_smooth = True
        self.parts.append(ob); return ob

    def cyl(self, p0, p1, r, cid, r2=None):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
        bpy.ops.mesh.primitive_cone_add(vertices=10 if self.low else 48, end_fill_type='TRIFAN' if self.low else 'NGON', radius1=r * self.k, radius2=(r if r2 is None else r2) * self.k, depth=d.length)
        ob = bpy.context.object; ob.location = (p0 + p1) / 2; ob.rotation_mode = "QUATERNION"; ob.rotation_quaternion = quat_to(d)
        return self._fin(ob, cid)

    def sph(self, c, r, cid, nowire=False):
        if self.low and nowire: return None
        r = r if isinstance(r, (tuple, list)) else (r, r, r); r = tuple(x * self.k for x in r)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10 if self.low else 48, ring_count=6 if self.low else 24, radius=1)
        ob = bpy.context.object; ob.location = c; ob.scale = r
        return self._fin(ob, cid)

    def box(self, c, s, cid, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = bpy.context.object; ob.location = c; ob.scale = s; ob.rotation_euler = rot
        return self._fin(ob, cid, smooth=False)

    def torus(self, c, R, r, cid, rot=(math.pi / 2, 0, 0)):
        bpy.ops.mesh.primitive_torus_add(major_segments=14 if self.low else 56, minor_segments=5 if self.low else 14, major_radius=R, minor_radius=r)
        ob = bpy.context.object; ob.location = c; ob.rotation_euler = rot
        return self._fin(ob, cid)


def build_watch(b):
    R = 1.3
    b.cyl((0, 0.2, R), (0, -0.2, R), R, 4)
    b.torus((0, -0.2, R), R - 0.1, 0.1, 4)
    b.cyl((0, -0.15, R), (0, -0.22, R), 1.12, 5)
    for i in range(12):
        a = i * math.pi / 6; big = i % 3 == 0
        b.box((0.97 * math.sin(a), -0.24, R + 0.97 * math.cos(a)), (0.09 if big else 0.05, 0.03, 0.26 if big else 0.15), 2, (0, -a, 0))
    for ang, ln, w in ((math.radians(-60), 0.62, 0.09), (math.radians(60), 0.88, 0.07)):  # ~10:10
        dx, dz = math.sin(ang), math.cos(ang)
        b.box((dx * ln / 2, -0.27, R + dz * ln / 2), (w, 0.03, ln), 6, (0, -ang, 0))
    b.sph((0, -0.29, R), (0.1, 0.05, 0.1), 2)
    b.cyl((0, 0, 2 * R + 0.02), (0, 0, 2 * R + 0.3), 0.2, 4)
    b.torus((0, 0, 2 * R + 0.68), 0.38, 0.07, 4)
    b.root.rotation_euler = (math.radians(-6), 0, math.radians(18))


def build_mannequin(b):
    b.k = 1.25; S = lambda *a: b.sph(*a)
    S((0, 0, 1.9), (0.42, 0.3, 0.28), 1); S((0, 0, 2.78), (0.5, 0.3, 0.56), 1); S((0, 0, 2.3), 0.2, 2)
    b.cyl((0, 0, 3.25), (0, 0, 3.55), 0.12, 1); S((0, 0, 3.92), (0.3, 0.34, 0.4), 1, True)
    for sgn in (-1, 1):
        S((sgn * 0.62, 0, 3.12), 0.17, 2); S((sgn * 0.27, 0, 1.78), 0.17, 2)
        b.cyl((sgn * 0.27, 0, 1.78), (sgn * 0.3, 0, 1.0), 0.16, 1); S((sgn * 0.3, 0, 1.0), 0.15, 2)
        b.cyl((sgn * 0.3, 0, 1.0), (sgn * 0.32, 0, 0.22), 0.12, 1); S((sgn * 0.32, -0.12, 0.1), (0.14, 0.3, 0.1), 1)
    # left arm relaxed, right arm raised
    b.cyl((-0.62, 0, 3.12), (-1.25, 0, 2.85), 0.13, 1); S((-1.25, 0, 2.85), 0.13, 2)
    b.cyl((-1.25, 0, 2.85), (-1.9, 0.1, 2.3), 0.1, 1); S((-2.0, 0.1, 2.2), (0.12, 0.1, 0.16), 1)
    b.cyl((0.62, 0, 3.12), (1.25, 0, 3.0), 0.13, 1); S((1.25, 0, 3.0), 0.13, 2)
    b.cyl((1.25, 0, 3.0), (1.55, 0, 3.85), 0.1, 1); S((1.58, 0, 3.97), (0.12, 0.1, 0.17), 1)
    b.root.rotation_euler = (0, 0, math.radians(8))


def build_rocket(b):
    b.cyl((0, 0, 1.0), (0, 0, 3.4), 0.72, 5)
    b.cyl((0, 0, 3.4), (0, 0, 4.7), 0.72, 2, r2=0.02)
    b.cyl((0, 0, 1.55), (0, 0, 1.8), 0.74, 2)
    b.torus((0, -0.72, 2.6), 0.27, 0.06, 4)
    b.cyl((0, -0.69, 2.6), (0, -0.74, 2.6), 0.23, 6) if False else b.sph((0, -0.7, 2.6), (0.23, 0.05, 0.23), 6)
    b.cyl((0, 0, 0.55), (0, 0, 1.0), 0.38, 4, r2=0.62)
    for k in range(3):
        a = k * 2 * math.pi / 3 + math.radians(30)
        x, y = 0.95 * math.cos(a), 0.95 * math.sin(a)
        b.box((x, y, 0.95), (0.12, 0.8, 1.3), 2, (0, 0, a + math.pi / 2))
    b.root.rotation_euler = (0, 0, math.radians(20))


BUILD = {"watch": build_watch, "mannequin": build_mannequin, "rocket": build_rocket}[shot]
CAM = {"watch": (22, 14, 2.9, 0.62), "mannequin": (-8, 16, 2.3, 0.6), "rocket": (34, 24, 2.7, 0.62)}[shot]
az, el, discr, tgtz = CAM

hi, lo = Builder(False), Builder(True)
BUILD(hi); BUILD(lo)
for o in lo.parts:
    m = o.modifiers.new("w", "WIREFRAME"); m.thickness = 0.016; m.offset = 1.0; m.use_even_offset = True; m.use_replace = True
    o.hide_render = False

# floor disc (class 3) under the subject
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=discr, depth=0.05, location=(0, 0, -0.025))
floor = bpy.context.object; floor["cid"] = 3

# lights: one warm key from upper-left front, dim cool fill from the right
bpy.ops.object.light_add(type="AREA", location=(-5, -4.5, 7))
key = bpy.context.object; key.data.energy = 900; key.data.size = 1.2
key.rotation_euler = (Vector((0, 0, 0.8)) - key.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.light_add(type="SUN"); fill = bpy.context.object; fill.data.energy = 0.35; fill.rotation_euler = (math.radians(60), 0, math.radians(120))
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.01, 0.015, 1)

# orthographic camera, fitted so the subject sits in the top-left box
bpy.ops.object.camera_add(); cam = bpy.context.object; sc.camera = cam
cam.data.type = "ORTHO"; cam.data.clip_end = 100
az_r, el_r = math.radians(az + 90), math.radians(el)
d = Vector((math.sin(math.radians(az)) * math.cos(el_r), -math.cos(math.radians(az)) * math.cos(el_r), math.sin(el_r)))
tgt = Vector((0, 0, tgtz * 2))
cam.location = tgt + 20 * d
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()


# --- fit: project the subject's vertices through the camera (orthographic, so exact) into the top-left box
from bpy_extras.object_utils import world_to_camera_view
TX0, TX1, TY0, TY1 = 150, 1130, 80, 700
cam.data.ortho_scale = 11.0


def bbox_px():
    bpy.context.view_layer.update()
    pts = [world_to_camera_view(sc, cam, o.matrix_world @ v.co) for o in hi.parts for v in o.data.vertices]
    xs = [p.x * 1800 for p in pts]; ys = [(1 - p.y) * 1080 for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


for it in range(4):
    x0, x1, y0, y1 = bbox_px()
    k = max((x1 - x0) / (TX1 - TX0), (y1 - y0) / (TY1 - TY0))
    ppx, ppy = 900 - cam.data.shift_x * 1800 * k, 540 + cam.data.shift_y * 1800 * k
    ncx, ncy = ppx + ((x0 + x1) / 2 - ppx) / k, ppy + ((y0 + y1) / 2 - ppy) / k
    cam.data.ortho_scale *= k
    cam.data.shift_x += (ncx - (TX0 + TX1) / 2) / 1800.0
    cam.data.shift_y += ((TY0 + TY1) / 2 - ncy) / 1800.0
print("subject bbox px", [round(v) for v in bbox_px()])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "scene.blend"))
