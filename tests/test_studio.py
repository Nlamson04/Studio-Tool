"""Regression tests for the editor. Everything generated here is temporary."""

import io
import json
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image, PngImagePlugin
from studio import app, catalog, comfy, packages, mesh, visual


class StudioUpdate(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_catalog(self):
        models = [
            "hunyuan_3d_v2.1.safetensors",
            "sd_xl_base_1.0.safetensors",
            "stable-audio-open-1.0.safetensors",
            "v1-5-pruned-emaonly.safetensors",
        ]
        self.assertEqual(catalog.sd_models(models, {}), [models[3], models[1]])
        spec = app.spec_from(dict(module="image", prompt="sample", checkpoint=models[0]))
        with patch.object(comfy.Client, "checkpoints", return_value=models), patch.object(
            comfy.Client, "upload"
        ) as upload:
            with self.assertRaises(ValueError):
                comfy.generate(self.root, spec, Path("unused"), {}, app.WORKFLOWS, lambda *a: None)
            upload.assert_not_called()
        for name, module in [
            ("hunyuan3d-2.1-shape.json", "ai3d"),
            ("stable-audio-sfx-4s.json", "aisfx"),
            ("sd15-vfx-video-pulse.json", "aivfx"),
            ("wan22-t2v-5b.json", "aivfx"),
            ("wan22-i2v-5b.json", "aivfx"),
            ("hunyuan3d-2.1-shape-preview.json", "ai3d"),
            ("wan22-t2v-5b-preview.json", "aivfx"),
            ("wan22-i2v-5b-preview.json", "aivfx"),
            ("sd15-vfx-reference.json", "image"),
            ("sd15-vfx-text.json", "image"),
        ]:
            ref = any(s in name for s in ["hunyuan", "i2v", "reference"])
            spec.update(workflow=name, module=module)
            catalog.validate(spec, ref, {}, app.WORKFLOWS)
            spec["module"] = "aisfx" if module != "aisfx" else "ai3d"
            with self.assertRaises(ValueError):
                catalog.validate(spec, ref, {}, app.WORKFLOWS)

    def test_cancel_target(self):
        key = "20260101-110022-123456abcd"
        pid = "0c163bc5-bf6a-4d9a-b9e3-25c25e6c0810"
        folder = self.root / key
        folder.mkdir()
        spec = app.spec_from(dict(module="aivfx", workflow="wan22-t2v-5b-preview.json", prompt="test"))

        def check_history(*args, **kwargs):
            app.cancel_ai(key)
            return {}

        with patch.object(app, "EXPORTS", self.root), patch.object(
            app, "JOBS", {key: {"state": "running"}}
        ), patch.object(app, "config", return_value={}), patch.object(
            comfy.Client, "get", side_effect=check_history
        ), patch.object(
            comfy.Client, "post", side_effect=[{"prompt_id": pid}, {"cancelled": True}]
        ) as post:
            with self.assertRaises(ValueError):
                app.cancel_ai(key)
            with self.assertRaises(ValueError):
                app.cancel_ai("../" + key)
            with self.assertRaisesRegex(RuntimeError, "dừng tác vụ"):
                comfy.generate(folder, spec, None, {}, app.WORKFLOWS, lambda *a: None)
            self.assertEqual(post.call_count, 2)
            post.assert_called_with("/jobs/" + pid + "/cancel", {})
            app.JOBS[key]["state"] = "done"
            with self.assertRaises(ValueError):
                app.cancel_ai(key)

    def test_frame_sequence(self):
        def render(cmd, **kwargs):
            if cmd[0] == "blender":
                (self.root / "scene.blend").touch()
                frames = self.root / "render-frames"
                frames.mkdir()
                for i in range(23):
                    (frames / f"frame-{i:04d}.png").touch()
                return app.subprocess.CompletedProcess(cmd, 0)
            self.assertEqual(cmd[cmd.index("-start_number") + 1], "0")
            (self.root / "cinematic.mp4").touch()

        spec = app.spec_from(dict(module="cutscene", video=True, duration=1.25, fps=18))
        with patch.object(app, "blender_path", return_value="blender"), patch.object(
            app.shutil, "which", return_value="ffmpeg"
        ), patch.object(app.subprocess, "run", side_effect=render):
            app.blender_export(self.root, "asset.glb", spec, {}, lambda *a: None)
        self.assertTrue((self.root / "cinematic.mp4").is_file())
        self.assertFalse((self.root / "render-frames").exists())

    def test_combo_video(self):
        data = dict(module="combo", video=True, size=128, frames=4, fps=12, duration=1.5)
        self.assertFalse(app.spec_from(data)["blender"])
        self.assertTrue(app.spec_from(dict(data, render=True))["blender"])
        with self.assertRaises(ValueError):
            app.spec_from(dict(data, fps=30))

        def encode(cmd, **kw):
            graph = cmd[cmd.index("-filter_complex") + 1]
            self.assertEqual(graph.count("adelay="), 4)
            self.assertIn("amix=inputs=4", graph)
            self.assertIn("alimiter=limit=0.8:level=0:latency=1", graph)
            self.assertIn("adelay=18000S", graph)
            self.assertNotIn("[object]", graph)
            Path(cmd[-1]).write_bytes(b"test")

        with patch.object(app.shutil, "which", return_value="ffmpeg"), patch.object(
            app.subprocess, "run", side_effect=encode
        ):
            app.generate(self.root, data, settings={})
        with zipfile.ZipFile(self.root / "assets.zip") as z:
            self.assertIn("combo.mp4", z.namelist())
        self.assertEqual(packages.read(self.root / "manifest.json")["effective"]["frames"], 18)

    def test_timing(self):
        spec = dict(module="combo", duration=1.5, frames=24, size=128, fps=12)
        app.generate(self.root, spec, settings={})
        tl = packages.read(self.root / "timeline.json")
        self.assertEqual(
            packages.read(self.root / "manifest.json")["effective"]["eventFrames"], [12, 12, 9, 5]
        )
        for evt in tl["events"]:
            meta = packages.read(self.root / evt["spriteMeta"])
            self.assertEqual(evt["duration"], meta["frames"] / meta["fps"])
            self.assertLessEqual(evt["time"] + evt["duration"], tl["duration"] + 1e-7)
        self.assertEqual(app.spec_from(dict(module="sprite", frames=22, size=1024))["size"], 384)

    def test_shield(self):
        mesh.generate(self.root, app.spec_from(dict(model="shield")), visual.PALETTES["fire"])
        data = (self.root / "asset.glb").read_bytes()
        length = struct.unpack_from("<I", data, 12)[0]
        g = json.loads(data[20 : 20 + length])
        part = next(m for m in g["meshes"] if m["name"] == "Shield plate")
        pos = part["primitives"][0]["attributes"]["POSITION"]
        a = g["accessors"][pos]
        offset = 28 + length + g["bufferViews"][a["bufferView"]]["byteOffset"]
        tri = np.frombuffer(data, dtype="<f4", count=a["count"] * 3, offset=offset).reshape(-1, 3, 3)
        oriented = (np.cross(tri[:, 1], tri[:, 2]) * tri[:, 0]).sum(axis=1)
        self.assertTrue(np.all(oriented > 0))

    def test_recovery_and_sharing(self):
        exports = self.root / "exports"
        job = "20260101-110022-123456abcd"
        src = exports / job
        out = self.root / "output" / "FXStudio"
        src.mkdir(parents=True)
        out.mkdir(parents=True)
        graph = {
            "1": {
                "class_type": "SaveImage",
                "inputs": {"filename_prefix": "FXStudio/" + job, "text": "secret"},
            }
        }
        visual.save_json(src / "workflow-executed.json", graph)
        img = Image.new("RGBA", (24, 24), (1, 2, 3, 4))
        path = out / (job + "_00001_.png")
        img.save(path)
        cfg = {"comfy_output_dir": str(out.parent)}
        self.assertEqual(packages.candidates(exports, cfg), {})
        meta = PngImagePlugin.PngInfo()
        meta.add_text("prompt", json.dumps(graph))
        img.save(path, pnginfo=meta)
        original = path.read_bytes()
        self.assertEqual(packages.candidates(exports, cfg, {job}), {})
        with patch.object(app, "EXPORTS", exports), patch.object(
            app, "config", return_value=cfg
        ), patch.object(app, "JOBS", {}):
            dest = exports / app.recover(job)
            self.assertEqual(app.recoverable(), {})
            with self.assertRaises(ValueError):
                app.recover(job)
        self.assertEqual(original, path.read_bytes())
        self.assertEqual(original, (dest / "ai-01.png").read_bytes())
        self.assertFalse((src / "assets.zip").exists())
        img.save(dest / "reference.png")
        media = self.root / "media.zip"
        packages.share(dest, media)
        with zipfile.ZipFile(media) as z:
            self.assertEqual(z.namelist(), ["ai-01.png"])
            raw = z.read("ai-01.png")
            self.assertNotIn(b"secret", raw)
            with Image.open(io.BytesIO(raw)) as clean:
                self.assertNotIn("prompt", clean.info)
                self.assertEqual(img.tobytes(), clean.tobytes())

    def test_nova_preview(self):
        spec = app.spec_from(dict(module="vfx", kind="nova", style="fire", seed=42, size=128))
        app.generate(self.root, spec, settings={})
        with Image.open(self.root / "effect.png") as rendered, Image.open(
            io.BytesIO(app.preview("nova", "fire", 42, 0.85, 128))
        ) as preview:
            self.assertEqual(rendered.tobytes(), preview.tobytes())
            self.assertEqual(rendered.getchannel("A").getextrema()[0], 0)

    def test_upstream_ogg(self):
        def mock_render(folder, *args):
            nested = folder / "sfx-render" / "master"
            nested.mkdir(parents=True)
            app.audio.pcm(nested / "fx.wav", np.zeros((4800, 2)))

        def mock_run(command, **kwargs):
            Path(command[-1]).write_bytes(b"OggS")

        with patch.object(app.upstream, "render", mock_render), patch.object(
            app.shutil, "which", return_value="ffmpeg"
        ), patch.object(app.subprocess, "run", mock_run):
            app.generate(self.root, dict(module="sfx-upstream", ogg=True), settings={})
        with zipfile.ZipFile(self.root / "assets.zip") as z:
            self.assertIn("sfx-render/master/fx.ogg", z.namelist())


if __name__ == "__main__":
    unittest.main()
