import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_data  # noqa: E402
import cadao  # noqa: E402


class DataTest(unittest.TestCase):
    def setUp(self):
        self.data = cadao.load()
        self.items = self.data["cau"]

    def test_fields(self):
        for m in self.items:
            with self.subTest(id=m["id"]):
                self.assertIn(m["loai"], self.data["loai"])
                self.assertIn(m["chu_de"], self.data["chu_de"])
                self.assertTrue(m["cau"].startswith(m["ve_dau"]), m["cau"])
                self.assertTrue(cadao.ve_sau(m), "vế sau trống")
                self.assertTrue(m["nghia"])
                self.assertEqual(bool(m.get("di_ban")), bool(m.get("ghi_chu")))

    def test_unique(self):
        ids = [m["id"] for m in self.items]
        self.assertEqual(len(ids), len(set(ids)))
        texts = [cadao.bo_dau(m["cau"]) for m in self.items]
        self.assertEqual(len(texts), len(set(texts)))

    def test_every_topic_used(self):
        used = {m["chu_de"] for m in self.items}
        self.assertEqual(used, set(self.data["chu_de"]))

    def test_source_note(self):
        self.assertIn("dân gian", self.data["ghi_chu_nguon"])

    def test_data_js_in_sync(self):
        with open(build_data.OUT, encoding="utf-8") as f:
            self.assertEqual(f.read(), build_data.render(self.data),
                             "data.js cũ: chạy python tools/build_data.py")


if __name__ == "__main__":
    unittest.main()


class NfcTest(unittest.TestCase):
    def test_text_files_are_nfc(self):
        import unicodedata
        for name in ("data/cadao.json", "data.js", "index.html", "doan.html", "cadao_emailer.py"):
            with open(os.path.join(ROOT, name), encoding="utf-8") as f:
                s = f.read()
            self.assertEqual(s, unicodedata.normalize("NFC", s), f"{name} có chữ tách dấu")
