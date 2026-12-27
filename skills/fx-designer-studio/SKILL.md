---
name: fx-designer-studio
description: Design, generate, review and export reusable game and web assets using the user's local FX Designer Studio 2.0, including VFX textures, sprite sheets, layered sound effects, PBR materials, GLB props, animation, cinematic cameras, and synchronized skill combos. Route to the user's existing Blender MCP, SFX Skill and ComfyUI for custom and AI generation, and use when the user requests game assets, combat skill effects, reference-based assets or integrated creative asset packs.
---
# FX Designer Studio

Locate the Studio from the user-supplied path, `studio-root.txt` beside this installed skill, or the containing project. Verify `AGENTS.md` and `studio/app.py`. Read `AGENTS.md`, `README.md`, `docs/INTEGRATION.md`, `docs/TEST-REPORT.md`. From Studio root, run `.venv` Python `-m studio.app --doctor` and report engine status; do not guess.

Translate the brief to asset types, style, target engine, palette, dimensions, alpha, FPS, audio placement and precise event timing. Prefer local execution and output under `exports/`. Create JSON spec using defaults/validation in `studio/app.py`, then run `python -m studio.app --generate SPEC [--reference IMAGE]` using Studio's interpreter. Use examples as starting points; use `--audio-recipe RECIPE` for gain edits. Preset prompt is only metadata unless the user opted into Codex planner; palette extraction is not semantic generation.

- Image: use ComfyUI with native SD checkpoint graph or trusted API workflow. For image-to-3D Hunyuan shape, validate model/node compatibility; it produces geometry, not textured/rigged characters. See `workflows/README.md`. Ask before downloading weights, installing custom nodes or sending data outside local machine.
- VFX/sprite: select or develop transparent textures and consistent frame grids; verify alpha, pivot, edge padding, FPS and preview. For complex 3D effects use Blender MCP or target engine shaders/particles when requested.
- Audio: use built-in DSP for reproducible five-layer WAV or upstream SFX Skill when available. Read upstream SKILL.md, run its doctor/validate/render, retain editable project and licenses, use audition page and measurements. Do not imply listening; ask the user to audition. Do not fetch sample library without permission.
- 3D/rig/animation/cutscene: use native GLB presets for quick props; use the user's existing interactive Blender MCP for custom assets, new scene or copy, UV/topology, material, skinning/rigging, camera and rendered review. Check Blender headless log for BLEND/render. Do not reinstall or change MCP settings. Native rigid mannequin is not skinned. Canvas preview is limited.
- Combo: plan animation, charge, hit, recovery, VFX, SFX, camera on the same seconds timeline. Validate all asset names, event boundaries, sprite metadata, audio onset and GLB animation keys. Treat damage/hit detection as separate runtime logic. Export manifest and ZIP, plus integration instructions. Preserve approved assets.

Do not bypass sandbox, copy credentials, make local server public, auto-install large dependencies, or overwrite projects. Report tested versus untested functions, source/model licensing, remaining manual quality checks, and any failed integration. Deliver actual asset files, not only a prompt, whenever possible.
