import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import cadao  # noqa: E402
import cadao_emailer  # noqa: E402


class PickTest(unittest.TestCase):
    def test_bo_dau(self):
        self.assertEqual(cadao.bo_dau("Ăn quả nhớ kẻ trồng cây."), "an qua nho ke trong cay")
        self.assertEqual(cadao.bo_dau("Đường vô xứ Nghệ"), "duong vo xu nghe")

    def test_daily_pick_cycles_through_all(self):
        n = 152
        start = datetime.date(2026, 1, 1)
        seen = {cadao.vi_tri_hom_nay(n, start + datetime.timedelta(days=i)) for i in range(n)}
        self.assertEqual(len(seen), n)

    def test_step_is_coprime(self):
        for n in (1, 37, 74, 152, 1369):
            import math
            self.assertEqual(math.gcd(cadao.buoc_nhay(n), n), 1)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_same_pick_as_lib_js(self):
        days = [datetime.date(2024, 12, 30) + datetime.timedelta(days=i * 17) for i in range(40)]
        script = ("const L=require(%r);const d=%s;console.log(JSON.stringify(d.map(x=>L.viTriHomNay(152,x))));"
                  % (os.path.join(ROOT, "lib.js"), json.dumps([d.isoformat() for d in days])))
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), [cadao.vi_tri_hom_nay(152, d) for d in days])


class EmailTest(unittest.TestCase):
    def test_generate_and_send(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        now = datetime.datetime(2026, 12, 28, 6, 10, tzinfo=cadao_emailer.TZ)
        with mock.patch.object(cadao_emailer, "EMAIL_DIR", os.path.join(tmp, "email")), \
             mock.patch.object(cadao_emailer, "LAST_EMAIL_FILE", os.path.join(tmp, "latest.json")):
            mail = cadao_emailer.cmd_generate(now)
            item = cadao.cau_hom_nay(cadao.load()["cau"], now.date())
            self.assertEqual(mail["id"], item["id"])
            self.assertIn("(28/12)", mail["subject"])
            self.assertIn(item["cau"], mail["text"])
            self.assertIn("doan.html?id=" + item["id"], mail["html"])

            sent = []
            env = {"GMAIL_ADDRESS": "bot@example.com", "GMAIL_APP_PASSWORD": "x", "CA_DAO_RECIPIENT": "me@example.com"}
            cwd = os.getcwd()
            os.chdir(tmp)  # mark_daily_done writes state/daily_done.json here
            self.addCleanup(os.chdir, cwd)
            with mock.patch.dict(os.environ, env), \
                 mock.patch.object(cadao_emailer.botkit, "send_email", lambda msg, *a, **k: sent.append(msg)):
                cadao_emailer.cmd_send()
            self.assertEqual(len(sent), 1)
            self.assertEqual(sent[0]["To"], "me@example.com")
            self.assertTrue(os.path.exists(os.path.join(tmp, "state", "daily_done.json")))
            with open(os.path.join(tmp, "latest.json"), encoding="utf-8") as f:
                self.assertEqual(json.load(f)["id"], item["id"])

    def test_email_text_is_nfc_and_font_has_vietnamese(self):
        import unicodedata
        data = cadao.load()
        start = datetime.date(2026, 12, 28)
        for i in range(len(data["cau"])):  # one full cycle covers every saying
            mail = cadao_emailer.compose(data, start + datetime.timedelta(days=i))
            for key in ("subject", "text", "html"):
                v = mail[key]
                self.assertEqual(v, unicodedata.normalize("NFC", v), key)
                self.assertFalse(any(0x300 <= ord(c) <= 0x36F for c in v), f"dấu rời trong {key} của {mail['id']}")
            self.assertNotIn("Georgia", mail["html"], "Georgia trên Windows thiếu chữ hai dấu (ấ, ồ...)")
            self.assertIn("Times New Roman", mail["html"])

    def test_digest_saves_todays_saying(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        now = datetime.datetime(2026, 12, 30, 5, 10, tzinfo=cadao_emailer.TZ)
        cwd = os.getcwd()
        os.chdir(tmp)  # mark_daily_done writes state/daily_done.json here
        self.addCleanup(os.chdir, cwd)
        with mock.patch.object(cadao_emailer, "HERE", tmp):
            part = cadao_emailer.cmd_digest(now)
        item = cadao.cau_hom_nay(cadao.load()["cau"], now.date())
        with open(os.path.join(tmp, "docs", "digest.json"), encoding="utf-8") as f:
            saved = json.load(f)
        self.assertEqual(saved["blocks"][0]["lines"], [item["cau"]])
        self.assertEqual(saved["blocks"][0]["size"], "large")
        self.assertIn("doan.html?id=" + item["id"], saved["link"][1])
        self.assertEqual(part["id"], item["id"])
        self.assertTrue(os.path.exists(os.path.join(tmp, "state", "daily_done.json")))

    def test_send_without_secrets_exits(self):
        with mock.patch.dict(os.environ, {"GMAIL_ADDRESS": "", "GMAIL_APP_PASSWORD": "", "CA_DAO_RECIPIENT": ""}), \
             self.assertRaises(SystemExit):
            cadao_emailer.cmd_send()


if __name__ == "__main__":
    unittest.main()
