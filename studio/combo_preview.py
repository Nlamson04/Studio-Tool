"""Offline review video for a trusted, unpacked Studio combo."""

import argparse
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from . import packages


def compose(source, output, spec, ff, frames=None):
    source = source.resolve()
    output = output.resolve()
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Chọn tên MP4 mới để tránh ghi đè.")

    def asset(name):
        path = (source / name).resolve()
        if path.parent != source or not path.is_file():
            raise ValueError(f"Tệp không hợp lệ trong combo: {name}")
        return path

    timeline = packages.read(asset("timeline.json"))
    events = timeline["events"]
    if spec["module"] != "combo" or not 1 <= len(events) <= 16:
        raise ValueError("Cần ZIP đầy đủ của Combo Designer đã giải nén.")
    fps = spec["fps"]
    count = math.floor(spec["duration"] * fps + 0.5)
    duration = count / fps
    cmd = [
        ff,
        "-hide_banner",
        "-loglevel",
        "error",
        "-n",
        "-f",
        "lavfi",
        "-i",
        f"color=c=0x081221:s=512x512:r={fps}:d={duration}",
    ]
    layers = []
    inputs = 1
    base = "0:v"
    if frames is not None:
        if sorted(x.name for x in frames.glob("frame-*.png")) != [
            f"frame-{i:04d}.png" for i in range(count)
        ]:
            raise RuntimeError("Số khung render chưa đầy đủ.")
        cmd += ["-framerate", str(fps), "-start_number", "0", "-i", frames / "frame-%04d.png"]
        layers.append("[1:v]scale=512:512:flags=lanczos,format=rgba[object]")
        layers.append("[0:v][object]overlay=shortest=1[model]")
        base = "model"
        inputs += 1
    tracks = []
    for i, e in enumerate(events):
        meta = packages.read(asset(e["spriteMeta"]))
        cols, rows, total, rate = (int(meta[k]) for k in ("columns", "rows", "frames", "fps"))
        if not (1 <= cols <= 24 and 1 <= rows <= 24 and 1 <= total <= cols * rows and 1 <= rate <= 60):
            raise ValueError("Kiểm tra lại kích thước sheet và FPS.")
        start = float(e["time"])
        if not 0 <= start < duration:
            raise ValueError("Mốc ngoài thời lượng combo.")
        cmd += ["-i", asset(e["sprite"]), "-i", asset(e["sfx"])]
        layers += [
            f"[{inputs}:v]untile={cols}x{rows},trim=end_frame={total},"
            f"scale=512:512:flags=lanczos,format=rgba,settb=1/{fps},"
            f"setpts=round(N*{fps}/{rate})+{math.floor(start*fps+.5)}[fx{i}]",
            f"[{base}][fx{i}]overlay=eof_action=pass:repeatlast=0[v{i}]",
            f"[{inputs+1}:a]aresample=48000,adelay={round(start*48000)}S:all=1[a{i}]",
        ]
        base = f"v{i}"
        tracks.append(f"[a{i}]")
        inputs += 2
    layers.append(
        "".join(tracks) + f"amix=inputs={len(tracks)}:normalize=0,"
        f"alimiter=limit=0.8:level=0:latency=1,apad,atrim=duration={duration}[mix]"
    )
    cmd += [
        "-filter_complex",
        ";".join(layers),
        "-map",
        f"[{base}]",
        "-map",
        "[mix]",
        "-t",
        str(duration),
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        output,
    ]
    subprocess.run(cmd, check=True, timeout=600)


def preview(source, output, render):
    from . import app

    source = source.resolve()
    output = output.resolve()
    if output.suffix.lower() != ".mp4" or output.exists():
        raise ValueError("Chọn tên MP4 mới để tránh ghi đè.")
    ff = app.local_ffmpeg() or shutil.which("ffmpeg")
    if not ff:
        raise ValueError("Cần FFmpeg để ghép video.")
    spec = app.spec_from(packages.read(source / "manifest.json")["spec"])
    if spec["module"] != "combo":
        raise ValueError("Cần ZIP đầy đủ của Combo Designer đã giải nén.")
    with tempfile.TemporaryDirectory(prefix="fx-review-") as d:
        frames = None
        if render:
            model = source / "asset.glb"
            if model.is_symlink() or not model.is_file():
                raise ValueError("Thiếu asset.glb của combo.")
            # Import only the GLB, never scripts from a supplied .blend.
            app.blender_export(
                Path(d),
                model,
                dict(spec, video=True, render=False, size=512),
                app.config(),
                lambda *a: None,
                keep_frames=True,
            )
            frames = Path(d) / "render-frames"
        compose(source, output, spec, ff, frames)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Unpacked folder containing timeline.json")
    parser.add_argument("output", type=Path, help="New MP4 path")
    parser.add_argument("--blender", action="store_true", help="Include the animated GLB via Blender")
    args = parser.parse_args()
    preview(args.source, args.output, args.blender)
