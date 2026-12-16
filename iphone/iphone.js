(function () {
  const { $, valChip, calcSensi, mostrarSensi, guia, le } = window.PJ;
  // modelo → tela (polegadas) e taxa máxima
  const M = [
    ["iPhone SE (2ª/3ª geração)", 4.7, 60], ["iPhone 8", 4.7, 60], ["iPhone 8 Plus", 5.5, 60], ["iPhone X / XS", 5.8, 60], ["iPhone XR", 6.1, 60], ["iPhone XS Max", 6.5, 60],
    ["iPhone 11", 6.1, 60], ["iPhone 11 Pro", 5.8, 60], ["iPhone 11 Pro Max", 6.5, 60],
    ["iPhone 12 mini", 5.4, 60], ["iPhone 12 / 12 Pro", 6.1, 60], ["iPhone 12 Pro Max", 6.7, 60],
    ["iPhone 13 mini", 5.4, 60], ["iPhone 13", 6.1, 60], ["iPhone 13 Pro", 6.1, 120], ["iPhone 13 Pro Max", 6.7, 120],
    ["iPhone 14", 6.1, 60], ["iPhone 14 Plus", 6.7, 60], ["iPhone 14 Pro", 6.1, 120], ["iPhone 14 Pro Max", 6.7, 120],
    ["iPhone 15", 6.1, 60], ["iPhone 15 Plus", 6.7, 60], ["iPhone 15 Pro", 6.1, 120], ["iPhone 15 Pro Max", 6.7, 120],
    ["iPhone 16 / 16e", 6.1, 60], ["iPhone 16 Plus", 6.7, 60], ["iPhone 16 Pro", 6.3, 120], ["iPhone 16 Pro Max", 6.9, 120],
    ["iPhone 17", 6.3, 120], ["iPhone Air", 6.5, 120], ["iPhone 17 Pro", 6.3, 120], ["iPhone 17 Pro Max", 6.9, 120],
  ];
  const sel = $("#modelo");
  sel.innerHTML = M.map((m, i) => `<option value="${i}">${m[0]}</option>`).join("");
  // chute pelo tamanho da tela
  const larg = Math.min(screen.width, screen.height), alt = Math.max(screen.width, screen.height);
  const palpite = { "375x667": 0, "414x736": 2, "375x812": 3, "414x896": 4, "390x844": 13, "428x926": 15, "393x852": 20, "430x932": 21, "402x874": 26, "440x956": 27, "360x780": 12 }[`${larg}x${alt}`];
  sel.value = le("modelo", palpite != null ? palpite : 20);
  const info = () => { const m = M[sel.value]; $("#modeloInfo").textContent = `Tela de ${m[1]}" · ${m[2]} Hz${m[2] >= 120 ? " (ProMotion)" : ""}`; };
  sel.onchange = () => { info(); window.PJ.guarda("modelo", sel.value); }; info();
  $("#gerar").onclick = () => { const m = M[sel.value]; mostrarSensi($("#resSensi"), calcSensi({ pol: m[1], hz: m[2] }, +valChip("dedos"), valChip("estilo"), valChip("ajuste")), "Sensi pro " + m[0]); };

  // aviso pra instalar (só no Safari fora do modo app)
  const app = navigator.standalone || matchMedia("(display-mode: standalone)").matches;
  if (!app && /iPhone|iPad|iPod/.test(navigator.userAgent)) $("#instalar").classList.remove("oculto");

  guia([
    { t: "Libera os 120 Hz (iPhone Pro)", p: "No iPhone 13 Pro em diante, a Apple pode segurar a tela em 60 Hz. Desliga a opção que limita.", c: "Ajustes → Acessibilidade → Movimento → Limitar Taxa de Quadros → DESLIGADO" },
    { t: "Desliga o Modo Pouca Energia", p: "Ele diminui o desempenho do processador e trava a tela em 60 Hz.", c: "Ajustes → Bateria → Modo Pouca Energia → DESLIGADO" },
    { t: "Brilho fixo", p: "O brilho automático escurece a tela no meio da partida.", c: "Ajustes → Acessibilidade → Tela e Tamanho do Texto → Brilho Automático → DESLIGADO" },
    { t: "Sem atualização em segundo plano", p: "Apps atualizando escondidos roubam internet e processador.", c: "Ajustes → Geral → Atualização em 2º Plano → DESLIGADO (ou só Wi-Fi)" },
    { t: "Downloads automáticos desligados", p: "Evita a App Store baixar atualização no meio do jogo.", c: "Ajustes → App Store → Atualizações de Apps → DESLIGADO" },
    { t: "Reduz animações do sistema", p: "Deixa abrir e fechar apps mais rápido.", c: "Ajustes → Acessibilidade → Movimento → Reduzir Movimento → LIGADO" },
    { t: "Toque mais rápido", p: "Diminui a demora do toque longo (bom pra quem usa olhadinha e gelo segurando).", c: "Ajustes → Acessibilidade → Toque → Toque Háptico → Rápido" },
    { t: "Espaço livre", p: "iPhone com menos de 5 GB livres fica lento. Apaga vídeos e apps que não usa.", c: "Ajustes → Geral → Armazenamento do iPhone" },
    { t: "Celular frio", p: "Quente, o iPhone diminui a velocidade sozinho. Tira a capinha, não joga carregando e fecha os outros apps antes.", c: "Deslizar de baixo pra cima e segurar → fechar os apps abertos" },
    { t: "Wi-Fi 5 GHz", p: "Se teu roteador tem duas redes, conecta na de 5 GHz (normalmente termina com “5G”). Perto do roteador o ping cai.", c: "Ajustes → Wi-Fi" },
  ]);
})();
