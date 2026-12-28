/* Trò đoán vế sau. ES5 cho Kindle: chỉ dùng nút bấm, không hiệu ứng. */
(function () {
  var D = window.CADAO, L = window.CaDao;
  function $(id) { return document.getElementById(id); }
  var bo = [], viTri = 0, dung = 0, da = 0, hienTai = null, xong = false;

  function locBo() {
    var cd = $("chude").value;
    bo = L.tron(L.timKiem(D.cau, "", cd, ""), Math.random);
    viTri = 0;
  }

  function hoi(m) {
    hienTai = m; xong = false;
    $("vedau").innerHTML = L.thoatHtml(m.ve_dau.replace(/[\s,]+$/, ""));
    $("giaithich").innerHTML = "";
    var pa = L.phuongAn(D.cau, m, 4);
    var noi = $("cac");
    noi.innerHTML = "";
    for (var j = 0; j < pa.cac.length; j++) {
      var b = document.createElement("button");
      b.innerHTML = L.thoatHtml(pa.cac[j]);
      b.setAttribute("data-dung", pa.cac[j] === pa.dung ? "1" : "0");
      b.onclick = chon;
      noi.appendChild(b);
    }
  }

  function chon() {
    if (xong) { return; }
    xong = true; da++;
    var trung = this.getAttribute("data-dung") === "1";
    if (trung) { dung++; }
    var nut = $("cac").getElementsByTagName("button");
    for (var j = 0; j < nut.length; j++) {
      if (nut[j].getAttribute("data-dung") === "1") { nut[j].className = "dung"; }
      else if (nut[j] === this) { nut[j].className = "sai"; }
    }
    var m = hienTai;
    var h = '<p><b>' + (trung ? "Đúng rồi!" : "Chưa đúng.") + "</b></p>";
    h += '<div class="cau">' + L.thoatHtml(m.cau) + "</div>";
    if (m.nghia) { h += '<p class="nghia nho">' + L.thoatHtml(m.nghia) + "</p>"; }
    if (m.ghi_chu) { h += '<p class="nho">Dị bản: ' + L.thoatHtml(m.ghi_chu) + "</p>"; }
    $("giaithich").innerHTML = h;
    $("diem").innerHTML = "Đúng " + dung + " / " + da;
    $("tiep").innerHTML = "Câu tiếp";
  }

  function tiep() {
    if (!bo.length) { locBo(); }
    if (viTri >= bo.length) { locBo(); }
    hoi(bo[viTri++]);
  }

  for (var k in D.chu_de) {
    if (D.chu_de.hasOwnProperty(k)) {
      var o = document.createElement("option");
      o.value = k; o.text = D.chu_de[k];
      $("chude").appendChild(o);
    }
  }
  $("chude").onchange = function () { locBo(); tiep(); };
  $("tiep").onclick = tiep;
  $("diem").innerHTML = "Chọn vế sau đúng.";

  var hoiId = /[?&]id=([a-z0-9]+)/.exec(window.location.search);
  var dau = hoiId ? L.timTheoId(D.cau, hoiId[1]) : null;
  locBo();
  if (dau) { hoi(dau); } else { tiep(); }
})();
