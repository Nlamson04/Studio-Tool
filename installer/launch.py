"""Launch existing local services without changing drivers or the system PATH."""

import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

from hardware import BACKENDS, flags

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / ".runtime"
ENGINE = ROOT / "engines/ComfyUI"


def available(url):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
            url, timeout=3
        ) as response:
            return isinstance(json.load(response), dict)
    except (OSError, ValueError):
        return False


def running(port):
    with socket.socket() as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def comfy(mode):
    info = json.loads((STATE / "device.json").read_text(encoding="utf-8"))
    if info["backend"] not in BACKENDS:
        raise RuntimeError("Run INSTALL-ALL.bat again.")
    python = STATE / ("ai-" + info["backend"]) / "Scripts/python.exe"
    args = flags(info)
    if mode in ("cpu", "compact"):
        args = flags({"backend": "cpu"})
        if mode == "compact":
            args += ["--fp16-unet", "--fast-disk"]
    if mode == "gpu" and info["backend"] == "cpu":
        raise RuntimeError("GPU unavailable. Check driver then run INSTALL-ALL.bat.")
    if "--cpu" in args:
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"):
            os.environ.setdefault(key, "4")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    print("ComfyUI:", "CPU" if "--cpu" in args else info["name"], flush=True)
    return subprocess.call(
        [
            python,
            "-B",
            "-X",
            "utf8",
            "main.py",
            *args,
            "--offline",
            "--disable-all-custom-nodes",
            "--disable-auto-launch",
            "--listen",
            "127.0.0.1",
            "--port",
            "8188",
        ],
        cwd=ENGINE,
    )


def start():
    import webbrowser

    config = ROOT / "config.json"
    settings = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    url = settings.get("comfy_url", "http://127.0.0.1:8188").rstrip("/")
    if url in ("http://127.0.0.1:8188", "http://localhost:8188"):
        if not running(8188):
            # Both commands and cwd are fixed; keep the ComfyUI console open separately.
            child = subprocess.Popen(
                [os.environ["ComSpec"], "/d", "/c", "START-COMFY.bat"],
                cwd=ROOT,
                creationflags=subprocess.CREATE_NEW_CONSOLE,
            )
            print("Waiting for ComfyUI (up to 180 seconds)...", flush=True)
            start_time = time.monotonic()
            while child.poll() is None and time.monotonic() - start_time < 180:
                if running(8188):
                    break
                time.sleep(2)
        if not available(url + "/api/system_stats"):
            print("ComfyUI not ready. Check its console, then refresh engines in Studio.")
    else:
        print("Custom ComfyUI URL: start that server separately.")
    if running(8765):
        if not available("http://127.0.0.1:8765/api/status"):
            raise RuntimeError("Port 8765 is already in use.")
        webbrowser.open("http://127.0.0.1:8765")
        return 0
    return subprocess.call([ROOT / ".venv/Scripts/python.exe", "-B", "-m", "studio.app"], cwd=ROOT)


if __name__ == "__main__":
    try:
        sys.exit(
            start() if sys.argv[1] == "all" else comfy(sys.argv[2] if len(sys.argv) > 2 else "auto")
        )
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as e:
        print(e)
        sys.exit(1)
