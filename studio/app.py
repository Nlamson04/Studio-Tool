"""Local FX Studio: CLI + same-origin web API. No external web dependencies."""

import tempfile, functools, math
from . import packages, catalog
import argparse, base64, io, json, mimetypes, os, shutil, subprocess, threading, time, uuid, webbrowser, zipfile, re, struct, wave
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, unquote, quote
from PIL import Image
from . import visual as v, audio, mesh, comfy, agent, upstream

ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
WEB = ROOT / "web"
WORKFLOWS = ROOT / "workflows"
LOCK = threading.Lock()
JOBS = {}
MODULES = (
    "vfx",
    "sfx",
    "image",
    "texture",
    "sprite",
    "material",
    "3d",
    "animation",
    "cutscene",
    "combo",
    "music",
    "ai3d",
    "aivfx",
    "aisfx",
    "sfx-upstream",
)
AI_MODULES = ("image", "ai3d", "aivfx", "aisfx")
ALLOWED = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".wav",
    ".ogg",
    ".mp3",
    ".flac",
    ".zip",
    ".blend",
    ".glb",
    ".json",
    ".log",
    ".mp4",
    ".webm",
}
DEFAULT = {
    "module": "combo",
    "style": "arcane",
    "kind": "slash",
    "material": "stone",
    "model": "sword",
    "seed": 42,
    "size": 512,
    "frames": 16,
    "fps": 24,
    "duration": 2.4,
    "intensity": 0.85,
    "variants": 3,
    "prompt": "",
    "negative": "blurry, watermark, text, low quality",
    "checkpoint": "",
    "workflow": "builtin",
    "steps": 28,
    "cfg": 7.0,
    "denoise": 0.62,
    "palette_reference": False,
    "codex_plan": False,
    "blender": False,
    "render": False,
    "video": False,
    "ogg": False,
}


def config():
    p = ROOT / "config.json"
    data = json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}
    if not isinstance(data, dict):
        raise ValueError("config.json must be a JSON object.")
    if port := os.environ.get("FX_MANAGED_COMFY_PORT"):
        data["comfy_url"] = f"http://127.0.0.1:{int(port)}"
    return data


def blender_path(c):
    specified = os.environ.get("BLENDER_PATH") or c.get("blender_path")
    candidates = []
    if specified and Path(specified).is_file():
        return str(Path(specified).resolve())
    if os.name == "nt":
        user_blender = (
            Path(os.environ.get("LOCALAPPDATA", ""))
            / "Programs/Blender Foundation/blender-5.3.1-windows-x64/blender.exe"
        )
        for exe in (user_blender, ROOT / ".runtime/blender/blender.exe"):
            if exe.is_file():
                return str(exe)
    if shutil.which("blender"):
        return shutil.which("blender")
    if os.name == "nt":
        for base in [
            os.environ.get("ProgramFiles", "C:/Program Files"),
            os.environ.get("ProgramFiles(x86)", "C:/Program Files (x86)"),
        ]:
            candidates.extend((Path(base) / "Blender Foundation").glob("Blender */blender.exe"))
        if candidates:
            return str(
                sorted(
                    candidates,
                    key=lambda p: tuple(int(x) for x in re.findall(r"\d+", p.parent.name)),
                    reverse=True,
                )[0]
            )
    for p in ("/Applications/Blender.app/Contents/MacOS/Blender",):
        if Path(p).is_file():
            return p
    return None


def sfx_path(c):
    paths = [
        ROOT / "engines" / "sfx-skill",
        ROOT.parent / "SFX-Designer" / "sfx-skill",
        Path.home() / ".agents" / "skills" / "sound-effects",
    ]
    if c.get("sfx_root"):
        paths.insert(0, Path(c["sfx_root"]))
    for p in paths:
        for f in (p / "skills" / "sound-effects" / "SKILL.md", p / "SKILL.md"):
            if f.is_file():
                return str(f)
    return None


