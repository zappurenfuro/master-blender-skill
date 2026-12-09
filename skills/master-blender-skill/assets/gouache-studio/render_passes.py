"""Render the three passes the painter needs from any open scene.
  blender -b scene.blend --python render_passes.py -- <outdir>
Tag objects with a custom property: cid = 1..6 (paint class) on everything that should be painted
(1 main body, 2 red accent, 3 floor, 4 brass/secondary, 5 cream, 6 dark ink); wire = 1 on optional low-poly
wireframe proxies (give them a Wireframe modifier, offset 1). Untagged objects are ignored by the ID pass
(they still light and shadow the shade pass). Writes shade.png, id.png, wire.png at the scene's resolution."""
import bpy, sys, os

out = sys.argv[sys.argv.index("--") + 1]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
sc.render.resolution_percentage = 100

ID_COL = {1: (1, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1), 4: (1, 1, 0), 5: (0, 1, 1), 6: (1, 0, 1)}


def node_mat(name, kind, col=(1, 1, 1)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    if kind == "clay":
        b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.8, 0.8, 0.8, 1); b.inputs["Roughness"].default_value = 0.6
        return m
    nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial")
    n = nt.nodes.new("ShaderNodeEmission" if kind == "emit" else "ShaderNodeHoldout")
    if kind == "emit": n.inputs[0].default_value = (*col, 1)
    nt.links.new(n.outputs[0], o.inputs[0]); return m


M_CLAY, M_HOLD, M_WIRE = node_mat("clay", "clay"), node_mat("hold", "hold"), node_mat("wire", "emit")
M_ID = {k: node_mat(f"id{k}", "emit", v) for k, v in ID_COL.items()}
black = bpy.data.worlds.new("black"); black.use_nodes = True
black.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)
world0 = sc.world
painted = [o for o in bpy.data.objects if "cid" in o and not o.get("wire")]
proxies = [o for o in bpy.data.objects if o.get("wire")]
for o in bpy.data.objects:
    if o.type == "MESH" and "cid" not in o and not o.get("wire"): o["_other"] = 1
others = [o for o in bpy.data.objects if o.get("_other")]


def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)


def render(kind):
    sc.render.film_transparent = kind == "wire"
    sc.render.filter_size = 0.0 if kind == "id" else 1.0   # hard pixels in the ID pass so classes never blend
    sc.eevee.taa_render_samples = 1 if kind == "id" else 48
    sc.world = world0 if kind == "shade" else black
    for o in painted:
        o.hide_render = kind == "wire" and o["cid"] == 3     # no floor in the wire pass
        setmat(o, {"shade": M_CLAY, "id": M_ID[o["cid"]], "wire": M_HOLD}[kind])
    for o in others:
        o.hide_render = kind != "shade"
    for o in proxies:
        o.hide_render = kind != "wire"; setmat(o, M_WIRE)
    sc.render.filepath = os.path.join(out, kind + ".png"); bpy.ops.render.render(write_still=True)


for kind in ("shade", "id", "wire" if proxies else None):
    if kind: render(kind)
print("passes written to", out)
