"""Offline checks for the Windows installer. No network or GPU required."""

import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from installer import hardware, install, launch, transfer


class Response(io.BytesIO):
    def __init__(self, data, status, headers):
        super().__init__(data)
        self.status = status
        self.headers = headers


class SetupTest(unittest.TestCase):
    def test_devices(self):
        self.assertEqual(hardware.candidates(["AMD Radeon(TM) 610M"], [], True), ["cpu"])
        self.assertEqual(hardware.candidates(["Intel Arc A770"], [], True), ["xpu", "cpu"])
        self.assertEqual(hardware.candidates(["AMD Radeon RX 9070 XT"], [], True), ["rocm", "cpu"])
        for driver, cap, target in [
            (581, 12, "cu130"),
            (558, 8.6, "cu128"),
            (550, 6.1, "cu126"),
            (512, 6.1, "cpu"),
        ]:
            self.assertEqual(
                hardware.candidates([], [dict(driver=driver, cap=cap, mb=8192)], True)[0], target
            )
        flags = hardware.flags(dict(backend="cu130", index=1, memory=4096 * 2**20))
        self.assertIn("--lowvram", flags)
        self.assertIn("1", flags)

    def test_manifest(self):
        src = json.loads((Path(__file__).resolve().parents[1] / "installer/sources.json").read_text())
        self.assertEqual(len(src["engines"]), 5)
        self.assertEqual(len({m["path"] for m in src["models"]}), 8)
        for m in src["models"]:
            self.assertRegex(m["sha256"], "^[0-9a-f]{64}$")
            self.assertRegex(m["url"], r"^https://huggingface\.co/.+/resolve/[a-f0-9]{40}/")
            self.assertTrue(m["url"].endswith(Path(m["path"]).name))

    def test_resume(self):
        spec = dict(
            url="https://example.invalid/test", bytes=6, sha256=hashlib.sha256(b"abcdef").hexdigest()
        )
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "m"
            part = Path(tmp) / "m.part"
            for status, body in [(206, b"def"), (200, b"abcdef")]:
                part.write_bytes(b"abc")
                with patch.object(
                    transfer,
                    "request",
                    return_value=Response(body, status, {"Content-Range": "bytes 3-5/6"}),
                ) as request:
                    transfer.fetch(target, spec, lambda x: None)
                    transfer.fetch(target, spec, lambda x: None)
                    request.assert_called_once_with(spec["url"], 3)
                self.assertEqual(target.read_bytes(), b"abcdef")
                target.unlink()
            target.write_bytes(b"custom")
            with self.assertRaises(ValueError):
                transfer.fetch(target, spec)
            self.assertEqual(target.read_bytes(), b"custom")

    def test_corrupt(self):
        spec = dict(url="https://example.invalid/bad", bytes=3, sha256="a" * 64)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad"
            with patch.object(transfer, "request", return_value=Response(b"bad", 200, {})):
                with self.assertRaises(ValueError):
                    transfer.fetch(p, spec, lambda x: None)
            self.assertFalse(p.exists())
            self.assertEqual(len(list(Path(tmp).glob("*.invalid"))), 1)

    def test_bounded_ranges(self):
        body = b"abcdefg"
        spec = dict(
            url="https://example.invalid/b", bytes=len(body), sha256=hashlib.sha256(body).hexdigest()
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test"
            replies = [
                Response(bytes([c]), 206, {"Content-Range": f"bytes {i}-{i}/7"})
                for i, c in enumerate(body)
            ]
            with patch.object(transfer, "request", side_effect=replies) as request:
                transfer.fetch(path, spec, lambda msg: None)
                self.assertEqual([r.args[1] for r in request.call_args_list], list(range(len(body))))
                self.assertEqual(path.read_bytes(), body)

    def test_failed_range_does_not_append(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.part"
            path.write_bytes(b"abc")
            for header in ["bytes 0-2/6", "bytes 3-6/6", "bytes 3-2/6", "bytes 3-5/7"]:
                with patch.object(
                    transfer, "request", return_value=Response(b"xyz", 206, {"Content-Range": header})
                ):
                    with self.assertRaises(ValueError):
                        transfer.stream(path, dict(url="https://example.invalid", bytes=6), print)
                    self.assertEqual(path.read_bytes(), b"abc")

    def test_reuse_only_matching_instance(self):
        here = {"studio": "2.0", "exports": str(launch.ROOT / "exports")}
        other = {"studio": "2.0", "exports": "other"}
        with patch.object(launch, "running", return_value=True), patch.object(
            launch, "read_local", side_effect=[other, {}, here]
        ):
            self.assertEqual(launch.studio_port(), (8767, True))
        with patch.object(launch, "running", side_effect=[True, False]), patch.object(
            launch, "read_local", return_value=other
        ):
            self.assertEqual(launch.studio_port(), (8766, False))

    def test_comfy_for_second_copy(self):
        external = {"system": {"argv": ["main.py"]}}
        current = {"system": {"argv": [str(launch.ENGINE / "main.py")]}}
        with patch.object(launch, "running", return_value=True), patch.object(
            launch, "read_local", side_effect=[external, current, external]
        ):
            self.assertEqual(launch.comfy_port(True), (8189, True))
            self.assertEqual(launch.comfy_port(False), (8188, True))

    def test_port_forwarding(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(launch, "ROOT", Path(tmp)), patch.dict(
            launch.os.environ, {"FX_NO_BROWSER": "1", "ComSpec": "cmd.exe"}
        ), patch.object(launch, "studio_port", return_value=(8766, False)), patch.object(
            launch, "comfy_port", return_value=(8189, False)
        ), patch.object(
            launch, "read_local", return_value={"system": {"argv": ["main.py"]}}
        ), patch.object(
            launch.subprocess, "Popen"
        ) as spawn, patch.object(
            launch.subprocess, "call", return_value=0
        ) as app:
            launch.start()
            self.assertIn("8766", app.call_args.args[0])
            self.assertIn("--no-browser", app.call_args.args[0])
            for call in (spawn, app):
                self.assertEqual(call.call_args.kwargs["env"]["FX_MANAGED_COMFY_PORT"], "8189")

    def test_check_missing_tool_never_installs_it(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(
            install, "STATE", Path(temp)
        ), patch.object(install, "ROOT", Path(temp) / "uninstalled" / "checkout" / "app"), patch.object(
            install, "unpack"
        ) as unpack:
            with self.assertRaisesRegex(RuntimeError, "ffmpeg.exe"):
                install.tools(check_only=True)
            unpack.assert_not_called()

    def test_mirror_resumes_verified_content(self):
        spec = dict(
            url="https://one.invalid/v",
            mirrors=["https://two.invalid/v"],
            bytes=6,
            sha256=hashlib.sha256(b"abcdef").hexdigest(),
        )
        with tempfile.TemporaryDirectory() as temp, patch.object(transfer.time, "sleep"), patch.object(
            transfer,
            "request",
            side_effect=[
                Response(b"abc", 200, {}),
                Response(b"def", 206, {"Content-Range": "bytes 3-5/6"}),
            ],
        ) as request:
            path = Path(temp) / "download"
            transfer.fetch(path, spec, lambda message: None)
            self.assertEqual(path.read_bytes(), b"abcdef")
            self.assertEqual(request.call_args.args, (spec["mirrors"][0], 3))