def doctor():
    c = config()
    models = []
    online = False
    error = ""
    try:
        client = comfy.Client(c.get("comfy_url", "http://127.0.0.1:8188"))
        client.get("/system_stats", timeout=3)
        online = True
        models = client.checkpoints()
    except Exception as e:
        error = str(e)[:220]
    return {
        "studio": "2.0",
        "blender": blender_path(c),
        "codex": shutil.which("codex"),
        "codex_planner_enabled": bool(c.get("enable_codex_planner")),
        "ffmpeg": shutil.which("ffmpeg"),
        "sfx_skill_for_agent": sfx_path(c),
        "comfyui_running": online,
        "comfy_url": c.get("comfy_url", "http://127.0.0.1:8188"),
        "checkpoints": models,
        "sd_checkpoints": catalog.sd_models(models, c),
        "catalog": catalog.list_workflows(WORKFLOWS, c),
        "workflows": [p.name for p in sorted(WORKFLOWS.glob("*.json")) if p.is_file()],
        "comfy_error": error,
        "exports": str(EXPORTS),
    }


def spec_from(data):
    if not isinstance(data, dict):
        raise ValueError("Request must be an object")
    s = DEFAULT.copy()
    for k in DEFAULT:
        if k in data:
            s[k] = data[k]
    for k, choices in [
        ("module", MODULES),
        ("style", v.PALETTES),
        ("kind", v.EFFECTS + (("nova",) if s["module"] == "vfx" else ())),
        ("material", v.MATERIALS),
        ("model", mesh.MODELS),
    ]:
        if not isinstance(s[k], str) or s[k] not in choices:
            raise ValueError("Unknown " + k)
    for k, lo, hi in [
        ("seed", 0, 2**32 - 1),
        ("size", 128, 1024),
        ("frames", 4, 24),
        ("fps", 12, 30),
        ("variants", 1, 5),
        ("steps", 4, 60),
    ]:
        x = s[k]
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not lo <= x <= hi or int(x) != x:
            raise ValueError(f"{k} must be integer {lo}..{hi}")
        s[k] = int(x)
    if s["size"] % 64:
        raise ValueError("Size must be divisible by 64.")
    for k, lo, hi in [("duration", 0.25, 8), ("intensity", 0, 1), ("cfg", 1, 15), ("denoise", 0.05, 1)]:
        if isinstance(s[k], bool) or not isinstance(s[k], (int, float)) or not lo <= s[k] <= hi:
            raise ValueError(f"{k} must be {lo}..{hi}")
        s[k] = float(s[k])
    for k, n in [("prompt", 6000), ("negative", 2000), ("checkpoint", 250), ("workflow", 120)]:
        if not isinstance(s[k], str) or len(s[k]) > n:
            raise ValueError("Invalid " + k)
    for k in ("palette_reference", "codex_plan", "blender", "render", "video", "ogg"):
        if not isinstance(s[k], bool):
            raise ValueError(k + " must be boolean")
    if s["module"] == "combo":
        s.update(
            frames=min(12, s["frames"]), size=min(512, s["size"]), duration=max(1.5, s["duration"])
        )
    if s["module"] == "sprite":
        s["size"] = min(s["size"], 512 if s["frames"] <= 16 else 384)
    if s["video"] and (
        s["module"] not in ("animation", "cutscene", "combo") or s["duration"] > 4 or s["fps"] > 24
    ):
        raise ValueError("MP4 hỗ trợ Animation, Cutscene và Combo, tối đa 4 giây ở 24 fps.")
    if s["render"] or (s["video"] and s["module"] != "combo"):
        s["blender"] = True
    if s["module"] in AI_MODULES and s["codex_plan"]:
        raise ValueError(
            "Use original AI prompt with ComfyUI; Codex planner is for procedural presets."
        )
    return s


def save_reference(folder, data=None, path=None):
    if not data and not path:
        return None
    if path:
        path = Path(path)
        if path.stat().st_size > 12 * 1024 * 1024:
            raise ValueError("Reference exceeds 12 MB.")
        buf = path.read_bytes()
    else:
        if (
            not isinstance(data, str)
            or not data.startswith(("data:image/png;", "data:image/jpeg;", "data:image/webp;"))
            or ", " in data[:40]
        ):
            raise ValueError("Use PNG, JPEG or WEBP reference.")
        buf = base64.b64decode(data.split(",", 1)[1], validate=True)
        if len(buf) > 12 * 1024 * 1024:
            raise ValueError("Reference exceeds 12 MB.")
    with Image.open(io.BytesIO(buf)) as img:
        if img.width * img.height > 24_000_000:
            raise ValueError("Reference exceeds 24 megapixels.")
        if img.format not in ("PNG", "JPEG", "WEBP"):
            raise ValueError("Unsupported reference image.")
        img.thumbnail((2048, 2048))
        img.convert("RGBA").save(folder / "reference.png")
    return folder / "reference.png"


