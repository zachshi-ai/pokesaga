"""Offline smoke tests for the packaging modes. No engine export required."""
import contextlib
import gzip
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_study_web as web

HOST = "https://static.example.test"


class BuildTests(unittest.TestCase):
    def test_origin_requires_guard_and_a_bare_host(self):
        with self.assertRaises(ValueError):
            web.player_script(False, HOST)
        for origin in (
            "http://static.example.test", "//static.example.test",
            HOST + "/", HOST + ":443", HOST + "?x", HOST + "#x",
            HOST + "</script>", "https://user@static.example.test",
            "https://broken-.example.test", "https://x..test",
            "https://" + "a" * 64 + ".example.test",
            "https://" + "abcd." * 52 + "test",
        ):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                web.player_script(True, origin)

    def test_optional_transport_and_plain_preview(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(web, "loader", return_value=""):
            root = Path(folder)
            raw = root / "raw"
            raw.mkdir()
            (raw / "index.icon.png").write_bytes(b"preview icon")
            (raw / "index.wasm").write_bytes(b"wasm sample")
            (raw / "index.pck").write_bytes(b"pack sample")
            standalone = root / "preview.html"
            with self.assertRaises(ValueError):
                web.assemble(raw, root / "bad", standalone, guarded=True, asset_origin=HOST)
            for name, guarded, origin in (
                ("preview", False, None), ("private", True, None), ("protected", True, HOST)
            ):
                site = root / name
                with self.subTest(mode=name), contextlib.redirect_stdout(io.StringIO()):
                    web.assemble(raw, site, None if guarded else standalone,
                                 guarded=guarded, asset_origin=origin)
                    html = (site / "index.html").read_text()
                    self.assertEqual("访问验证</title>" in html, guarded)
                    self.assertEqual("锁定并退出" in html, guarded)
                    self.assertEqual("sealed-parts-v1" in html, bool(origin))
                    self.assertEqual(HOST in html, bool(origin))
                    self.assertNotIn("@@", html)
                    data = json.loads(re.search(r"bundle:({.*})};", html)[1])
                    for ext in ("pck", "wasm"):
                        part = data[ext]["parts"][0]
                        block = (site / "bits" / (part["key"] + ".bin")).read_bytes()
                        self.assertEqual(len(block), part["size"])
                        self.assertEqual(gzip.decompress(block), (raw / ("index." + ext)).read_bytes())
            self.assertNotIn(HOST, standalone.read_text())
            self.assertEqual(standalone.read_text().count("Stage.inline("), 2)


if __name__ == "__main__":
    unittest.main()
