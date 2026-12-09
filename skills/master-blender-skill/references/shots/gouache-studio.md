# Gouache Studio (painted stills)

A hand-painted wet-brush still of a 3D object: visible brush strokes, soft paper grain, uneven edges, a locked colour palette, and optionally one side left as a half-built wireframe. Built from a real Blender scene, then repainted stroke by stroke.

Each recipe has: what it is for, what the user must supply, the tools, the length, what went wrong before it worked, and the steps that worked.

## Contents

- Painted still with a half-built wireframe

## Painted still with a half-built wireframe

**Use it for:** Covers, thumbnails, posters, package art and title stills that should read as a painting of "a 3D shot being built". One clear object on a plain studio floor, one warm light, a simple background.

**Needs from the user:** The subject (an object or a simple figure), the palette (default: deep night blue `#16264a`, lamp yellow `#ffd400`, brick red `#c0402c`), the size (default 1800x1080), and which edges must stay quiet if the picture will be cropped. Two or three subject options is the usual ask.

**Tools:** Blender (EEVEE, headless is fine), Python with numpy, opencv-python, Pillow and torch (CUDA if there is a GPU). All scripts are in `assets/gouache-studio/`. No Higgsfield needed.

**Length:** A still. Not video: the strokes are redrawn per image and would flicker if the camera or object moved.

**Examples:** `assets/gouache-studio/examples/` holds three finished options (watch, mannequin, rocket).

**What went wrong before it worked:**
- A plain filter over a render looks like a Photoshop filter. The look comes from snapping light to a few fixed palette steps, then drawing real strokes along the form.
- Soft strokes and JPEG chroma subsampling blended red into blue and made purple edges. Strokes are drawn with no anti-aliasing, the red ramp never shades toward blue, and the JPEG is saved with `subsampling=0`.
- Gradients are easy to add by accident. The background is flat with random +-4% value swipes, and the light on the floor is 3 to 5 flat steps.
- Fine wire lines vanish at 330 px. The wire is 5 to 6 px wide, cream rather than red, and inked after painting.
- A face-less subject needs care: wire dots on a head can read as eyes (skip the head's wire proxy), a pocket watch gets tick marks only (no numerals, no brand), and Suzanne or a clapperboard are out (a face, a mascot, text).

**The steps:**
1. Build the subject from primitives, or use the user's model. Tag every part with a custom property `cid`: 1 main body, 2 red accent, 3 floor disc, 4 brass or secondary, 5 cream, 6 dark ink. Add a low-poly copy of the parts with a Wireframe modifier (thickness about 0.016, offset 1) and tag it `wire = 1`. `bld.py` builds three example scenes this way, fits an orthographic camera so the subject sits in the top-left box, and saves `scene.blend`.
2. Light with one warm key from off-frame upper-left (keep the lamp out of frame) and a dim cool fill.
3. Render the passes: `blender -b scene.blend --python render_passes.py -- <outdir>` writes `shade.png` (clay), `id.png` (flat class colours) and `wire.png`.
4. Paint: `python paint.py <outdir> --wire left|right|top|bottom|none --seed N --out cover.jpg`. Change the look in `palette.json` (background, wire colour, one value ramp per class). The script prints which device it used; blur and noise run on the GPU, strokes on the CPU.
5. Check: `python check.py cover.jpg <outdir>` verifies size, no purple, flat background, subject inside the top-left box and nothing in the right and bottom margins. Look at a 330 px copy too: the silhouette and the wire side must both read.
6. Vary the subject, the angle and which side is wire across options, not just the colours. Write one alt-text sentence per option.

Run the commands from the skill's `assets/gouache-studio/` folder or use absolute paths. Files go in the user's chosen folder, never inside the skill.