def blender_export(folder, source, spec, c, progress, *, keep_frames=False):
    exe = blender_path(c)
    if not exe:
        raise RuntimeError(
            "Blender not found. Set blender_path to your existing blender.exe in config.json."
        )
    if spec["video"] and not keep_frames and not shutil.which("ffmpeg"):
        raise RuntimeError("Video needs FFmpeg on PATH.")
    progress("Blender: import, lighting, scene / render", 0.66)
    args = [
        exe,
        "--background",
        "--factory-startup",
        "--disable-autoexec",
        "--python-exit-code",
        "1",
        "--python",
        str(ROOT / "studio" / "blender_bridge.py"),
        "--",
        str(folder),
        str(source),
        str(int(spec["render"])),
        str(int(spec["video"])),
        str(spec["size"]),
        str(spec["duration"]),
        str(spec["fps"]),
    ]
    with (folder / "blender.log").open("wb") as log:
        p = subprocess.run(
            args, stdout=log, stderr=subprocess.STDOUT, timeout=3600 if spec["video"] else 900
        )
    if (
        p.returncode
        or not (folder / "scene.blend").is_file()
        or (spec["render"] and not (folder / "render.png").is_file())
    ):
        raise RuntimeError("Blender failed; inspect blender.log. Existing GLB has been retained.")
    if spec["video"]:
        frames = folder / "render-frames"
        files = sorted(frames.glob("frame-*.png"))
        count = max(2, math.floor(spec["duration"] * spec["fps"] + 0.5))
        if [p.name for p in files] != [f"frame-{i:04d}.png" for i in range(count)]:
            raise RuntimeError("Thiếu khung hình Blender. Kiểm tra blender.log.")
        if keep_frames:
            return
        progress("FFmpeg: encoding MP4", 0.9)
        subprocess.run(
            [
                shutil.which("ffmpeg"),
                "-y",
                "-loglevel",
                "error",
                "-framerate",
                str(spec["fps"]),
                "-start_number",
                "0",
                "-i",
                str(frames / "frame-%04d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(folder / "cinematic.mp4"),
            ],
            check=True,
            timeout=600,
        )
        shutil.rmtree(frames)


def combo(folder, spec, color, progress):
    # Keep VFX, sound and animation events on one timeline. Sequence and timing are deterministic.
    d = max(1.5, spec["duration"])
    spec["duration"] = d
    kinds = ["ring", "slash", "slash", "impact"]
    times = [0, 0.25 * d, 0.46 * d, 0.68 * d]
    events = []
    for i, (kind, when) in enumerate(zip(kinds, times)):
        progress("Combo: " + kind, 0.12 + 0.14 * i)
        name = f"{i+1:02d}-{kind}"
        local = {
            **spec,
            "kind": kind,
            "seed": (spec["seed"] + i * 19) % 2**32,
            "size": min(spec["size"], 512),
            "frames": min(12, spec["frames"]),
            "duration": min(1.25, max(0.25, d - when)),
            "variants": 1,
        }
        when = round(when, 4)
        local["duration"] = min(1.25, d - when)
        local["frames"] = min(local["frames"], math.floor((d - when) * local["fps"] + 1e-8))
        v.vfx(folder, local, color, name)
        v.sprite(folder, local, color, name)
        names = audio.render(folder, local, name, variants=1, stems=False)
        events.append(
            {
                "name": kind,
                "time": round(when, 4),
                "duration": local["frames"] / local["fps"],
                "vfx": name + ".png",
                "sprite": name + "-sheet.png",
                "spriteMeta": name + ".json",
                "preview": name + "-preview.webp",
                "sfx": names[0],
                "cameraShake": 0.65 if kind == "impact" else 0.10 if kind == "slash" else 0,
                "event": "hit" if kind == "impact" else kind,
            }
        )
    mesh.generate(folder, spec, color, "combo")
    v.save_json(
        folder / "timeline.json",
        {
            "version": 2,
            "duration": d,
            "timeUnit": "seconds",
            "events": events,
            "animation": {"asset": "asset.glb", "clip": "FX_Combo"},
            "note": "Preview layers; integrate hit detection, damage, animation controller and camera shake in target runtime.",
        },
    )


def validate_outputs(folder, module):
    checked = []
    for p in folder.rglob("*"):
        if not p.is_file() or p.name == "reference.png":
            continue
        ext = p.suffix.lower()
        if ext in (".png", ".jpg", ".jpeg", ".webp"):
            with Image.open(p) as im:
                im.verify()
        elif ext == ".glb":
            with p.open("rb") as f:
                magic, version, total = struct.unpack("<4sII", f.read(12))
            if magic != b"glTF" or version != 2 or total != p.stat().st_size:
                raise ValueError("Invalid GLB: " + p.name)
        elif ext == ".wav" and module not in AI_MODULES and module != "sfx-upstream":
            with wave.open(str(p), "rb") as w:
                if w.getnframes() <= 0 or w.getframerate() != 48000 or w.getsampwidth() != 3:
                    raise ValueError("Invalid PCM master: " + p.name)
        else:
            continue
        checked.append(p.relative_to(folder).as_posix())
    if module == "combo":
        t = json.loads((folder / "timeline.json").read_text(encoding="utf-8"))
        for e in t["events"]:
            if (
                not 0 <= e["time"] < t["duration"]
                or e["time"] + e["duration"] > t["duration"] + 1e-7
                or any(
                    not (folder / e[k]).is_file()
                    for k in ("vfx", "sprite", "spriteMeta", "sfx", "preview")
                )
            ):
                raise ValueError("Invalid combo timeline reference.")
    return checked


def archive(folder):
    temporary = folder / ".assets.tmp"
    with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for p in sorted(folder.rglob("*")):
            if (
                p.is_file()
                and not p.is_symlink()
                and p.suffix.lower() in ALLOWED.union({".html", ".txt", ".md", ".csv"})
                and p.name not in ("assets.zip", "reference.png", "job.json")
                and not p.name.startswith(".")
                and p.is_relative_to(folder)
            ):
                z.write(p, p.relative_to(folder).as_posix())
    temporary.replace(folder / "assets.zip")


def effective_output(spec, folder):
    result = {
        key: spec[key] for key in ("size", "frames", "fps", "duration", "variants", "seed", "intensity")
    }
    module = spec["module"]
    if module == "music":
        with wave.open(str(folder / "ambient-loop.wav"), "rb") as w:
            result["duration"] = w.getnframes() / w.getframerate()
    if module == "combo":
        result["eventFrames"] = [
            round(e["duration"] * spec["fps"])
            for e in packages.read(folder / "timeline.json")["events"]
        ]
    if spec["video"]:
        result["videoSize"] = 512 if module == "combo" else min(512, spec["size"])
        result["frames"] = max(2, math.floor(spec["duration"] * spec["fps"] + 0.5))
        result["duration"] = result["frames"] / spec["fps"]
    if module in AI_MODULES:
        result = {"seed": spec["seed"]}
        for item in packages.read(folder / "workflow-executed.json").values():
            params = item["inputs"]
            if "width" in params and "height" in params:
                result.update(width=params["width"], height=params["height"])
            if "seconds" in params:
                result["duration"] = params["seconds"]
            if "fps" in params:
                result["fps"] = params["fps"]
            if "length" in params:
                result["frames"] = params["length"]
        if spec["workflow"] == "sd15-vfx-video-pulse.json":
            result["frames"] = 12
        if "width" in result and "height" in result and result["width"] == result["height"]:
            result["size"] = result["width"]
        if (
            "frames" in result
            and isinstance(result.get("fps"), (int, float))
            and result["fps"] > 0
            and isinstance(result["frames"], int)
        ):
            result["duration"] = result["frames"] / result["fps"]
    return result


def generate(folder, spec, ref=None, progress=lambda *a: None, settings=None):
    c = config() if settings is None else settings
    s = spec_from(spec)
    module = s["module"]
    original = s.copy()
    progress("Đang chuẩn bị", 0.05)
    if s["codex_plan"]:
        progress("Codex: mapping brief to presets (opt-in)", 0.10)
        s = agent.plan(folder, s, ref, c)
    reference_used = bool(
        ref
        and (
            module in AI_MODULES
            or (s["palette_reference"] and module not in ("sfx", "sfx-upstream", "music"))
            or (module in ("material", "texture") and s["material"] == "reference")
            or s["codex_plan"]
        )
    )
    if s["palette_reference"] and not ref:
        raise ValueError("Palette reference requires an uploaded image.")
    color = v.color_for(s["style"], ref if s["palette_reference"] else None)
    progress("Đang tạo " + module, 0.20)
    backend = "Original procedural DSP / geometry / texture; not semantic AI"
    if module in AI_MODULES:
        ai_files = comfy.generate(folder, s, ref, c, WORKFLOWS, progress)
        backend = "ComfyUI local workflow"
        if module == "ai3d" and s["blender"]:
            blender_export(folder, next(p for p in ai_files if p.suffix == ".glb"), s, c, progress)
    elif module == "vfx":
        v.vfx(folder, s, color)
    elif module == "sprite":
        v.sprite(folder, s, color)
    elif module == "sfx":
        audio.render(folder, s)
    elif module == "sfx-upstream":
        upstream.render(folder, s, sfx_path(c), progress)
        backend = "Upstream SFX Skill CLI (sound-effects/1)"
    elif module == "music":
        audio.music(folder, s)
    elif module in ("material", "texture"):
        v.material(folder, s, color, ref)
    elif module in ("3d", "animation", "cutscene", "combo"):
        if module == "combo":
            combo(folder, s, color, progress)
        else:
            mesh.generate(folder, s, color, module)
        if s["blender"]:
            blender_export(folder, folder / "asset.glb", s, c, progress, keep_frames=module == "combo")
        if module == "combo" and s["video"]:
            from .combo_preview import compose

            progress("Đang ghép hiệu ứng và âm thanh", 0.90)
            ff = shutil.which("ffmpeg")
            if not ff:
                raise ValueError("Cần FFmpeg để ghép video combo.")
            frames = folder / "render-frames" if s["blender"] else None
            compose(folder, folder / "combo.mp4", s, ff, frames)
            if frames:
                shutil.rmtree(frames)
    if s["ogg"]:
        ff = shutil.which("ffmpeg")
        if not ff:
            raise RuntimeError("OGG export needs FFmpeg on PATH.")
        masters = (
            list((folder / "sfx-render").rglob("*.wav"))
            if module == "sfx-upstream"
            else list(folder.glob("*.wav"))
        )
        if not masters:
            raise ValueError("Không có WAV để chuyển sang OGG.")
        for p in masters:
            subprocess.run(
                [
                    ff,
                    "-y",
                    "-loglevel",
                    "error",
                    "-i",
                    str(p),
                    "-c:a",
                    "libvorbis",
                    "-q:a",
                    "5",
                    str(p.with_suffix(".ogg")),
                ],
                check=True,
                timeout=90,
            )
            if p.with_suffix(".ogg").stat().st_size < 4:
                raise ValueError("OGG trống.")
    progress("Đang kiểm tra và đóng gói", 0.95)
    checked = validate_outputs(folder, module)
    warnings = []
    if ref and not reference_used:
        warnings.append(
            "Ảnh được lưu cục bộ. Bật lấy màu từ ảnh hoặc chọn vật liệu tham chiếu để sử dụng."
        )
    if original["prompt"] and module not in AI_MODULES and not s["codex_plan"]:
        warnings.append("Mô tả đã lưu làm ghi chú. Tài nguyên được tạo theo thông số.")
    if s["codex_plan"]:
        warnings.append("Codex đã chọn thông số theo mô tả.")
    if (
        module in AI_MODULES
        and s["workflow"] != "builtin"
        and "__PROMPT__" not in (WORKFLOWS / s["workflow"]).read_text(encoding="utf-8")
    ):
        warnings.append("Workflow này chỉ lưu mô tả làm ghi chú.")
    if module == "ai3d" and s["workflow"].startswith("hunyuan3d-2.1-shape"):
        warnings.append("Hunyuan tạo hình khối 3D chưa có vật liệu hoặc rig.")
    if module in ("3d", "animation", "cutscene", "combo"):
        warnings.append("Mô hình low-poly dùng chuyển động vật thể hoặc khớp cứng.")
    v.save_json(
        folder / "manifest.json",
        {
            "studio": "2.0",
            "module": module,
            "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "spec": s,
            "effective": effective_output(s, folder),
            "originalBrief": original["prompt"],
            "backend": backend,
            "referenceUsed": reference_used,
            "referenceBundled": False,
            "warnings": warnings,
            "verifiedFormats": checked,
            "files": [
                p.relative_to(folder).as_posix()
                for p in sorted(folder.rglob("*"))
                if p.is_file()
                and not p.name.startswith(".")
                and p.name not in ("reference.png", "job.json", "assets.zip")
            ],
        },
    )
    archive(folder)


def new_folder():
    EXPORTS.mkdir(exist_ok=True)
    p = EXPORTS / (time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:10])
    p.mkdir()
    return p


