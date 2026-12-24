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

// "Atualizado hoje às 13:27" (horário de Manaus)
(function () {
  var a = (window.JC || {}).ATUALIZADO || {};
  function quando(iso) {
    var d = new Date(iso), agora = new Date();
    var f = function (x, o) { return x.toLocaleString("pt-BR", Object.assign({ timeZone: "America/Manaus" }, o)); };
    var dia = function (x) { return f(x, { year: "numeric", month: "2-digit", day: "2-digit" }); };
    var hora = f(d, { hour: "2-digit", minute: "2-digit" });
    var ontem = new Date(agora.getTime() - 86400000);
    if (dia(d) === dia(agora)) return "hoje às " + hora;
    if (dia(d) === dia(ontem)) return "ontem às " + hora;
    return "em " + f(d, { day: "2-digit", month: "2-digit" }) + " às " + hora;
  }
  document.querySelectorAll("[data-atualizado]").forEach(function (e) {
    var i = a[e.getAttribute("data-atualizado")]; if (!i) return;
    e.textContent = "✅ Atualizado " + quando(i.em) + " · versão " + i.v;
  });
  document.querySelectorAll("[data-atualizado-curto]").forEach(function (e) {
    var i = a[e.getAttribute("data-atualizado-curto")]; if (!i) return;
    e.textContent = "v" + i.v + " · atualizado " + quando(i.em);
  });
})();

// O botão de baixar que fica preso embaixo some enquanto o principal tá na tela (não ficam dois encavalados)
(function () {
  var fixo = document.querySelector(".fixo"), principal = document.querySelector("main [data-baixar]");
  if (!fixo || !principal || !window.IntersectionObserver) return;
  fixo.style.transition = "opacity .2s";
  new IntersectionObserver(function (v) {
    var some = v[0].isIntersecting; fixo.style.opacity = some ? "0" : "1"; fixo.style.pointerEvents = some ? "none" : "";
  }, { threshold: 0.6 }).observe(principal);
})();
