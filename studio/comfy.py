"""Local ComfyUI adapter. Default SD checkpoint graphs; trusted custom API graphs."""

import io, json, time, uuid, urllib.parse, urllib.request, urllib.error, shutil
from pathlib import Path
from PIL import Image
from .visual import save_json
from . import catalog


class Client:
    def __init__(self, base="http://127.0.0.1:8188", output_dir=""):
        p = urllib.parse.urlsplit(base)
        if (
            p.scheme != "http"
            or p.hostname not in ("127.0.0.1", "localhost", "::1")
            or p.username
            or p.password
            or p.query
            or p.fragment
            or p.path not in ("", "/")
        ):
            raise ValueError("ComfyUI URL must be localhost HTTP with a port.")
        self.base = base.rstrip("/") + "/api"
        self.output_dir = Path(output_dir).resolve() if output_dir else None

    def request(self, path, data=None, headers=None, timeout=15, max_bytes=8 * 1024 * 1024):
        req = urllib.request.Request(self.base + path, data=data, headers=headers or {})

        # No proxies or redirects to external hosts.
        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a, **kw):
                return None

        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
        try:
            with opener.open(req, timeout=timeout) as r:
                d = r.read(max_bytes + 1)
                if len(d) > max_bytes:
                    raise ValueError("ComfyUI response exceeds configured size limit.")
                return d
        except urllib.error.HTTPError as e:
            raise RuntimeError(
                f"ComfyUI HTTP {e.code}: " + e.read(1500).decode("utf-8", "replace")
            ) from e

    def get(self, path, **kw):
        return json.loads(self.request(path, **kw))

    def post(self, path, obj):
        return json.loads(
            self.request(path, json.dumps(obj).encode(), {"Content-Type": "application/json"})
        )

    def checkpoints(self):
        data = self.get("/object_info/CheckpointLoaderSimple", timeout=5)
        return (
            data.get("CheckpointLoaderSimple", {})
            .get("input", {})
            .get("required", {})
            .get("ckpt_name", [[]])[0]
        )

    def upload(self, image):
        boundary = uuid.uuid4().hex
        name = "fx-" + uuid.uuid4().hex + ".png"
        payload = (
            (
                f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\nContent-Type: image/png\r\n\r\n'
            ).encode()
            + image.read_bytes()
            + f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="type"\r\n\r\ninput\r\n--{boundary}--\r\n'.encode()
        )
        res = json.loads(
            self.request(
                "/upload/image", payload, {"Content-Type": f"multipart/form-data; boundary={boundary}"}
            )
        )
        return "/".join(filter(None, [res.get("subfolder"), res["name"]]))

    def download(self, item, folder, index):
        name = str(item.get("filename", ""))
        suffix = Path(name).suffix.lower()
        allowed = {
            ".png",
            ".jpg",
            ".jpeg",
            ".webp",
            ".glb",
            ".wav",
            ".mp3",
            ".ogg",
            ".mp4",
            ".webm",
            ".flac",
        }
        if suffix not in allowed or item.get("type", "output") not in ("output", "temp"):
            return None
        target = folder / f"ai-{index:02d}{suffix}"
        query = urllib.parse.urlencode({k: item.get(k, "") for k in ["filename", "subfolder", "type"]})
        try:
            data = self.request("/view?" + query, timeout=90, max_bytes=256 * 1024 * 1024)
        except (RuntimeError, urllib.error.URLError):
            if not self.output_dir or item.get("type") != "output":
                raise
            path = (self.output_dir / item.get("subfolder", "") / name).resolve()
            if (
                not path.is_relative_to(self.output_dir)
                or not path.is_file()
                or path.stat().st_size > 256 * 1024 * 1024
            ):
                raise ValueError("Invalid ComfyUI output file.")
            data = path.read_bytes()
        if suffix in (".png", ".jpeg", ".jpg", ".webp"):
            with Image.open(io.BytesIO(data)) as image:
                image.verify()
        if suffix == ".glb" and (len(data) < 12 or data[:4] != b"glTF"):
            raise ValueError("Invalid GLB from ComfyUI")
        if not data:
            raise ValueError("Empty ComfyUI output")
        target.write_bytes(data)
        return target