def status_write(folder, state, message="", progress=0, error=""):
    data = {"state": state, "message": message, "progress": progress, "error": error}
    with LOCK:
        tmp = folder / ".job.tmp"
        v.save_json(tmp, data)
        tmp.replace(folder / "job.json")
        JOBS[folder.name] = data
    return data


def work(folder, spec, ref):
    try:
        generate(folder, spec, ref, lambda msg, p: status_write(folder, "running", msg, p))
        status_write(folder, "done", "Đã xuất xong", 1)
    except Exception as e:
        status_write(folder, "error", "Tác vụ chưa hoàn tất", 1, str(e)[:2200])


def file_list(folder):
    return [
        {
            "name": p.relative_to(folder).as_posix(),
            "url": "/exports/"
            + quote(folder.name)
            + "/"
            + quote(p.relative_to(folder).as_posix(), safe="/"),
            "bytes": p.stat().st_size,
        }
        for p in sorted(folder.rglob("*"))
        if p.is_file()
        and not p.is_symlink()
        and p.suffix.lower() in ALLOWED
        and p.name not in ("job.json", "reference.png")
        and not p.name.startswith(".")
    ]


def get_job(jid):
    if not re.fullmatch(r"\d{8}-\d{6}-[a-f0-9]{10}", jid):
        return {"state": "missing"}
    folder = EXPORTS / jid
    with LOCK:
        data = JOBS.get(jid)
    if data is None and (folder / "job.json").is_file():
        data = json.loads((folder / "job.json").read_text(encoding="utf-8"))
        if data.get("state") == "running":
            data = {
                **data,
                "state": "error",
                "error": "Studio đã dừng trước khi hoàn tất. Kiểm tra mục khôi phục trong Thư viện.",
            }
    if data is None:
        return {"state": "missing"}
    return {**data, "files": file_list(folder)} if data["state"] != "running" else data


