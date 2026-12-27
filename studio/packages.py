"""Opt-in media-only downloads and non-destructive recovery of local ComfyUI images."""

import json
import io
import re
import shutil
import subprocess
import tempfile
import time
import zipfile
from pathlib import Path
from PIL import Image, ImageSequence
from .visual import save_json

ID = re.compile(r"\d{8}-\d{6}-[a-f0-9]{10}")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def candidates(exports, config, active=()):
    # A filename alone isn't enough. Require both the job prefix and the embedded graph.
    if not config.get("comfy_output_dir"):
        return {}
    root = (Path(__file__).resolve().parents[1] / config["comfy_output_dir"]).resolve()
    outputs = (root / "FXStudio").resolve()
    if not outputs.is_relative_to(root) or not outputs.is_dir():
        return {}
    restored = set()
    for m in exports.glob("*/manifest.json"):
        try:
            if (m.parent / "assets.zip").is_file():
                restored.add(read(m).get("recoveredFrom"))
        except (ValueError, OSError, TypeError, AttributeError):
            continue
    found = {}
    for wf in exports.glob("*/workflow-executed.json"):
        d = wf.parent
        jid = d.name
        if not ID.fullmatch(jid) or jid in active or jid in restored or (d / "assets.zip").is_file():
            continue
        try:
            graph = read(wf)
            if not any(
                n.get("inputs", {}).get("filename_prefix") == "FXStudio/" + jid for n in graph.values()
            ):
                continue
            images = []
            for image in sorted(outputs.glob(jid + "_*.png")):
                if image.is_symlink() or image.stat().st_size > 256 * 1024**2:
                    continue
                with Image.open(image) as im:
                    if im.format == "PNG" and json.loads(im.info.get("prompt", "null")) == graph:
                        im.verify()
                        images.append(image)
            if images:
                found[jid] = images
        except (ValueError, TypeError, OSError, SyntaxError, AttributeError):
            continue
    return found


def restore(source, images, target):
    graph = read(source / "workflow-executed.json")
    saved = source / ".request.json"
    spec = read(saved) if saved.exists() else {}
    # Legacy jobs only retained the submitted graph, not all Studio parameters.
    inputs = [v["inputs"] for v in graph.values()]
    for key in ("seed", "steps", "cfg"):
        for item in inputs:
            if key in item:
                spec.setdefault(key, item[key])
                break
    files = []
    for idx, path in enumerate(images, 1):
        dest = target / f"ai-{idx:02}.png"
        shutil.copyfile(path, dest)
        with Image.open(dest) as im:
            im.load()
            if im.format != "PNG" or json.loads(im.info["prompt"]) != graph:
                raise ValueError("Ảnh không trùng với workflow đã lưu.")
            spec.setdefault("size", im.width)
        files.append(dest.name)
    module = spec.get("module", "image")
    shutil.copyfile(source / "workflow-executed.json", target / "workflow-executed.json")
    save_json(
        target / "manifest.json",
        {
            "studio": "2.0",
            "module": module,
            "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "spec": spec,
            "backend": "ComfyUI",
            "recoveredFrom": source.name,
            "verifiedFormats": files,
            "files": files + ["workflow-executed.json"],
            "warnings": ["Đã khôi phục ảnh từ ComfyUI. Bản gốc vẫn còn nguyên."],
        },
    )


def clean_image(path):
    with Image.open(path) as src:
        frames = []
        durations = []
        for frame in ImageSequence.Iterator(src):
            durations.append(frame.info.get("duration", 100))
            copy = frame.convert("RGBA" if frame.mode not in ("RGB", "L") else frame.mode)
            copy.info.clear()
            frames.append(copy)
        options = {"lossless": True}
        if len(frames) > 1:
            options.update(save_all=True, append_images=frames[1:], duration=durations, loop=0)
        stream = io.BytesIO()
        frames[0].save(stream, format="WEBP" if path.suffix.lower() == ".webp" else "PNG", **options)
        return stream.getvalue()


def share(folder, destination):
    # Exclude manifests, workflows, logs, source images and opaque scene files.
    meta = read(folder / "manifest.json")
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED, compresslevel=4) as out:
        for p in sorted(folder.rglob("*")):
            if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(folder.resolve()):
                continue
            rel = p.relative_to(folder)
            if p.name == "reference.png" or any(part.startswith(".") for part in rel.parts):
                continue
            ext = p.suffix.lower()
            if ext in (".png", ".jpg", ".jpeg", ".webp"):
                out.writestr(
                    rel.with_suffix(".webp" if ext == ".webp" else ".png").as_posix(), clean_image(p)
                )
            elif (
                ext == ".glb"
                and p.name == "asset.glb"
                and meta["module"] in ("3d", "animation", "combo", "cutscene")
            ):
                out.write(p, rel.as_posix())
            elif ext in (".wav", ".mp3", ".flac", ".ogg", ".mp4", ".webm"):
                ff = shutil.which("ffmpeg")
                if not ff:
                    raise ValueError("Cần FFmpeg để xóa thông tin trong âm thanh hoặc video.")
                with tempfile.TemporaryDirectory() as tmp:
                    dest = Path(tmp) / ("media" + ext)
                    subprocess.run(
                        [
                            ff,
                            "-v",
                            "error",
                            "-i",
                            str(p),
                            "-map",
                            "0:a?",
                            "-map",
                            "0:v?",
                            "-map_metadata",
                            "-1",
                            "-map_metadata:s",
                            "-1",
                            "-map_chapters",
                            "-1",
                            "-c",
                            "copy",
                            str(dest),
                        ],
                        check=True,
                        timeout=120,
                        capture_output=True,
                    )
                    out.write(dest, rel.as_posix())
        if not out.namelist():
            raise ValueError("Không có ảnh, âm thanh, video hoặc GLB nội bộ để chia sẻ.")
