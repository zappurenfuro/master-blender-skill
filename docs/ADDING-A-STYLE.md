# Adding a style

Gouache Studio was added this way. A style is one recipe file, an optional asset folder and three small edits.

1. **Recipe:** write `skills/master-blender-skill/references/shots/<name>.md` in the house layout: what it is for, what the user supplies, tools, length, what went wrong before it worked, and the steps that worked. Be honest about what is untested.
2. **Assets (optional):** put scripts, palettes and finished examples in `skills/master-blender-skill/assets/<name>/`. Run them end to end from a clean folder before you rely on them, and keep outputs out of the skill.
3. **Menu:** add the style to `references/styles.md` under a family heading (new numbers go at the end so existing ones do not move) and update the `Total:` line. The first-use menu prints this file whole.
4. **Router:** add a row to the recipe table in `SKILL.md`, and add a few words to the frontmatter `description` so the skill triggers on it. Keep `SKILL.md` under 500 lines.
5. **Validate:** `python -m scripts.quick_validate <skill folder>` from the skill-creator skill, then `python scripts/test_first_run.py`.
6. **Publish:** the README's style table and full list are generated from `styles.md`, so do not edit them by hand.