def cancel_ai(jid):
    # Only the current local Studio job can be cancelled. Never interrupt the whole queue.
    with LOCK:
        if not packages.ID.fullmatch(jid) or JOBS.get(jid, {}).get("state") != "running":
            raise ValueError("Tác vụ không còn chạy trong phiên này.")
    record = EXPORTS / jid / "comfy-job.json"
    if not record.is_file():
        raise ValueError("Tác vụ chưa được gửi đến ComfyUI.")
    prompt_id = str(uuid.UUID(packages.read(record)["prompt_id"]))
    url = config().get("comfy_url", "http://127.0.0.1:8188")
    result = comfy.Client(url).post("/jobs/" + prompt_id + "/cancel", {})
    if result.get("cancelled") is True:
        # Dequeued prompts never get an entry in /history.
        (record.parent / ".cancelled").write_text(prompt_id, encoding="ascii")
    return result


def recoverable():
    with LOCK:
        active = {jid for jid, job in JOBS.items() if job["state"] == "running"}
    return packages.candidates(EXPORTS, config(), active)


RECOVERY_LOCK = threading.Lock()


def recover(jid):
    with RECOVERY_LOCK:
        images = recoverable().get(jid)
        if not images:
            raise ValueError("Không tìm thấy ảnh phù hợp hoặc ảnh đã được khôi phục.")
        folder = new_folder()
        try:
            packages.restore(EXPORTS / jid, images, folder)
            validate_outputs(folder, "image")
            archive(folder)
            status_write(folder, "done", "Đã khôi phục", 1)
        except Exception as exc:
            status_write(folder, "error", "Khôi phục thất bại", 1, str(exc))
            raise
        return folder.name


