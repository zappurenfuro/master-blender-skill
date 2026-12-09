# Body-cam Realism (handed to its own skill)

A believable, worn, dark interior (concrete hall, basement, warehouse) filmed like the game Bodycam: chest-height wide lens, walking bob, torch and floodlights in haze, layered debris, then a grain, muted-colour and glare camera finish. Portrait 1080x1920, 24 fps.

This style is too detailed to live inside the master skill, so it is its own skill: **`blender-bodycam-realism`** (public repo `zappurenfuro/blender-bodycam-realism`). The master only routes to it.

## What to do when the user picks this style

1. Check whether `blender-bodycam-realism` is installed: look for `SKILL.md` in `~/.claude/skills/blender-bodycam-realism/` or `<project>/.claude/skills/blender-bodycam-realism/`.
2. If it is, load it with the Skill tool and give it the user's brief. Tell it to follow `references/bodycam-realism.md` inside that skill. Stop using this master's 4K, Cycles and very-low-grain rules: that skill has its own.
3. If it is not, say so and offer the install, because it downloads files from GitHub: `npx skills add zappurenfuro/blender-bodycam-realism`. Install only on the user's yes, then continue at step 2. Without an install the style cannot be built, because the scripts live in that skill.

**Needs from the user:** the hero (a statue, a prop, any model) and a reference frame or clip of the look. Music is optional. CC0 scans (Poly Haven, ambientCG) are advised.

**Tools it needs:** Blender 4.2+ headless, an NVIDIA GPU (OptiX), Python with torch and opencv-python, ffmpeg with NVENC (or libx264). No MCP.
