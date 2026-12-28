const test = require("node:test");
const assert = require("node:assert");
const path = require("node:path");
const fs = require("node:fs");
const vm = require("node:vm");
const L = require("../lib.js");

function loadData() {
  const ctx = {};
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, "..", "data.js"), "utf8"), ctx);
  return ctx.CADAO;
}

test("boDau bỏ dấu tiếng Việt", () => {
  assert.strictEqual(L.boDau("Ăn quả nhớ kẻ trồng cây."), "an qua nho ke trong cay");
  assert.strictEqual(L.boDau("ĐƯỜNG VÔ XỨ NGHỆ"), "duong vo xu nghe");
});

test("tìm không dấu và lọc chủ đề", () => {
  const D = loadData();
  const kq = L.timKiem(D.cau, "an qua", "", "");
  assert.ok(kq.some((m) => m.cau.startsWith("Ăn quả nhớ kẻ trồng cây")));
  const tt = L.timKiem(D.cau, "", "thoi-tiet", "");
  assert.ok(tt.length > 0 && tt.every((m) => m.chu_de === "thoi-tiet"));
  assert.strictEqual(L.timKiem(D.cau, "", "", "").length, D.cau.length);
});

test("phương án có đúng một vế sau đúng, không trùng", () => {
  const D = loadData();
  let r = 0.37;
  const rand = () => { r = (r * 9301 + 0.49297) % 1; return r; };
  for (const m of D.cau) {
    const pa = L.phuongAn(D.cau, m, 4, rand);
    assert.strictEqual(pa.cac.length, 4);
    assert.strictEqual(new Set(pa.cac).size, 4);
    assert.strictEqual(pa.cac.filter((x) => x === L.veSau(m)).length, 1);
  }
});

test("câu hôm nay đổi mỗi ngày và đi hết bộ", () => {
  const seen = new Set();
  const n = 152;
  for (let i = 0; i < n; i++) {
    const d = new Date(Date.UTC(2026, 0, 1) + i * 86400000).toISOString().slice(0, 10);
    seen.add(L.viTriHomNay(n, d));
  }
  assert.strictEqual(seen.size, n);
});

test("ngayVietNam dùng giờ UTC+7", () => {
  assert.strictEqual(L.ngayVietNam(new Date(Date.UTC(2026, 11, 27, 17, 30))), "2026-12-28");
  assert.strictEqual(L.ngayVietNam(new Date(Date.UTC(2026, 11, 27, 16, 30))), "2026-12-27");
});

test("trang dùng file có thật và không dùng cú pháp mới", () => {
  const root = path.join(__dirname, "..");
  for (const page of ["index.html", "doan.html"]) {
    const html = fs.readFileSync(path.join(root, page), "utf8");
    for (const m of html.matchAll(/(?:src|href)="([^"?#:]+)"/g)) {
      assert.ok(fs.existsSync(path.join(root, m[1])), `${page}: thiếu ${m[1]}`);
    }
  }
  for (const f of ["lib.js", "app.js", "doan.js"]) {
    const src = fs.readFileSync(path.join(root, f), "utf8");
    assert.ok(!/\b(let|const)\s|=>|`/.test(src), `${f} dùng cú pháp ES6, Kindle cũ không chạy`);
  }
});
