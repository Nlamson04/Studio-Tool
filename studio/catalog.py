"""Discover trusted local workflow capabilities before uploading or submitting anything."""

import json
import re
from pathlib import Path

OUTPUTS = {
    "image": ("SaveImage",),
    "aivfx": ("SaveImage", "SaveAnimatedWEBP", "SaveVideo", "SaveWEBM", "VHS_VideoCombine"),
    "aisfx": ("SaveAudio", "SaveAudioMP3", "SaveAudioOpus", "SaveAudioWAV"),
    "ai3d": ("SaveGLB",),
}


def sd_models(names, config):
    approved = config.get("sd_checkpoints", [])

    def supported(name):
        base = Path(name.replace(chr(92), "/")).stem.lower()
        return name in approved or bool(
            re.match(
                r"^(?:v1[-_.]?[1-5]|sd[-_.]?(?:1[._-]?[1-5]|xl)|stable[-_ ]diffusion[-_ ](?:v?1|xl))(?:[._ -]|$)",
                base,
            )
        )

    return sorted((n for n in names if supported(n)), key=lambda n: ("xl" in n.lower(), n))


def describe(path, config):
    graph = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(graph, dict) or not graph:
        raise ValueError("Invalid workflow")
    kinds = {node["class_type"] for node in graph.values()}
    tokens = sorted(set(re.findall(r"__([A-Z]+)__", json.dumps(graph))))
    modules = [m for m, outputs in OUTPUTS.items() if kinds.intersection(outputs)]
    override = config.get("workflow_modules", {}).get(path.name)
    if isinstance(override, list):
        modules = [m for m in override if m in OUTPUTS]
    return {"name": path.name, "modules": modules, "tokens": tokens}


def list_workflows(directory, config):
    result = []
    for path in sorted(directory.glob("*.json")):
        if not path.is_file() or not path.resolve().is_relative_to(directory.resolve()):
            continue
        try:
            result.append(describe(path, config))
        except (ValueError, TypeError, KeyError, OSError):
            result.append({"name": path.name, "modules": [], "tokens": [], "invalid": True})
    return result


def validate(spec, reference, config, directory):
    name = spec["workflow"]
    if name == "builtin":
        if spec["module"] != "image":
            raise ValueError("Hãy chọn workflow đúng loại tài nguyên.")
        tokens = ["CHECKPOINT", "PROMPT"]
    else:
        entry = next((w for w in list_workflows(directory, config) if w["name"] == name), None)
        if not entry or spec["module"] not in entry["modules"]:
            raise ValueError("Workflow không có đầu ra phù hợp với công cụ đang chọn.")
        tokens = entry["tokens"]
        if bool(reference) != ("REFERENCE" in tokens):
            raise ValueError(
                "Workflow cần ảnh tham chiếu." if not reference else "Workflow này không nhận ảnh."
            )
    if "PROMPT" in tokens and not spec["prompt"].strip() and not reference:
        raise ValueError("Hãy nhập mô tả cho workflow AI.")
    return tokens
