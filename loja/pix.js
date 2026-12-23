// Pix automático da loja: cria o pedido, mostra o Pix com o valor exato e espera a confirmação (o Console do JC confirma).
// Se qualquer parte falhar, a loja volta sozinha pro jeito antigo: pedido pelo WhatsApp.
(() => {
  const BASE = window.LOJA_API || "https://firestore.googleapis.com/v1/";
  const RAIZ = "projects/pro-cb5f0/databases/(default)/documents";
  const campo = (id, v) => id + String(v.length).padStart(2, "0") + v;
  function crc(s) { let c = 0xffff; for (const ch of s) { c ^= ch.charCodeAt(0) << 8; for (let i = 0; i < 8; i++) c = c & 0x8000 ? ((c << 1) ^ 0x1021) & 0xffff : (c << 1) & 0xffff; } return c.toString(16).toUpperCase().padStart(4, "0"); }
  /** Pix copia e cola (BR Code do Banco Central) com o valor já preenchido. */
  function copiaECola(chave, centavos, nome = "JC LABS", cidade = "BRASIL") {
    const s = campo("00", "01") + campo("26", campo("00", "br.gov.bcb.pix") + campo("01", chave)) + campo("52", "0000") + campo("53", "986") +
      campo("54", (centavos / 100).toFixed(2)) + campo("58", "BR") + campo("59", nome) + campo("60", cidade) + campo("62", campo("05", "***")) + "6304";
    return s + crc(s);
  }
  const sorte = (n) => crypto.getRandomValues(new Uint32Array(1))[0] % n;
  function novoId() { const a = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"; return Array.from({ length: 24 }, () => a[sorte(a.length)]).join(""); }
  const comTempo = (url, o = {}, ms = 12000) => { const c = new AbortController(); const t = setTimeout(() => c.abort(), ms); return fetch(url, { ...o, signal: c.signal }).finally(() => clearTimeout(t)); };
  const gravar = (writes, ms) => comTempo(`${BASE}${RAIZ}:commit`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ writes }) }, ms);

  const novo = (id, nome, itens, valor) => ({
    update: { name: `${RAIZ}/pedidos/${id}`, fields: { nome: { stringValue: nome.slice(0, 80) }, itens: { arrayValue: { values: itens.map((i) => ({ stringValue: i })) } }, valor: { integerValue: String(valor) }, status: { stringValue: "aguardando" } } },
    updateTransforms: [{ fieldPath: "criado", setToServerValue: "REQUEST_TIME" }], currentDocument: { exists: false } });
  /** Papel que guarda o valor por uma hora cheia. O código é sempre o mesmo pra mesma hora e valor: se já existe, o valor está em uso. */
  const vaga = (valor, hora) => novo(("VAGA" + String(valor).padStart(6, "0") + String(hora).padStart(8, "0")).padEnd(24, "0"), "vaga", ["vaga"], 99999);

  /** itens: ["curso_pro"], somaCentavos: preço cheio. Tira de 1 a 49 centavos pra este pedido ter um valor só dele. */
  async function criar(nome, itens, somaCentavos) {
    const id = novoId(), usados = new Set(), hora = Math.floor(Date.now() / 3600000);
    // Tenta até 8 valores com reserva (esta hora e a próxima, porque o Pix vale 1 hora). Pedido e reserva entram juntos ou nenhum entra.
    for (let n = 0; n < 9; n++) {
      let tira; do tira = 1 + sorte(49); while (usados.has(tira)); usados.add(tira);
      const valor = somaCentavos - tira, pedido = novo(id, nome, itens, valor);
      const r = await gravar(n < 8 ? [pedido, vaga(valor, hora), vaga(valor, hora + 1)] : [pedido]);   // na última vai sem reserva: melhor vender que travar
      if (r.ok) return { id, valor, itens, criado: Date.now() };
      if (![400, 403, 409].includes(r.status) || n === 8) throw new Error("pedido " + r.status);
    }
  }
  async function ler(caminho) { const r = await comTempo(`${BASE}${RAIZ}/${caminho}`); if (!r.ok) throw new Error("consulta " + r.status); return (await r.json()).fields || {}; }
  async function consultar(id) {
    const f = await ler("pedidos/" + id);
    return { status: f.status?.stringValue, nome: f.nome?.stringValue || "", valor: +(f.valor?.integerValue || 0), itens: (f.itens?.arrayValue?.values || []).map((v) => v.stringValue), criado: Date.parse(f.criado?.timestampValue) || Date.now(), entrega: (f.entrega?.arrayValue?.values || []).map((v) => ({ nome: v.mapValue?.fields?.nome?.stringValue || "", link: v.mapValue?.fields?.link?.stringValue || "" })) };
  }
  /** O Console avisa que está vivo em avisos/loja. sozinho: true = confirma na hora, false = o JC confere na mão, null = não dá pra saber. */
  async function situacao() {
    try {
      const f = await ler("avisos/loja"), visto = Date.parse(f.visto?.timestampValue);
      return { sozinho: visto ? f.auto?.booleanValue !== false && Date.now() - visto < 50 * 60000 : null, celulares: +(f.celulares?.integerValue || 0) };
    } catch (e) { return { sozinho: null, celulares: 0 }; }
  }
  /** Só avaliações reais, mandadas de dentro dos apps, que o JC marcou como públicas no Console. */
  async function avaliacoes() {
    try {
      const r = await comTempo(`${BASE}${RAIZ}:runQuery`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ structuredQuery: { from: [{ collectionId: "feedback" }], where: { fieldFilter: { field: { fieldPath: "publico" }, op: "EQUAL", value: { booleanValue: true } } }, limit: 30 } }) });
      if (!r.ok) return [];
      return (await r.json()).filter((x) => x.document).map((x) => x.document.fields).map((f) => ({ estrelas: +(f.estrelas?.integerValue || 0), texto: f.texto?.stringValue || "", nome: f.nome?.stringValue || "", app: f.app?.stringValue || "", criado: Date.parse(f.criado?.timestampValue) || 0 })).filter((f) => f.texto.trim().length > 3).sort((a, b) => b.criado - a.criado);
    } catch (e) { return []; }
  }
  /** Conta a visita: só soma 1 no dia, sem dado da pessoa. Quem chama garante 1 vez por dia por celular (o Firebase é o grátis). */
  function visita(primeira) {
    const dia = new Intl.DateTimeFormat("en-CA", { timeZone: "America/Sao_Paulo" }).format(new Date()), soma = (c) => ({ fieldPath: c, increment: { integerValue: "1" } });
    return gravar([{ transform: { document: `${RAIZ}/apps/loja/dias/${dia}`, fieldTransforms: primeira ? [soma("aberturas"), soma("novos")] : [soma("aberturas")] } }]).then((r) => r.ok).catch(() => false);
  }
  window.PixAuto = { copiaECola, criar, consultar, situacao, avaliacoes, visita };
})();
