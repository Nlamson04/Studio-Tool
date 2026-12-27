"""Project-scoped Windows installer. Use INSTALL-ALL.bat from a checkout."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if __package__:
    from . import hardware, skill, transfer
else:
    sys.path.insert(0, str(HERE))
    import hardware
    import skill
    import transfer

STATE = ROOT / ".runtime"
CACHE = STATE / "downloads"
ENGINES = ROOT / "engines"
COMFY = ENGINES / "ComfyUI"
STUDIO = ROOT / ".venv/Scripts/python.exe"
UV = STATE / "uv-0.14.0/uv.exe"
DATA = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
VERSIONS = json.loads((ROOT / "docs/engine-versions.json").read_text(encoding="utf-8"))
GIB = 1024**3
LOG = STATE / "install.log"


def log(message):
    print(message, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        print(message, file=f)


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def run(*args, cwd=ROOT, timeout=7200, quiet=False):
    env = os.environ.copy()
    for key in (
        "HF_TOKEN",
        "HUGGING_FACE_HUB_TOKEN",
        "GITHUB_TOKEN",
        "GH_TOKEN",
        "PYTHONPATH",
        "PYTHONHOME",
    ):
        env.pop(key, None)
    with tempfile.TemporaryFile(dir=STATE) as trace:
        p = subprocess.run(
            args,
            cwd=cwd,
            env=env,
            stdout=trace if quiet else None,
            stderr=subprocess.STDOUT,
            timeout=timeout,
        )
        if quiet:
            trace.seek(0)
            text = trace.read().decode("utf-8", "replace")
            if p.returncode:
                log(text[-2300:])
    if p.returncode:
        raise RuntimeError(f"{Path(args[0]).name} thoát với mã {p.returncode}. Xem lỗi bên trên.")
    if quiet:
        return text


def venv(folder, version="3.12"):
    py = folder / "Scripts/python.exe"
    if not py.exists():
        if folder.exists() and any(folder.iterdir()):
            raise RuntimeError(
                f"Môi trường chưa đầy đủ: {folder}. Chuyển thư mục cũ sang chỗ khác trước khi cài lại."
            )
        run(UV, "venv", "--managed-python", "--python", version, "--seed", folder)
    run(
        py,
        "-I",
        "-c",
        "import sys,struct; assert sys.version_info >= (3,10) and struct.calcsize('P') == 8",
        quiet=True,
    )
    return py


def pip(py, *args):
    run(
        py,
        "-I",
        "-X",
        "utf8",
        "-m",
        "pip",
        "--disable-pip-version-check",
        "install",
        "--no-input",
        "--no-cache-dir",
        "--no-compile",
        "--progress-bar",
        "off",
        "--retries",
        "5",
        "--timeout",
        "150",
        *args,
    )


def unpack(name, spec, folder):
    entry = folder / spec["entry"]
    if folder.exists():
        if not entry.is_file():
            raise RuntimeError(f"Giữ nguyên thư mục cũ thiếu {entry}. Kiểm tra trước khi cài lại.")
        log("  Dùng lại: " + str(folder))
        return entry
    archive = transfer.fetch(CACHE / (name + ".zip"), spec, log)
    transfer.unpack(archive, folder, spec["entry"])
    archive.unlink()
    return entry


def engines():
    ENGINES.mkdir(exist_ok=True)
    record = ENGINES / "sources.json"
    installed = json.loads(record.read_text(encoding="utf-8-sig")) if record.exists() else {}
    for name, data in VERSIONS.items():
        spec = DATA["engines"][name].copy()
        slug = data["repo"].removeprefix("https://github.com/").removesuffix(".git")
        spec["url"] = f"https://codeload.github.com/{slug}/zip/{data['commit']}"
        dest = ENGINES / name
        fresh = not dest.exists()
        unpack(name, spec, dest)
        if fresh:
            installed[name] = data
            save(record, installed)


def vc_runtime():
    if all(
        (hardware.SYSTEM / name).is_file()
        for name in ("msvcp140.dll", "vcruntime140_1.dll", "vcruntime140.dll")
    ):
        return
    log(
        "Nếu gặp lỗi DLL, cài Microsoft Visual C++ x64 từ https://aka.ms/vc14/vc_redist.x64.exe rồi chạy lại."
    )


def tools(check_only=False):
    def tool(name, folder):
        spec = DATA["tools"][name]
        if check_only:
            entry = folder / spec["entry"]
            if not entry.is_file():
                raise RuntimeError("Thiếu " + str(entry))
            return entry
        return unpack(name, spec, folder)

    ff = None
    for folder in [STATE / "ffmpeg/bin", ROOT.parent.parent / "FFmpeg/bin", ROOT / "FFmpeg/bin"]:
        if all((folder / k).is_file() for k in ("ffmpeg.exe", "ffprobe.exe")):
            ff = folder / "ffmpeg.exe"
            break
    if not ff:
        ff = tool("ffmpeg-9.1", STATE / "ffmpeg")
    os.environ["PATH"] = str(ff.parent) + os.pathsep + os.environ.get("PATH", "")
    enc = run(ff, "-hide_banner", "-encoders", quiet=True)
    for encoder in ("libvorbis", "libx264", "aac"):
        if encoder not in enc:
            raise RuntimeError(f"FFmpeg thiếu {encoder}. Kiểm tra {ff}")
    run(ff.with_name("ffprobe.exe"), "-version", quiet=True)
    log("  FFmpeg + FFprobe OK: " + str(ff))
    standard = (
        Path(os.environ["LOCALAPPDATA"])
        / "Programs/Blender Foundation/blender-5.3.1-windows-x64/blender.exe"
    )
    bl = standard if standard.is_file() else tool("blender-5.3.1", STATE / "blender")
    if not run(bl, "--version", quiet=True).startswith("Blender 5.3.1"):
        raise RuntimeError("Không đúng Blender 5.3.1")
    log("  Blender 5.3.1: " + str(bl))
    mm = tool("material-1.8", STATE / "material-maker")
    log("  Material Maker: " + str(mm))


def studio():
    py = venv(ROOT / ".venv")
    for name in ("exports", "references"):
        (ROOT / name).mkdir(exist_ok=True)
    if not (ROOT / "config.json").exists():
        shutil.copyfile(ROOT / "config.example.json", ROOT / "config.json")
    for name, skill in [("sfx-skill", "sound-effects"), ("music-skill", "music-production")]:
        req = ENGINES / name / "skills" / skill / "requirements.txt"
        pip(py, "-r", req)
    pip(py, "-r", ROOT / "requirements.txt")
    run(py, "-I", "-m", "pip", "check")
    run(py, "-B", ENGINES / "sfx-skill/skills/sound-effects/scripts/sfx.py", "doctor", quiet=True)
    run(py, "-B", "-m", "unittest", "discover", "-s", "tests")


def setup_ai(backend):
    path = STATE / ("ai-" + backend)
    py = venv(path, "3.13" if backend == "rocm" else "3.12")
    log("  PyTorch: " + backend)
    pip(py, *hardware.torch_args(backend))
    pip(py, "-r", COMFY / "requirements.txt")
    run(py, "-I", "-m", "pip", "check")
    log("  Đang thử phép tính PyTorch trên thiết bị, tối đa 4 phút...")
    text = run(py, "-I", "-B", "-X", "utf8", HERE / "hardware.py", backend, quiet=True, timeout=240)
    info = json.loads(text.strip().splitlines()[-1])
    log(f"  Torch {info['torch']} OK: {info['name']} ({info['memory']/GIB:.1f} GiB VRAM)")
    log("  Đang khởi động thử ComfyUI ngoại tuyến, tối đa 8 phút...")
    with tempfile.TemporaryDirectory(dir=STATE) as temp:
        run(
            py,
            "-B",
            "-X",
            "utf8",
            "main.py",
            *hardware.flags(info),
            "--quick-test-for-ci",
            "--disable-all-custom-nodes",
            "--offline",
            "--disable-auto-launch",
            "--listen",
            "127.0.0.1",
            "--temp-directory",
            temp,
            "--user-directory",
            temp,
            cwd=COMFY,
            timeout=480,
            quiet=True,
        )
    save(STATE / "device.json", info)
    return info


def models():
    problems = []
    for i, spec in enumerate(DATA["models"], 1):
        log(f"  Model {i}/{len(DATA['models'])}")
        try:
            transfer.fetch(COMFY / "models" / spec["path"], spec, log)
        except Exception as exc:
            log(f"  Lỗi {spec['path']}: {exc}")
            problems.append(spec["path"])
    if problems:
        raise RuntimeError("Thiếu hoặc chưa xác minh: " + ", ".join(problems))


def plan():
    cards, devices = hardware.hardware()
    choices = hardware.candidates(cards, devices, sys.getwindowsversion().build >= 22000)
    log("  Card Windows: " + (", ".join(cards) or "không nhận diện được"))
    log("  Thứ tự thử: " + " → ".join(choices))
    return choices


def preflight(opts):
    need = 0
    if not opts.no_models:
        for spec in DATA["models"]:
            p = COMFY / "models" / spec["path"]
            part = p.with_name(p.name + ".part")
            if not p.exists():
                need += max(0, spec["bytes"] - (part.stat().st_size if part.is_file() else 0))
    free = shutil.disk_usage(ROOT).free
    log(f"  Trống {free/GIB:.1f} GiB. Model còn cần tải khoảng {need/GIB:.2f} GiB.")
    if not opts.check and free < need + (2 if (STATE / "device.json").exists() else 10) * GIB:
        raise RuntimeError("Không đủ dung lượng. Nên dành 65–80 GiB cho bộ đầy đủ, nhiều hơn với ROCm.")


def audit():
    tools(check_only=True)
    for name, entry in DATA["engines"].items():
        if not (ENGINES / name / entry["entry"]).is_file():
            raise RuntimeError("Thiếu " + name)
    if not STUDIO.is_file():
        raise RuntimeError("Thiếu môi trường Studio.")
    record = json.loads((STATE / "device.json").read_text(encoding="utf-8"))
    backend = record["backend"]
    if backend not in hardware.BACKENDS:
        raise RuntimeError("Thiết bị không hợp lệ.")
    py = STATE / ("ai-" + backend) / "Scripts/python.exe"
    for python in (STUDIO, py):
        run(python, "-I", "-m", "pip", "check")
    run(py, "-I", "-B", "-X", "utf8", HERE / "hardware.py", backend, timeout=200)
    run(STUDIO, "-B", "-m", "studio.app", "--doctor")


def main():
    parser = argparse.ArgumentParser(description="Cài đặt FX Studio Windows")
    parser.add_argument("--backend", choices=["auto", *hardware.BACKENDS], default="auto")
    parser.add_argument("--no-models", action="store_true")
    parser.add_argument(
        "--no-skill", action="store_true", help="Bỏ qua cài hoặc kiểm tra skill Codex của người dùng."
    )
    parser.add_argument(
        "--check", action="store_true", help="Kiểm tra tệp mà không cài thêm engine hoặc model."
    )
    parser.add_argument("--plan", action="store_true", help="Chỉ phát hiện GPU và tính dung lượng.")
    opts = parser.parse_args()
    log("\n== FX Studio " + time.strftime("%Y-%m-%d %H:%M:%S") + " ==")
    choices = plan()
    preflight(opts)
    if opts.plan:
        return
    if opts.check:
        audit()
        if not opts.no_skill:
            skill.check(ROOT, log)
        if not opts.no_models:
            for spec in DATA["models"]:
                log("  Đang kiểm tra SHA-256: " + spec["path"])
                if not transfer.valid(COMFY / "models" / spec["path"], spec):
                    raise ValueError("Thiếu hoặc sai dữ liệu: " + spec["path"])
                log("  OK " + spec["path"])
        return
    if not opts.no_skill:
        skill.source(ROOT)  # Fail early if the checkout is incomplete.
    log("[3/9] FFmpeg, Blender, Material Maker")
    vc_runtime()
    tools()
    log("[4/9] Năm bộ mã nguồn theo docs/engine-versions.json")
    engines()
    log("[5/9] Studio, SFX và Music")
    studio()
    log("[6/9] Môi trường AI và kiểm tra thiết bị thật")
    if opts.backend != "auto":
        choices = [opts.backend]
    for i, backend in enumerate(choices):
        try:
            info = setup_ai(backend)
            break
        except Exception as exc:
            log(f"  Không dùng được {backend}: {exc}")
            if i + 1 == len(choices):
                raise
            log("  Thử môi trường riêng: " + choices[i + 1])
    log("[7/9] Tám tệp model")
    if opts.no_models:
        log("  Đã bỏ qua model theo --no-models.")
    else:
        models()
    log("[8/9] Kiểm tra Studio")
    run(STUDIO, "-B", "-m", "studio.app", "--doctor", quiet=True)
    log("[9/9] Codex skill · fx-designer-studio")
    if opts.no_skill:
        log("  Đã bỏ qua skill theo --no-skill.")
    else:
        skill.install(ROOT, log)
    log(f"ĐÃ CÀI XONG · {info['name']} · {info['backend']}")
    log("Chạy START-ALL.bat để mở Studio và ComfyUI.")
    if info["backend"] == "cpu":
        log("Chế độ CPU. Hãy cập nhật driver và chạy lại bộ cài nếu muốn dùng GPU.")


if __name__ == "__main__":
    import msvcrt

    STATE.mkdir(exist_ok=True)
    for var in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE"):
        os.environ[var] = "1"
    os.environ["PIP_REQUIRE_VIRTUALENV"] = "true"
    try:
        with (STATE / "install.lock").open("a+b") as lock:
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise RuntimeError("Một bộ cài khác đang chạy.") from None
            main()
    except KeyboardInterrupt:
        log("Đã dừng. Chạy INSTALL-ALL.bat để tiếp tục.")
        sys.exit(130)
    except Exception as exc:
        log(f"CHƯA HOÀN TẤT · {exc}")
        sys.exit(1)
