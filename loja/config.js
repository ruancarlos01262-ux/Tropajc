// ===== JC LABS STORE — dados da loja (edite aqui) =====
// WHATSAPP: número com DDI e DDD, só números. PIX: chave Pix (vazio = a chave é enviada no WhatsApp).
window.LOJA = {
  NOME: "JC Labs Store",
  WHATSAPP: "5592993659288",
  PIX: "a537e696-387e-4eab-8c96-ab3bb4c73885",
  // PIX_AUTO: true = confirma o Pix e entrega o curso sozinho (precisa do Console 1.8 ligado). false = tudo pelo WhatsApp.
  // Pra testar com ele desligado, abre a loja com ?teste=1 no fim do link.
  PIX_AUTO: false,
  INSTAGRAM: "tropajcff",
  // Vitrine de vídeos feitos pela JC Labs (arquivo .mp4 e .jpg com o mesmo nome).
  VIDEOS: [{ src: "img/v1", nome: "Gibi" }, { src: "img/v4", nome: "Mascote 3D" }, { src: "img/v2", nome: "Celular 3D" }, { src: "img/v3", nome: "Curiosidade no espaço" }, { src: "img/v5", nome: "Claro e limpo" }],
  // Tabela dos cursos: [o que é, tem no Simples, tem no Pro]
  COMPARA: [["Criar vídeos, apps e jogos passo a passo", 1, 1], ["Prompts prontos pra colar", 1, 1], ["Versão com IA grátis", 1, 1], ["Claude Code e GitHub do zero", 0, 1], ["Vídeo completo com voz e animação 2D/3D", 0, 1], ["Postagem automática e páginas de venda", 0, 1], ["Portfólio, preço e clientes", 0, 1]],
  // tipo: "Apps grátis" | "Cursos" | "Serviços"
  // preco: valor fixo. faixa: preço que varia (combina no WhatsApp). gratis: true = baixa direto pelo link.
  PRODUTOS: [
    { id: "projc", nome: "PRO JC", tipo: "Apps grátis", gratis: true, link: "../projc/", icone: "img/logo.jpg",
      resumo: "Deixa o Free Fire mais leve e fluido no seu Android.",
      desc: "O app principal da JC Labs. Ajusta o seu celular pra deixar o jogo mais leve e fluido, usando opções do próprio Android. Não mexe em nenhum arquivo do jogo.",
      prints: ["img/pj2.jpg", "img/pj3.jpg", "img/pj4.jpg"],
      itens: ["Gráfico mais leve (massinha)", "Modo Foco que liga sozinho ao abrir o jogo", "Contador de FPS ao vivo na tela", "Gerador de sensibilidade pelo seu celular", "Botão pra voltar tudo ao normal"],
      ficha: [["Preço", "Grátis"], ["Sistema", "Android 11 ou mais novo"], ["Precisa de root?", "Não"]] },
    { id: "raiz", nome: "PRO JC RAIZ", tipo: "Apps grátis", gratis: true, link: "../raiz/", icone: "img/raiz.jpg", prints: ["img/rz1.jpg", "img/rz2.jpg"],
      resumo: "Versão pra celular mais simples.",
      desc: "Feito pra celular mais simples, que não pega o gráfico de massinha. O Modo Batata alivia o jogo e o Modo Foco libera memória enquanto você joga.",
      itens: ["Modo Batata (deixa o jogo mais leve)", "Modo Foco automático", "Contador de FPS no topo da tela", "Mira fixa e sensibilidade sugerida"],
      ficha: [["Preço", "Grátis"], ["Sistema", "Android 11 ou mais novo"], ["Precisa de root?", "Não"]] },
    { id: "curso_simples", mini: "img/mascote.jpg", nome: "Curso Simples", tipo: "Cursos", preco: 7.99, capa: { tipo: "chat", src: "img/mascote.jpg", texto: "Cria um vídeo de 20 segundos com 3 dicas pra bateria durar mais." }, tag: "Pré-venda",
      resumo: "O básico pra criar seus primeiros vídeos e apps com IA.",
      desc: "Os métodos que a JC Labs usa no dia a dia, explicados do zero, com comandos prontos pra copiar e colar. Cada método tem uma versão com ferramentas grátis.",
      pra: "Pra quem nunca criou nada e quer começar do jeito certo.",
      itens: ["Passo a passo pra criar vídeos, apps e jogos", "Como usar IA paga e IA grátis", "Prompts prontos pra colar na sua IA", "Quais conectores usar e como ligar", "Como transformar isso em trabalho"],
      ficha: [["Acesso", "Pelo WhatsApp, depois do Pix"], ["Nível", "Iniciante"], ["Precisa pagar IA?", "Não"]] },
    { id: "curso_pro", mini: "img/deserto.jpg", nome: "Curso Pro", tipo: "Cursos", preco: 20.99, capa: { tipo: "tres", imgs: ["img/chip.jpg", "img/deserto.jpg", "img/pj2.jpg"] }, tag: "13 módulos",
      resumo: "O método completo: vídeos virais, apps e jogos.",
      desc: "Tudo do Curso Simples e mais o método completo da JC Labs, do primeiro prompt até conseguir clientes. Cada módulo tem a versão com ferramentas pagas e a versão grátis.",
      pra: "Pra quem quer criar de verdade e transformar em renda.",
      itens: ["A base da IA e prompts que funcionam", "Claude Code do zero", "GitHub: projetos, site grátis e hospedagem", "Vídeo completo: roteiro, voz, animação 2D/3D e legenda", "Apps Android do zero até o link de download", "Jogos 3D e mobile com atualização automática", "Automação, páginas de venda e postagem automática", "Negócio: portfólio, preço e clientes"],
      ficha: [["Acesso", "Pelo WhatsApp, depois do Pix"], ["Módulos", "13"], ["Precisa pagar IA?", "Não"]] },
    { id: "app_encomenda", mini: "img/raiz.jpg", nome: "App sob encomenda", tipo: "Serviços", faixa: "R$ 15 a 50", capa: { tipo: "fones", imgs: ["img/pj3.jpg", "img/rz1.jpg"] },
      resumo: "Um app Android com o seu nome, logo e cores.",
      desc: "Você explica a ideia e a gente faz. O preço e o prazo são combinados antes de começar, e você vê uma prévia e pode pedir ajustes antes de receber.",
      itens: ["R$ 15: app simples (poucas telas, uma função)", "Até R$ 50: app completo, com visual caprichado", "Entrega do arquivo do app pronto pra instalar", "Prévia e ajustes antes da entrega"],
      ficha: [["Preço", "Combinado antes de começar"], ["Entrega", "Arquivo do app (Android)"]] },
    { id: "video_encomenda", mini: "img/minivideo.jpg", nome: "Vídeo sob encomenda", tipo: "Serviços", faixa: "R$ 3 a 5", capa: { tipo: "video", src: "img/video.mp4", poster: "img/video.jpg" },
      resumo: "Vídeo pronto pra postar: animação, história ou anúncio.",
      desc: "Vídeo pronto pra postar no Instagram, TikTok ou YouTube. Você manda o assunto e um exemplo do estilo que você gosta.",
      itens: ["R$ 3: vídeo curto (até uns 30 segundos)", "R$ 5: vídeo maior ou anúncio (até 1 minuto)", "Estilos: história animada, humor, suspense, anúncio", "O vídeo é seu pra postar onde quiser"],
      ficha: [["Preço", "Combinado antes de começar"], ["Formato", "Vídeo em pé (celular)"]] },
  ]
};
