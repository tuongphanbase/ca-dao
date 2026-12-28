/* Ca dao tục ngữ: các hàm dùng chung cho trang tra cứu và trò đoán vế sau.
   Viết kiểu ES5 (var, function) để chạy được trên trình duyệt cũ của Kindle.
   cadao.py có cùng cách chọn "câu hôm nay", để email và trang luôn trùng câu. */
(function (root) {
  var NHOM = {
    a: "àáảãạăằắẳẵặâầấẩẫậ", e: "èéẻẽẹêềếểễệ", i: "ìíỉĩị",
    o: "òóỏõọôồốổỗộơờớởỡợ", u: "ùúủũụưừứửữự", y: "ỳýỷỹỵ", d: "đ"
  };
  var BANG = {};
  for (var goc in NHOM) {
    if (NHOM.hasOwnProperty(goc)) {
      var chuoi = NHOM[goc];
      for (var k = 0; k < chuoi.length; k++) { BANG[chuoi.charAt(k)] = goc; }
    }
  }

  /* "Ăn quả nhớ kẻ trồng cây" -> "an qua nho ke trong cay" */
  function boDau(s) {
    s = String(s || "").toLowerCase();
    var ra = "";
    for (var j = 0; j < s.length; j++) {
      var c = s.charAt(j);
      ra += BANG.hasOwnProperty(c) ? BANG[c] : c;
    }
    return ra.replace(/[^a-z0-9]+/g, " ").replace(/^ +| +$/g, "");
  }

  function veSau(muc) {
    return muc.cau.substring(muc.ve_dau.length).replace(/^[\s,]+/, "");
  }

  /* Tìm theo từ khóa (không cần gõ dấu), chủ đề và loại. "" là tất cả. */
  function timKiem(ds, tuKhoa, chuDe, loai) {
    var cac = boDau(tuKhoa).split(" ");
    var ra = [];
    for (var j = 0; j < ds.length; j++) {
      var m = ds[j];
      if (chuDe && m.chu_de !== chuDe) { continue; }
      if (loai && m.loai !== loai) { continue; }
      var chu = " " + boDau(m.cau + " " + (m.nghia || "")) + " ";
      var hop = true;
      for (var t = 0; t < cac.length; t++) {
        if (cac[t] && chu.indexOf(cac[t]) < 0) { hop = false; break; }
      }
      if (hop) { ra.push(m); }
    }
    return ra;
  }

  /* Số ngày từ 2025-01-01 đến ngay ("YYYY-MM-DD"). */
  function soNgay(ngay) {
    var p = ngay.split("-");
    var t = Date.UTC(+p[0], +p[1] - 1, +p[2]);
    return Math.round((t - Date.UTC(2025, 0, 1)) / 86400000);
  }

  function ucln(a, b) { while (b) { var r = a % b; a = b; b = r; } return a; }

  /* Bước nhảy 37, 38, ... đầu tiên không có ước chung với n, để mỗi ngày
     một câu khác và đi hết cả bộ trước khi lặp lại. */
  function buocNhay(n) {
    var b = 37;
    while (ucln(b, n) !== 1) { b++; }
    return b;
  }

  function viTriHomNay(n, ngay) {
    var d = soNgay(ngay);
    return ((d * buocNhay(n)) % n + n) % n;
  }

  function cauHomNay(ds, ngay) { return ds[viTriHomNay(ds.length, ngay)]; }

  /* Ngày hôm nay theo giờ Việt Nam (UTC+7), dạng YYYY-MM-DD. */
  function ngayVietNam(luc) {
    var d = new Date((luc || new Date()).getTime() + 7 * 3600000);
    function hai(x) { return (x < 10 ? "0" : "") + x; }
    return d.getUTCFullYear() + "-" + hai(d.getUTCMonth() + 1) + "-" + hai(d.getUTCDate());
  }

  function soDong(s) { return s.split("\n").length; }

  /* Các phương án cho câu hỏi: vế sau đúng và soLuong - 1 vế sau của câu khác,
     ưu tiên câu cùng loại, cùng số dòng. ngauNhien() trả về số trong [0, 1). */
  function phuongAn(ds, muc, soLuong, ngauNhien) {
    ngauNhien = ngauNhien || Math.random;
    var dung = veSau(muc);
    var gan = [], xa = [];
    for (var j = 0; j < ds.length; j++) {
      var m = ds[j];
      if (m.id === muc.id) { continue; }
      var v = veSau(m);
      if (!v || v === dung) { continue; }
      if (m.loai === muc.loai && soDong(v) === soDong(dung)) { gan.push(v); } else { xa.push(v); }
    }
    tron(gan, ngauNhien);
    tron(xa, ngauNhien);
    var chon = [dung];
    var nguon = gan.concat(xa);
    for (var t = 0; t < nguon.length && chon.length < soLuong; t++) {
      if (chon.indexOf(nguon[t]) < 0) { chon.push(nguon[t]); }
    }
    tron(chon, ngauNhien);
    return { dung: dung, cac: chon };
  }

  function tron(a, ngauNhien) {
    for (var j = a.length - 1; j > 0; j--) {
      var r = Math.floor(ngauNhien() * (j + 1));
      var tam = a[j]; a[j] = a[r]; a[r] = tam;
    }
    return a;
  }

  function timTheoId(ds, id) {
    for (var j = 0; j < ds.length; j++) { if (ds[j].id === id) { return ds[j]; } }
    return null;
  }

  function thoatHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  var API = {
    boDau: boDau, veSau: veSau, timKiem: timKiem, soNgay: soNgay, buocNhay: buocNhay,
    viTriHomNay: viTriHomNay, cauHomNay: cauHomNay, ngayVietNam: ngayVietNam,
    phuongAn: phuongAn, tron: tron, timTheoId: timTheoId, thoatHtml: thoatHtml
  };
  if (typeof module !== "undefined" && module.exports) { module.exports = API; } else { root.CaDao = API; }
})(this);
