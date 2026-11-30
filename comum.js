// Download travado/liberado + aviso de navegador do Instagram/TikTok
(function () {
  var cfg = window.JC || { LIBERADO: true };
  document.querySelectorAll("[data-baixar]").forEach(function (a) {
    if (!cfg.LIBERADO) {
      a.classList.add("travado"); a.removeAttribute("href"); a.removeAttribute("download");
      a.textContent = cfg.MSG_TRAVADO;
      var r = a.nextElementSibling; if (r && r.classList.contains("reserva")) r.style.display = "none";
    }
  });
  document.querySelectorAll("[data-so-travado]").forEach(function (e) { e.style.display = cfg.LIBERADO ? "none" : ""; });
  var ua = navigator.userAgent || "";
  if (/Instagram|FBAN|FBAV|FB_IAB|musical_ly|TikTok|BytedanceWebview/i.test(ua)) {
    var box = document.querySelector(".inapp"); if (box) box.style.display = "block";
    var url = location.href.replace(/^https?:\/\//, "");
    var chrome = /Android/i.test(ua) ? "intent://" + url + "#Intent;scheme=https;package=com.android.chrome;end" : location.href;
    document.querySelectorAll(".abrir-chrome").forEach(function (a) { a.href = chrome; });
    if (cfg.LIBERADO) document.querySelectorAll("[data-baixar]").forEach(function (a) { a.addEventListener("click", function (e) { e.preventDefault(); location.href = chrome; }); });
  }
})();
