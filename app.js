/* Trang tra cứu. ES5 cho Kindle. */
(function () {
  var D = window.CADAO, L = window.CaDao, ds = D.cau;
  function $(id) { return document.getElementById(id); }

  function the(m, coLink) {
    var h = '<div class="cau">' + L.thoatHtml(m.cau) + "</div>";
    h += '<div class="nho">' + L.thoatHtml(D.loai[m.loai] + " · " + D.chu_de[m.chu_de]) + "</div>";
    if (m.nghia) { h += '<div class="nghia nho">' + L.thoatHtml(m.nghia) + "</div>"; }
    if (m.ghi_chu) { h += '<div class="nho">Dị bản: ' + L.thoatHtml(m.ghi_chu) + "</div>"; }
    if (coLink) { h += '<div class="nho"><a href="doan.html?id=' + m.id + '">Đoán vế sau câu này</a></div>'; }
    return h;
  }

  function themLuaChon(sel, bang) {
    for (var k in bang) {
      if (bang.hasOwnProperty(k)) {
        var o = document.createElement("option");
        o.value = k; o.text = bang[k];
        sel.appendChild(o);
      }
    }
  }

  function veLai() {
    var kq = L.timKiem(ds, $("tukhoa").value, $("chude").value, $("loai").value);
    $("dem").innerHTML = kq.length + " câu";
    var h = "";
    for (var j = 0; j < kq.length; j++) { h += "<li>" + the(kq[j], true) + "</li>"; }
    $("ketqua").innerHTML = h;
  }

  $("homnay").innerHTML = the(L.cauHomNay(ds, L.ngayVietNam()), true);
  themLuaChon($("chude"), D.chu_de);
  themLuaChon($("loai"), D.loai);
  $("tukhoa").onkeyup = veLai;
  $("tukhoa").oninput = veLai;
  $("chude").onchange = veLai;
  $("loai").onchange = veLai;
  $("nguon").innerHTML = L.thoatHtml(D.ghi_chu_nguon);
  veLai();
})();
