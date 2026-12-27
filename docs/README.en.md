# FX Designer Studio 2.0

[Tiếng Việt](../README.md) · **English**　|　[Studio & ComfyUI handbook (VI)](HUONG-DAN-STUDIO.md) · [MIT license guide](MIT.en.md)

Build game effects, sounds and animated 3D assets in a local web interface. Studio brings **15 tools** together, so you can test a single sword trail, add motion and sound, and export an editable combat sequence.

![Four exported effects in sequence, a violet charge ring, two curved sword trails and a bright radial impact](../examples/demo-preview.png)

*Four effects exported from Studio.* [Download the demo bundle](../examples/demo-combo.zip) · [Inspect the example settings](../examples/dark-combo.json) · [Game integration notes](INTEGRATION.md)

## Quick start on Windows

**Run `INSTALL-ALL.bat` once. Use `START-ALL.bat` for subsequent launches.** The full installer includes the `fx-designer-studio` skill for Codex. You can use the website without a Codex installation or account.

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

1. Double-click [INSTALL-ALL.bat](../INSTALL-ALL.bat) in the project root. Keep the machine awake. Wait for **ĐÃ CÀI XONG** (installation complete) and the selected device name.
2. Double-click [START-ALL.bat](../START-ALL.bat). Keep both server windows open while working.
3. The browser normally opens [Studio on port 8765](http://127.0.0.1:8765). [ComfyUI on port 8188](http://127.0.0.1:8188) handles AI tasks. If another copy is running, follow the addresses printed in the new console.
4. Choose **Trạng thái engine → Kiểm tra lại** (Engine status → Refresh). Check the output directory and ComfyUI address. Finish active jobs before pressing `Ctrl+C` in each server window to stop the services.

> **Short on space?** Start with `.\INSTALL-ALL.bat --no-models` to skip the eight model files. This still installs the tools, AI environment and skill. Run the full installer later to add the models.

## Build an ice sword combo

Open **Combo Designer**. Pick **Băng** (ice) and the sword model. Use **256 px**, **12** sprite frames, **24 fps**, **2.4 seconds** and seed **73**. These settings come from the [Băng Nguyệt example](../examples/bang-nguyet.json).

1. **Review timing.** Leave rendering off initially and generate the assets. Review the charge, two slashes and final impact. Open `timeline.json` for the timing of each event.
2. **Check picture and sound.** Enable **Ghép MP4 hiệu ứng và âm thanh** to create `combo.mp4` with FFmpeg. Enable **Lưu cảnh Blender** to include an animated model in the video, **Render ảnh PNG** for a still and **Xuất thêm OGG** for compressed audio.
3. **Import into your game.** Download the ZIP from **Thư viện** (Library) and open `manifest.json`. Use `asset.glb` for the model, `*-sheet.png` files for sprites and WAV or OGG files for sound. Trigger effects using the timeline in seconds. Implement hit detection and damage in the game.

The sprite frame count determines the number of cells on the sheet. Video length and FPS determine the number of video frames. You can adjust playback smoothness without changing the sprite set.

## Tool directory

The first column matches the labels in the Studio interface.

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

## First image with ComfyUI

Choose **Tạo ảnh → SD 1.x / SDXL** and select `v1-5-pruned-emaonly.safetensors`. Try 256 × 256, 8 steps and `blue ice crystal, dark background, game icon`. Keep the seed constant when comparing settings. Increase the resolution after a successful test. With a reference, lower denoise usually retains more of the original composition.

The [workflows directory](../workflows/README.md) includes 10 example graphs. Setup installs eight files under `engines/ComfyUI/models/`. Only some appear in the checkpoint selector. Text encoders, VAEs and diffusion models have their own folders.

| Group | Model files | Purpose |
| --- | --- | --- |
| Images | SD 1.5 and SDXL Base | Image generation, image editing and effects |
| Audio | Stable Audio Open and T5 Base | Text to sound |
| 3D | Hunyuan3D 2.1 | Shape from a reference image |
| Video | Wan 2.2 TI2V 5B, UMT5 XXL and VAE | Text or image to video |

See the [download manifest](../installer/sources.json) for source URLs, sizes and SHA-256 checksums. For a restricted download, obtain access from the provider and set `HF_TOKEN` in your personal environment. Keep credentials out of Git. For a separate ComfyUI installation, set `comfy_url` and `comfy_output_dir` in `config.json` and start that server yourself.

## Codex skill

Step 9 copies the [skill instructions](../skills/fx-designer-studio/SKILL.md) to `%USERPROFILE%\.agents\skills\fx-designer-studio` and records the current checkout in `studio-root.txt`. Open a fresh Codex session and try this request.

> Use $fx-designer-studio to make an ice sword combo. Check the engines first. Start from the Băng Nguyệt example, synchronize both slashes with sound and export GLB, sprites, WAV and a timeline. List anything you could not verify.

- Setup leaves a matching skill and path in place. When they differ, it saves the previous folder under `%USERPROFILE%\.agents\backups\`.
- Each Windows user has one active Studio path for this skill. To switch checkouts, run [INSTALL-SKILL.bat](../INSTALL-SKILL.bat) in the desired checkout and open a fresh Codex session.
- Setup leaves Codex installation, account sign-in, planner activation and Blender MCP configuration to you. The website planner is a separate option in the [configuration template](../config.example.json).
- On shared machines, pass `--no-skill` to leave the user's skill directory untouched. All website tools remain available.

## Installation options and updates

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

**Updating a Git checkout.** Finish active jobs, stop both servers and back up `exports/` and `config.json`. Save local source changes first. Run `git pull --ff-only`, then run `INSTALL-ALL.bat` to check dependencies and update the skill. Setup keeps existing engine directories. Review the [pinned versions](engine-versions.json) before manually replacing an engine.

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

## Troubleshooting

| Symptom | What to try |
| --- | --- |
| Interrupted download or `Setup incomplete` | Keep `.part` files and rerun setup. Check `.runtime/install.log`. The installer can switch FFmpeg sources and validate the same checksum. |
| A model or node is missing | Check the ComfyUI port and workflow, then choose **Kiểm tra lại**. Verify models with `--check`. |
| Out of memory | Try SD 1.5 at low resolution, close unused AI servers and reduce the video frame count. Wan or Hunyuan may exceed your device's memory. |
| Blender or video export fails | Inspect `blender.log` in the output folder and the FFmpeg path. Set `blender_path` in `config.json` if needed. Keep the original GLB for Blender. |
| Codex finds another checkout | Run `INSTALL-SKILL.bat` in the intended checkout and open a fresh session. Prior folders are under `.agents\backups` in your Windows profile. |
| Missing Windows DLL | Check the [Microsoft Visual C++ x64 runtime](https://aka.ms/vc14/vc_redist.x64.exe) and [setup notes (VI)](CAI-DAT-MOT-LAN.md). |

## Storage, sharing and game integration

- Studio listens on `127.0.0.1` for personal use. Keep it off the public internet. Only run workflows and extensions you trust.
- Use **Thư viện** (Library) to review exports, download files or recover interrupted PNG jobs when ComfyUI data still matches. Full ZIPs may include prompts and logs. Use **Chia sẻ** (Share) for a smaller package and inspect it before sending.
- When importing into Unity, Unreal, Godot or Three.js, check the Y-up axis, meters and normal map conventions. ORM stores ambient occlusion in red, roughness in green and metallic in blue. See [integration notes](INTEGRATION.md).
- When moving to another machine, clone a clean checkout. The `.runtime/`, `.venv/`, `engines/`, `exports/` and `config.json` paths belong to the local machine. Back up personal assets separately.

## Documentation and licensing

[Full handbook (VI)](HUONG-DAN-STUDIO.md) · [Setup guide (VI)](CAI-DAT-MOT-LAN.md) · [ComfyUI workflows](../workflows/README.md) · [Dependency sources](SOURCES.md) · [Report an issue](https://github.com/Nlamson04/Studio-Tool/issues)

Windows testing covered SD 1.5 image generation on CPU, Blender 5.3.1 rendering and MP4 assembly with FFmpeg. A SHA-256 match confirms the model file matches the manifest. Test inference on your target hardware before relying on a workflow.

Studio source code is released under the [MIT License](../LICENSE.md). Include the copyright and permission notices when distributing copies or substantial portions of the software. Engines, model weights, sample libraries and reference assets have separate terms.

**[Read the MIT guide and examples](MIT.en.md)** · [Giấy phép tiếng Việt](MIT.vi.md) · [README tiếng Việt](../README.md)
