#!/usr/bin/env python3
"""Tạo data.js từ data/cadao.json, để trang chạy được cả khi mở file trực tiếp
và trên Kindle (không cần fetch). Sửa data/cadao.json rồi chạy:

    python tools/build_data.py

tests/test_data.py báo lỗi khi data.js không khớp với data/cadao.json.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "data", "cadao.json")
OUT = os.path.join(HERE, "data.js")


def render(data):
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return "/* Tạo tự động từ data/cadao.json bằng tools/build_data.py. Đừng sửa tay. */\nvar CADAO = " + body + ";\n"


def main():
    with open(SRC, encoding="utf-8") as f:
        data = json.load(f)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(render(data))
    print(f"data.js: {len(data['cau'])} câu")
    return 0


if __name__ == "__main__":
    sys.exit(main())
