"""Ca dao tục ngữ: đọc dữ liệu và chọn câu hôm nay, giống hệt lib.js."""
import json
import math
import os
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, "data", "cadao.json")
EPOCH_ORDINAL = 739252  # date(2025, 1, 1).toordinal()


def load(path=DATA_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def bo_dau(s):
    s = (s or "").lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    out = "".join(c if ("a" <= c <= "z" or c.isdigit()) else " " for c in s)
    return " ".join(out.split())


def ve_sau(item):
    return item["cau"][len(item["ve_dau"]):].lstrip(" ,\n")


def buoc_nhay(n):
    b = 37
    while math.gcd(b, n) != 1:
        b += 1
    return b


def vi_tri_hom_nay(n, day):
    """day: datetime.date. Cùng công thức với viTriHomNay() trong lib.js."""
    d = day.toordinal() - EPOCH_ORDINAL
    return (d * buoc_nhay(n)) % n


def cau_hom_nay(items, day):
    return items[vi_tri_hom_nay(len(items), day)]
