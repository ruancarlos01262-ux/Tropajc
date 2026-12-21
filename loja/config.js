// ===== LOJA JC LABS — dados da loja =====
// WHATSAPP: número com DDI e DDD, só números. PIX: chave Pix (vazio = a chave é passada no WhatsApp).
window.LOJA = {
  NOME: "JC Labs Store",
  WHATSAPP: "5592993659288",
  PIX: "",
  INSTAGRAM: "tropajcff",
  // tipo: "Apps grátis" | "Cursos" | "Serviços"
  // preco: valor fixo. faixa: preço que varia (combina no WhatsApp). gratis: true = baixa direto (link).
  PRODUTOS: [
    { id: "projc", nome: "PRO JC", tipo: "Apps grátis", gratis: true, link: "../projc/", img: "../logo.png", selo: "PRINCIPAL",
      resumo: "Gráfico de massinha, FPS e Hz no máximo.",
      desc: "O app principal da JC Labs. Ajusta o celular pra deixar o Free Fire mais leve e fluido, usando opções do próprio Android. Não mexe em nenhum arquivo do jogo.",
      itens: ["Gráfico de massinha (textura leve)", "Modo Foco automático ao abrir o jogo", "Menu flutuante com FPS ao vivo", "Gerador de sensi pelo teu celular", "Voltar tudo ao normal num toque"] },
    { id: "raiz", nome: "PRO JC RAIZ", tipo: "Apps grátis", gratis: true, link: "../raiz/", img: "../raiz/icone.png", selo: "CELULAR FRACO",
      resumo: "Pra celular que não pega a massinha.",
      desc: "Feito pra celular mais simples. O Modo Batata alivia o jogo sem estragar a imagem, e o Modo Foco libera memória enquanto tu joga.",
      itens: ["Modo Batata (resolução mais leve)", "Modo Foco automático", "Contador de FPS no topo da tela", "Mira fixa e sensi gerada"] },
    { id: "curso_simples", nome: "Curso Simples", tipo: "Cursos", preco: 7.99, emoji: "📘", selo: "PRÉ-VENDA",
      resumo: "O básico pra criar teus vídeos e teu primeiro app.",
      desc: "Os métodos que a JC Labs usa no dia a dia, com IA paga e com ferramentas grátis. Pra quem nunca fez nada: começa do zero, com comandos pra copiar e colar.",
      itens: ["Passo a passo pra criar vídeos, apps e jogos", "IA paga e grátis (Claude Code e ferramentas gratuitas)", "Prompts prontos pra colar na tua IA", "Conectores: quais usar e como ligar", "Como transformar em trabalho"] },
    { id: "curso_pro", nome: "Curso Pro", tipo: "Cursos", preco: 20.99, emoji: "👑", selo: "COMPLETO · 13 MÓDULOS",
      resumo: "Tudo do Simples + vídeos virais e apps completos.",
      desc: "O método completo da JC Labs, do primeiro prompt até vender teu trabalho. Cada método tem duas versões: com ferramentas pagas e com grátis.",
      itens: ["A base da IA e prompts que funcionam", "Claude Code do zero", "GitHub: projetos, site grátis e hospedagem", "Vídeo completo: roteiro viral, voz, animação 2D/3D e legenda", "Apps Android do zero ao link de download", "Jogos 3D e mobile com atualização automática", "Automação, páginas de venda e postagem automática", "Negócio: portfólio, preço e clientes"] },
    { id: "app_encomenda", nome: "App sob encomenda", tipo: "Serviços", faixa: "R$ 15 a 50", emoji: "📱",
      resumo: "Teu próprio app Android, com teu nome, logo e cores.",
      desc: "Tu manda a ideia e a gente faz. O preço e o prazo são fechados antes de começar, e tu vê uma prévia antes de receber.",
      itens: ["R$ 15: app simples (poucas telas, uma função)", "Até R$ 50: app completo, visual caprichado", "Entrega do APK pronto pra instalar e divulgar", "Prévia e ajustes antes da entrega"] },
    { id: "video_encomenda", nome: "Vídeo sob encomenda", tipo: "Serviços", faixa: "R$ 3 a 5", emoji: "🎬",
      resumo: "Animado, história, meme ou anúncio.",
      desc: "Vídeo pronto pra postar no Instagram, TikTok ou YouTube. Manda o assunto e um exemplo do estilo que tu curte.",
      itens: ["R$ 3: vídeo curto (até ~30 s)", "R$ 5: vídeo maior ou anúncio (até ~1 min)", "Estilos: história animada, meme, terror, anúncio", "O vídeo é teu pra postar onde quiser"] },
  ]
};
