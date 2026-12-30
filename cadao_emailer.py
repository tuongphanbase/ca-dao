#!/usr/bin/env python3
"""Một câu ca dao, tục ngữ mỗi sáng.

    python cadao_emailer.py digest     # lưu câu hôm nay vào docs/digest.json cho bản tin
                                       # sáng của emailer-dashboard (workflow chạy lệnh này)
    python cadao_emailer.py generate   # soạn email riêng vào thư mục email/
    python cadao_emailer.py send       # gửi email riêng qua Gmail (cần GMAIL_ADDRESS,
                                       # GMAIL_APP_PASSWORD, CA_DAO_RECIPIENT)

Từ 30/12/2026 bot không gửi email riêng nữa: câu hôm nay nằm trong email
"Tổng hợp buổi sáng" của emailer-dashboard. generate/send vẫn còn để gửi tay.

Câu được chọn theo ngày (giờ Việt Nam), cùng cách với trang web, nên email
và mục "Câu hôm nay" trên trang luôn là một câu.
"""
import datetime
import html
import unicodedata
import json
import os
import sys
from email.utils import formataddr
from zoneinfo import ZoneInfo

import botkit
import cadao

HERE = os.path.dirname(os.path.abspath(__file__))
EMAIL_DIR = os.path.join(HERE, "email")
LAST_EMAIL_FILE = os.path.join(HERE, "latest.json")
SITE_URL = os.environ.get("SITE_URL") or "https://tuongphanbase.github.io/ca-dao/"
SENDER_NAME = "Ca dao mỗi ngày"
TZ = ZoneInfo(os.environ.get("TIMEZONE") or "Asia/Ho_Chi_Minh")


# Phông có đủ chữ tiếng Việt trên Windows, macOS, Android, iOS.
FONT = "'Times New Roman',Times,'Noto Serif','Liberation Serif',serif"


def today(now=None):
    return (now or datetime.datetime.now(TZ)).astimezone(TZ).date()


def compose(data, day):
    m = cadao.cau_hom_nay(data["cau"], day)
    kind = data["loai"][m["loai"]]
    topic = data["chu_de"][m["chu_de"]]
    first = m["cau"].split("\n")[0].rstrip(".,")
    subject = f"{kind} hôm nay ({day.day}/{day.month}): {first}"
    game = f"{SITE_URL}doan.html?id={m['id']}"

    text = [m["cau"], "", f"{kind} · {topic}"]
    if m.get("nghia"):
        text.append(f"Nghĩa: {m['nghia']}")
    if m.get("ghi_chu"):
        text.append(f"Dị bản: {m['ghi_chu']}")
    text += ["", f"Tra cứu thêm: {SITE_URL}", f"Chơi đoán vế sau: {game}"]

    e = html.escape
    parts = [
        # Không dùng Georgia: bản Georgia trên Windows thiếu chữ có hai dấu (ấ, ồ, ế...),
        # Gmail hiện dấu thanh rời ra ("Mấ´t").
        f'<div style="font-family:{FONT};font-size:18px;line-height:1.6">',
        f'<p style="font-size:22px">{e(m["cau"]).replace(chr(10), "<br>")}</p>',
        f'<p style="color:#555">{e(kind)} · {e(topic)}</p>',
    ]
    if m.get("nghia"):
        parts.append(f"<p><i>Nghĩa: {e(m['nghia'])}</i></p>")
    if m.get("ghi_chu"):
        parts.append(f'<p style="color:#555">Dị bản: {e(m["ghi_chu"])}</p>')
    parts.append(f'<p><a href="{e(SITE_URL)}">Tra cứu thêm</a> · <a href="{e(game)}">Chơi đoán vế sau</a></p></div>')
    nfc = lambda v: unicodedata.normalize("NFC", v)
    return {"id": m["id"], "subject": nfc(subject), "text": nfc("\n".join(text) + "\n"), "html": nfc("\n".join(parts))}


def cmd_generate(now=None):
    data = cadao.load()
    day = today(now)
    mail = compose(data, day)
    os.makedirs(EMAIL_DIR, exist_ok=True)
    for name, key in (("subject.txt", "subject"), ("body.txt", "text"), ("body.html", "html")):
        with open(os.path.join(EMAIL_DIR, name), "w", encoding="utf-8") as f:
            f.write(mail[key])
    botkit.save_json(os.path.join(EMAIL_DIR, "meta.json"), {"send": True, "id": mail["id"], "date": day.isoformat()})
    print(f"{day}: {mail['id']} - {mail['subject']}")
    return mail


def digest_section(data, day):
    """Câu hôm nay cho email tổng hợp buổi sáng (botkit.save_digest)."""
    m = cadao.cau_hom_nay(data["cau"], day)
    kind, topic = data["loai"][m["loai"]], data["chu_de"][m["chu_de"]]
    nfc = lambda v: unicodedata.normalize("NFC", v)
    small = [f"{kind} · {topic}"]
    if m.get("nghia"):
        small.append(f"Nghĩa: {m['nghia']}")
    if m.get("ghi_chu"):
        small.append(f"Dị bản: {m['ghi_chu']}")
    return {"id": m["id"],
            "blocks": [{"type": "lines", "size": "large", "lines": [nfc(m["cau"])]},
                       {"type": "lines", "lines": [nfc(x) for x in small]}],
            "text": [nfc(x) for x in m["cau"].split("\n") + small],
            "link": ("Chơi đoán vế sau", f"{SITE_URL}doan.html?id={m['id']}")}


def cmd_digest(now=None):
    """Lưu câu hôm nay vào docs/digest.json; email tổng hợp buổi sáng đọc tệp này."""
    day = today(now)
    part = digest_section(cadao.load(), day)
    botkit.save_digest(blocks=part["blocks"], text=part["text"], link=part["link"],
                       path=os.path.join(HERE, botkit.DIGEST_FILE))
    botkit.mark_daily_done()
    print(f"{day}: {part['id']} saved to {botkit.DIGEST_FILE}")
    return part


def cmd_send():
    sender, password, recipient = botkit.require_env("GMAIL_ADDRESS", "GMAIL_APP_PASSWORD", "CA_DAO_RECIPIENT")
    draft = botkit.read_draft(EMAIL_DIR)
    if draft["meta"] is None:
        print("No meta.json found - run 'generate' first.", file=sys.stderr)
        sys.exit(1)
    if not draft["meta"].get("send"):
        print("Nothing to send this run.")
        return
    msg = botkit.build_email(draft["subject"], formataddr((SENDER_NAME, sender)), recipient,
                             draft["text"], draft["html"], charset="utf-8")
    botkit.send_email(msg, sender, password)
    print("Sent!")
    botkit.mark_daily_done()
    botkit.save_json(LAST_EMAIL_FILE, {"date": draft["meta"].get("date"), "id": draft["meta"].get("id"),
                                       "subject": draft["subject"]}, trailing_newline=True)


def main(argv):
    commands = {"digest": cmd_digest, "generate": cmd_generate, "send": cmd_send}
    if len(argv) != 2 or argv[1] not in commands:
        print(__doc__)
        return 2
    commands[argv[1]]()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