@functools.lru_cache(maxsize=48)
def preview(kind, style, seed, intensity, size):
    spec_from(dict(module="vfx", kind=kind, style=style, seed=seed, intensity=intensity, size=size))
    if size > 512:
        raise ValueError("Preview too large")
    cached = WEB / f"{kind}-{style}-{size}.png"
    if seed == 42 and intensity == 0.85 and cached.is_file():
        return cached.read_bytes()
    buf = io.BytesIO()
    v.effect_image(size, style, kind, seed, 0.62, intensity).save(buf, format="PNG", compress_level=2)
    return buf.getvalue()


class Handler(BaseHTTPRequestHandler):
    def host_ok(self):
        return self.headers.get("Host") in (
            f"127.0.0.1:{self.server.server_port}",
            f"localhost:{self.server.server_port}",
        )

    def send_json(self, obj, status=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def send_file(self, path):
        if not path.is_file():
            self.send_error(404)
            return
        size = path.stat().st_size
        start = 0
        end = size - 1
        code = 200
        r = self.headers.get("Range")
        if r and size:
            m = re.fullmatch(r"bytes=(\d*)-(\d*)", r)
            if m:
                a, b = m.groups()
                start = int(a) if a else max(0, size - int(b or 0))
                end = min(size - 1, int(b)) if a and b else size - 1
                if start > end or start >= size:
                    self.send_error(416)
                    return
                code = 206
        mime = (
            {
                ".js": "text/javascript",
                ".css": "text/css",
                ".html": "text/html",
                ".glb": "model/gltf-binary",
                ".wav": "audio/wav",
            }.get(path.suffix.lower())
            or mimetypes.guess_type(path.name)[0]
            or "application/octet-stream"
        )
        self.send_response(code)
        self.send_header(
            "Content-Type",
            mime + ("; charset=utf-8" if path.suffix in (".html", ".js", ".css") else ""),
        )
        self.send_header("Content-Length", str(max(0, end - start + 1)))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: blob:; media-src 'self' blob:; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",
        )
        if code == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        with path.open("rb") as f:
            f.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                data = f.read(min(65536, remaining))
                if not data:
                    break
                try:
                    self.wfile.write(data)
                except (BrokenPipeError, ConnectionResetError):
                    break
                remaining -= len(data)

    def do_GET(self):
        if not self.host_ok():
            self.send_error(403)
            return
        path = unquote(urlsplit(self.path).path)
        try:
            if path in ("/", "/app.js", "/viewer.js", "/style.css", "/icons.js", "/logo.svg"):
                self.send_file(WEB / ("index.html" if path == "/" else path[1:]))
            elif path == "/HUONG-DAN-STUDIO.md":
                self.send_file(ROOT / "docs" / "HUONG-DAN-STUDIO.md")
            elif path == "/api/status":
                self.send_json(doctor())
            elif path == "/api/recoverable":
                self.send_json(list(recoverable()))
            elif path.startswith("/api/preview/"):
                kind, style, seed, intensity, size = path.split("/")[3:]
                data = preview(kind, style, int(seed), float(intensity), int(size))
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "private, max-age=3600")
                self.end_headers()
                self.wfile.write(data)
            elif path.startswith("/api/share/"):
                jid = path.rsplit("/", 1)[-1]
                folder = EXPORTS / jid
                if not packages.ID.fullmatch(jid) or not (folder / "manifest.json").is_file():
                    self.send_error(404)
                    return
                with tempfile.TemporaryDirectory() as tmp:
                    dest = Path(tmp) / "media.zip"
                    packages.share(folder, dest)
                    self.send_file(dest)
            elif path == "/api/library":
                items = []
                for p in sorted(EXPORTS.iterdir(), reverse=True):
                    if (
                        not packages.ID.fullmatch(p.name)
                        or not p.is_dir()
                        or not (p / "manifest.json").is_file()
                        or not (p / "assets.zip").is_file()
                    ):
                        continue
                    try:
                        m = packages.read(p / "manifest.json")
                    except (ValueError, OSError):
                        continue
                    if (
                        not isinstance(m, dict)
                        or not isinstance(m.get("spec"), dict)
                        or m.get("module") not in MODULES
                    ):
                        continue
                    items.append(
                        {
                            "id": p.name,
                            "module": m["module"],
                            "recoveredFrom": m.get("recoveredFrom"),
                            "spec": m["spec"],
                            "files": file_list(p),
                        }
                    )
                    if len(items) >= 100:
                        break
                self.send_json(items)
            elif path.startswith("/api/jobs/"):
                self.send_json(get_job(path.rsplit("/", 1)[-1]))
            elif path.startswith("/exports/"):
                parts = path.split("/")[2:]
                p = (EXPORTS.joinpath(*parts)).resolve()
                if (
                    len(parts) < 2
                    or any(x in ("", ".", "..") or x.startswith(".") for x in parts)
                    or not re.fullmatch(r"\d{8}-\d{6}-[a-f0-9]{10}", parts[0])
                    or not p.is_relative_to(EXPORTS.resolve())
                    or p.suffix.lower() not in ALLOWED
                    or p.name in ("reference.png", "job.json")
                ):
                    self.send_error(403)
                    return
                self.send_file(p)
            else:
                self.send_error(404)
        except Exception as e:
            self.send_json({"error": str(e)[:1000]}, 500)

    def do_POST(self):
        if (
            not self.host_ok()
            or self.headers.get("Origin")
            not in (
                f"http://127.0.0.1:{self.server.server_port}",
                f"http://localhost:{self.server.server_port}",
            )
            or self.headers.get("Content-Type", "").split(";")[0] != "application/json"
        ):
            self.send_error(403)
            return
        if self.path.startswith("/api/cancel/"):
            try:
                self.send_json(cancel_ai(self.path.rsplit("/", 1)[-1]))
            except Exception as exc:
                self.send_json({"error": str(exc)}, 400)
            return
        if self.path.startswith("/api/recover/"):
            try:
                self.send_json({"id": recover(self.path.rsplit("/", 1)[-1])})
            except Exception as exc:
                self.send_json({"error": str(exc)}, 400)
            return
        if self.path != "/api/generate":
            self.send_error(404)
            return
        folder = None
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 18 * 1024 * 1024:
                raise ValueError("Invalid request size")
            data = json.loads(self.rfile.read(size))
            spec = spec_from(data)
            if spec["module"] in AI_MODULES:
                catalog.validate(spec, data.get("reference"), config(), WORKFLOWS)
            with LOCK:
                if any(x["state"] == "running" for x in JOBS.values()):
                    self.send_json(
                        {"error": "Máy đang xử lý một tác vụ khác. Vui lòng đợi hoàn tất."}, 409
                    )
                    return
                folder = new_folder()
                JOBS[folder.name] = {"state": "running", "message": "Đang chờ", "progress": 0}
            try:
                ref = save_reference(folder, data.get("reference"))
                status_write(folder, "running", "Đang chờ", 0)
            except Exception:
                with LOCK:
                    JOBS.pop(folder.name, None)
                shutil.rmtree(folder)
                raise
            threading.Thread(target=work, args=(folder, spec, ref), daemon=True).start()
            self.send_json({"id": folder.name}, 202)
        except Exception as e:
            self.send_json({"error": str(e)[:1000]}, 400)


