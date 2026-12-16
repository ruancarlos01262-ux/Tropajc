(function () {
  const { $, $$, valChip, calcSensi, mostrarSensi, guarda, le } = window.PJ;
  let C = null;            // conexão ADB
  const estado = le("pc_estado", {});
  const log = t => { const l = $("#log"); l.textContent += "\n" + t; l.scrollTop = 1e9; };
  const sh = async c => { if (!C) throw new Error("desconectado"); return (await C.sh(c)).trim(); };
  const jogo = () => valChip("jogoSel");

  if (!window.JCADB || !JCADB.suportado()) { $("#semSuporte").classList.remove("oculto"); $("#conectar").disabled = true; }

  function ui() {
    const on = !!C;
    $("#ponto").classList.toggle("on", on);
    $("#statusTxt").textContent = on ? "Celular conectado" : "Celular desconectado";
    $("#conectar").classList.toggle("oculto", on); $("#desconectar").classList.toggle("oculto", !on);
    $("#precisaConectar").classList.toggle("oculto", on);
    $$("#funcs button").forEach(b => { b.disabled = !on; const f = b.dataset.f; if (f !== "liberar") { b.classList.toggle("on", !!estado[f]); b.textContent = estado[f] ? "Desligar" : "Ativar"; } });
    $("#larg").disabled = $("#aplicarLarg").disabled = !on;
  }

  $("#conectar").onclick = async () => {
    const b = $("#conectar"); b.disabled = true; b.textContent = "Olha o celular e toca em Permitir...";
    try {
      C = await JCADB.conectar();
      C.perdeu.then(() => { C = null; ui(); log("Celular desconectado."); });
      const [modelo, marca, andr] = (await sh("getprop ro.product.model; getprop ro.product.manufacturer; getprop ro.build.version.release")).split("\n");
      $("#aparelho").textContent = `${(marca || "").toUpperCase()} ${modelo} · Android ${andr}`;
      log("Conectado: " + modelo); await lerTela(); ui();
    } catch (e) {
      const m = String(e && e.message || e);
      log("Erro: " + m);
      alert(/busy|ocupad|claim/i.test(m) ? "O celular está ocupado por outro programa de ADB no PC. Fecha ele e tenta de novo." :
            /nenhum|No device/i.test(m) ? "Nenhum celular escolhido. Confere o cabo e a Depuração USB." : "Não conectou: " + m);
    }
    b.disabled = false; b.textContent = "Conectar celular"; ui();
  };
  $("#desconectar").onclick = async () => { try { await C.fechar(); } catch (e) {} C = null; ui(); };

  // ---------- tela / largura mínima
  let fis = null, dpOriginal = null;
  async function lerTela() {
    const sz = await sh("wm size"), dn = await sh("wm density");
    const m = sz.match(/Physical size: (\d+)x(\d+)/), o = sz.match(/Override size: (\d+)x(\d+)/);
    const d0 = +(dn.match(/Physical density: (\d+)/) || [])[1], d1 = +((dn.match(/Override density: (\d+)/) || [])[1] || d0);
    if (!m) return;
    const w = o ? Math.min(+o[1], +o[2]) : Math.min(+m[1], +m[2]); fis = { menor: w, d0 };
    const dp = Math.round(w * 160 / d1); dpOriginal = dp;
    const max = Math.round(w * 160 / Math.max(120, d0 * .45));
    $("#larg").max = Math.min(900, max); $("#larg").min = Math.max(300, Math.round(w * 160 / (d0 * 1.4))); $("#larg").value = dp; $("#largVal").textContent = dp + " dp";
    // sensi: polegadas pela densidade física
    const H = Math.max(+m[1], +m[2]), pol = Math.sqrt(w * w + H * H) / d0 * 0.82;
    const hz = +(await sh("dumpsys display | grep -oE 'fps=[0-9.]+' | sort -t= -k2 -n | tail -1 | cut -d= -f2").catch(() => 60)) || 60;
    $("#pol").value = Math.max(5, Math.min(7.2, pol)).toFixed(1); $("#polVal").textContent = $("#pol").value;
    const hzc = [144, 120, 90, 60].find(h => hz >= h - 2) || 60; $$("#hz .chip").forEach(c => c.classList.toggle("sel", +c.dataset.v === hzc));
    $("#celInfo").textContent = `Lido do celular: tela de ~${$("#pol").value}" e ${Math.round(hz)} Hz.`;
  }
  $("#larg").oninput = e => $("#largVal").textContent = e.target.value + " dp";
  let tim = null;
  $("#aplicarLarg").onclick = async () => {
    if (!fis) return; const dp = +$("#larg").value, dens = Math.round(fis.menor * 160 / dp);
    const antes = await sh("wm density"); const volta = +((antes.match(/Override density: (\d+)/) || [])[1] || 0);
    await sh("wm density " + dens); log(`Largura ${dp} dp (densidade ${dens})`);
    let s = 15; $("#manter").classList.remove("oculto"); $("#manterSeg").textContent = s;
    clearInterval(tim); tim = setInterval(async () => {
      s--; $("#manterSeg").textContent = s;
      if (s <= 0) { clearInterval(tim); $("#manter").classList.add("oculto"); await sh(volta ? "wm density " + volta : "wm density reset"); log("Não confirmou: voltou como estava."); lerTela(); }
    }, 1000);
  };
  $("#manterSim").onclick = () => { clearInterval(tim); $("#manter").classList.add("oculto"); log("Largura mantida ✓"); };
  $("#fabricaLarg").onclick = async () => { if (!C) return; await sh("wm density reset"); log("Largura de fábrica."); lerTela(); };

  // ---------- funções liga/desliga
  const F = {
    async massinha(on) {
      const n = valChip("nivel"), p = "com.dts.freefireth,com.dts.freefiremax";
      if (on) {
        await sh(`settings put global angle_gl_driver_selection_pkgs ${p}; settings put global angle_gl_driver_selection_values angle,angle; setprop debug.angle.feature_overrides_enabled forceTextureLodOffset${n}`);
        const tem = await sh("getprop ro.gfx.angle.supported; ls /system/lib64 /vendor/lib64 2>/dev/null | grep -ic angle; pm list packages -a 2>/dev/null | grep -ic angle");
        const ok = tem.split("\n").some(l => l === "true" || (+l > 0));
        return ok ? "Massinha ativada. Fecha o jogo e abre de novo." : "Ativada, mas o teste não achou o ANGLE neste celular. Se não mudar no jogo, use o PRO JC RAIZ (Modo Batata).";
      }
      await sh("settings delete global angle_gl_driver_selection_pkgs; settings delete global angle_gl_driver_selection_values; setprop debug.angle.feature_overrides_enabled ''");
      return "Massinha desligada.";
    },
    async foco(on) {
      if (on) {
        estado.anim = (await sh("settings get global window_animation_scale; settings get global transition_animation_scale; settings get global animator_duration_scale")).split("\n");
        const manter = [jogo(), "com.dts.freefireth", "com.dts.freefiremax", "com.android.systemui", "android", "com.prowr.v3", "com.jclabs.raiz"];
        const abertos = (await sh("dumpsys activity recents | grep 'realActivity' | sed 's/.*=//;s/\\/.*//'")).split("\n").map(x => x.trim()).filter(x => x && !manter.includes(x) && !/launcher|inputmethod|keyboard/.test(x));
        for (const a of [...new Set(abertos)].slice(0, 25)) await sh("am force-stop " + a).catch(() => {});
        for (const c of ["am kill-all", "settings put global window_animation_scale 0", "settings put global transition_animation_scale 0", "settings put global animator_duration_scale 0", "settings put global low_power 0",
          "cmd power set-fixed-performance-mode-enabled true", `cmd game mode performance ${jogo()}`]) await sh(c + " 2>/dev/null").catch(() => {});
        return `Modo Foco ligado: ${abertos.length} apps fechados.`;
      }
      const a = estado.anim || ["1", "1", "1"]; const v = k => (a[k] && a[k] !== "null") ? a[k] : "1";
      for (const c of [`settings put global window_animation_scale ${v(0)}`, `settings put global transition_animation_scale ${v(1)}`, `settings put global animator_duration_scale ${v(2)}`,
        "cmd power set-fixed-performance-mode-enabled false", `cmd game mode standard ${jogo()}`]) await sh(c + " 2>/dev/null").catch(() => {});
      return "Modo Foco desligado.";
    },
    async fps(on) {
      const r = await sh(`service call SurfaceFlinger 1034 i32 ${on ? 1 : 0}`);
      return /Parcel/.test(r) ? (on ? "FPS do sistema ligado (canto da tela)." : "FPS do sistema desligado.") : "Este celular não deixou mostrar o FPS do sistema.";
    },
    async hz(on) {
      if (on) {
        const hz = Math.round(+(await sh("dumpsys display | grep -oE 'fps=[0-9.]+' | sort -t= -k2 -n | tail -1 | cut -d= -f2")) || 60);
        await sh(`settings put system peak_refresh_rate ${hz}.0; settings put system min_refresh_rate ${hz}.0`); return `Tela travada em ${hz} Hz.`;
      }
      await sh("settings delete system min_refresh_rate; settings delete system peak_refresh_rate"); return "Taxa de atualização de volta ao normal.";
    },
    async dnd(on) { await sh(`cmd notification set_dnd ${on ? "priority" : "off"}`); return on ? "Não Perturbe ligado." : "Não Perturbe desligado."; },
    async dns(on) {
      if (on) await sh("settings put global private_dns_specifier one.one.one.one; settings put global private_dns_mode hostname");
      else await sh("settings put global private_dns_mode opportunistic; settings delete global private_dns_specifier");
      return on ? "DNS rápido ligado." : "DNS de volta ao automático.";
    },
    async liberar() {
      let n = 0;
      for (const p of ["com.prowr.v3", "com.jclabs.raiz"]) {
        if (!(await sh(`pm path ${p}`)).includes("package:")) continue; n++;
        for (const c of [`appops set ${p} SYSTEM_ALERT_WINDOW allow`, `appops set ${p} WRITE_SETTINGS allow`, `appops set ${p} GET_USAGE_STATS allow`, `appops set ${p} RUN_ANY_IN_BACKGROUND allow`,
          `appops set ${p} RUN_IN_BACKGROUND allow`, `cmd deviceidle whitelist +${p}`, `am set-standby-bucket ${p} active`, `pm grant ${p} android.permission.POST_NOTIFICATIONS`, `pm grant ${p} android.permission.WRITE_SECURE_SETTINGS`]) await sh(c + " 2>/dev/null").catch(() => {});
      }
      return n ? `Liberado (${n} app${n > 1 ? "s" : ""}): permissões dadas e fora da economia de bateria. O menu flutuante e o FPS não morrem mais.` : "Nem o PRO JC nem o RAIZ estão instalados neste celular.";
    },
  };
  $("#funcs").addEventListener("click", async e => {
    const b = e.target.closest("button[data-f]"); if (!b || !C) return;
    const f = b.dataset.f, ligar = f === "liberar" ? true : !estado[f];
    b.disabled = true; b.textContent = "...";
    try { const msg = await F[f](ligar); if (f !== "liberar") estado[f] = ligar; guarda("pc_estado", estado); log("✓ " + msg); }
    catch (err) { log("✗ " + (err.message || err)); }
    b.disabled = false; ui(); if (f === "liberar") b.textContent = "Liberado ✓";
  });
  $("#normal").onclick = async () => {
    if (!C) return;
    for (const f of ["massinha", "foco", "fps", "hz", "dnd", "dns"]) { try { log("✓ " + await F[f](false)); } catch (e) {} estado[f] = false; }
    await sh("wm density reset").catch(() => {}); guarda("pc_estado", estado); log("Tudo de volta ao normal."); lerTela(); ui();
  };

  // ---------- terminal
  const saida = $("#saida");
  async function rodar(c) {
    if (!c) return; if (!C) { saida.textContent += "\nConecta o celular primeiro."; return; }
    saida.textContent += "\n$ " + c;
    try { const r = await sh(c + " 2>&1"); saida.textContent += "\n" + (r || "(ok)"); } catch (e) { saida.textContent += "\nerro: " + e.message; }
    saida.scrollTop = 1e9;
    if (/^wm (size|density) \S/.test(c) && !/reset/.test(c)) { if (!confirm("Ficou bom? Cancelar volta a tela ao normal.")) { await sh(c.startsWith("wm size") ? "wm size reset" : "wm density reset"); saida.textContent += "\n(voltou ao normal)"; } }
  }
  $("#rodar").onclick = () => { rodar($("#cmd").value.trim()); $("#cmd").value = ""; };
  $("#cmd").onkeydown = e => { if (e.key === "Enter") $("#rodar").click(); };
  $("#prontos").addEventListener("click", e => { const c = e.target.closest("[data-c]"); if (c) rodar(c.dataset.c); });

  // ---------- sensi
  $("#pol").oninput = e => $("#polVal").textContent = e.target.value;
  $("#gerar").onclick = () => mostrarSensi($("#resSensi"), calcSensi({ pol: +$("#pol").value, hz: +valChip("hz") }, +valChip("dedos"), valChip("estilo"), valChip("ajuste")));

  ui();
})();
