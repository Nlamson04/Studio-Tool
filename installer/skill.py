"""Install the bundled Codex skill without pip, network access or a Codex login."""

from datetime import datetime
from pathlib import Path
import shutil
import sys
import tempfile

NAME = "fx-designer-studio"
FILES = ("SKILL.md", "agents/openai.yaml")
MARKER = "studio-root.txt"


def destination():
    return Path.home() / ".agents" / "skills" / NAME


def source(root):
    folder = root / "skills" / NAME
    for relative in FILES:
        path = folder / relative
        if not path.is_file() or not path.stat().st_size:
            raise FileNotFoundError(f"Thiếu tệp skill: {path}")
    return folder


def current(src, dst, root):
    marker = dst / MARKER
    return (
        marker.is_file()
        and marker.read_bytes().strip() == str(root).encode("utf-8")
        and all(
            (dst / name).is_file() and (dst / name).read_bytes() == (src / name).read_bytes()
            for name in FILES
        )
    )


def check(root, log=print):
    root = root.resolve()
    dst = destination()
    if not current(source(root), dst, root):
        raise RuntimeError(
            f"Skill {NAME} thiếu, đã thay đổi hoặc trỏ tới bản Studio khác. "
            "Chạy INSTALL-SKILL.bat để cập nhật hoặc --check --no-skill để bỏ qua."
        )
    log(f"  OK Codex skill: {dst}")


def install(root, log=print):
    root = root.resolve()
    src = source(root)
    dst = destination()
    if dst.is_symlink() or getattr(dst, "is_junction", lambda: False)():
        raise RuntimeError(f"Không thay thế liên kết: {dst}")
    if root.is_relative_to(dst.resolve()) or (dst.exists() and not dst.is_dir()):
        raise RuntimeError(f"Vị trí cài skill không hợp lệ: {dst}")
    if current(src, dst, root):
        log(f"  Skill đã đúng phiên bản và đường dẫn: {dst}")
        return dst

    agents = dst.parent.parent
    dst.parent.mkdir(parents=True, exist_ok=True)
    # Stage outside skills/ so Codex never discovers a partially written skill.
    with tempfile.TemporaryDirectory(dir=agents, prefix=".fx-stage-") as tmp:
        staged = Path(tmp) / NAME
        for name in FILES:
            target = staged / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / name, target)
        (staged / MARKER).write_text(str(root), encoding="utf-8")
        if not current(src, staged, root):
            raise RuntimeError("Không thể xác minh bản sao skill.")

        backup = None
        if dst.exists():
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
            backup = agents / "backups" / f"{NAME}-{stamp}"
            backup.parent.mkdir(parents=True, exist_ok=True)
            log(f"  Sao lưu skill cũ: {backup}")
            dst.rename(backup)
        try:
            staged.rename(dst)
        except BaseException:
            if backup is not None and not dst.exists():
                backup.rename(dst)
            raise
    log(f"  Đã cài Codex skill: {dst}")
    log("  Mở phiên Codex mới để dùng $fx-designer-studio.")
    return dst


if __name__ == "__main__":
    try:
        install(Path(__file__).resolve().parents[1])
    except (OSError, RuntimeError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
