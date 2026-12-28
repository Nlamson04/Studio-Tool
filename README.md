<p align="center">
  <strong>English</strong> &nbsp;·&nbsp; <a href="docs/README.vi.md">Tiếng Việt</a>
</p>

<h1 align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/studio-cover.webp">
    <img src="docs/assets/studio-cover.svg" width="100%" alt="FX Designer Studio 2.0">
  </picture>
</h1>

<p align="center">
  <a href="#what-you-can-build">Use&nbsp;Cases</a> &nbsp;|&nbsp; <a href="#quick-start">Quick&nbsp;Start</a> &nbsp;|&nbsp; <a href="#demo">Demo</a> &nbsp;|&nbsp; <a href="#documentation">Documentation</a> &nbsp;|&nbsp; <a href="https://github.com/Nlamson04/Studio-Tool">⭐&nbsp;Star&nbsp;on&nbsp;GitHub</a> &nbsp;|&nbsp; <a href="https://github.com/Nlamson04/Studio-Tool/issues">Report&nbsp;an&nbsp;Issue</a>
</p>

<p align="center">
  <strong>Create 3D models, effects and sound for interactive websites, games and short films.</strong>
</p>

<p align="center">
  <a href="LICENSE.md"><img alt="MIT" src="https://img.shields.io/badge/license-MIT-298663?style=flat"></a>
  <a href="docs/CAI-DAT-MOT-LAN.md"><img alt="Windows x64" src="https://img.shields.io/badge/Windows-x64-1967a5?style=flat"></a>
  <a href="docs/SOURCES.md"><img alt="Blender" src="https://img.shields.io/badge/Blender-3D-c85b22?style=flat"></a>
  <a href="docs/SOURCES.md"><img alt="FFmpeg" src="https://img.shields.io/badge/FFmpeg-media-24825c?style=flat"></a>
  <a href="workflows/README.md"><img alt="ComfyUI" src="https://img.shields.io/badge/ComfyUI-AI-6053ae?style=flat"></a>
  <a href="skills/fx-designer-studio/SKILL.md"><img alt="Codex Skill" src="https://img.shields.io/badge/Codex-Skill-326485?style=flat"></a>
  <a href="https://github.com/Nlamson04/Studio-Tool"><img alt="GitHub Stars" src="https://img.shields.io/github/stars/Nlamson04/Studio-Tool?style=flat&amp;logo=github&amp;label=Stars&amp;color=f59e0b"></a>
</p>

**One portal, two experiences.** On a portfolio site, a visitor scrolls through a glowing portal to enter the next scene. In a game, the same portal lights up and hums when a player gets close. Start with [one portal preset](examples/arcane-portal.json) and export the model once. Your website or game controls what makes it respond.

![An ice slash, eight frames of a charge effect, a portal in the 3D viewer and a golden impact](docs/assets/studio-gallery.webp)