def builtin_graph(spec, remote, prefix):
    # These native nodes support normal SD1.x/SDXL checkpoint files, not every model family.
    ckpt = spec["checkpoint"]
    width = spec["size"]
    steps = spec["steps"]
    seed = spec["seed"]
    positive = spec["prompt"]
    negative = spec["negative"]
    graph = {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": ckpt}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": positive, "clip": ["1", 1]}},
        "3": {"class_type": "CLIPTextEncode", "inputs": {"text": negative, "clip": ["1", 1]}},
        "4": {
            "class_type": "EmptyLatentImage",
            "inputs": {"width": width, "height": width, "batch_size": 1},
        },
        "5": {
            "class_type": "KSampler",
            "inputs": {
                "seed": seed,
                "steps": steps,
                "cfg": spec["cfg"],
                "sampler_name": "euler",
                "scheduler": "normal",
                "denoise": 1.0,
                "model": ["1", 0],
                "positive": ["2", 0],
                "negative": ["3", 0],
                "latent_image": ["4", 0],
            },
        },
        "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
        "7": {"class_type": "SaveImage", "inputs": {"images": ["6", 0], "filename_prefix": prefix}},
    }
    if remote:
        graph["4"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["9", 0], "vae": ["1", 2]}}
        graph["8"] = {"class_type": "LoadImage", "inputs": {"image": remote}}
        graph["9"] = {
            "class_type": "ImageScale",
            "inputs": {
                "image": ["8", 0],
                "upscale_method": "lanczos",
                "width": width,
                "height": width,
                "crop": "center",
            },
        }
        graph["5"]["inputs"]["denoise"] = spec["denoise"]
    return graph


def custom_graph(path, spec, remote, prefix):
    graph = json.loads(path.read_text(encoding="utf-8-sig"))
    raw = json.dumps(graph)
    if (
        not isinstance(graph, dict)
        or not graph
        or not all(
            isinstance(v, dict)
            and isinstance(v.get("class_type"), str)
            and isinstance(v.get("inputs"), dict)
            for v in graph.values()
        )
    ):
        raise ValueError("Custom workflow must be ComfyUI API format, not editor graph.")
    if remote and "__REFERENCE__" not in raw:
        raise ValueError(
            "Workflow does not consume a reference: add __REFERENCE__ to the LoadImage node."
        )
    if not remote and "__REFERENCE__" in raw:
        raise ValueError("This workflow requires a reference image.")
    substitutions = {
        "__PROMPT__": spec["prompt"],
        "__NEGATIVE__": spec["negative"],
        "__REFERENCE__": remote or "",
        "__SEED__": spec["seed"],
        "__WIDTH__": spec["size"],
        "__HEIGHT__": spec["size"],
        "__STEPS__": spec["steps"],
        "__DENOISE__": spec["denoise"],
        "__CFG__": spec["cfg"],
        "__CHECKPOINT__": spec["checkpoint"],
        "__PREFIX__": prefix,
    }

    def sub(v):
        if isinstance(v, dict):
            return {k: sub(x) for k, x in v.items()}
        if isinstance(v, list):
            return [sub(x) for x in v]
        if isinstance(v, str):
            if v in substitutions:
                return substitutions[v]
            # Replace only known literal placeholders, never parse prompt as code.
            for k, a in substitutions.items():
                if k in v:
                    v = v.replace(k, str(a))
        return v

    return sub(graph)


def walk_items(value):
    if isinstance(value, dict):
        if isinstance(value.get("filename"), str):
            yield value
        else:
            for v in value.values():
                yield from walk_items(v)
    elif isinstance(value, list):
        for v in value:
            yield from walk_items(v)


