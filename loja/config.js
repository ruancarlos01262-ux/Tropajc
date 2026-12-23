// ===== JC LABS STORE — dados da loja (edite aqui) =====
// WHATSAPP: número com DDI e DDD, só números. PIX: chave Pix (vazio = a chave é enviada no WhatsApp).
window.LOJA = {
  NOME: "JC Labs Store",
  WHATSAPP: "5592993659288",
  PIX: "a537e696-387e-4eab-8c96-ab3bb4c73885",
  // PIX_AUTO: true = confirma o Pix e entrega o curso sozinho (precisa do Console ligado no celular do JC). false = tudo pelo WhatsApp.
  PIX_AUTO: true,
  INSTAGRAM: "tropajcff",
  // Vitrine de vídeos feitos pela JC Labs: NOME.mp4 (curto e mudo), NOMEf.mp4 (inteiro, com som) e NOME.jpg.
  VIDEOS: [{ src: "../loja/img/v1", nome: "Gibi" }, { src: "../loja/img/v4", nome: "Mascote 3D" }, { src: "../loja/img/v2", nome: "Celular 3D" }, { src: "../loja/img/v3", nome: "Curiosidade no espaço" }, { src: "../loja/img/v5", nome: "Claro e limpo" }],
  // "Do pedido ao vídeo": o que a pessoa pede e o vídeo que a gente fez com esse tema.
  DEMO: [
    { src: "../loja/img/v3", nome: "Dia em Vênus", texto: "Explica em 20 segundos por que um dia em Vênus dura mais que um ano. Usa o mascote, voz e legenda grande." },
    { src: "../loja/img/v5", nome: "Celular quente", texto: "Faz um vídeo curto sobre por que o celular esquenta e o que fazer. Fundo claro, animação limpa, voz e legenda." },
    { src: "../loja/img/v1", nome: "Humor de celular", texto: "Cria um vídeo engraçado com coisas que todo mundo faz no celular. Estilo gibi, colorido, com voz e legenda." },
  ],
  // "Veja um app sendo criado": cor = posição da cor e partes = posições da lista na página de pedido.
  DEMO_APP: [
    { nome: "Barbearia", app: "Barbearia do Léo", cor: 2, partes: [1, 4], texto: "Quero um app pra minha barbearia. O cliente vê os serviços e marca o horário.", itens: [["Corte", "30 minutos"], ["Barba", "20 minutos"], ["Horário livre", "Sexta, 15h"]], botao: "Marcar horário", feito: "Horário marcado!" },
    { nome: "Loja de açaí", app: "Açaí da Praça", cor: 4, partes: [0, 2, 4], texto: "Quero um app da minha loja de açaí, com os tamanhos e um botão de pedir.", itens: [["Açaí pequeno", "300 ml"], ["Açaí médio", "500 ml"], ["Açaí grande", "700 ml"]], botao: "Fazer pedido", feito: "Pedido feito!" },
    { nome: "Estudos", app: "Meus Estudos", cor: 3, partes: [1, 5], texto: "Quero um app que me lembra das provas e das tarefas da escola.", itens: [["Matemática", "Prova na terça"], ["História", "Trabalho na quinta"], ["Lembrete", "Estudar às 18h"]], botao: "Marcar como feito", feito: "Feito!" },
  ],
  // Tabela dos cursos: [o que é, tem no Simples, tem no Pro]
  COMPARA: [["Criar vídeo e app pelo celular", 1, 1], ["Comandos prontos pra copiar", 1, 1], ["Dá pra fazer com IA grátis", 1, 1], ["Vídeo com animação 2D e 3D", 0, 1], ["Jogo 3D no navegador", 0, 1], ["App Android completo", 0, 1], ["Site, posts e respostas automáticas", 0, 1], ["Preço, portfólio e clientes", 0, 1]],
  // Aulas de verdade: [nome, tempo, o que ensina, foto da aula]
  AULAS: {
    curso_simples: [
      ["Começando do zero", "3:06", "O que é inteligência artificial e como usar uma de graça.", "img/a1.webp"],
      ["Comandos prontos", "2:54", "Como pedir do jeito certo, copiando e colando.", "img/a2.webp"],
      ["Seu primeiro vídeo", "2:49", "Ideia, voz, imagens e montagem, tudo no celular.", "img/a3.webp"],
      ["Seu primeiro app", "2:57", "Uma lista de tarefas e um joguinho, sem escrever código.", "img/a4.webp"],
      ["Transformar em trabalho", "2:50", "Como mostrar, combinar o preço e entregar pro cliente.", "img/a5.webp"]],
    curso_pro: [
      ["A base da IA", "2:23", "O jeito de pedir que faz a IA acertar mais.", "img/p1.webp"],
      ["Claude Code do zero", "2:24", "O programa que a gente usa pra criar, passo a passo.", "img/p2.webp"],
      ["Conectores", "2:25", "Ligar a IA no GitHub, no Canva e na agenda, com segurança.", "img/p3.webp"],
      ["Skills próprias", "2:35", "Ensinar o seu estilo pra IA uma vez só.", "img/p4.webp"],
      ["GitHub", "2:34", "Guardar os projetos e pôr um site no ar de graça.", "img/p5.webp"],
      ["Vídeo completo", "2:41", "A nossa receita: história, voz, cenas, som e conferência.", "img/p6.webp"],
      ["Mercado e anúncios", "2:22", "Achar o que chama atenção e testar anúncio gastando pouco.", "img/p7.webp"],
      ["Apps Android", "2:26", "Dois caminhos pra ter o seu app no celular.", "img/p8.webp"],
      ["Jogos 3D", "2:23", "Um jogo de corrida que roda no navegador.", "img/p9.webp"],
      ["Automação", "2:20", "Posts agendados, página de venda e respostas prontas.", "img/p10.webp"],
      ["O seu negócio", "2:45", "Portfólio, pacotes, preço e conversa com o cliente.", "img/p11.webp"]]
  },
  // tipo: "Apps grátis" | "Cursos" | "Serviços"
  // preco: valor fixo. faixa: preço que varia (combina no WhatsApp). gratis: true = baixa direto pelo link.
  PRODUTOS: [
    { id: "projc", nome: "PRO JC", tipo: "Apps grátis", gratis: true, link: "../projc/", icone: "../loja/img/logo.jpg",
      resumo: "Deixa o Free Fire mais leve e fluido no seu Android.",
      desc: "O app principal da JC Labs. Ajusta o seu celular pra deixar o jogo mais leve e fluido, usando opções do próprio Android. Não mexe em nenhum arquivo do jogo.",
      prints: ["../loja/img/pj2.jpg", "../loja/img/pj3.jpg", "../loja/img/pj4.jpg"],
      itens: ["Gráfico mais leve (massinha)", "Modo Foco que liga sozinho ao abrir o jogo", "Contador de FPS ao vivo na tela", "Gerador de sensibilidade pelo seu celular", "Botão pra voltar tudo ao normal"],
      como: { src: "../tutorial.mp4", poster: "../loja/img/como_projc.jpg", tempo: "2 minutos" },
      ficha: [["Preço", "Grátis"], ["Sistema", "Android 11 ou mais novo"], ["Precisa de root?", "Não"]] },
    { id: "raiz", nome: "PRO JC RAIZ", tipo: "Apps grátis", gratis: true, link: "../raiz/", icone: "../loja/img/raiz.jpg", prints: ["../loja/img/rz1.jpg", "../loja/img/rz2.jpg"],
      resumo: "Versão pra celular mais simples.",
      desc: "Feito pra celular mais simples, que não pega o gráfico de massinha. O Modo Batata alivia o jogo e o Modo Foco libera memória enquanto você joga.",
      itens: ["Modo Batata (deixa o jogo mais leve)", "Modo Foco automático", "Contador de FPS no topo da tela", "Mira fixa e sensibilidade sugerida"],
      como: { src: "../loja/img/como_raiz.mp4", poster: "../loja/img/como_raiz.jpg", tempo: "1 minuto" }, nota: "No Android 8, 9 ou 10, a ativação é pelo app Shizuku, ligado uma vez por um PC.",
      ficha: [["Preço", "Grátis"], ["Sistema", "Android 8 ou mais novo"], ["Precisa de root?", "Não"]] },
    { id: "curso_simples", mini: "img/simples.webp", nome: "Curso Simples", tipo: "Cursos", preco: 7.99, tag: "5 aulas", colagem: "img/cs", amostra: { src: "img/ts", nome: "Um pedaço da aula 3" },
      resumo: "Faça o seu primeiro vídeo e o seu primeiro app com inteligência artificial, mesmo começando do zero.",
      curto: "O básico, pra quem nunca criou nada.",
      itens: ["5 videoaulas curtas, feitas pra ver no celular", "Os comandos prontos de cada aula, é só copiar e colar", "Um testador pra rodar o app que você criar", "O acesso é seu: assista quando quiser"],
      avisos: ["Você precisa de um celular com internet.", "Dá pra fazer tudo com ferramenta grátis. O ChatGPT é pra maiores de 13 anos, e menor de 18 usa com autorização dos pais.", "O curso ensina a fazer. Ganhar dinheiro com isso depende do seu trabalho, e ninguém aqui promete valor."],
      ficha: [["Aulas", "5, com 3 minutos cada"], ["Acesso", "Abre aqui depois do Pix"], ["Precisa pagar IA?", "Não"]] },
    { id: "curso_pro", mini: "img/pro.webp", nome: "Curso Pro", tipo: "Cursos", preco: 20.99, tag: "16 aulas", colagem: "img/cp", amostra: { src: "img/tp", nome: "Um pedaço da aula 6" },
      resumo: "O jeito completo que a gente usa pra criar vídeos 3D, apps, jogos e sites. Já vem com o Curso Simples inteiro.",
      curto: "O método completo. Já vem com o Simples.",
      itens: ["11 videoaulas do Pro e mais as 5 do Simples", "Os comandos prontos de cada aula, é só copiar e colar", "O caminho grátis e o caminho pago, lado a lado", "O acesso é seu: assista quando quiser"],
      avisos: ["Dá pra ver tudo no celular. Algumas partes ficam mais fáceis num computador, e a aula avisa quais.", "O Claude e a ElevenLabs são só pra maiores de 18 anos. Quem é menor faz as aulas com o ChatGPT, com autorização dos pais.", "O curso ensina a fazer. Ganhar dinheiro com isso depende do seu trabalho, e ninguém aqui promete valor."],
      ficha: [["Aulas", "16, de 2 a 3 minutos"], ["Acesso", "Abre aqui depois do Pix"], ["Precisa pagar IA?", "Não"]] },
    { id: "app_encomenda", mini: "img/celapp.webp", nome: "App sob encomenda", tipo: "Serviços", faixa: "R$ 15 a 50", pedir: "app",
      resumo: "Um app Android com o seu nome, logo e cores.",
      desc: "Você explica a ideia e a gente faz. O preço e o prazo são combinados antes de começar, e você vê uma prévia e pode pedir ajustes antes de receber.",
      itens: ["R$ 15: app simples (poucas telas, uma função)", "Até R$ 50: app completo, com visual caprichado", "Entrega do arquivo do app pronto pra instalar", "Prévia e ajustes antes da entrega"],
      ficha: [["Preço", "Combinado antes de começar"], ["Entrega", "Arquivo do app (Android)"]] },
    { id: "video_encomenda", mini: "img/pedir.webp", nome: "Vídeo sob encomenda", tipo: "Serviços", faixa: "R$ 3 a 5", pedir: "video",
      resumo: "Vídeo pronto pra postar: animação, história ou anúncio.",
      desc: "Vídeo pronto pra postar no Instagram, TikTok ou YouTube. Você manda o assunto e um exemplo do estilo que você gosta.",
      itens: ["R$ 3: vídeo curto (até uns 30 segundos)", "R$ 5: vídeo maior ou anúncio (até 1 minuto)", "Estilos: história animada, humor, suspense, anúncio", "O vídeo é seu pra postar onde quiser"],
      ficha: [["Preço", "Combinado antes de começar"], ["Formato", "Vídeo em pé (celular)"]] },
  ]
};
