"""Offline checks for the Windows installer. No network or GPU required."""

import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from installer import hardware, transfer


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
