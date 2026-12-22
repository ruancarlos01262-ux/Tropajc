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

  /** itens: ["curso_pro"], somaCentavos: preço cheio. Tira de 1 a 49 centavos pra este pedido ter um valor só dele. */
  async function criar(nome, itens, somaCentavos) {
    const id = novoId(), valor = somaCentavos - 1 - sorte(49), nomeDoc = `${RAIZ}/pedidos/${id}`;
    const r = await comTempo(`${BASE}${RAIZ}:commit`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ writes: [{
      update: { name: nomeDoc, fields: { nome: { stringValue: nome.slice(0, 80) }, itens: { arrayValue: { values: itens.map((i) => ({ stringValue: i })) } }, valor: { integerValue: String(valor) }, status: { stringValue: "aguardando" } } },
      updateTransforms: [{ fieldPath: "criado", setToServerValue: "REQUEST_TIME" }], currentDocument: { exists: false } }] }) });
    if (!r.ok) throw new Error("pedido " + r.status);
    return { id, valor, itens, criado: Date.now() };
  }
  async function consultar(id) {
    const r = await comTempo(`${BASE}${RAIZ}/pedidos/${id}`); if (!r.ok) throw new Error("consulta " + r.status);
    const f = (await r.json()).fields || {};
    return { status: f.status?.stringValue, nome: f.nome?.stringValue || "", valor: +(f.valor?.integerValue || 0), itens: (f.itens?.arrayValue?.values || []).map((v) => v.stringValue), criado: Date.parse(f.criado?.timestampValue) || Date.now(), entrega: (f.entrega?.arrayValue?.values || []).map((v) => ({ nome: v.mapValue?.fields?.nome?.stringValue || "", link: v.mapValue?.fields?.link?.stringValue || "" })) };
  }
  window.PixAuto = { copiaECola, criar, consultar };
})();
