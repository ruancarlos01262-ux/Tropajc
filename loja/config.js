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
  // Vitrine de vídeos feitos pela JC Labs: NOME.mp4 (curto e mudo), NOMEf.mp4 (inteiro, com som) e NOME.jpg.
  VIDEOS: [{ src: "img/v1", nome: "Gibi" }, { src: "img/v4", nome: "Mascote 3D" }, { src: "img/v2", nome: "Celular 3D" }, { src: "img/v3", nome: "Curiosidade no espaço" }, { src: "img/v5", nome: "Claro e limpo" }],
  // "Do pedido ao vídeo": o que a pessoa pede e o vídeo que a gente fez com esse tema.
  DEMO: [
    { src: "img/v3", nome: "Dia em Vênus", texto: "Explica em 20 segundos por que um dia em Vênus dura mais que um ano. Usa o mascote, voz e legenda grande." },
    { src: "img/v5", nome: "Celular quente", texto: "Faz um vídeo curto sobre por que o celular esquenta e o que fazer. Fundo claro, animação limpa, voz e legenda." },
    { src: "img/v1", nome: "Humor de celular", texto: "Cria um vídeo engraçado com coisas que todo mundo faz no celular. Estilo gibi, colorido, com voz e legenda." },
  ],
  // "Veja um app sendo criado": cor = posição da cor e partes = posições da lista na página de pedido.
  DEMO_APP: [
    { nome: "Barbearia", app: "Barbearia do Léo", cor: 2, partes: [1, 4], texto: "Quero um app pra minha barbearia. O cliente vê os serviços e marca o horário.", itens: [["Corte", "30 minutos"], ["Barba", "20 minutos"], ["Horário livre", "Sexta, 15h"]], botao: "Marcar horário", feito: "Horário marcado!" },
    { nome: "Loja de açaí", app: "Açaí da Praça", cor: 4, partes: [0, 2, 4], texto: "Quero um app da minha loja de açaí, com os tamanhos e um botão de pedir.", itens: [["Açaí pequeno", "300 ml"], ["Açaí médio", "500 ml"], ["Açaí grande", "700 ml"]], botao: "Fazer pedido", feito: "Pedido feito!" },
    { nome: "Estudos", app: "Meus Estudos", cor: 3, partes: [1, 5], texto: "Quero um app que me lembra das provas e das tarefas da escola.", itens: [["Matemática", "Prova na terça"], ["História", "Trabalho na quinta"], ["Lembrete", "Estudar às 18h"]], botao: "Marcar como feito", feito: "Feito!" },
  ],
  // Tabela dos cursos: [o que é, tem no Simples, tem no Pro]
  COMPARA: [["Criar vídeos, apps e jogos passo a passo", 1, 1], ["Comandos prontos pra copiar e colar", 1, 1], ["Funciona com IA grátis", 1, 1], ["Claude Code e GitHub, os programas que a gente usa", 0, 1], ["Vídeo completo com voz e animação 2D/3D", 0, 1], ["Postagem automática e páginas de venda", 0, 1], ["Como conseguir clientes e cobrar", 0, 1]],
  // tipo: "Apps grátis" | "Cursos" | "Serviços"
  // preco: valor fixo. faixa: preço que varia (combina no WhatsApp). gratis: true = baixa direto pelo link.
  PRODUTOS: [
    { id: "projc", nome: "PRO JC", tipo: "Apps grátis", gratis: true, link: "../projc/", icone: "img/logo.jpg",
      resumo: "Deixa o Free Fire mais leve e fluido no seu Android.",
      desc: "O app principal da JC Labs. Ajusta o seu celular pra deixar o jogo mais leve e fluido, usando opções do próprio Android. Não mexe em nenhum arquivo do jogo.",
      prints: ["img/pj2.jpg", "img/pj3.jpg", "img/pj4.jpg"],
      itens: ["Gráfico mais leve (massinha)", "Modo Foco que liga sozinho ao abrir o jogo", "Contador de FPS ao vivo na tela", "Gerador de sensibilidade pelo seu celular", "Botão pra voltar tudo ao normal"],
      como: { src: "../tutorial.mp4", poster: "img/como_projc.jpg", tempo: "2 minutos" },
      ficha: [["Preço", "Grátis"], ["Sistema", "Android 11 ou mais novo"], ["Precisa de root?", "Não"]] },
    { id: "raiz", nome: "PRO JC RAIZ", tipo: "Apps grátis", gratis: true, link: "../raiz/", icone: "img/raiz.jpg", prints: ["img/rz1.jpg", "img/rz2.jpg"],
      resumo: "Versão pra celular mais simples.",
      desc: "Feito pra celular mais simples, que não pega o gráfico de massinha. O Modo Batata alivia o jogo e o Modo Foco libera memória enquanto você joga.",
      itens: ["Modo Batata (deixa o jogo mais leve)", "Modo Foco automático", "Contador de FPS no topo da tela", "Mira fixa e sensibilidade sugerida"],
      como: { src: "img/como_raiz.mp4", poster: "img/como_raiz.jpg", tempo: "1 minuto" }, nota: "No Android 8, 9 ou 10, a ativação é pelo app Shizuku, ligado uma vez por um PC.",
      ficha: [["Preço", "Grátis"], ["Sistema", "Android 8 ou mais novo"], ["Precisa de root?", "Não"]] },
    { id: "curso_simples", mini: "img/mascote.jpg", nome: "Curso Simples", tipo: "Cursos", preco: 7.99, capa: { tipo: "chat", src: "img/mascote.jpg", texto: "Cria um vídeo de 20 segundos com 3 dicas pra bateria durar mais." }, tag: "Pré-venda",
      resumo: "Pra quem nunca criou nada. Ensina o básico pra fazer vídeo e app com IA.",
      desc: "Os métodos que a JC Labs usa no dia a dia, explicados do zero, com comandos prontos pra copiar e colar. Cada método tem uma versão com ferramentas grátis.",
      pra: "Pra quem nunca criou nada e quer começar do jeito certo.",
      itens: ["Passo a passo pra criar vídeos, apps e jogos", "Funciona com IA grátis", "Comandos prontos: é só copiar e colar", "Quais programas usar e como ligar", "Como transformar isso em trabalho"],
      modulos: [["Nossos métodos", "O passo a passo pra criar vídeos, apps e jogos."], ["IA paga e IA grátis", "Claude Code e as ferramentas gratuitas que fazem o mesmo caminho."], ["Comandos prontos (prompts)", "Você cola na sua IA e ela já entende o estilo."], ["Conectores", "Quais usar e como ligar."], ["Transformar em trabalho", "Como vender vídeos e apps."]],
      ficha: [["Acesso", "Pelo WhatsApp, depois do Pix"], ["Nível", "Iniciante"], ["Precisa pagar IA?", "Não"]] },
    { id: "curso_pro", mini: "img/deserto.jpg", nome: "Curso Pro", tipo: "Cursos", preco: 20.99, capa: { tipo: "tres", imgs: ["img/chip.jpg", "img/deserto.jpg", "img/pj2.jpg"] }, tag: "13 módulos",
      resumo: "Pra quem quer trabalhar com isso. Tem tudo do Simples e muito mais.",
      desc: "Tudo do Curso Simples e mais o método completo da JC Labs, do primeiro prompt até conseguir clientes. Cada módulo tem a versão com ferramentas pagas e a versão grátis.",
      pra: "Pra quem quer criar de verdade e transformar em renda.",
      itens: ["Tudo do Curso Simples", "Vídeo completo: história, voz, animação e legenda", "App de celular, do zero até o link pra baixar", "Como conseguir clientes e cobrar", "Claude Code e GitHub do zero", "Jogos 3D e mobile com atualização automática", "Automação, páginas de venda e postagem automática", "Site grátis pra mostrar o seu trabalho"],
      modulos: [["A base da IA", "Como a IA pensa e como escrever prompts que funcionam."], ["Claude Code do zero", "Instalação, comandos e permissões."], ["Conectores", "GitHub, Canva, Figma, Instagram, YouTube, voz e pesquisa de virais."], ["Skills próprias", "Sua IA passa a lembrar do seu estilo."], ["GitHub", "Projetos, site grátis e hospedagem de vídeos e apps."], ["Vídeo completo", "Roteiro, voz, animação 2D e 3D, motion e legenda."], ["Mercado e anúncios", "O que viraliza no seu nicho e como fazer anúncio que vende."], ["Apps Android", "Do zero até o link de download."], ["Jogos 3D e mobile", "Com atualização automática."], ["Automação", "Sites, páginas de venda e postagem automática."], ["Duas versões de cada método", "Uma com ferramentas pagas e outra com grátis."], ["Material", "Biblioteca de prompts, videoaulas e comandos pra copiar e colar."], ["Negócio", "Portfólio, preço, clientes e WhatsApp."]],
      ficha: [["Acesso", "Pelo WhatsApp, depois do Pix"], ["Módulos", "13"], ["Precisa pagar IA?", "Não"]] },
    { id: "app_encomenda", mini: "img/raiz.jpg", nome: "App sob encomenda", tipo: "Serviços", faixa: "R$ 15 a 50", pedir: "app", capa: { tipo: "fones", imgs: ["img/pj3.jpg", "img/rz1.jpg"] },
      resumo: "Um app Android com o seu nome, logo e cores.",
      desc: "Você explica a ideia e a gente faz. O preço e o prazo são combinados antes de começar, e você vê uma prévia e pode pedir ajustes antes de receber.",
      itens: ["R$ 15: app simples (poucas telas, uma função)", "Até R$ 50: app completo, com visual caprichado", "Entrega do arquivo do app pronto pra instalar", "Prévia e ajustes antes da entrega"],
      ficha: [["Preço", "Combinado antes de começar"], ["Entrega", "Arquivo do app (Android)"]] },
    { id: "video_encomenda", mini: "img/minivideo.jpg", nome: "Vídeo sob encomenda", tipo: "Serviços", faixa: "R$ 3 a 5", pedir: "video", capa: { tipo: "video", src: "img/video.mp4", poster: "img/video.jpg" },
      resumo: "Vídeo pronto pra postar: animação, história ou anúncio.",
      desc: "Vídeo pronto pra postar no Instagram, TikTok ou YouTube. Você manda o assunto e um exemplo do estilo que você gosta.",
      itens: ["R$ 3: vídeo curto (até uns 30 segundos)", "R$ 5: vídeo maior ou anúncio (até 1 minuto)", "Estilos: história animada, humor, suspense, anúncio", "O vídeo é seu pra postar onde quiser"],
      ficha: [["Preço", "Combinado antes de começar"], ["Formato", "Vídeo em pé (celular)"]] },
  ]
};
