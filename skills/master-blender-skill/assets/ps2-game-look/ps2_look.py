"""Give any scene a PS2-era game look and render it at the console's low internal resolution.
  blender -b scene.blend --python ps2_look.py -- <outdir> [--start N --end N] [--height 540] [--tris 8000] [--tex 256] [--fog 0.03]
Writes <outdir>/frames/0001.png ... at the low internal resolution (same aspect as the scene), then run ps2_post.py.
What it does (PS2, not PS1): no anti-aliasing (filter size 0) so edges stay jagged, meshes over the triangle budget are decimated,
textures shrunk to <= --tex px but left bilinear, no raytracing, one short fog volume, Standard view transform.
Bloom, dither, black lift and the upscale happen in ps2_post.py (on the GPU)."""
import bpy, sys, os, argparse

argv = sys.argv[sys.argv.index("--") + 1:]
ap = argparse.ArgumentParser(); ap.add_argument("out")
ap.add_argument("--start", type=int); ap.add_argument("--end", type=int)
ap.add_argument("--height", type=int, default=540); ap.add_argument("--tris", type=int, default=8000)
ap.add_argument("--tex", type=int, default=256); ap.add_argument("--fog", type=float, default=0.03)
a = ap.parse_args(argv)
sc = bpy.context.scene
done = []

# internal resolution: same aspect as the scene, `height` px tall (landscape scenes: pass the short side as height)
aspect = sc.render.resolution_x / sc.render.resolution_y
if aspect < 1: sc.render.resolution_y = a.height; sc.render.resolution_x = round(a.height * aspect)
else: sc.render.resolution_x = a.height; sc.render.resolution_y = round(a.height / aspect)
sc.render.resolution_percentage = 100
done.append(f"internal resolution {sc.render.resolution_x}x{sc.render.resolution_y}")

sc.render.engine = "BLENDER_EEVEE"
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.eevee.taa_render_samples = 16         # samples only denoise fog and shadows ...
sc.render.filter_size = 0.0              # ... filter 0 keeps every pixel hard: no anti-aliasing
for prop, val in (("use_raytracing", False), ("use_gtao", False), ("use_bloom", False), ("use_ssr", False)):
    if hasattr(sc.eevee, prop): setattr(sc.eevee, prop, val)
done.append("no AA (filter 0), raytracing off")

# triangle budget: decimate heavy meshes at render time (modifier, non-destructive)
n = 0
for o in bpy.data.objects:
    if o.type != "MESH": continue
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tris > a.tris:
        m = o.modifiers.new("ps2_budget", "DECIMATE"); m.ratio = a.tris / tris; n += 1
done.append(f"{n} meshes decimated to <= {a.tris} tris")

# textures: shrink, keep bilinear
t = 0
for im in bpy.data.images:
    if im.type == "IMAGE" and im.size[0] > a.tex and im.users:
        k = a.tex / max(im.size); im.scale(max(1, int(im.size[0] * k)), max(1, int(im.size[1] * k))); t += 1
done.append(f"{t} textures shrunk to <= {a.tex}px")

# one short fog volume in the world (compositor fog is not used: its API changed between Blender versions)
w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes.get("Background"); col = tuple(bg.inputs[0].default_value[:3]) if bg else (0.05, 0.03, 0.08)
for nd in [n for n in nt.nodes if n.type == "VOLUME_SCATTER"]: nt.nodes.remove(nd)
if a.fog > 0:
    vs = nt.nodes.new("ShaderNodeVolumeScatter"); vs.inputs["Density"].default_value = a.fog
    vs.inputs["Color"].default_value = (min(1, col[0] * 2 + .05), min(1, col[1] * 2 + .04), min(1, col[2] * 2 + .08), 1)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD"); nt.links.new(vs.outputs[0], out.inputs["Volume"])
    done.append(f"fog density {a.fog}")

if a.start is not None: sc.frame_start = a.start
if a.end is not None: sc.frame_end = a.end
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
fdir = os.path.join(a.out, "frames"); os.makedirs(fdir, exist_ok=True)
sc.render.filepath = os.path.join(fdir, "")
print("PS2 look:", "; ".join(done))
bpy.ops.render.render(animation=True)
print("frames written to", fdir)