def generate(folder, spec, reference, config, workflow_dir, progress):
    tokens = catalog.validate(spec, reference, config, workflow_dir)
    client = Client(
        config.get("comfy_url", "http://127.0.0.1:8188"), config.get("comfy_output_dir", "")
    )
    wf = spec["workflow"]
    if "CHECKPOINT" in tokens:
        names = client.checkpoints()
        if wf == "builtin":
            names = catalog.sd_models(names, config)
        if not spec["checkpoint"] and names:
            spec["checkpoint"] = names[0]
        if spec["checkpoint"] not in names:
            raise ValueError("Chọn checkpoint tương thích đã cài trong ComfyUI.")
    remote = client.upload(reference) if reference else None
    prefix = "FXStudio/" + folder.name
    if wf == "builtin":
        graph = builtin_graph(spec, remote, prefix)
    else:
        graph = custom_graph(workflow_dir / wf, spec, remote, prefix)
    save_json(folder / ".request.json", spec)
    save_json(folder / "workflow-executed.json", graph)
    progress("Đang gửi workflow đến ComfyUI", 0.15)
    job = client.post("/prompt", {"prompt": graph, "client_id": uuid.uuid4().hex})
    pid = job.get("prompt_id")
    if not pid:
        raise RuntimeError("ComfyUI rejected the graph: " + str(job)[:1200])
    save_json(folder / "comfy-job.json", {"prompt_id": pid})
    start = time.monotonic()
    timeout = int(config.get("comfy_timeout_seconds", 1800))
    timeout = min(7200, max(60, timeout))
    transient = 0
    while time.monotonic() - start < timeout:
        try:
            data = client.get(
                "/history/" + urllib.parse.quote(str(pid), safe=""),
                timeout=30,
                max_bytes=32 * 1024 * 1024,
            )
            transient = 0
        except (TimeoutError, ConnectionError, urllib.error.URLError) as exc:
            transient += 1
            if transient >= 5:
                raise RuntimeError(
                    "Mất kết nối ComfyUI. Kiểm tra cửa sổ ComfyUI và Thư viện trước khi tạo lại."
                ) from exc
            progress(f"Đang kết nối lại ComfyUI · lần {transient}/5", 0.20)
            time.sleep(3)
            continue
        if pid in data:
            item = data[pid]
            status = item.get("status", {})
            if status.get("status_str") == "error":
                for kind, details in reversed(status.get("messages", [])):
                    if kind == "execution_error":
                        node = details.get("node_type", "")
                        reason = str(details.get("exception_message", "")).strip()
                        raise RuntimeError(f"ComfyUI · {node} · {reason[:1100]}")
                    if kind == "execution_interrupted":
                        raise RuntimeError("Tác vụ đã dừng trong ComfyUI.")
                raise RuntimeError("Lỗi xử lý. Mở ComfyUI và kiểm tra lịch sử tác vụ.")
            progress("Đang nhận kết quả ComfyUI", 0.86)
            files = []
            seen = set()
            for x in walk_items(item.get("outputs", {})):
                key = (x.get("filename"), x.get("subfolder"), x.get("type"))
                if key in seen:
                    continue
                seen.add(key)
                f = client.download(x, folder, len(files) + 1)
                if f:
                    files.append(f)
                if len(files) >= 32:
                    break
            suffixes = {p.suffix for p in files}
            expected = {
                "image": {".png", ".jpg", ".jpeg", ".webp"},
                "ai3d": {".glb"},
                "aivfx": {".png", ".webp", ".mp4", ".webm"},
                "aisfx": {".wav", ".mp3", ".ogg", ".flac"},
            }.get(spec["module"], set())
            if not expected.intersection(suffixes):
                raise RuntimeError(
                    "Workflow finished without required output. Use a Save node matching the module."
                )
            return files
        marker = folder / ".cancelled"
        if marker.exists() and marker.read_text(encoding="ascii") == pid:
            raise RuntimeError("Đã yêu cầu ComfyUI dừng tác vụ. Kiểm tra hàng đợi trước khi tạo lại.")
        progress(
            f"ComfyUI đang chờ hoặc xử lý · {int(time.monotonic() - start)} giây",
            0.20,
        )
        time.sleep(2)
    raise TimeoutError(
        "ComfyUI polling timed out. Job may still be running in ComfyUI; use its queue to inspect or cancel."
    )
