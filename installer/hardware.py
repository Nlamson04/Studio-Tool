"""Choose a Windows torch build, then verify on the actual device."""

import csv
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BACKENDS = ("cpu", "cu126", "cu128", "cu130", "xpu", "rocm")
SYSTEM = Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32"
PS = SYSTEM / "WindowsPowerShell/v1.0/powershell.exe"


def output(args):
    try:
        return subprocess.check_output(
            args, encoding="utf-8", errors="replace", stderr=subprocess.DEVNULL, timeout=20
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def hardware():
    names = output(
        [
            PS,
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
            "([System.Management.ManagementObjectSearcher]'SELECT Name FROM Win32_VideoController').Get() | ForEach-Object { $_.Name }",
        ]
    )
    cards = [n.strip() for n in names.splitlines() if n.strip()]
    gpu = []
    smi = shutil.which("nvidia-smi") or SYSTEM / "nvidia-smi.exe"
    text = output(
        [
            smi,
            "--query-gpu=name,driver_version,memory.total,compute_cap",
            "--format=csv,noheader,nounits",
        ]
    )
    for row in csv.reader(text.splitlines(), skipinitialspace=True):
        try:
            name, driver, mem, cap = row
            gpu.append(dict(name=name, driver=float(driver), mb=int(mem), cap=float(cap)))
        except (ValueError, TypeError):
            continue
    return cards, gpu


def candidates(cards, nvidia, windows11):
    choices = []
    for dev in sorted(nvidia, key=lambda d: d["mb"], reverse=True):
        if dev["driver"] < 527.41 or dev["cap"] < 5:
            continue
        if dev["cap"] < 7.5:
            choices.append("cu126")
        else:
            choices.append("cu130" if dev["driver"] >= 580.88 else "cu128")
    names = " ".join(cards).upper()
    if not nvidia and "NVIDIA" in names:
        choices.append("cu126" if re.search(r"GTX\s*(9\d\d|10\d\d)", names) else "cu130")
    if windows11 and re.search(
        r"RADEON.*\b(RX\s*[679]\d{3}|PRO\s+[WR][67-9]\d{3}|8[09]\d+S?|7[68]0M|890M|880M)\b|RYZEN AI MAX",
        names,
    ):
        choices.append("rocm")
    if "INTEL" in names and re.search(r"\bARC\b", names):
        choices.append("xpu")
    return list(dict.fromkeys(choices + ["cpu"]))


def torch_args(backend):
    if backend not in BACKENDS:
        raise ValueError("Unknown device")
    if backend == "rocm":
        return [
            "--index-url",
            "https://stable.repo.amd.com/rocm/whl-next/",
            "torch[device-all]==2.13.0+rocm10.0.0",
            "torchvision[device-all]==0.28.0+rocm10.0.0",
            "torchaudio==2.11.0.2+rocm10.0.0",
        ]
    return [
        "--index-url",
        "https://download.pytorch.org/whl/" + backend,
        "torch==2.11.0+" + backend,
        "torchvision==0.26.0+" + backend,
        "torchaudio==2.11.0+" + backend,
    ]


def probe(backend):
    import torch
    import torchvision
    import torchaudio

    kind = "cpu" if backend == "cpu" else "xpu" if backend == "xpu" else "cuda"
    if backend == "rocm" and not torch.version.hip:
        raise RuntimeError("Missing ROCm")
    if backend.startswith("cu") and not torch.version.cuda:
        raise RuntimeError("Missing CUDA")
    api = getattr(torch, kind)
    if kind != "cpu" and not api.is_available():
        raise RuntimeError("Driver or device not available")
    supported = []
    for index in range(1 if kind == "cpu" else api.device_count()):
        try:
            name = "CPU" if kind == "cpu" else api.get_device_name(index)
            device = "cpu" if kind == "cpu" else f"{kind}:{index}"
            a = torch.ones((32, 32), device=device)
            if (a @ a)[0, 0].item() != 32:
                raise RuntimeError("Unexpected torch result")
            mem = 0 if kind == "cpu" else int(api.get_device_properties(index).total_memory)
            supported.append(
                dict(backend=backend, name=name, index=index, memory=mem, torch=torch.__version__)
            )
        except Exception as e:
            print(f"GPU {index}: {e}", file=sys.stderr)
    if not supported:
        raise RuntimeError("No working torch device")
    return max(supported, key=lambda info: info["memory"])


def flags(info):
    if info["backend"] == "cpu":
        return ["--cpu", "--cache-none", "--use-split-cross-attention"]
    args = []
    if info["backend"].startswith("cu") or info["backend"] == "rocm":
        args += ["--cuda-device", str(int(info["index"]))]
    elif info["backend"] == "xpu":
        args += ["--default-device", str(int(info["index"]))]
    if info["memory"] and info["memory"] < 6 * 1024**3:
        args += ["--lowvram", "--cache-none"]
    return args


if __name__ == "__main__":
    print(json.dumps(probe(sys.argv[1])))
