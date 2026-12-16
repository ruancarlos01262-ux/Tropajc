/* PRO JC web (iPhone e PC) — navegação, sensi, famosos, treino, testes e HUD */
(function () {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const guarda = (k, v) => { try { localStorage.setItem("projc_" + k, JSON.stringify(v)); } catch (e) {} };
  const le = (k, d) => { try { const v = localStorage.getItem("projc_" + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  window.PJ = { $, $$, guarda, le };

  // ---------------- abertura + navegação
  setTimeout(() => { const a = $("#abertura"); if (a) { a.classList.add("some"); setTimeout(() => a.remove(), 600); } }, 1150);
  function vai(t) {
    if (!$(`[data-tela="${t}"]`)) return;
    $$(".tela").forEach(x => x.classList.toggle("ativa", x.dataset.tela === t));
    $$(".barra button").forEach(b => b.classList.toggle("sel", b.dataset.vai === t));
    window.scrollTo({ top: 0 }); if (location.hash !== "#" + t) history.replaceState(null, "", "#" + t);
    document.dispatchEvent(new CustomEvent("tela", { detail: t }));
  }
  window.PJ.vai = vai;
  document.addEventListener("click", e => { const b = e.target.closest("[data-vai]"); if (b) vai(b.dataset.vai); });
  const pelaHash = () => { const h = location.hash.slice(1); if (h) vai(h); };
  window.addEventListener("load", pelaHash); window.addEventListener("hashchange", pelaHash);

  // chips de escolha única
  $$(".chips").forEach(g => g.addEventListener("click", e => { const c = e.target.closest(".chip"); if (!c) return; $$(".chip", g).forEach(x => x.classList.remove("sel")); c.classList.add("sel"); }));
  const valChip = id => { const c = $(`#${id} .chip.sel`); return c ? c.dataset.v : null; };
  window.PJ.valChip = valChip;

  // sub-abas da sensi
  $$("[data-sub]").forEach(b => b.addEventListener("click", () => {
    $$("[data-sub]").forEach(x => x.classList.toggle("sel", x === b));
    $$("[data-subtela]").forEach(x => x.classList.toggle("oculto", x.dataset.subtela !== b.dataset.sub));
  }));

  // ---------------- SENSI
  // tela: { pol: polegadas, hz: 60|90|120|144 }
  window.PJ.calcSensi = function (tela, dedos, estilo, ajuste) {
    let g = 150 + (6.1 - tela.pol) * 14;
    if (tela.hz >= 120) g -= 8; else if (tela.hz >= 90) g -= 4;
    g += { 2: 10, 3: 0, 4: -6 }[dedos] || 0;
    g += { rush: 12, eq: 0, prec: -15 }[estilo] || 0;
    g += +ajuste || 0;
    const c = v => Math.max(1, Math.min(200, Math.round(v)));
    return { "Geral": c(g), "Ponto vermelho": c(g + 8), "Mira 2x": c(g - 4), "Mira 4x": c(g - 22), "Mira AWM": c(g * .45), "Olhadinha": c(g - 10) };
  };
  window.PJ.mostrarSensi = function (alvo, s, titulo) {
    alvo.classList.remove("oculto");
    const txt = Object.entries(s).map(([k, v]) => `${k}: ${v}`).join("\n");
    alvo.innerHTML = `<div class="passo"><span class="n">✓</span>${titulo || "Tua sensi"}</div>` +
      Object.entries(s).map(([k, v]) => `<div class="linha"><div class="t"><span>${k}</span><b>${v}</b></div><div class="barra-s"><i style="width:0" data-w="${v / 2}"></i></div></div>`).join("") +
      `<button class="btn" data-copiar>Copiar sensi</button><p class="dica">Coloca no jogo: Configurações → Sensibilidade. Joga 3 partidas antes de mexer de novo.</p>`;
    requestAnimationFrame(() => setTimeout(() => $$("i[data-w]", alvo).forEach(i => i.style.width = i.dataset.w + "%"), 30));
    $("[data-copiar]", alvo).onclick = e => { navigator.clipboard && navigator.clipboard.writeText("Sensi PRO JC\n" + txt); e.target.textContent = "Copiado ✓"; };
    guarda("sensi", s); alvo.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  // sensi divulgada de jogadores (fonte pública; valores mudam)
  const FAMOSOS = [
    { n: "Nobru", i: "NB", s: { "Geral": 128, "Ponto vermelho": 147, "Mira 2x": 157, "Mira 4x": 140 }, nota: "Valor que circula em 2026 (escala até 200). Outros sites mostram 91/100 de antes.", fonte: "https://www.mobilegamer.com.br/calculadora-sensibilidade-ff" },
    { n: "Two9", i: "T9", s: { "Geral": 94, "Ponto vermelho": 100 }, antiga: 1, nota: "Valor antigo, de quando a escala ia até 100. Pra escala nova, dobra os números.", fonte: "https://gametimes.com.br/melhores-configuracoes-de-sensibilidade-do-free-fire/" },
    { n: "Cerol", i: "CR", s: { "Geral": 45, "Ponto vermelho": 37, "Mira 2x": 70, "Mira 4x": 20, "Mira AWM": 3 }, antiga: 1, nota: "Valor antigo (escala até 100). Ele joga com sensi baixa, de precisão.", fonte: "https://gametimes.com.br/melhores-configuracoes-de-sensibilidade-do-free-fire/" },
  ];
  const lf = $("#listaFamosos");
  if (lf) {
    lf.innerHTML = FAMOSOS.map((f, k) => `<div class="card"><div class="famoso" data-f="${k}"><div class="av">${f.i}</div><div><b>${f.n}${f.antiga ? '<span class="tag">ESCALA ANTIGA</span>' : ""}</b><small>${f.nota}</small></div></div><div class="res-f oculto"></div><p class="dica"><a href="${f.fonte}" target="_blank" rel="noopener">Fonte</a></p></div>`).join("");
    lf.addEventListener("click", e => { const c = e.target.closest("[data-f]"); if (!c) return; const f = FAMOSOS[c.dataset.f]; const r = $(".res-f", c.parentNode); if (!r.classList.contains("oculto")) { r.classList.add("oculto"); return; } window.PJ.mostrarSensi(r, f.s, "Sensi do " + f.n); });
  }

  // ---------------- TREINO DE CAPA
  const cv = $("#jogo");
  if (cv) {
    const cx = cv.getContext("2d"), W = cv.width, H = cv.height;
    let cam = { x: 0, y: 0 }, alvos = [], pontos = 0, cabecas = 0, tiros = 0, fim = 0, rodando = false, flash = 0, last = 0, hits = [];
    const rec = () => le("recorde", 0); $("#recorde").textContent = rec();
    function novo() { const z = 0.6 + Math.random() * 0.8; return { x: cam.x + (Math.random() - .5) * 700, y: 60 + Math.random() * 200, v: (Math.random() < .5 ? -1 : 1) * (60 + Math.random() * 120), z, vivo: 1 }; }
    function inicia() { alvos = [novo(), novo(), novo(), novo()]; pontos = cabecas = tiros = 0; fim = performance.now() + 30000; rodando = true; $("#jogoTela").classList.add("oculto"); document.body.classList.add("jogando"); cv.scrollIntoView({ block: "center", behavior: "smooth" }); }
    $("#jogoIni").onclick = inicia;
    let toque = null;
    cv.parentNode.addEventListener("pointerdown", e => { if (e.target.id === "atirar") return; toque = { x: e.clientX, y: e.clientY }; });
    window.addEventListener("pointermove", e => { if (!toque) return; const k = W / cv.clientWidth * 1.15; cam.x += (e.clientX - toque.x) * k; cam.y += (e.clientY - toque.y) * k; cam.y = Math.max(-300, Math.min(300, cam.y)); toque = { x: e.clientX, y: e.clientY }; });
    window.addEventListener("pointerup", () => toque = null);
    $("#atirar").addEventListener("pointerdown", e => {
      e.preventDefault(); if (!rodando) return; tiros++; flash = 1;
      for (const a of alvos) {
        const sx = W / 2 + a.x - cam.x, sy = H / 2 + a.y - cam.y, s = a.z;
        const hx = sx, hy = sy - 150 * s, hr = 26 * s;
        if (Math.hypot(W / 2 - hx, H / 2 - hy) < hr) { pontos += 3; cabecas++; hits.push({ x: hx, y: hy, t: 1, txt: "CAPA!" }); Object.assign(a, novo()); return; }
        if (Math.abs(W / 2 - sx) < 34 * s && H / 2 > sy - 120 * s && H / 2 < sy + 40 * s) { pontos += 1; hits.push({ x: sx, y: sy - 60 * s, t: 1, txt: "+1" }); Object.assign(a, novo()); return; }
      }
      if (navigator.vibrate) navigator.vibrate(12);
    });
    function frame(t) {
      const dt = Math.min(.05, (t - last) / 1000 || 0); last = t;
      const g = cx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#2A1A22"); g.addColorStop(.55, "#4A2A1A"); g.addColorStop(1, "#1A120E");
      cx.fillStyle = g; cx.fillRect(0, 0, W, H);
      cx.save(); cx.translate(-cam.x * .3 % 240, -cam.y * .3);
      cx.fillStyle = "rgba(0,0,0,.35)"; for (let i = -2; i < 6; i++) cx.fillRect(i * 240, 420, 150, 500);
      cx.restore();
      cx.fillStyle = "#24170F"; cx.fillRect(0, H / 2 + 230 - cam.y, W, H);
      for (const a of alvos) {
        if (rodando) { a.x += a.v * dt; if (Math.abs(a.x - cam.x) > 520) a.v = -Math.sign(a.x - cam.x) * Math.abs(a.v); }
        const sx = W / 2 + a.x - cam.x, sy = H / 2 + a.y - cam.y, s = a.z;
        cx.fillStyle = "#1B1B22"; cx.fillRect(sx - 34 * s, sy - 120 * s, 68 * s, 160 * s);
        cx.fillStyle = "#FF6A1F"; cx.fillRect(sx - 34 * s, sy - 120 * s, 68 * s, 14 * s);
        cx.beginPath(); cx.arc(sx, sy - 150 * s, 26 * s, 0, 7); cx.fillStyle = "#E8B48A"; cx.fill();
      }
      cx.strokeStyle = "#fff"; cx.lineWidth = 4;
      [[-30, 0, -10, 0], [10, 0, 30, 0], [0, -30, 0, -10], [0, 10, 0, 30]].forEach(l => { cx.beginPath(); cx.moveTo(W / 2 + l[0], H / 2 + l[1]); cx.lineTo(W / 2 + l[2], H / 2 + l[3]); cx.stroke(); });
      cx.fillStyle = "#FF6A1F"; cx.beginPath(); cx.arc(W / 2, H / 2, 4, 0, 7); cx.fill();
      if (flash > 0) { cx.fillStyle = `rgba(255,200,120,${flash * .25})`; cx.fillRect(0, 0, W, H); flash -= dt * 6; }
      hits = hits.filter(h => (h.t -= dt) > 0);
      for (const h of hits) { cx.globalAlpha = h.t; cx.fillStyle = h.txt === "CAPA!" ? "#FFD23D" : "#fff"; cx.font = "900 44px system-ui"; cx.textAlign = "center"; cx.fillText(h.txt, h.x, h.y - (1 - h.t) * 60); cx.globalAlpha = 1; }
      cx.fillStyle = "rgba(0,0,0,.5)"; cx.fillRect(0, 0, W, 90);
      cx.fillStyle = "#fff"; cx.font = "900 40px system-ui"; cx.textAlign = "left"; cx.fillText(`${pontos} pts`, 24, 60);
      cx.textAlign = "right"; const r = rodando ? Math.max(0, (fim - t) / 1000) : 30; cx.fillStyle = r < 5 ? "#FF4D6D" : "#FF9B45"; cx.fillText(r.toFixed(1) + "s", W - 24, 60);
      if (rodando && t > fim) {
        rodando = false; const pr = tiros ? Math.round(cabecas * 100 / tiros) : 0;
        if (pontos > rec()) guarda("recorde", pontos);
        $("#jogoTit").textContent = pontos + " pontos"; $("#jogoSub").innerHTML = `${cabecas} capas · ${pr}% de capa nos tiros<br>Recorde: <i>${rec()}</i>`;
        $("#jogoIni").textContent = "Jogar de novo"; $("#jogoTela").classList.remove("oculto"); document.body.classList.remove("jogando");
      }
      requestAnimationFrame(frame);
    }
    requestAnimationFrame(frame);
  }

  // ---------------- TESTES
  const pb = $("#pingBtn");
  if (pb) pb.onclick = async () => {
    pb.disabled = true; $("#pingTxt").textContent = "Testando...";
    const urls = ["https://www.google.com/generate_204", "https://cloudflare.com/cdn-cgi/trace"];
    let melhor = 1e9;
    for (let i = 0; i < 6; i++) {
      const u = urls[i % 2] + "?r=" + Math.random(), t0 = performance.now();
      try { await fetch(u, { mode: "no-cors", cache: "no-store" }); const d = performance.now() - t0; if (i > 1) melhor = Math.min(melhor, d); } catch (e) {}
      $("#pingVal").textContent = melhor < 1e9 ? Math.round(melhor) : "...";
    }
    const v = Math.round(melhor);
    $("#pingTxt").textContent = melhor >= 1e9 ? "Sem internet?" : v < 60 ? "Ótimo pra jogar 🔥" : v < 110 ? "Dá pra jogar, mas pode oscilar" : "Ping alto: chega perto do roteador ou troca de rede";
    pb.disabled = false;
  };
  const ta = $("#toqueArea");
  if (ta) {
    let max = 0, ev = 0, t0 = performance.now();
    const desenha = e => {
      e.preventDefault(); ev++;
      $$("i", ta).forEach(x => x.remove()); const r = ta.getBoundingClientRect();
      [...e.touches].forEach(t => { const i = document.createElement("i"); i.style.left = (t.clientX - r.left) + "px"; i.style.top = (t.clientY - r.top) + "px"; ta.appendChild(i); });
      max = Math.max(max, e.touches.length); $("#tDedos").textContent = e.touches.length; $("#tMax").textContent = max;
      const agora = performance.now(); if (agora - t0 > 1000) { $("#tHz").textContent = Math.round(ev * 1000 / (agora - t0)); ev = 0; t0 = agora; }
    };
    ["touchstart", "touchmove", "touchend"].forEach(n => ta.addEventListener(n, desenha, { passive: false }));
  }
  const rf = $("#reflexo");
  if (rf) {
    let est = 0, t0 = 0, to, lista = [];
    rf.onclick = () => {
      if (est === 0) { est = 1; rf.className = "reflexo esperar"; rf.textContent = "Espera..."; to = setTimeout(() => { est = 2; rf.className = "reflexo ja"; rf.textContent = "TOCA!"; t0 = performance.now(); }, 1200 + Math.random() * 2500); }
      else if (est === 1) { clearTimeout(to); est = 0; rf.className = "reflexo"; rf.textContent = "Cedo demais! Toca pra tentar de novo"; }
      else { const d = Math.round(performance.now() - t0); lista.push(d); est = 0; rf.className = "reflexo"; const m = Math.round(lista.reduce((a, b) => a + b) / lista.length); rf.innerHTML = `${d} ms<br><small style="font-size:14px;font-weight:700">média ${m} ms · toca de novo</small>`; }
    };
  }

  // ---------------- HUD
  const HUDS = {
    2: { txt: "2 dedos: um polegar anda, o outro mira E atira. Bom pra começar, mas é mais difícil dar capa andando.", b: [["Andar", 140, 270, "E"], ["Atirar", 640, 250, "D"], ["Pular", 700, 150, "D"], ["Agachar", 560, 320, "D"], ["Gelo", 600, 130, "D"], ["Mira", 720, 300, "D"]] },
    3: { txt: "3 dedos: polegar esquerdo anda, indicador esquerdo ATIRA (em cima, à esquerda), polegar direito mira. O mais usado.", b: [["Andar", 140, 270, "E"], ["Atirar", 120, 80, "I"], ["Pular", 690, 230, "D"], ["Agachar", 620, 320, "D"], ["Gelo", 700, 130, "D"], ["Mira", 560, 250, "D"]] },
    4: { txt: "4 dedos: dois indicadores em cima (atirar e pular/gelo), polegares andam e miram. O mais rápido, precisa de treino.", b: [["Andar", 140, 270, "E"], ["Atirar", 130, 80, "I"], ["Gelo", 670, 80, "I2"], ["Pular", 740, 150, "I2"], ["Agachar", 620, 320, "D"], ["Mira", 600, 240, "D"]] },
  };
  const cores = { E: "#5CE1FF", D: "#FF6A1F", I: "#FFD166", I2: "#3DF5A0" };
  function hud(k) {
    const h = HUDS[k], s = $("#hudSvg"); if (!s) return;
    s.innerHTML = `<rect x="4" y="4" width="792" height="372" rx="40" fill="#0B0A0D" stroke="#26242B" stroke-width="3"/>` +
      h.b.map(([n, x, y, d]) => `<circle cx="${x}" cy="${y}" r="${n === "Andar" ? 70 : 38}" fill="${cores[d]}22" stroke="${cores[d]}" stroke-width="3"/><text x="${x}" y="${y + 6}" fill="#F5F2EF" font-size="22" font-weight="800" text-anchor="middle">${n}</text>`).join("");
    $("#hudTxt").innerHTML = h.txt + '<br><small style="color:#5CE1FF">● polegar esquerdo</small> · <small style="color:#FF6A1F">● polegar direito</small> · <small style="color:#FFD166">● indicador esq.</small> · <small style="color:#3DF5A0">● indicador dir.</small>';
  }
  $$("[data-hud]").forEach(b => b.addEventListener("click", () => { $$("[data-hud]").forEach(x => x.classList.toggle("sel", x === b)); hud(b.dataset.hud); }));
  hud(3);

  // ---------------- guia genérico
  window.PJ.guia = function (itens) {
    const g = $("#guiaLista"); if (!g) return;
    g.innerHTML = itens.map((it, k) => `<div class="card"><div class="passo"><span class="n">${k + 1}</span>${it.t}</div><p class="fraco">${it.p}</p>${it.c ? `<div class="acoes"><span>${it.c}</span></div>` : ""}</div>`).join("");
  };
})();
