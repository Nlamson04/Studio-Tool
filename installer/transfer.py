"""Verified, resumable downloads. Never replace an existing model or engine."""

import hashlib
import http.client
import os
import re
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def valid(path, spec):
    return (
        path.is_file()
        and (not spec.get("bytes") or path.stat().st_size == spec["bytes"])
        and digest(path) == spec["sha256"]
    )


class HTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise ValueError("Không cho phép chuyển hướng ra ngoài HTTPS.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url, offset):
    if not url.startswith("https://"):
        raise ValueError("HTTPS required")
    req = urllib.request.Request(
        url, headers={"User-Agent": "FXStudioInstaller/2", "Accept-Encoding": "identity"}
    )
    if offset:
        req.add_header("Range", f"bytes={offset}-")
    if url.startswith("https://huggingface.co/") and os.environ.get("HF_TOKEN"):
        req.add_unredirected_header("Authorization", "Bearer " + os.environ["HF_TOKEN"])
    return urllib.request.build_opener(HTTPSRedirect()).open(req, timeout=45)


def stream(part, spec, log):
    offset = part.stat().st_size if part.exists() else 0
    total = spec["bytes"]
    if offset == total:
        return
    if offset > total:
        raise ValueError("Tệp tải dở lớn hơn nguồn.")
    with request(spec["url"], offset) as res:
        end = total
        if res.status == 206:
            token = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", res.headers.get("Content-Range", ""))
            if not token or int(token[1]) != offset or int(token[3]) != total:
                raise ValueError("Content-Range không khớp.")
            end = int(token[2]) + 1
            if not offset < end <= total:
                raise ValueError("Độ dài Content-Range không hợp lệ.")
        elif res.status == 200:
            offset = 0
            if int(res.headers.get("Content-Length", total)) != total:
                raise ValueError("Dung lượng tải khác danh mục.")
        else:
            raise OSError(f"HTTP {res.status}")
        written = offset
        then = time.monotonic()
        with part.open("ab" if offset else "wb") as out:
            # read1 returns the bytes already available, even on slow links.
            read = getattr(res, "read1", res.read)
            while chunk := read(2**20):
                written += len(chunk)
                if written > end:
                    raise ValueError("Máy chủ trả nhiều dữ liệu hơn dự kiến.")
                out.write(chunk)
                if time.monotonic() - then >= 8:
                    log(f"  {part.stem} {written/total:.1%} ({written//2**20}/{total//2**20} MiB)")
                    then = time.monotonic()
    if written < end:
        raise OSError("Tải chưa đủ dữ liệu.")
    # A complete, bounded 206 response can cover only part of the file.
    return written < total


def fetch(path, spec, log=print):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    if path.exists():
        if not valid(path, spec):
            raise ValueError(
                f"File khác SHA-256 hoặc kích thước. Giữ nguyên {path}. Chuyển file cũ ra ngoài rồi chạy lại."
            )
        log("  OK SHA-256: " + path.name)
        return path
    part = path.with_name(path.name + ".part")
    if part.is_symlink() or path.is_symlink():
        raise ValueError("Không ghi vào liên kết.")
    log(f"  {path.name} · {spec['bytes']/2**20:.1f} MiB")
    sources = [spec["url"], *spec.get("mirrors", [])]
    for attempt in range(5):
        source = sources[attempt % len(sources)]
        try:
            while stream(part, {**spec, "url": source}, log):
                pass
            break
        except (OSError, http.client.HTTPException) as exc:
            if (
                len(sources) == 1
                and isinstance(exc, urllib.error.HTTPError)
                and exc.code in (401, 403, 404)
            ):
                raise RuntimeError(
                    f"HTTP {exc.code}. Kiểm tra quyền truy cập và nguồn {spec['url']}"
                ) from None
            if attempt == 4:
                raise RuntimeError(f"Không tải được {path.name}. Đã giữ .part, hãy chạy lại.") from None
            saved = part.stat().st_size if part.is_file() else 0
            log(
                f"  {path.name} · {type(exc).__name__} · đã lưu {saved/2**20:.1f} MiB. Kết nối lại sau {2**attempt} giây..."
            )
            if len(sources) > 1:
                log("  Đổi nguồn tải, giữ nguyên SHA-256.")
            time.sleep(2**attempt)
    if not valid(part, spec):
        bad = part.with_name(part.name + "." + str(time.time_ns()) + ".invalid")
        part.rename(bad)
        raise ValueError(f"Sai SHA-256, đã cách ly {bad.name}. Chạy lại để tải bản mới.")
    part.rename(path)
    log("  OK SHA-256: " + path.name)
    return path


def unpack(archive, target, entry):
    # All upstream ZIPs have one enclosing directory.
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        raise ValueError(f"Thư mục đã tồn tại: {target}")
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".fx-") as tmp:
        root = Path(tmp).resolve()
        with zipfile.ZipFile(archive) as z:
            for item in z.infolist():
                path = (root / item.filename).resolve()
                if (
                    not path.is_relative_to(root)
                    or ":" in item.filename
                    or ".." in Path(item.filename).parts
                ):
                    raise ValueError("Đường dẫn ZIP không hợp lệ.")
            z.extractall(root)
        dirs = list(root.iterdir())
        if len(dirs) != 1 or not (dirs[0] / entry).is_file():
            raise ValueError("Thiếu " + entry + " trong " + archive.name)
        dirs[0].rename(target)
