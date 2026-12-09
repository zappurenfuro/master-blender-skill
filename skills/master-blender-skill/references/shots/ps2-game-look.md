# PS2 game look (stills and clips)

The look of a PlayStation 2 cutscene: low internal resolution, jagged unfiltered edges, soft bilinear textures, chunky low-poly people, one warm practical light with bloom, short fog, 15-bit dithered colour and slightly lifted blacks. Built from any Blender scene, so the user's own characters and sets work.

Each recipe has: what it is for, what the user must supply, the tools, the length, what went wrong before it worked, and the steps that worked.

## Contents

- PS2 cutscene look

## PS2 cutscene look

**Use it for:** Nostalgic game-cutscene clips, "classic PS2 game" reels, horror or sitcom scenes with a retro-console finish, a pixel-font clock or caption over a dim room.

**Needs from the user:** The scene or the characters. A hero person is never modelled from scratch (house rule): ask for the characters as `.blend`, `.fbx` or `.glb`, or agree to faceless low-poly stand-ins like the demo. Optional: an on-screen caption such as "2:14 AM", the aspect (9:16 reel or 4:3), the length.

**Tools:** Blender (EEVEE, headless is fine), Python with numpy, Pillow and torch with CUDA, and ffmpeg with `h264_nvenc`. Scripts are in `assets/ps2-game-look/`. No Higgsfield needed.

**Length:** Stills or clips. Unlike Gouache Studio, nothing is random per frame, so clips are stable.

**Examples:** `assets/ps2-game-look/examples/` has a still and a 2-second push-in clip of the demo scene.

**The look, by number** (PS2, not PS1):
- Internal resolution about half the output height (540 px tall for a 9:16 reel, or 640x480 for 4:3), upscaled bilinear.
- No anti-aliasing: EEVEE filter size 0, so every edge stays jagged. 16 samples are only there to clean up fog and shadows.
- 5 to 10 thousand triangles per character, flat or lightly smoothed shading; background props far less.
- Textures 256 to 512 px, bilinear (not nearest), no normal-map detail, no raytracing.
- One warm key light plus a dim cool fill, a short fog, bloom on the brightest lights, 5 bits per colour with an ordered dither, blacks lifted a little.
- Any text is a pixel font drawn at the internal resolution so it upscales into chunky pixels.

**What went wrong before it worked:**
- Nearest-neighbour textures, vertex jitter and affine texture warp are PS1 traits. On PS2 they look wrong; the pipeline leaves them out. (A PS1 variant would use 240 px height, 64 px textures, under 1,000 triangles and nearest filtering. Vertex jitter is not built: a static grid snap never shimmers, so it would have to snap in camera space on every frame.)
- One render sample made the fog volume speckle. Keep filter size 0 and raise the samples instead.
- A first demo framed too tight and left the lamp out of shot. The lamp is the bloom source, so keep it in frame.
- Do not use the compositor for fog or bloom: its API changed in Blender 5. Fog is a world volume, bloom is done in the GPU post step.

**The steps:**
1. Build or open the scene. `demo_scene.py` builds a couch scene and shows the pattern; use it as a model.
2. Render the internal frames: `blender -b scene.blend --python ps2_look.py -- <outdir> --start 1 --end 48 [--height 540 --tris 8000 --tex 256 --fog 0.03]`. It prints what it changed (resolution, decimated meshes, shrunk textures, fog).
3. Post on the GPU: `python ps2_post.py <outdir>/frames clip.mp4 --size 1080x1920 --fps 24 --text "2:14 AM"`. Use a `.png` or `.jpg` output for a still. It prints the device (`cuda`) and the encoder (`h264_nvenc`).
4. Look at one frame at full size: jagged edges, visible dither, lamp bloom, no smooth gradients on flat walls. If it reads as modern 3D, lower `--height` or raise `--fog`.
5. Deliver the MP4 and say where it is.

Run the commands from the skill's `assets/ps2-game-look/` folder or use absolute paths. Outputs go in the user's folder, never inside the skill.

**Sources:** the numbers were cross-checked against the PS1/PS2 notes in the `lowpoly-style`, `psx-horror-style` and `visual-console-eras` skills found with `/find-skills`. None of them ships scripts, so the scripts here are original.