[Recreate these four examples](docs/SHOWCASE.md) · [Try the portal on the web or in a game](#supported-workflows)

## What you can build

FX Designer Studio brings **15 tools** into a single web interface on your computer. **10 work offline** after setup. You can try the portal and sword combo without a dedicated GPU and [save nearly 40 GiB by skipping AI models](#quick-start).

| Project | How to use Studio |
| --- | --- |
| **Interactive 3D websites** | Export a GLB prop for a portfolio, landing page or product viewer. Load it in Three.js or React Three Fiber and connect the camera to scrolling or pointer movement. |
| **2D games and interface effects** | Draw spell circles, lightning or sword trails. Overlay a transparent PNG on a button, play a WebP preview or use a sprite sheet and frame timings in a game. |
| **Textures and materials** | Make a repeating surface from a preset or reference. Use normal, roughness and metallic maps to change how a shield catches the light without adding geometry. |
| **3D props and animation** | Prototype a sword, crystal or portal. Preview keyframed motion, then open the GLB in Blender to refine the shape or build a character rig. |
| **Combat combos** | Time a charge, two slashes and an impact together. Use [the sample timeline](#demo) to trigger sprites, sound and camera shake alongside the animation in Unity, Unreal or Godot. |
| **Sound and music** | Layer the crack and tail of an [ice impact](examples/ice-audio.json), adjust their levels independently or create a looping background track. Export WAV or use FFmpeg for OGG. |
| **Cutscenes and demo videos** | Plan a camera move, render a still in Blender or combine animation, effects and sound in an MP4. Review the timing before integrating the scene into a game. |
| **AI concepts and variations** | With ComfyUI and compatible models, explore image generation and editing, image-to-video, sound from text and a first 3D mesh from a photo. See [tested workflows and limits](#documentation). |

## Demo

**Two seconds, four cues.** Charge at 0.00 s, slash at 0.50 s and 0.92 s, then land the hit at **1.36 s**. Open `timeline.json` to see exactly when to trigger each sprite and sound.

**[Download demo ZIP · 3.64 MiB](https://raw.githubusercontent.com/Nlamson04/Studio-Tool/main/examples/demo-combo.zip)** · [Sample preset](examples/arcane-combo.json) · [Game integration](docs/INTEGRATION.md)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/combo-ui.webp">
  <img width="100%" src="docs/assets/combo-steps-en.webp" alt="Combo Designer showing 256 px setup, the charge ring and slash sheet, four timeline events and ZIP export">
</picture>

This silent walkthrough combines [actual Studio captures](docs/assets/combo-ui.webp) and exported files. The [36-file archive](examples/demo-combo.zip) includes `asset.glb` with the `FX_Combo` clip, PNGs, sprite sheets, WebP previews, WAV files and JSON. [View the four effects in the ZIP](examples/demo-preview.png).

The sample GLB is a low-poly sword for testing motion. The [cover illustration](docs/SHOWCASE.md) shows the visual concept.

## Why Studio?

- **Change one thing at a time.** For a preset effect, keep the seed fixed, change the color or intensity and compare previews. Each export has its own folder and `manifest.json` so you can revisit the settings.
- **Reuse individual parts.** Keep the same model, swap the spell effect or adjust one sound layer. Save the full ZIP for editing. Use **Chia sẻ** (Share) for a smaller media package that leaves out the logs and manifest.
- **Repeat a workflow.** Run a JSON preset from the command line or ask the [Codex skill](#codex-skill) to prepare variations and check the exported files.

<details>
<summary><strong>All 15 tools, outputs and requirements</strong></summary>

The first column uses the labels you’ll see in Studio. Ten tools use local presets, four connect to ComfyUI and SFX Advanced uses the separate SFX Skill engine.

| Tool | Use it for | Output or dependency |
| --- | --- | --- |
| VFX Designer | Tune shapes and colors for rings, slashes and impacts | Transparent PNG, mask and pivot |
| Sprite Designer | Animate a 2D effect | Sprite sheet, animated WebP, frame and FPS metadata |
| Texture Designer | Make a repeating surface or use a reference | Color and surface maps |
| Material Designer | Prepare material inputs for a shader | Normal, roughness, metallic, AO, ORM and preset-specific maps |
| Tạo ảnh | Generate or transform an image | ComfyUI with SD 1.x, SDXL or a compatible workflow |
| VFX & Video | Generate effects or animate an image | SD or Wan workflow and matching models |
| 3D Designer | Prototype a prop from a preset | GLB with optional Blender scene and render |
| Animation | Animate rigid joints or props | Keyframed GLB. Character deformation requires separate rigging. |
| Cutscene | Block out a camera move or short shot | GLB with optional BLEND, PNG and MP4 |
| Combo Designer | Synchronize motion, effects and sound | Timeline, sprites, GLB, WAV and optional video |
| Ảnh sang 3D | Recover a shape from an object photo | Hunyuan3D 2.1 mesh. Add materials and rigging separately. |
| SFX Designer | Synthesize layered sound effects | WAV, isolated layers and editable JSON recipe |
| SFX Advanced | Work with layered sound projects | Requires SFX Skill in `engines/`. Includes an audition page when the engine produces one. |
| Music Designer | Build a preset ambient loop | Loopable WAV |
| Tạo âm thanh | Generate sound from a description | ComfyUI workflow, Stable Audio Open and a T5 encoder |

**Prompts and presets.** Preset tools use parameters, colors and a seed. With the Codex planner off, the prompt is saved as a brief in the manifest. For text-guided image synthesis use **Tạo ảnh**. To reuse a reference image's colors in an effect, enable its palette option.

Preset GLBs export directly. Blender is required for BLEND scenes and still renders. FFmpeg handles OGG and MP4 assembly. SFX Advanced needs the separate SFX engine. The Codex skill coordinates Studio tasks.

</details>

## Quick Start

**Run `INSTALL-ALL.bat` once. Use `START-ALL.bat` for subsequent launches.** The full installer includes the `fx-designer-studio` skill for Codex. You can use the website without a Codex installation or account.

> **Short on space?** Start with `.\INSTALL-ALL.bat --no-models` to skip the eight model files. This still installs the tools, AI environment and skill. Run the full installer later to add the models.

| Requirement | What to plan for |
| --- | --- |
| Operating system | Windows 10 or 11 x64. Choose a short, writable path such as `D:\Studio-Tool`. |
| Disk space | Keep 65–80 GiB free for a full installation. The eight model files alone use about 39.54 GiB. ROCm may require additional space. |
| Network | The first installation needs internet access. Studio provisions its own Python runtime. The ZIP option works without Git. |
| Hardware | Install the vendor's graphics driver. Setup tests PyTorch on the actual device and can fall back to CPU. Start with a small image if RAM or VRAM is limited. |

### 1. Get the source

[Download the main branch as a ZIP](https://github.com/Nlamson04/Studio-Tool/archive/refs/heads/main.zip) and extract the entire archive. If you have Git, open PowerShell in your preferred parent folder and run

```powershell
git clone https://github.com/Nlamson04/Studio-Tool.git
cd Studio-Tool
```

### 2. Install and launch

1. Double-click [INSTALL-ALL.bat](INSTALL-ALL.bat) in the project root. Keep the machine awake. Wait for **ĐÃ CÀI XONG** (installation complete) and the selected device name.
2. Double-click [START-ALL.bat](START-ALL.bat). Keep both server windows open while working.
3. The browser normally opens Studio on port 8765 (`http://127.0.0.1:8765`). ComfyUI on port 8188 (`http://127.0.0.1:8188`) handles AI tasks. If another copy is running, follow the addresses printed in the new console.
4. Choose **Trạng thái engine → Kiểm tra lại** (Engine status → Refresh). Check the output directory and ComfyUI address. Finish active jobs before pressing `Ctrl+C` in each server window to stop the services.

### 3. Export your first combo

In **Combo Designer**, choose **Kiếm** (sword) and **Huyền thuật** (arcane). Set **256 px**, **8 frames**, **24 FPS**, **2 seconds**, intensity **85%** and seed **42**. Leave advanced options off. Choose **Tạo tài nguyên** (Generate), **Phát combo** (Play combo), then **ZIP đầy đủ** (Full ZIP). Inspect `timeline.json` in the download. Each sprite lasts 8/24 of a second within the two-second sequence.

Alternatively, run these PowerShell commands one at a time in the Studio folder after installation.

```powershell
.\.venv\Scripts\python.exe -m studio.app --generate examples/arcane-combo.json
.\DOCTOR.bat
.\SELF-TEST.bat
```

[DOCTOR.bat](DOCTOR.bat) reports engine status. [SELF-TEST.bat](SELF-TEST.bat) runs the offline smoke and unit tests. Check available VRAM separately for each AI workload.

<details>
<summary><strong>Installer flags, GPU selection, verification and updates</strong></summary>

Run these PowerShell commands individually from the Studio folder.

| Command | Purpose |
| --- | --- |
| `.\INSTALL-ALL.bat --plan` | Show graphics devices, backend order and disk usage. May bootstrap uv and Python on first use. Leaves the skill alone. |
| `.\INSTALL-ALL.bat --no-models` | Install the skill and engines while skipping all eight model files. |
| `.\INSTALL-ALL.bat --no-skill` | Install Studio and the models while preserving the current user skill. |
| `.\INSTALL-ALL.bat --backend cpu` | Force CPU. Other choices are `cu130`, `cu128`, `cu126`, `rocm` and `xpu`. |
| `.\INSTALL-ALL.bat --check` | Check the tools, both Python environments, the device, the skill and model checksums. Repeat the corresponding skip flags if you omitted components. |
| `.\INSTALL-SKILL.bat` | Update only the skill using Studio's Python when available. |
| `.\START-STUDIO.bat` | Launch just the website. To change the port, append `--port 8767`. |
| `.\DOCTOR.bat` and `.\SELF-TEST.bat` | Inspect the environment and run offline checks. |

Auto mode tries CUDA for NVIDIA, ROCm on selected AMD systems running Windows 11 and XPU for Intel Arc. It can fall back to CPU. Forcing a backend stops setup if that backend fails. Check `.runtime/device.json` for the selected device. A successful device test does not guarantee enough VRAM for every workflow.

**Updating a Git checkout.** Finish active jobs, stop both servers and back up `exports/` and `config.json`. Save local source changes first. Run `git pull --ff-only`, then run `INSTALL-ALL.bat` to check dependencies and update the skill. Setup keeps existing engine directories. Review the [pinned versions](docs/engine-versions.json) before manually replacing an engine.

</details>

<details>
<summary>Minimal setup and command-line usage</summary>

With Python 3.11 or 3.12 installed, use `INSTALL.bat` and then `START-STUDIO.bat` for preset tools. To fetch only the SFX engine, run `FETCH-TOOLS.bat sfx-skill` with Git installed. Configure Blender, FFmpeg and AI separately for their respective features in this minimal setup.

```powershell
.\.venv\Scripts\python.exe -m studio.app --doctor
.\.venv\Scripts\python.exe -m studio.app --generate examples/dark-combo.json
.\.venv\Scripts\python.exe -m studio.app --generate examples/arcane-portal.json
.\.venv\Scripts\python.exe -m studio.app --generate examples/ice-audio.json
```

Use `--reference` followed by an image path during generation. For audio edits, set recipe gains between 0 and 3 and pass the JSON path to `--audio-recipe`. Each export gets its own folder.

On macOS or Linux, try `python3 setup.py` and `./.venv/bin/python -m studio.app`. The command `python3 setup.py --install-skill` installs only the skill. The full installation instructions and test results here apply to Windows x64.

</details>

## Supported Workflows

### One portal for a website and a game

1. **Export the model.** In **3D Designer**, select **Cổng** (portal), **Huyền thuật** (arcane), 512 px and seed 8. Choose **Tạo tài nguyên** (Generate). The [portal preset](examples/arcane-portal.json) uses these settings. Open the export folder and find `asset.glb`.
2. **On the web**, load the GLB with Three.js `GLTFLoader`. Map scroll progress to the camera’s distance from the portal. Try the scene on a phone and check load time and frame rate as the camera passes through.
3. **In a game**, import the same GLB. Use **Sprite Designer** for a glowing ring and **SFX Designer** for the hum. Add a trigger zone in your engine to play them together when the player enters.

The portal preset supplies a static model. Use **Animation** for a keyframed prop, or control motion and interactions directly in your project.

### Build a game combo

The [arcane combo](examples/arcane-combo.json) matches the ZIP settings and timing. The [shadow combo](examples/dark-combo.json) is a separate 3.2-second variant.

<details>
<summary><strong>Băng Nguyệt ice sword · Blender, FFmpeg and video export</strong></summary>

Open **Combo Designer**. Pick **Băng** (ice) and the sword model. Use **256 px**, **12** sprite frames, **24 fps**, **2.4 seconds** and seed **73**. These settings come from the [Băng Nguyệt example](examples/bang-nguyet.json).

1. **Review timing.** Leave rendering off initially and generate the assets. Review the charge, two slashes and final impact. Open `timeline.json` for the timing of each event.
2. **Check picture and sound.** Enable **Ghép MP4 hiệu ứng và âm thanh** to create `combo.mp4` with FFmpeg. Enable **Lưu cảnh Blender** to include an animated model in the video, **Render ảnh PNG** for a still and **Xuất thêm OGG** for compressed audio.
3. **Import into your game.** Download the ZIP from **Thư viện** (Library) and open `manifest.json`. Use `asset.glb` for the model, `*-sheet.png` files for sprites and WAV or OGG files for sound. Trigger effects using the timeline in seconds. Implement hit detection and damage in the game.

The sprite frame count determines the number of cells on the sheet. Video length and FPS determine the number of video frames. You can adjust playback smoothness without changing the sprite set.

Running the example JSON as supplied requests a PNG render and OGG audio. Those options require Blender and FFmpeg.

</details>

<details>
<summary><strong>Optional AI · images, video, meshes and sound with ComfyUI</strong></summary>

Choose **Tạo ảnh → SD 1.x / SDXL** and select `v1-5-pruned-emaonly.safetensors`. Try 256 × 256, 8 steps and `blue ice crystal, dark background, game icon`. Keep the seed constant when comparing settings. Increase the resolution after a successful test. With a reference, lower denoise usually retains more of the original composition.

The [workflows directory](workflows/README.md) includes 10 example graphs. Setup installs eight files under `engines/ComfyUI/models/`. Only some appear in the checkpoint selector. Text encoders, VAEs and diffusion models have their own folders.

| Group | Model files | Purpose |
| --- | --- | --- |
| Images | SD 1.5 and SDXL Base | Image generation, image editing and effects |
| Audio | Stable Audio Open and T5 Base | Text to sound |
| 3D | Hunyuan3D 2.1 | Shape from a reference image |
| Video | Wan 2.2 TI2V 5B, UMT5 XXL and VAE | Text or image to video |

See the [download manifest](installer/sources.json) for source URLs, sizes and SHA-256 checksums. For a restricted download, obtain access from the provider and set `HF_TOKEN` in your personal environment. Keep credentials out of Git. For a separate ComfyUI installation, set `comfy_url` and `comfy_output_dir` in `config.json` and start that server yourself.

</details>

<details>
<summary><strong>Library, sharing and game integration</strong></summary>

- Studio listens on `127.0.0.1` for personal use. Keep it off the public internet. Only run workflows and extensions you trust.
- Use **Thư viện** (Library) to review exports, download files or recover interrupted PNG jobs when ComfyUI data still matches. Full ZIPs may include prompts and logs. Use **Chia sẻ** (Share) for a smaller package and inspect it before sending.
- When importing into Unity, Unreal, Godot or Three.js, check the Y-up axis, meters and normal map conventions. ORM stores ambient occlusion in red, roughness in green and metallic in blue. See [integration notes](docs/INTEGRATION.md).
- When moving to another machine, clone a clean checkout. The `.runtime/`, `.venv/`, `engines/`, `exports/` and `config.json` paths belong to the local machine. Back up personal assets separately.

</details>

## Codex Skill

Step 9 copies the [skill instructions](skills/fx-designer-studio/SKILL.md) to `%USERPROFILE%\.agents\skills\fx-designer-studio` and records the current checkout in `studio-root.txt`. Open a fresh Codex session and try this request.

> Use $fx-designer-studio to make an ice sword combo. Check the engines first. Start from the Băng Nguyệt example, synchronize both slashes with sound and export GLB, sprites, WAV and a timeline. List anything you could not verify.

- Setup leaves a matching skill and path in place. When they differ, it saves the previous folder under `%USERPROFILE%\.agents\backups\`.
- Each Windows user has one active Studio path for this skill. To switch checkouts, run [INSTALL-SKILL.bat](INSTALL-SKILL.bat) in the desired checkout and open a fresh Codex session.
- Setup leaves Codex installation, account sign-in, planner activation and Blender MCP configuration to you. The website planner is a separate option in the [configuration template](config.example.json).
- On shared machines, pass `--no-skill` to leave the user's skill directory untouched. All website tools remain available.

## Documentation

- [Studio and ComfyUI handbook (VI)](docs/HUONG-DAN-STUDIO.md) · [Setup details (VI)](docs/CAI-DAT-MOT-LAN.md) · [Configuration](config.example.json)
- [Game integration (VI)](docs/INTEGRATION.md) · [AI workflows (VI)](workflows/README.md) · [Dependency sources (VI)](docs/SOURCES.md)
- [Demo and image notes](docs/SHOWCASE.md) · [Windows test record (VI)](docs/HUONG-DAN-STUDIO.md#test) · [Earlier test notes (VI)](docs/TEST-REPORT.md)

**Test coverage.** The sample combo and offline suite were checked on Windows. Earlier Windows tests covered SD 1.5 on CPU, Stable Audio Open, Blender 5.3.1 and FFmpeg. The Hunyuan3D 2.1 trial stopped before producing a GLB. SDXL and Wan inference and performance across GPUs remain unverified. SHA-256 verifies file integrity only.

## Troubleshooting

| Symptom | What to try |
| --- | --- |
| Interrupted download or `Setup incomplete` | Keep `.part` files and rerun setup. Check `.runtime/install.log`. The installer can switch FFmpeg sources and validate the same checksum. |
| A model or node is missing | Check the ComfyUI port and workflow, then choose **Kiểm tra lại**. Verify models with `--check`. |
| Out of memory | Try SD 1.5 at low resolution, close unused AI servers and reduce the video frame count. Wan or Hunyuan may exceed your device's memory. |
| Blender or video export fails | Inspect `blender.log` in the output folder and the FFmpeg path. Set `blender_path` in `config.json` if needed. Keep the original GLB for Blender. |
| Codex finds another checkout | Run `INSTALL-SKILL.bat` in the intended checkout and open a fresh session. Prior folders are under `.agents\backups` in your Windows profile. |
| Missing Windows DLL | Check the [Microsoft Visual C++ x64 runtime](https://aka.ms/vc14/vc_redist.x64.exe) and [setup notes (VI)](docs/CAI-DAT-MOT-LAN.md). |

## Contributing & Support

- [Report a bug or suggest a feature](https://github.com/Nlamson04/Studio-Tool/issues). Include the tool, Windows version, GPU and VRAM, preset, seed, steps, expected result and actual result. Redact tokens and personal paths in logs and screenshots.
- To contribute code, work on a branch in your fork, run `SELF-TEST.bat` and open a pull request with a small reproducible example. Only share assets you have permission to distribute. Keep weights, `config.json` and runtime directories out of the patch.
- [Contact the maintainer on GitHub](https://github.com/Nlamson04).

[If FX Designer Studio helps your workflow, please consider giving it a star on GitHub. It helps other developers discover the project!](https://github.com/Nlamson04/Studio-Tool)

## License

Studio source code is released under the [MIT License](LICENSE.md). Include the copyright and permission notices when distributing copies or substantial portions of the software. Engines, model weights, sample libraries and reference assets have separate terms. Check the terms for the models, inputs and third-party assets you used before sharing outputs.

**[Read the MIT guide and examples](docs/MIT.en.md)** · [Giấy phép tiếng Việt](docs/MIT.vi.md) · [README tiếng Việt](docs/README.vi.md)