def local_ffmpeg():
    for folder in (
        ROOT / ".runtime/ffmpeg/bin",
        ROOT.parent.parent / "FFmpeg/bin",
        ROOT / "FFmpeg/bin",
    ):
        if (folder / "ffmpeg.exe").is_file():
            return folder / "ffmpeg.exe"
    return None


def main():
    local = local_ffmpeg()
    if local:
        os.environ["PATH"] = str(local.parent) + os.pathsep + os.environ.get("PATH", "")
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--doctor", action="store_true")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--generate", metavar="SPEC_JSON")
    parser.add_argument("--reference")
    parser.add_argument("--audio-recipe", metavar="RECIPE_JSON")
    args = parser.parse_args()
    EXPORTS.mkdir(exist_ok=True)
    if args.doctor:
        print(json.dumps(doctor(), ensure_ascii=False, indent=2))
        return
    if args.generate or args.audio_recipe:
        folder = new_folder()
        try:
            if args.audio_recipe:
                recipe = json.loads(Path(args.audio_recipe).read_text(encoding="utf-8"))
                s = spec_from({**recipe, "module": "sfx"})
                gains = recipe.get("gains", {})
                if not isinstance(gains, dict) or any(
                    k not in audio.LAYERS or not isinstance(x, (int, float)) or not 0 <= x <= 3
                    for k, x in gains.items()
                ):
                    raise ValueError("Layer gains must be 0..3.")
                audio.render(folder, s, gains=gains)
                v.save_json(
                    folder / "manifest.json",
                    {"studio": "2.0", "module": "sfx", "spec": s, "backend": "Edited audio recipe"},
                )
                archive(folder)
            else:
                s = spec_from(json.loads(Path(args.generate).read_text(encoding="utf-8")))
                ref = save_reference(folder, path=args.reference)
                generate(folder, s, ref, lambda msg, p: print(f"{p:.0%} {msg}", flush=True))
            status_write(folder, "done", "Đã xuất xong", 1)
            print(str(folder / "assets.zip"))
        except Exception as e:
            status_write(folder, "error", "Failed", 1, str(e))
            raise
        return
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}"
    print("FX Designer Studio: " + url, flush=True)
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
