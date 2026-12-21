// ===== LOJA JC LABS =====
// WHATSAPP: número com DDI e DDD, só números. PIX: chave Pix (vazio = a chave é passada no WhatsApp).
window.LOJA = {
  WHATSAPP: "5592993659288",
  PIX: "",
  PRODUTOS: [
    // preco: valor fixo em reais. faixa: preço que varia (combina no WhatsApp, não entra no total).
    { id: "curso_simples", nome: "Curso Simples", desc: "O básico pra criar teus vídeos e teu primeiro app.", emoji: "📘", tipo: "Curso", preco: 7.99 },
    { id: "curso_pro", nome: "Curso Pro", desc: "Tudo do Simples + vídeos virais e apps completos, passo a passo.", emoji: "👑", tipo: "Curso", preco: 20.99 },
    { id: "app_encomenda", nome: "App sob encomenda", desc: "Do app simples ao app top, com o teu nome, logo e cores.", emoji: "📱", tipo: "Serviço", faixa: "R$ 15 a 50" },
    { id: "video_encomenda", nome: "Vídeo sob encomenda", desc: "Animado, história, meme ou anúncio.", emoji: "🎬", tipo: "Serviço", faixa: "R$ 3 a 5" },
  ]
};
