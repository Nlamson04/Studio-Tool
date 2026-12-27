"""Launch existing local services without changing drivers or the system PATH."""

import http.client
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request

if __package__:
    from .hardware import BACKENDS, flags
else:
    from hardware import BACKENDS, flags

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / ".runtime"
ENGINE = ROOT / "engines/ComfyUI"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_local(url):
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect()).open(
            url, timeout=3
        ) as response:
            value = json.loads(response.read(1024 * 1024))
            return value if isinstance(value, dict) else {}
    except (OSError, ValueError, http.client.HTTPException):
        return {}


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
            ENGINE / "main.py",
            *args,
            "--offline",
            "--disable-all-custom-nodes",
            "--disable-auto-launch",
            "--listen",
            "127.0.0.1",
            "--port",
            str(int(os.environ.get("FX_MANAGED_COMFY_PORT", "8188"))),
        ],
        cwd=ENGINE,
    )


def studio_port():
    # Never open a different checkout's UI when its port is already taken.
    for port in range(8765, 8775):
        if not running(port):
            return port, False
        status = read_local(f"http://127.0.0.1:{port}/api/status")
        if status.get("studio") and status.get("exports") == str(ROOT / "exports"):
            return port, True
    raise RuntimeError("Studio ports 8765-8774 are busy.")


def comfy_port(separate):
    for port in range(8188, 8198):
        if not running(port):
            return port, False
        stats = read_local(f"http://127.0.0.1:{port}/api/system_stats")
        system = stats.get("system")
        if not isinstance(system, dict):
            continue
        argv = system.get("argv") or []
        if isinstance(argv, list) and argv and isinstance(argv[0], str):
            entry = Path(argv[0])
            if entry == ENGINE / "main.py":
                return port, True
            if entry.is_absolute():
                continue
        # Allow a manually started default server for a single checkout.
        if port == 8188 and not separate:
            return port, True
    raise RuntimeError("ComfyUI ports 8188-8197 are busy.")


def start():
    import webbrowser

    port, existing = studio_port()
    site = f"http://127.0.0.1:{port}"
    headless = os.environ.get("FX_NO_BROWSER") == "1"
    print("Studio:", site, flush=True)

    config = ROOT / "config.json"
    settings = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    url = settings.get("comfy_url", "http://127.0.0.1:8188").rstrip("/")
    env = os.environ.copy()
    env.pop("FX_MANAGED_COMFY_PORT", None)
    if url in ("http://127.0.0.1:8188", "http://localhost:8188"):
        ai_port, ready = comfy_port(separate=port != 8765)
        url = f"http://127.0.0.1:{ai_port}"
        print("ComfyUI:", url, flush=True)
        env["FX_MANAGED_COMFY_PORT"] = str(ai_port)
        if not ready:
            child = subprocess.Popen(
                [os.environ["ComSpec"], "/d", "/c", "START-COMFY.bat"],
                cwd=ROOT,
                env=env,
                creationflags=0 if headless else subprocess.CREATE_NEW_CONSOLE,
            )
            print("Waiting for ComfyUI (up to 180 seconds)...", flush=True)
            start_time = time.monotonic()
            while child.poll() is None and time.monotonic() - start_time < 180:
                if running(ai_port):
                    break
                time.sleep(2)
        if not read_local(url + "/api/system_stats").get("system"):
            print("ComfyUI not ready. Check its console, then refresh engines in Studio.")
    else:
        print("Custom ComfyUI URL: start that server separately.")
    if existing:
        if not headless:
            webbrowser.open(site)
        return 0
    cmd = [ROOT / ".venv/Scripts/python.exe", "-B", "-m", "studio.app", "--port", str(port)]
    if headless:
        cmd.append("--no-browser")
    return subprocess.call(cmd, cwd=ROOT, env=env)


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
