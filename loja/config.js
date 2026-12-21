// ===== LOJA JC LABS — o JC preenche aqui =====
// Número do WhatsApp com DDI e DDD, só números (ex.: 5511999999999). Vazio = botão de finalizar avisa que falta.
window.LOJA = {
  WHATSAPP: "",
  PIX: "",            // chave Pix que aparece pro cliente depois de finalizar
  PRODUTOS: [
    // preco: número em reais (ex.: 19.9). null = ainda sem preço (aparece "Em breve" e não entra no carrinho).
    { id: "projc_vip",  nome: "PRO JC — VIP",            desc: "Todas as funções liberadas no PRO JC.",            emoji: "⚡", tipo: "App",   preco: null },
    { id: "raiz_vip",   nome: "PRO JC RAIZ — VIP",       desc: "Todas as funções do RAIZ (Modo Batata e mais).",  emoji: "🔥", tipo: "App",   preco: null },
    { id: "app_pers",   nome: "App personalizado",       desc: "Teu próprio app com teu nome, logo e cores.",      emoji: "🛠️", tipo: "Serviço", preco: null },
    { id: "curso_1",    nome: "Curso (nome do curso)",   desc: "Descrição do curso.",                               emoji: "🎓", tipo: "Curso", preco: null },
  ]
};
