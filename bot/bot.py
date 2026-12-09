"""Bot da Tropa JC (Discord) — moeda JC só de diversão (não compra nem vira dinheiro).

Comandos (barra /):
  Jogadores: /diario /saldo /rank /perfil /desafiar /resgatar /loja /comprar /ajuda (filas: botões do /painel)
  ADM (permissão "Gerenciar servidor" ou cargo ADM): /painel /visual /dar /tirar /resultado /codigo /cargoloja

Token: variável de ambiente DISCORD_TOKEN (nunca no código).
"""
import os, sqlite3, time, random, string
import discord
from discord import app_commands

BANCO = os.environ.get("JC_BANCO", os.path.join(os.path.dirname(__file__), "tropa.db"))
DIARIO = 500                   # JC$ 5,00 por dia (valores guardados em centavos)
VALORES = [100, 500, 1000, 2000, 5000, 10000]   # filas: JC$ 1 até JC$ 100
# filas igual servidor de org: mobile, misto e emulador
MODOS = {**{f"{n}x{n}-mobile": n * 2 for n in (1, 2, 3, 4)}, **{f"{n}x{n}-misto": n * 2 for n in (2, 3, 4)}, **{f"{n}x{n}-emulador": n * 2 for n in (1, 2, 3, 4)}}
COR = 0xFF6A1F                 # laranja JC

db = sqlite3.connect(BANCO)
db.executescript("""
CREATE TABLE IF NOT EXISTS jog (id INTEGER PRIMARY KEY, moedas INTEGER DEFAULT 0, vit INTEGER DEFAULT 0, der INTEGER DEFAULT 0, diario REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS desafio (id INTEGER PRIMARY KEY AUTOINCREMENT, a INTEGER, b INTEGER, valor INTEGER, estado TEXT, canal INTEGER);
CREATE TABLE IF NOT EXISTS fila (modo TEXT, uid INTEGER, em REAL, PRIMARY KEY (modo, uid));
CREATE TABLE IF NOT EXISTS partida (id INTEGER PRIMARY KEY AUTOINCREMENT, modo TEXT, jogadores TEXT, canal INTEGER, estado TEXT, em REAL);
CREATE TABLE IF NOT EXISTS codigo (cod TEXT PRIMARY KEY, valor INTEGER, usos INTEGER);
CREATE TABLE IF NOT EXISTS resgate (cod TEXT, uid INTEGER, PRIMARY KEY (cod, uid));
CREATE TABLE IF NOT EXISTS loja (guild INTEGER, cargo INTEGER, preco INTEGER, PRIMARY KEY (guild, cargo));
CREATE TABLE IF NOT EXISTS cfg (k TEXT PRIMARY KEY, v TEXT);
""")
db.commit()


def jog(uid):
    db.execute("INSERT OR IGNORE INTO jog (id, moedas) VALUES (?, 10000)", (uid,))   # todo mundo começa com JC$ 100,00
    return db.execute("SELECT moedas, vit, der, diario FROM jog WHERE id=?", (uid,)).fetchone()


def somar(uid, q):
    jog(uid); db.execute("UPDATE jog SET moedas = MAX(0, moedas + ?) WHERE id=?", (q, uid)); db.commit()


IMG = "https://raw.githubusercontent.com/ruancarlos01262-ux/Tropajc/main/bot/img/"


def cfg(k, padrao=""):
    r = db.execute("SELECT v FROM cfg WHERE k=?", (k,)).fetchone()
    return r[0] if r else padrao


def banner(): return cfg("banner", IMG + "banner.jpg")
def emo(): return cfg("emoji", "🔥")
def moeda(): return cfg("moeda", "PG")


def valores(gid):
    """Valores das filas do servidor (em centavos). O dono muda com /valores."""
    v = cfg(f"valores_{gid}")
    return sorted({int(x) for x in v.split(",") if x}) if v else VALORES


def todos_valores():
    t = set(VALORES)
    for (v,) in db.execute("SELECT v FROM cfg WHERE k LIKE 'valores_%'").fetchall():
        t |= {int(x) for x in v.split(",") if x}
    return sorted(t)
def logo(): return cfg("logo", IMG + "logo.png")
def nome(): return cfg("nome", "TROPA JC")


def moderno(e: discord.Embed, com_banner=True):
    """Visual moderno: logo no topo, banner (foto ou GIF) embaixo, rodapé com ícone e hora."""
    e.color = int(cfg("cor", str(COR)))
    e.set_author(name=nome(), icon_url=logo())
    if com_banner: e.set_image(url=banner())
    e.set_footer(text=nome(), icon_url=logo())
    e.timestamp = discord.utils.utcnow()
    return e


def jc(c):
    """Formata centavos como dinheiro JC: JC$ 1.234,50"""
    return f"{moeda()}$ " + f"{c / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def caixa(titulo, texto=""):
    return moderno(discord.Embed(title=titulo, description=texto), com_banner=False)


def cargo_ok(m, *chaves):
    """Dono/gerente sempre pode. Senão, confere os cargos escolhidos no /config (ou nomes padrão)."""
    if not isinstance(m, discord.Member): return False
    if m.guild_permissions.manage_guild: return True
    ids = {cfg(f"cargo_{k}_{m.guild.id}") for k in chaves} - {""}
    if ids: return any(str(r.id) in ids for r in m.roles)
    return any(r.name.upper() in ("ADM", "ADMIN", "SUPORTE", "MEDIADOR") for r in m.roles)


def eh_adm(i: discord.Interaction):
    return cargo_ok(i.user, "adm")


def eh_mediador(i: discord.Interaction):
    return cargo_ok(i.user, "adm", "mediador")


intents = discord.Intents.default()
intents.members = os.environ.get("JC_MEMBROS", "0") == "1"   # precisa ligar "Server Members Intent" no portal
bot = discord.Client(intents=intents)
LIVRES = {"ativar", "licenca", "gerarkey", "ajuda"}
DONO_BOT: set[int] = set()


def licenca_ate(gid) -> float:
    return float(cfg(f"lic_{gid}", "0") or 0)


class Arvore(app_commands.CommandTree):
    """Servidor sem licença ativa não usa o bot (menos /ativar, /licenca e /ajuda)."""
    async def interaction_check(self, i: discord.Interaction) -> bool:
        if i.user.id in DONO_BOT or not i.guild_id or (i.command and i.command.name in LIVRES) or licenca_ate(i.guild_id) > time.time():
            return True
        await i.response.send_message(embed=caixa("🔒 Bot sem licença", "Esse servidor não tem licença ativa.\nCompra uma key e usa `/ativar`."), ephemeral=True)
        return False


arv = Arvore(bot)


@bot.event
async def on_ready():
    try:
        app = await bot.application_info()
        DONO_BOT.add(app.owner.id)
        if app.team: DONO_BOT.update(m.id for m in app.team.members)
    except Exception: pass
    for v in todos_valores():
        for mo in MODOS: bot.add_view(BotoesFila(v, mo))
    bot.add_view(PainelTicket()); bot.add_view(FecharTicket())
    if not getattr(bot, "_auto", False): bot._auto = True; bot.loop.create_task(laco_auto())
    if not cfg("avatar_ok") and bot.user.avatar is None:
        try:
            import urllib.request
            await bot.user.edit(avatar=urllib.request.urlopen(logo(), timeout=15).read())
            db.execute("INSERT OR REPLACE INTO cfg VALUES ('avatar_ok','1')"); db.commit()
        except Exception as e: print("Não troquei a foto do bot:", e)
    await arv.sync()
    print(f"Bot ligado como {bot.user}")


# ---------------- moeda ----------------
@arv.command(description="Pega tuas moedas do dia")
async def diario(i: discord.Interaction):
    m, _, _, ult = jog(i.user.id)
    falta = 86400 - (time.time() - ult)
    if falta > 0:
        return await i.response.send_message(f"⏳ Volta em {int(falta // 3600)}h{int(falta % 3600 // 60):02d}.", ephemeral=True)
    db.execute("UPDATE jog SET moedas = moedas + ?, diario = ? WHERE id=?", (DIARIO, time.time(), i.user.id)); db.commit()
    await i.response.send_message(embed=caixa("💵 Diário", f"{i.user.mention} ganhou **{jc(DIARIO)}**! Saldo: **{jc(m + DIARIO)}**"))


@arv.command(description="Mostra teu saldo (ou de alguém)")
async def saldo(i: discord.Interaction, membro: discord.Member | None = None):
    u = membro or i.user
    m, v, d, _ = jog(u.id)
    await i.response.send_message(embed=caixa(f"💵 {u.display_name}", f"Saldo: **{jc(m)}**\nVitórias: **{v}** · Derrotas: **{d}**"))


@arv.command(description="Top 10 da tropa")
async def rank(i: discord.Interaction):
    linhas = db.execute("SELECT id, moedas, vit FROM jog ORDER BY moedas DESC LIMIT 10").fetchall()
    txt = "\n".join(f"**{n}.** <@{u}> — {jc(m)} · {v} vitórias" for n, (u, m, v) in enumerate(linhas, 1)) or "Ninguém ainda. Usa /diario!"
    await i.response.send_message(embed=caixa("🏆 Ranking da Tropa JC", txt))


@arv.command(description="Resgata um código (dos vídeos/eventos)")
async def resgatar(i: discord.Interaction, codigo: str):
    c = codigo.strip().upper()
    r = db.execute("SELECT valor, usos FROM codigo WHERE cod=?", (c,)).fetchone()
    if not r or r[1] <= 0:
        return await i.response.send_message("❌ Código inválido ou esgotado.", ephemeral=True)
    if db.execute("SELECT 1 FROM resgate WHERE cod=? AND uid=?", (c, i.user.id)).fetchone():
        return await i.response.send_message("Tu já resgatou esse.", ephemeral=True)
    db.execute("INSERT INTO resgate VALUES (?,?)", (c, i.user.id)); db.execute("UPDATE codigo SET usos = usos - 1 WHERE cod=?", (c,)); db.commit()
    somar(i.user.id, r[0])
    await i.response.send_message(f"✅ +{jc(r[0])} na tua conta!", ephemeral=True)


# ---------------- desafio (x1 valendo moeda JC) ----------------
class AceitarDesafio(discord.ui.View):
    def __init__(self, did, b):
        super().__init__(timeout=600); self.did, self.b = did, b

    @discord.ui.button(label="Aceitar", style=discord.ButtonStyle.success)
    async def aceitar(self, i: discord.Interaction, _):
        if i.user.id != self.b:
            return await i.response.send_message("Esse desafio não é pra ti.", ephemeral=True)
        a, b, valor, estado = db.execute("SELECT a, b, valor, estado FROM desafio WHERE id=?", (self.did,)).fetchone()
        if estado != "aberto":
            return await i.response.send_message("Já foi.", ephemeral=True)
        if jog(b)[0] < valor:
            return await i.response.send_message("Tu não tem moedas suficientes.", ephemeral=True)
        somar(b, -valor); db.execute("UPDATE desafio SET estado='valendo' WHERE id=?", (self.did,)); db.commit()
        self.stop()
        await i.response.edit_message(embed=caixa(f"⚔️ Desafio #{self.did} valendo!", f"<@{a}> x <@{b}> · **{jc(valor * 2)}** pro vencedor.\nUm ADM confirma com `/resultado {self.did} @vencedor`."), view=None)

    @discord.ui.button(label="Recusar", style=discord.ButtonStyle.danger)
    async def recusar(self, i: discord.Interaction, _):
        if i.user.id != self.b:
            return await i.response.send_message("Esse desafio não é pra ti.", ephemeral=True)
        a, valor = db.execute("SELECT a, valor FROM desafio WHERE id=?", (self.did,)).fetchone()
        somar(a, valor); db.execute("UPDATE desafio SET estado='recusado' WHERE id=?", (self.did,)); db.commit()
        self.stop()
        await i.response.edit_message(embed=caixa("Desafio recusado", f"As moedas voltaram pro <@{a}>."), view=None)


@arv.command(description="Desafia alguém valendo moeda")
async def desafiar(i: discord.Interaction, membro: discord.Member, reais: app_commands.Range[float, 0.01, 100000.0]):
    moedas = round(reais * 100)
    if membro.id == i.user.id or membro.bot:
        return await i.response.send_message("Escolhe outro jogador.", ephemeral=True)
    if jog(i.user.id)[0] < moedas:
        return await i.response.send_message("Tu não tem moedas suficientes.", ephemeral=True)
    somar(i.user.id, -moedas)
    c = db.execute("INSERT INTO desafio (a, b, valor, estado, canal) VALUES (?,?,?,?,?)", (i.user.id, membro.id, moedas, "aberto", i.channel_id)); db.commit()
    await i.response.send_message(f"{membro.mention}", embed=caixa(f"⚔️ Desafio #{c.lastrowid}", f"{i.user.mention} te desafiou valendo **{jc(moedas)}**."), view=AceitarDesafio(c.lastrowid, membro.id))


@arv.command(description="(ADM) Confirma o vencedor de um desafio ou partida")
async def resultado(i: discord.Interaction, numero: int, vencedor: discord.Member):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    r = db.execute("SELECT a, b, valor, estado FROM desafio WHERE id=?", (numero,)).fetchone()
    if not r or r[3] != "valendo" or vencedor.id not in (r[0], r[1]):
        return await i.response.send_message("Desafio não encontrado / não está valendo / vencedor errado.", ephemeral=True)
    perdedor = r[1] if vencedor.id == r[0] else r[0]
    somar(vencedor.id, r[2] * 2)
    db.execute("UPDATE jog SET vit = vit + 1 WHERE id=?", (vencedor.id,)); db.execute("UPDATE jog SET der = der + 1 WHERE id=?", (perdedor,))
    db.execute("UPDATE desafio SET estado='fim' WHERE id=?", (numero,)); db.commit()
    await i.response.send_message(embed=caixa(f"🏆 Desafio #{numero}", f"{vencedor.mention} venceu e levou **{jc(r[2] * 2)}**!"))


# ---------------- fila e sala ----------------







# ---------------- filas estilo bot de sala (1 painel por valor, lista ao vivo, gelo, mediador) ----------------
import asyncio
# (valor, modo, gelo) -> lista de ids ; mensagens do painel pra atualizar a lista ao vivo
FILAS: dict[tuple[int, str, str], list[int]] = {}
MSGS: dict[tuple[int, str], discord.Message] = {}
GELOS = {"normal": "🧊 Gelo Normal", "infinito": "♾️ Gelo Infinito"}


def embed_fila(valor, modo):
    linhas = []
    for g, nm in GELOS.items():
        l = FILAS.get((valor, modo, g), [])
        quem = ", ".join(f"<@{u}>" for u in l) or "`vazio`"
        linhas.append(f"**{nm}** · `{len(l)}/{MODOS[modo]}`\n> {quem}")
    e = discord.Embed(title=f"⚔️  {modo.upper()}  ·  {jc(valor)}",
                      description=(f"```\n💰 Valor   {jc(valor)}\n🏆 Prêmio  {jc(valor * MODOS[modo])}\n```\n" + "\n\n".join(linhas)))
    moderno(e)
    e.set_image(url=cfg(f"img_{modo}", banner()))   # foto/GIF que o ADM escolheu pra essa fila
    e.set_thumbnail(url=logo())
    return e


async def atualizar(valor, modo):
    m = MSGS.get((valor, modo))
    if m:
        try: await m.edit(embed=embed_fila(valor, modo))
        except Exception: pass


class BotoesFila(discord.ui.View):
    def __init__(self, valor, modo):
        super().__init__(timeout=None); self.valor, self.modo = valor, modo
        for g, nome in GELOS.items():
            b = discord.ui.Button(label=nome, style=discord.ButtonStyle.primary if g == "normal" else discord.ButtonStyle.success, custom_id=f"jc_{modo}_{valor}_{g}")
            b.callback = self.fazer_entrar(g); self.add_item(b)
        s = discord.ui.Button(label="Sair", style=discord.ButtonStyle.danger, custom_id=f"jc_{modo}_{valor}_sair")
        s.callback = self.sair; self.add_item(s)

    def fazer_entrar(self, gelo):
        async def cb(i: discord.Interaction):
            await entrar_fila(i, self.modo, self.valor, gelo)
        return cb

    async def sair(self, i: discord.Interaction):
        saiu = False
        for g in GELOS:
            l = FILAS.get((self.valor, self.modo, g), [])
            if i.user.id in l: l.remove(i.user.id); somar(i.user.id, self.valor); saiu = True
        if saiu: await i.response.defer()
        else: await i.response.send_message("Tu não tá nessa fila.", ephemeral=True)
        await atualizar(self.valor, self.modo)


async def entrar_fila(i: discord.Interaction, modo: str, valor: int, gelo: str):
    if licenca_ate(i.guild_id) < time.time() and i.user.id not in DONO_BOT:
        return await i.response.send_message("🔒 A licença desse servidor acabou. Fala com o dono do servidor.", ephemeral=True)
    if any(i.user.id in l for l in FILAS.values()):
        return await i.response.send_message("Tu já tá numa fila. Sai dela primeiro.", ephemeral=True)
    falta = valor - jog(i.user.id)[0]
    if falta > 0:
        somar(i.user.id, falta)   # nunca bloqueia: completa o JC$ grátis (dinheiro da Tropa)
    l = FILAS.setdefault((valor, modo, gelo), [])
    somar(i.user.id, -valor); l.append(i.user.id)
    precisa = MODOS[modo]
    if len(l) < precisa:
        await i.response.defer()          # sem mensagem: o nome só aparece na lista da fila
        return await atualizar(valor, modo)
    jogadores = l[:precisa]; del l[:precisa]
    random.shuffle(jogadores)
    await i.response.defer()
    await atualizar(valor, modo)
    await abrir_sala(i.guild, modo, valor, gelo, jogadores)


async def registrar(guild: discord.Guild, titulo: str, texto: str):
    """Manda tudo que acontece pro canal de logs."""
    log = guild.get_channel(int(cfg(f"logs_{guild.id}", "0") or 0)) or discord.utils.get(guild.text_channels, name="📋・logs-partidas")
    if log:
        try: await log.send(embed=caixa(titulo, texto))
        except Exception: pass


async def abrir_sala(guild: discord.Guild, modo, valor, gelo, jogadores):
    c = db.execute("INSERT INTO partida (modo, jogadores, canal, estado, em) VALUES (?,?,?,?,?)",
                   (f"{modo}|{valor}|{gelo}", ",".join(map(str, jogadores)), 0, "aberta", time.time())); db.commit()
    pid = c.lastrowid
    perm = {guild.default_role: discord.PermissionOverwrite(view_channel=False), guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True)}
    for r in guild.roles:
        if r.permissions.manage_guild or str(r.id) in (cfg(f"cargo_adm_{guild.id}"), cfg(f"cargo_mediador_{guild.id}")) \
                or (not cfg(f"cargo_mediador_{guild.id}") and r.name.upper() in ("ADM", "ADMIN", "SUPORTE", "MEDIADOR")):
            perm[r] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    for u in jogadores:
        m = guild.get_member(u) or await guild.fetch_member(u)
        perm[m] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    cat = guild.get_channel(int(cfg(f"categoria_{guild.id}", "0"))) or discord.utils.get(guild.categories, name="PARTIDAS") or await guild.create_category("PARTIDAS")
    canal = await guild.create_text_channel(f"🎮・{modo}-{valor // 100}jc-{pid}", category=cat, overwrites=perm, reason="Sala Tropa JC")
    db.execute("UPDATE partida SET canal=? WHERE id=?", (canal.id, pid)); db.commit()
    metade = len(jogadores) // 2
    t1, t2 = jogadores[:metade], jogadores[metade:]
    e = discord.Embed(title=f"🎮 PARTIDA #{pid}", color=COR, description="⏳ **Aguardando um mediador assumir.**")
    e.add_field(name="⚔️ Modo", value=modo, inline=True); e.add_field(name="🧊 Gelo", value=GELOS[gelo], inline=True)
    e.add_field(name="💰 Valor", value=f"{jc(valor)} cada", inline=True)
    e.add_field(name="🔵 Time 1", value=" ".join(f"<@{u}>" for u in t1), inline=False)
    e.add_field(name="🔴 Time 2", value=" ".join(f"<@{u}>" for u in t2), inline=False)
    e.add_field(name="🏆 Prêmio", value=jc(valor * len(jogadores)), inline=False)
    moderno(e); e.set_thumbnail(url=logo())
    e.add_field(name="📜 Regras", value="Respeita o mediador · print do resultado aqui · quem sair perde", inline=False)
    await canal.send(" ".join(f"<@{u}>" for u in jogadores), embed=e, view=Mediador(pid, t1, t2, valor))
    await canal.send(embed=caixa("📜 CONFIRMAÇÃO", "Leiam as regras e toquem em **Confirmar**.\nQuando **todos** confirmarem, o ADM libera a partida."), view=Confirmar(pid, jogadores, valor))
    await registrar(guild, f"🟡 Partida #{pid} aberta", f"**{modo}** · {GELOS[gelo]} · {jc(valor)}\n{' '.join(f'<@{u}>' for u in jogadores)}\nStatus: **aguardando confirmação** · {canal.mention}")


class Confirmar(discord.ui.View):
    def __init__(self, pid, jogadores, valor):
        super().__init__(timeout=None); self.pid, self.jog, self.valor = pid, jogadores, valor; self.ok = set()

    @discord.ui.button(label="Confirmar", style=discord.ButtonStyle.success, emoji="✅")
    async def confirmar(self, i: discord.Interaction, b):
        if i.user.id not in self.jog:
            return await i.response.send_message("Só os jogadores da partida confirmam.", ephemeral=True)
        self.ok.add(i.user.id)
        falta = [u for u in self.jog if u not in self.ok]
        e = caixa("📜 CONFIRMAÇÃO", "\n".join(f"{'✅' if u in self.ok else '⏳'} <@{u}>" for u in self.jog))
        if falta:
            return await i.response.edit_message(embed=e, view=self)
        b.disabled = True; self.stop()
        await i.response.edit_message(embed=e, view=self)
        await i.channel.send(embed=caixa("✅ TODOS CONFIRMARAM", "Aguardando o ADM liberar a partida."), view=Liberar(self.pid, self.valor))
        await registrar(i.guild, f"✅ Partida #{self.pid} confirmada", f"Todos confirmaram em {i.channel.mention}. Aguardando o ADM liberar.")


class Finalizar(discord.ui.View):
    def __init__(self, pid):
        super().__init__(timeout=None); self.pid = pid

    @discord.ui.button(label="Finalizar partida e fechar", style=discord.ButtonStyle.danger, emoji="🔒")
    async def fim(self, i: discord.Interaction, _):
        if not eh_mediador(i):
            return await i.response.send_message("Só ADM/mediador.", ephemeral=True)
        await i.response.send_message("🔒 Partida finalizada. Fechando em 5 segundos…")
        await registrar(i.guild, f"🔒 Partida #{self.pid} finalizada", f"Fechada por {i.user.mention}.")
        await asyncio.sleep(5)
        try: await i.channel.delete(reason="Partida finalizada")
        except Exception: pass


class Liberar(discord.ui.View):
    def __init__(self, pid, valor):
        super().__init__(timeout=None); self.pid, self.valor = pid, valor

    @discord.ui.button(label="Liberar (ADM)", style=discord.ButtonStyle.primary, emoji="🔓")
    async def liberar(self, i: discord.Interaction, b):
        if not eh_mediador(i):
            return await i.response.send_message("Só ADM/mediador libera.", ephemeral=True)
        b.disabled = True; await i.response.edit_message(view=self)
        g = i.guild.id
        taxa = int(cfg(f"taxa_{g}", "0") or 0)
        recado = cfg(f"recado_{i.user.id}") or cfg(f"recado_{g}", "Pagamento confirmado! Manda GO que eu já crio a sala. 🔥")
        jog = db.execute("SELECT jogadores FROM partida WHERE id=?", (self.pid,)).fetchone()[0].split(",")
        e = caixa(f"💳 PAGAMENTO · MOEDA {moeda()}", f"🛡️ **ADM:** {i.user.mention}")
        e.add_field(name="🪙 Valor a pagar", value=f"{jc(self.valor)} por jogador", inline=True)
        e.add_field(name="💼 Taxa", value=jc(taxa), inline=True)
        e.add_field(name="✅ Pagamento", value="\n".join(f"✅ <@{u}> · {jc(self.valor)} (moeda {moeda()} descontada)" for u in jog), inline=False)
        e.add_field(name="📝 Mensagem do ADM", value=recado, inline=False)
        await i.channel.send(embed=e)
        await registrar(i.guild, f"🔓 Partida #{self.pid} liberada", f"ADM {i.user.mention} liberou em {i.channel.mention}. Pagamento em moeda {moeda()} confirmado.")


class ModalSala(discord.ui.Modal, title="Mandar a sala"):
    sala = discord.ui.TextInput(label="ID da sala", max_length=20)
    senha = discord.ui.TextInput(label="Senha", max_length=20)

    async def on_submit(self, i: discord.Interaction):
        e = discord.Embed(title="🎮 SALA CRIADA", color=0x3DDC97)
        e.add_field(name="🆔 ID", value=f"`{self.sala.value}`", inline=True); e.add_field(name="🔑 Senha", value=f"`{self.senha.value}`", inline=True)
        moderno(e, com_banner=False)
        go = discord.utils.utcnow() + __import__("datetime").timedelta(minutes=3)
        e.description = f"Entrem agora! ⏱️ **GO {discord.utils.format_dt(go, 'R')}** ({discord.utils.format_dt(go, 't')}).\nQuem não entrar até o GO perde."
        await i.response.send_message(embed=e)
        await registrar(i.guild, "🎮 Sala enviada", f"{i.user.mention} mandou a sala em {i.channel.mention}. GO em 3 minutos.")


class Mediador(discord.ui.View):
    def __init__(self, pid, t1, t2, valor):
        super().__init__(timeout=None); self.pid, self.t1, self.t2, self.valor = pid, t1, t2, valor; self.med = None

    @discord.ui.button(label="Assumir (mediador)", style=discord.ButtonStyle.secondary, emoji="🛡️", row=0)
    async def assumir(self, i: discord.Interaction, b):
        if not eh_mediador(i):
            return await i.response.send_message("Só mediador/ADM.", ephemeral=True)
        self.med = i.user.id; b.disabled = True; b.label = f"Mediador: {i.user.display_name}"
        e = i.message.embeds[0]; e.description = f"🛡️ **Mediador:** {i.user.mention}\nEle vai mandar a sala aqui."
        await i.response.edit_message(embed=e, view=self)

    @discord.ui.button(label="Mandar sala", style=discord.ButtonStyle.primary, emoji="🔑", row=0)
    async def mandar(self, i: discord.Interaction, _):
        if not eh_mediador(i):
            return await i.response.send_message("Só mediador/ADM.", ephemeral=True)
        await i.response.send_modal(ModalSala())

    async def fechar(self, i: discord.Interaction, ganhou):
        if not eh_mediador(i):
            return await i.response.send_message("Só o mediador (ADM).", ephemeral=True)
        if db.execute("SELECT estado FROM partida WHERE id=?", (self.pid,)).fetchone()[0] != "aberta":
            return await i.response.send_message("Essa partida já foi fechada.", ephemeral=True)
        todos = self.t1 + self.t2
        if ganhou is None:
            for u in todos: somar(u, self.valor)
            txt = "❌ Partida cancelada. O valor voltou pra todo mundo."
        else:
            taxa = min(int(cfg(f"taxa_{i.guild.id}", "0") or 0), self.valor)   # taxa por jogador, em moeda JC
            somar(i.user.id, taxa * len(todos))                               # vai pro ADM que mediou
            premio = (self.valor - taxa) * len(todos) // len(ganhou)
            for u in ganhou: somar(u, premio); db.execute("UPDATE jog SET vit = vit + 1 WHERE id=?", (u,))
            for u in todos:
                if u not in ganhou: db.execute("UPDATE jog SET der = der + 1 WHERE id=?", (u,))
            txt = f"🏆 Venceu: {' '.join(f'<@{u}>' for u in ganhou)} · **+{jc(premio)}** cada" + (f"\n💼 Taxa do ADM: {jc(taxa * len(todos))}" if taxa else "")
        db.execute("UPDATE partida SET estado='fim' WHERE id=?", (self.pid,)); db.commit()
        self.stop()
        await i.response.edit_message(view=None)
        await i.channel.send(embed=caixa(f"Partida #{self.pid} · resultado", txt), view=Finalizar(self.pid))
        await registrar(i.guild, ("❌" if ganhou is None else "🏆") + f" Partida #{self.pid} encerrada", txt + f"\nMediador: {i.user.mention}")

    @discord.ui.button(label="Chamar SS", style=discord.ButtonStyle.secondary, emoji="🔎", row=0)
    async def chamar_ss(self, i: discord.Interaction, _):
        if not eh_mediador(i):
            return await i.response.send_message("Só mediador/ADM chama o SS.", ephemeral=True)
        g = i.guild
        ch = g.get_channel(int(cfg(f"chamados_ss_{g.id}", "0") or 0))
        if not ch:
            return await i.response.send_message("Não tem canal de SS. Roda o /setup.", ephemeral=True)
        cargo_ss = g.get_role(int(cfg(f"cargo_ss_{g.id}", "0") or 0))
        url = f"https://meet.jit.si/TropaJC-{self.pid}-" + "".join(random.choices(string.ascii_letters + string.digits, k=10))
        # pro jogador: entra na chamada e compartilha a tela já
        t = caixa("📺 TRANSMITIR TELA", "O SS foi chamado.\n\n**1.** Toca no botão abaixo\n**2.** Entra na chamada\n**3.** Toca em **Compartilhar tela**\n\nO SS entra na tua chamada e analisa. Quem não transmitir perde a partida.")
        vj = discord.ui.View(); vj.add_item(discord.ui.Button(label="Entrar e transmitir tela", url=url, emoji="📺"))
        await i.response.send_message(embed=t, view=vj)
        # pro SS: o mesmo link, vai direto pra chamada de quem tá transmitindo
        await registrar(g, f"🔎 SS chamado · Partida #{self.pid}", f"{i.user.mention} chamou o SS em {i.channel.mention}.")
        e = caixa("🔎 PEDIDO DE ANÁLISE", f"Partida **#{self.pid}** em {i.channel.mention}\nPedido por {i.user.mention}\n\nToca em **Aceitar** e depois em **Ver a tela** pra entrar na chamada.")
        await ch.send(cargo_ss.mention if cargo_ss else "", embed=e, view=AceitarSS(i.channel.id, self.pid, url))

    @discord.ui.button(label="Vencedor: Time 1", style=discord.ButtonStyle.primary, emoji="🔵", row=1)
    async def v1(self, i, _): await self.fechar(i, self.t1)

    @discord.ui.button(label="Vencedor: Time 2", style=discord.ButtonStyle.danger, emoji="🔴", row=1)
    async def v2(self, i, _): await self.fechar(i, self.t2)

    @discord.ui.button(label="Cancelar", style=discord.ButtonStyle.secondary, emoji="✖️", row=1)
    async def cancelar(self, i, _): await self.fechar(i, None)


class AceitarSS(discord.ui.View):
    def __init__(self, canal_id, pid, url):
        super().__init__(timeout=None); self.canal_id, self.pid = canal_id, pid
        self.add_item(discord.ui.Button(label="Ver a tela (entrar na chamada)", url=url, emoji="📺"))

    @discord.ui.button(label="Aceitar análise", style=discord.ButtonStyle.success, emoji="✅")
    async def aceitar(self, i: discord.Interaction, b):
        if not cargo_ok(i.user, "ss", "dirss", "adm"):
            return await i.response.send_message("Só SS.", ephemeral=True)
        sala = i.guild.get_channel(self.canal_id)
        if not sala:
            return await i.response.send_message("Essa partida já acabou.", ephemeral=True)
        await sala.set_permissions(i.user, view_channel=True, send_messages=True, attach_files=True)
        b.disabled = True; b.label = f"Aceito por {i.user.display_name}"
        await i.response.edit_message(view=self)
        await sala.send(embed=caixa("🔎 SS NA SALA", f"{i.user.mention} aceitou e tá entrando na chamada pra ver a tela."))


@arv.command(description="(ADM) Cria as filas de um modo neste canal (uma por valor)")
@app_commands.choices(modo=[app_commands.Choice(name=m, value=m) for m in MODOS])
@app_commands.describe(imagem="Link da foto ou GIF que aparece embaixo dessas filas", canal="Canal onde as filas vão ficar (se vazio, aqui)")
async def painel(i: discord.Interaction, modo: app_commands.Choice[str], canal: discord.TextChannel | None = None, imagem: str | None = None):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    if imagem:
        db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (f"img_{modo.value}", imagem.strip())); db.commit()
    await i.response.send_message(f"✅ Criando as filas **{modo.value}**…", ephemeral=True)
    for v in sorted(valores(i.guild_id), reverse=True):   # maior em cima, menor lá embaixo
        try:
            msg = await (canal.send(embed=embed_fila(v, modo.value), view=BotoesFila(v, modo.value)) if canal
                         else i.followup.send(embed=embed_fila(v, modo.value), view=BotoesFila(v, modo.value), wait=True))
        except discord.Forbidden:
            return await i.followup.send(f"❌ O bot não tem permissão de escrever em {canal.mention}. Libera nas permissões do canal.", ephemeral=True)
        MSGS[(v, modo.value)] = msg


@arv.command(description="Teu perfil na Tropa")
async def perfil(i: discord.Interaction, membro: discord.Member | None = None):
    u = membro or i.user
    m, v, d, _ = jog(u.id)
    tot = v + d
    e = discord.Embed(title=f"👤 {u.display_name}", color=COR)
    moderno(e, com_banner=False); e.set_thumbnail(url=u.display_avatar.url)
    e.add_field(name="💵 Saldo", value=jc(m), inline=True); e.add_field(name="🏆 Vitórias", value=str(v), inline=True)
    e.add_field(name="💀 Derrotas", value=str(d), inline=True); e.add_field(name="📊 Aproveitamento", value=f"{(v * 100 // tot) if tot else 0}%", inline=True)
    await i.response.send_message(embed=e)


@arv.command(description="(Dono) Muda os valores das filas. Ex.: 0,10 0,20 0,50 1 5 10")
@app_commands.describe(lista="Valores separados por espaço. Ex.: 0,10 0,20 1 2 5 10 20 50 100")
async def valores_fila(i: discord.Interaction, lista: str):
    if not (isinstance(i.user, discord.Member) and i.user.guild_permissions.manage_guild):
        return await i.response.send_message("Só o dono do servidor.", ephemeral=True)
    vs = set()
    for p in lista.replace(";", " ").split():
        try: vs.add(round(float(p.replace("R$", "").replace("JC$", "").replace("PG$", "").replace(",", ".")) * 100))
        except ValueError: return await i.response.send_message(f"Valor inválido: `{p}`", ephemeral=True)
    vs = sorted(x for x in vs if x > 0)[:25]
    if not vs:
        return await i.response.send_message("Coloca pelo menos um valor.", ephemeral=True)
    db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (f"valores_{i.guild_id}", ",".join(map(str, vs)))); db.commit()
    for v in vs:
        for mo in MODOS: bot.add_view(BotoesFila(v, mo))
    await i.response.send_message(f"✅ Filas: {' · '.join(jc(v) for v in vs)}\nAgora apaga as filas antigas e usa `/painel` (ou `/setup`).", ephemeral=True)


@arv.command(description="(ADM) Programa a TUA mensagem que aparece no pagamento")
async def recado(i: discord.Interaction, mensagem: str):
    if not eh_mediador(i):
        return await i.response.send_message("Só ADM/mediador.", ephemeral=True)
    db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (f"recado_{i.user.id}", mensagem)); db.commit()
    await i.response.send_message(f"✅ Tua mensagem: {mensagem}", ephemeral=True)


# ---------------- licença (venda do bot) ----------------
db.execute("CREATE TABLE IF NOT EXISTS keys (k TEXT PRIMARY KEY, dias INTEGER, usada INTEGER DEFAULT 0, guild INTEGER)")
PLANOS = {"7 dias": 7, "15 dias": 15, "30 dias": 30, "1 ano": 365}


@arv.command(description="(Dono do bot) Gera keys de licença pra vender")
@app_commands.choices(plano=[app_commands.Choice(name=n, value=d) for n, d in PLANOS.items()])
async def gerarkey(i: discord.Interaction, plano: app_commands.Choice[int], quantidade: app_commands.Range[int, 1, 20] = 1):
    if i.user.id not in DONO_BOT:
        return await i.response.send_message("Só o dono do bot.", ephemeral=True)
    ks = []
    for _ in range(quantidade):
        k = "TJC-" + "-".join("".join(random.choices(string.ascii_uppercase + string.digits, k=4)) for _ in range(3))
        db.execute("INSERT INTO keys (k, dias) VALUES (?,?)", (k, plano.value)); ks.append(k)
    db.commit()
    await i.response.send_message(embed=caixa(f"🔑 Keys · {plano.name}", "\n".join(f"`{k}`" for k in ks)), ephemeral=True)


@arv.command(description="Ativa a licença do bot neste servidor com a tua key")
async def ativar(i: discord.Interaction, key: str):
    if not (isinstance(i.user, discord.Member) and i.user.guild_permissions.manage_guild):
        return await i.response.send_message("Só o dono do servidor ativa.", ephemeral=True)
    r = db.execute("SELECT dias, usada FROM keys WHERE k=?", (key.strip().upper(),)).fetchone()
    if not r: return await i.response.send_message("❌ Key inválida.", ephemeral=True)
    if r[1]: return await i.response.send_message("❌ Essa key já foi usada.", ephemeral=True)
    base = max(time.time(), licenca_ate(i.guild_id))   # se já tem, soma os dias
    ate = base + r[0] * 86400
    db.execute("UPDATE keys SET usada=1, guild=? WHERE k=?", (i.guild_id, key.strip().upper()))
    db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (f"lic_{i.guild_id}", str(ate))); db.commit()
    await i.response.send_message(embed=caixa("✅ Licença ativada", f"+{r[0]} dias · válida até {discord.utils.format_dt(discord.utils.utcnow() + __import__('datetime').timedelta(seconds=ate - time.time()), 'F')}"))


@arv.command(description="Mostra quanto tempo de licença falta neste servidor")
async def licenca(i: discord.Interaction):
    ate = licenca_ate(i.guild_id)
    if ate < time.time():
        return await i.response.send_message(embed=caixa("🔒 Sem licença", "Usa `/ativar` com uma key."), ephemeral=True)
    dias = int((ate - time.time()) // 86400)
    await i.response.send_message(embed=caixa("🔑 Licença", f"Faltam **{dias} dias**."), ephemeral=True)


# ---------------- mensagem automática ----------------
CREATE_AUTO = db.execute("CREATE TABLE IF NOT EXISTS auto (id INTEGER PRIMARY KEY AUTOINCREMENT, canal INTEGER, minutos INTEGER, texto TEXT, ultimo REAL DEFAULT 0)")


async def laco_auto():
    await bot.wait_until_ready()
    while not bot.is_closed():
        for aid, canal, minutos, texto, ultimo in db.execute("SELECT id, canal, minutos, texto, ultimo FROM auto").fetchall():
            if time.time() - ultimo >= minutos * 60:
                ch = bot.get_channel(canal)
                if ch:
                    try: await ch.send(embed=caixa("📢 AVISO", texto.replace("\\n", "\n")))
                    except Exception: pass
                db.execute("UPDATE auto SET ultimo=? WHERE id=?", (time.time(), aid)); db.commit()
        await asyncio.sleep(30)


@arv.command(description="(ADM) Mensagem automática: o bot manda sozinho de tempos em tempos")
@app_commands.describe(minutos="De quantos em quantos minutos (mín. 5)", texto="A mensagem (use \\n pra pular linha)")
async def automatica(i: discord.Interaction, canal: discord.TextChannel, minutos: app_commands.Range[int, 5, 10080], texto: str):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    c = db.execute("INSERT INTO auto (canal, minutos, texto) VALUES (?,?,?)", (canal.id, minutos, texto)); db.commit()
    await i.response.send_message(f"✅ Mensagem automática **#{c.lastrowid}** em {canal.mention} a cada {minutos} min. Pra parar: `/parar_automatica {c.lastrowid}`", ephemeral=True)


@arv.command(description="(ADM) Lista e para as mensagens automáticas")
async def parar_automatica(i: discord.Interaction, numero: int | None = None):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    if numero:
        db.execute("DELETE FROM auto WHERE id=?", (numero,)); db.commit()
        return await i.response.send_message(f"🛑 Automática #{numero} parada.", ephemeral=True)
    l = db.execute("SELECT id, canal, minutos, texto FROM auto").fetchall()
    await i.response.send_message("\n".join(f"**#{a}** <#{c}> · {m} min · {t[:60]}" for a, c, m, t in l) or "Nenhuma.", ephemeral=True)


# ---------------- PV pros membros ----------------
@arv.command(description="(Dono) Manda uma mensagem no PV dos membros do servidor (ou de um cargo)")
@app_commands.describe(texto="A mensagem", cargo="Só pra quem tem esse cargo (vazio = todos)")
async def pv(i: discord.Interaction, texto: str, cargo: discord.Role | None = None):
    if not (isinstance(i.user, discord.Member) and i.user.guild_permissions.manage_guild):
        return await i.response.send_message("Só o dono do servidor.", ephemeral=True)
    alvos = [m for m in (cargo.members if cargo else i.guild.members) if not m.bot]
    if not alvos:
        return await i.response.send_message("Pro /pv funcionar: liga **Intenção dos membros do servidor** no portal do Discord (aba Bot) e liga o bot com `JC_MEMBROS=1` antes do token.", ephemeral=True)
    await i.response.send_message(f"📨 Mandando pra {len(alvos)} pessoas… (devagar, pro Discord não bloquear o bot)", ephemeral=True)
    ok = 0
    for m in alvos:
        try:
            await m.send(embed=caixa(f"📨 {nome()}", texto.replace("\\n", "\n"))); ok += 1
        except Exception: pass
        await asyncio.sleep(1.5)
    await i.followup.send(f"✅ Entregue pra {ok} de {len(alvos)} (quem fechou o PV não recebe).", ephemeral=True)


@arv.command(description="(Dono) Escolhe cargos, canal de logs e categoria das partidas")
@app_commands.describe(cargo_adm="Cargo que manda em tudo no bot", cargo_mediador="Cargo que pode mediar as partidas",
                       canal_logs="Canal onde aparecem vitórias e derrotas", categoria_partidas="Categoria onde abrem as salas das partidas")
async def config(i: discord.Interaction, taxa: str | None = None, mensagem_pagamento: str | None = None, cargo_adm: discord.Role | None = None, cargo_mediador: discord.Role | None = None,
                 canal_logs: discord.TextChannel | None = None, categoria_partidas: discord.CategoryChannel | None = None):
    if not (isinstance(i.user, discord.Member) and i.user.guild_permissions.manage_guild):
        return await i.response.send_message("Só o dono do servidor (Gerenciar servidor).", ephemeral=True)
    g = i.guild_id
    if mensagem_pagamento:
        db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (f"recado_{g}", mensagem_pagamento.replace("\\n", "\n")))
    if taxa is not None:
        try: db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (f"taxa_{g}", str(round(float(taxa.replace("JC$", "").replace("PG$", "").replace(",", ".")) * 100))))
        except ValueError: return await i.response.send_message("Taxa inválida. Ex.: 0,15", ephemeral=True)
    for k, v in ((f"cargo_adm_{g}", cargo_adm), (f"cargo_mediador_{g}", cargo_mediador), (f"logs_{g}", canal_logs), (f"categoria_{g}", categoria_partidas)):
        if v: db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (k, str(v.id)))
    db.commit()
    def mostra(k, tipo):
        v = cfg(f"{k}_{g}"); return (f"<@&{v}>" if tipo == "c" else f"<#{v}>") if v else "`não escolhido`"
    e = caixa("⚙️ Configuração do bot", "")
    e.add_field(name="📝 Mensagem do pagamento", value=cfg(f"recado_{g}", "padrão"), inline=False)
    e.add_field(name="💼 Taxa por jogador", value=jc(int(cfg(f"taxa_{g}", "0") or 0)), inline=False)
    e.add_field(name="👑 Cargo ADM", value=mostra("cargo_adm", "c"), inline=True)
    e.add_field(name="🛡️ Cargo Mediador", value=mostra("cargo_mediador", "c"), inline=True)
    e.add_field(name="📋 Canal de logs", value=mostra("logs", "t"), inline=False)
    e.add_field(name="📁 Categoria das partidas", value=mostra("categoria", "t"), inline=False)
    e.add_field(name="🎮 Filas", value="Usa `/painel` → escolhe o modo e o **canal** onde a fila 1v1, 2v2 ou 4v4 vai ficar.", inline=False)
    await i.response.send_message(embed=e, ephemeral=True)


@arv.command(description="(ADM) Muda o visual: banner (foto ou GIF), logo, nome e cor")
async def visual(i: discord.Interaction, banner_url: str | None = None, logo_url: str | None = None, nome_org: str | None = None, cor_hex: str | None = None, emoji: str | None = None, nome_moeda: str | None = None):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    for k, v in (("banner", banner_url), ("logo", logo_url), ("nome", nome_org), ("emoji", emoji), ("moeda", nome_moeda.upper().replace("$", "") if nome_moeda else None)):
        if v: db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (k, v.strip()))
    if cor_hex:
        try: db.execute("INSERT OR REPLACE INTO cfg VALUES ('cor', ?)", (str(int(cor_hex.strip().lstrip("#"), 16)),))
        except ValueError: return await i.response.send_message("Cor inválida. Ex.: #FF6A1F", ephemeral=True)
    db.commit()
    await i.response.send_message(embed=caixa("✅ Visual atualizado", "Assim que vai ficar:").set_image(url=banner()), ephemeral=True)


# ---------------- ticket ----------------
# cada opção abre o ticket DENTRO do canal dela (tópico privado no canal de atendimento)
TIPOS_TICKET = {"suporte": ("🆘", "Suporte / ajuda"), "duvida": ("❓", "Tirar dúvida"), "reembolso": ("↩️", "Reembolso"),
                "receber-evento": ("🎁", "Receber evento"), "vaga-adm": ("🛡️", "Vaga de ADM"), "divulgação": ("📣", "Pedir divulgação"),
                "parceria": ("🤝", "Fazer parceria")}


class SelTicket(discord.ui.Select):
    def __init__(self):
        super().__init__(placeholder="Escolhe o tipo de atendimento", custom_id="jc_ticket",
                         options=[discord.SelectOption(label=n, value=k, emoji=e) for k, (e, n) in TIPOS_TICKET.items()])

    async def callback(self, i: discord.Interaction):
        g = i.guild; tipo = self.values[0]; emo_t, nomeT = TIPOS_TICKET[tipo]
        alvo = discord.utils.get(g.text_channels, name=f"{emo()}・{tipo}") or discord.utils.find(lambda c: c.name.endswith(f"・{tipo}"), g.text_channels)
        if not alvo:
            return await i.response.send_message(f"Não achei o canal de **{nomeT}**. O dono precisa rodar o /setup.", ephemeral=True)
        try:
            t = await alvo.create_thread(name=f"{emo_t} {tipo} · {i.user.display_name}"[:90], type=discord.ChannelType.private_thread, invitable=False)
            await t.add_user(i.user)
        except discord.Forbidden:
            return await i.response.send_message("O bot não tem permissão de criar tópico privado nesse canal.", ephemeral=True)
        nomes = ("👑 Dono", "💼 Gerente", "🛡️ ADM", "🎧 Suporte")
        staff = [r for r in [discord.utils.get(g.roles, name=n) for n in nomes] + [g.get_role(int(cfg(f"cargo_adm_{g.id}", "0") or 0))] if r]
        staff = list(dict.fromkeys(staff))
        e = caixa(f"{emo_t} {nomeT}", f"Fala, {i.user.mention}! Explica aqui o que tu precisa que a equipe já te responde.")
        await t.send(f"{i.user.mention} {' '.join(r.mention for r in staff)}", embed=e, view=FecharTicket())
        await i.response.send_message(f"✅ Ticket aberto em {alvo.mention}: {t.mention}", ephemeral=True)
        await registrar(g, f"🎫 Ticket · {nomeT}", f"{i.user.mention} abriu {t.mention}")


class PainelTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None); self.add_item(SelTicket())


def eh_staff(i: discord.Interaction):
    return cargo_ok(i.user, "adm", "mediador") or any(r.name in ("👑 Dono", "💼 Gerente", "🛡️ ADM", "🎧 Suporte") for r in getattr(i.user, "roles", []))


class ModalRenomear(discord.ui.Modal, title="Renomear ticket"):
    nome = discord.ui.TextInput(label="Novo nome", max_length=90)

    async def on_submit(self, i: discord.Interaction):
        await i.channel.edit(name=self.nome.value)
        await i.response.send_message(f"✏️ Renomeado pra **{self.nome.value}**.")


class ModalAdd(discord.ui.Modal, title="Adicionar pessoa"):
    quem = discord.ui.TextInput(label="ID ou @ da pessoa", max_length=40)

    async def on_submit(self, i: discord.Interaction):
        uid = "".join(c for c in self.quem.value if c.isdigit())
        try:
            m = await i.guild.fetch_member(int(uid))
            await i.channel.add_user(m) if isinstance(i.channel, discord.Thread) else await i.channel.set_permissions(m, view_channel=True, send_messages=True)
            await i.response.send_message(f"➕ {m.mention} entrou no ticket.")
        except Exception:
            await i.response.send_message("Não achei essa pessoa.", ephemeral=True)


class FecharTicket(discord.ui.View):
    """Painel do ticket: só a equipe usa."""
    def __init__(self):
        super().__init__(timeout=None)

    async def interaction_check(self, i: discord.Interaction) -> bool:
        if not eh_staff(i):
            await i.response.send_message("Só a equipe mexe no ticket.", ephemeral=True); return False
        return True

    @discord.ui.button(label="Assumir", style=discord.ButtonStyle.success, emoji="🙋", custom_id="jc_tk_assumir")
    async def assumir(self, i: discord.Interaction, b):
        b.disabled = True; b.label = f"Assumido por {i.user.display_name}"
        await i.response.edit_message(view=self)
        await i.channel.send(embed=caixa("🙋 Ticket assumido", f"{i.user.mention} vai te atender."))

    @discord.ui.button(label="Renomear", style=discord.ButtonStyle.secondary, emoji="✏️", custom_id="jc_tk_renomear")
    async def renomear(self, i: discord.Interaction, _):
        await i.response.send_modal(ModalRenomear())

    @discord.ui.button(label="Adicionar", style=discord.ButtonStyle.secondary, emoji="➕", custom_id="jc_tk_add")
    async def adicionar(self, i: discord.Interaction, _):
        await i.response.send_modal(ModalAdd())

    @discord.ui.button(label="Chamar equipe", style=discord.ButtonStyle.primary, emoji="🔔", custom_id="jc_tk_chamar")
    async def chamar(self, i: discord.Interaction, _):
        rs = [r for r in (discord.utils.get(i.guild.roles, name=n) for n in ("💼 Gerente", "🛡️ ADM", "🎧 Suporte")) if r]
        await i.response.send_message(f"🔔 {' '.join(r.mention for r in rs)} chamados por {i.user.mention}.")

    @discord.ui.button(label="Fechar", style=discord.ButtonStyle.danger, emoji="🔒", custom_id="jc_fechar_ticket")
    async def fechar(self, i: discord.Interaction, _):
        await i.response.send_message("🔒 Ticket fechado.")
        await registrar(i.guild, "🔒 Ticket fechado", f"{i.channel.mention} fechado por {i.user.mention}")
        await asyncio.sleep(3)
        try:
            if isinstance(i.channel, discord.Thread): await i.channel.edit(archived=True, locked=True)
            else: await i.channel.delete(reason="Ticket fechado")
        except Exception: pass


@arv.command(description="(ADM) Põe o painel de ticket neste canal")
async def ticket(i: discord.Interaction):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    await i.response.send_message(embed=painel_ticket_embed(), view=PainelTicket())


def painel_ticket_embed():
    e = caixa("🎫 ATENDIMENTO", "Precisa de ajuda, tem dúvida, problema ou quer parceria?\nEscolhe a opção abaixo que abre um canal só teu com o suporte.")
    e.set_image(url=banner())
    return e


# ---------------- setup automático ----------------
@arv.command(description="(Dono) Cria todos os canais e cargos que o bot precisa, já configurado")
async def setup(i: discord.Interaction):
    if not (isinstance(i.user, discord.Member) and i.user.guild_permissions.manage_guild):
        return await i.response.send_message("Só o dono do servidor (Gerenciar servidor).", ephemeral=True)
    await i.response.send_message("⏳ Montando o servidor…", ephemeral=True)
    g = i.guild
    try:
        P = discord.Permissions
        mod = P(manage_messages=True, kick_members=True, moderate_members=True, move_members=True, mute_members=True, deafen_members=True,
                manage_nicknames=True, view_audit_log=True, mention_everyone=True, attach_files=True, embed_links=True, read_message_history=True)

        faltou = []

        async def cargo(nome, cor, perms):
            r = discord.utils.get(g.roles, name=nome)
            if r: return r
            try:
                return await g.create_role(name=nome, colour=discord.Colour(cor), hoist=True, mentionable=True, permissions=perms)
            except discord.Forbidden:
                # bot sem Administrador: cria o cargo sem as permissões fortes (o dono põe depois)
                faltou.append(nome)
                return await g.create_role(name=nome, colour=discord.Colour(cor), hoist=True, mentionable=True)
        # do mais alto pro mais baixo
        dono = await cargo("👑 Dono", 0xFFD34E, P(administrator=True))
        await cargo("💼 Gerente", 0xFF2E2E, P(administrator=True))
        dirss = await cargo("🕵️ Diretor SS", 0x9B5CFF, mod)
        ss = await cargo("🔎 SS", 0xB98CFF, P(moderate_members=True, attach_files=True, embed_links=True, read_message_history=True, move_members=True))
        adm = await cargo("🛡️ ADM", 0xFF6A1F, mod | P(manage_channels=True, manage_roles=True))
        med = await cargo("⚖️ Mediador", 0xFFA43A, mod)
        sup = await cargo("🎧 Suporte", 0x3D9BFF, P(manage_messages=True, moderate_members=True, attach_files=True, embed_links=True, read_message_history=True))
        await cargo("🎮 Jogador", 0xBFC6D4, P.none())
        staff = {g.default_role: discord.PermissionOverwrite(view_channel=False), adm: discord.PermissionOverwrite(view_channel=True), med: discord.PermissionOverwrite(view_channel=True), sup: discord.PermissionOverwrite(view_channel=True), dono: discord.PermissionOverwrite(view_channel=True), dirss: discord.PermissionOverwrite(view_channel=True),
                 g.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True)}
        so_ler = {g.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=False), g.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}

        async def cat(nome, perm=None):
            return discord.utils.get(g.categories, name=nome) or await g.create_category(nome, overwrites=perm or {})

        async def canal(nome, c, perm=None):
            return discord.utils.get(c.text_channels, name=nome) or await g.create_text_channel(nome, category=c, overwrites=perm or {})

        voz = {g.default_role: discord.PermissionOverwrite(view_channel=True, connect=True)}
        # ordem organizada, padrão de servidor de org: categoria minúscula, canal "emoji・nome"
        c_info = await cat("informações")
        regras = await canal("📚・regras", c_info, so_ler)
        avisos = await canal("📢・avisos", c_info, so_ler)
        await canal("🏆・ranking", c_info, so_ler)
        await canal("📝・vagas", c_info, so_ler)
        await canal(f"{emo()}・transmitir-tela", c_info, so_ler)
        await canal("📊・feedback-adm", c_info)
        await canal("🎰・lojinha", c_info, so_ler)
        await canal("💬・chat", c_info)
        c_ev = await cat("eventos")
        for n in ("🎁・1-vt-3-no-pix-22h", "🎁・2-vt-5-no-pix-20h", "🎁・2-vt-4-no-pix-14h", "🎁・1-vt-1-no-pix"):
            await canal(n, c_ev, so_ler)
        await canal("💰・evento-pagos", c_ev, so_ler)
        c_part = await cat("partidas", staff)
        c_tick = await cat("atendimento")
        abrir = await canal("📢・ticket", c_tick, so_ler)
        for n in TIPOS_TICKET:
            await canal(f"{emo()}・{n}", c_tick, so_ler)
        c_tickets = await cat("tickets", staff)
        filas = {}
        for nomecat, suf in (("mob", "mobile"), ("misto", "misto"), ("emu", "emulador")):
            c = await cat(nomecat)
            for m in [k for k in MODOS if k.endswith(suf)]:
                filas[m] = await canal(f"{emo()}・{m}", c, so_ler)
        await canal("🏆・ranking-diario", c_info, so_ler)
        c_tel = await cat("telagem")
        await canal("🔎・regras-telagem", c_tel, so_ler)
        await canal("🕵️・blacklist", c_tel, so_ler)
        await canal("🕵️・exposed", c_tel, so_ler)
        c_staff = await cat("staff", staff)
        await canal("💼・chat-staff", c_staff, staff)
        logs = await canal("📋・logs-partidas", c_staff, staff)
        so_ss = {g.default_role: discord.PermissionOverwrite(view_channel=False), ss: discord.PermissionOverwrite(view_channel=True), dirss: discord.PermissionOverwrite(view_channel=True),
                 dono: discord.PermissionOverwrite(view_channel=True), g.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
        chss = await canal("🔎・chamados-ss", c_staff, so_ss)
        c_voz = await cat("voz")
        for n in ("🔊・geral", "🎮・partida 1", "🎮・partida 2", "🎮・partida 3"):
            if not discord.utils.get(c_voz.voice_channels, name=n): await g.create_voice_channel(n, category=c_voz, overwrites=voz)
        if not [m async for m in regras.history(limit=1)]:
            r = caixa("📜 REGRAS DA TROPA", "**1.** Respeita todo mundo.\n**2.** Proibido hack, mod ou qualquer vantagem ilegal: o SS analisa.\n"
                      "**3.** Na partida, obedece o mediador.\n**4.** Print do resultado no canal da partida.\n**5.** Quem sair da partida perde.\n**6.** Dúvida? Abre ticket.")
            r.set_image(url=banner()); await regras.send(embed=r)
        for k, v in ((f"cargo_adm_{g.id}", adm.id), (f"cargo_mediador_{g.id}", med.id), (f"logs_{g.id}", logs.id),
                     (f"categoria_{g.id}", c_part.id), (f"cat_ticket_{g.id}", c_tickets.id),
                     (f"cargo_ss_{g.id}", ss.id), (f"cargo_dirss_{g.id}", dirss.id), (f"chamados_ss_{g.id}", chss.id)):
            db.execute("INSERT OR REPLACE INTO cfg VALUES (?,?)", (k, str(v)))
        db.commit()
        for m, ch in filas.items():
            for v in sorted(valores(g.id), reverse=True):
                MSGS[(v, m)] = await ch.send(embed=embed_fila(v, m), view=BotoesFila(v, m))
        await abrir.send(embed=painel_ticket_embed(), view=PainelTicket())
    except discord.Forbidden:
        return await i.followup.send("❌ O bot precisa das permissões **Gerenciar canais** e **Gerenciar cargos**. Sobe o cargo do bot pro topo e tenta de novo.", ephemeral=True)
    txt = (f"✅ **Pronto!** Criei:\n• Cargos 👑 Dono, 💼 Gerente, 🕵️ Diretor SS, 🔎 SS, 🛡️ ADM, ⚖️ Mediador, 🎧 Suporte e 🎮 Jogador\n• Canal {chss.mention} (só SS)\n• Filas: {' '.join(c.mention for c in filas.values())}\n"
           f"• Logs: {logs.mention} · Tickets: {abrir.mention}\n• Categorias de partidas e tickets\n\n"
           "Agora só dá os cargos pra tua equipe. ⚠️ O cargo do bot precisa ficar no topo."
           + (f"\n\n⚠️ Sem permissão de Administrador, criei sem as permissões fortes: {', '.join(faltou)}. Coloca elas na mão ou dá Administrador pro bot e roda de novo." if faltou else ""))
    await i.followup.send(embed=caixa("⚙️ Servidor montado", txt), ephemeral=True)


# ---------------- loja (só cargos do Discord) ----------------
@arv.command(description="Vê a loja de cargos")
async def loja(i: discord.Interaction):
    itens = db.execute("SELECT cargo, preco FROM loja WHERE guild=? ORDER BY preco", (i.guild_id,)).fetchall()
    txt = "\n".join(f"<@&{c}> — **{jc(p)}**" for c, p in itens) or "Loja vazia. ADM: `/cargoloja`."
    await i.response.send_message(embed=caixa("🛒 Loja da Tropa", txt + "\n\nCompra com `/comprar`."))


@arv.command(description="Compra um cargo da loja")
async def comprar(i: discord.Interaction, cargo: discord.Role):
    r = db.execute("SELECT preco FROM loja WHERE guild=? AND cargo=?", (i.guild_id, cargo.id)).fetchone()
    if not r:
        return await i.response.send_message("Esse cargo não tá na loja.", ephemeral=True)
    if jog(i.user.id)[0] < r[0]:
        return await i.response.send_message("Moedas insuficientes.", ephemeral=True)
    try:
        await i.user.add_roles(cargo, reason="Loja Tropa JC")
    except discord.Forbidden:
        return await i.response.send_message("O bot não tem permissão pra dar esse cargo (sobe o cargo do bot).", ephemeral=True)
    somar(i.user.id, -r[0])
    await i.response.send_message(f"✅ Tu comprou {cargo.mention}!")


# ---------------- ADM ----------------
@arv.command(description="(ADM) Dá moedas pra alguém (ex.: curtiu o vídeo)")
async def dar(i: discord.Interaction, membro: discord.Member, reais: app_commands.Range[float, 0.01, 1000000.0]):
    moedas = round(reais * 100)
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    somar(membro.id, moedas)
    await i.response.send_message(f"💵 {membro.mention} ganhou **{jc(moedas)}**!")


@arv.command(description="(ADM) Tira moedas de alguém")
async def tirar(i: discord.Interaction, membro: discord.Member, reais: app_commands.Range[float, 0.01, 1000000.0]):
    moedas = round(reais * 100)
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    somar(membro.id, -moedas)
    await i.response.send_message(f"{membro.mention} perdeu {jc(moedas)}.", ephemeral=True)


@arv.command(description="(ADM) Cria um código de moedas (pra pôr no vídeo)")
async def codigo(i: discord.Interaction, reais: app_commands.Range[float, 0.01, 100000.0], usos: app_commands.Range[int, 1, 100000], nome: str | None = None):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    moedas = round(reais * 100)
    c = (nome or "JC" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))).upper()
    db.execute("INSERT OR REPLACE INTO codigo VALUES (?,?,?)", (c, moedas, usos)); db.commit()
    await i.response.send_message(f"✅ Código **{c}** · {jc(moedas)} · {usos} usos. A galera usa `/resgatar {c}`.", ephemeral=True)


@arv.command(description="(ADM) Põe ou tira um cargo da loja (preço 0 = tira)")
async def cargoloja(i: discord.Interaction, cargo: discord.Role, reais: app_commands.Range[float, 0.0, 1000000.0]):
    preco = round(reais * 100)
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    if preco == 0:
        db.execute("DELETE FROM loja WHERE guild=? AND cargo=?", (i.guild_id, cargo.id))
    else:
        db.execute("INSERT OR REPLACE INTO loja VALUES (?,?,?)", (i.guild_id, cargo.id, preco))
    db.commit()
    await i.response.send_message("✅ Loja atualizada.", ephemeral=True)


@arv.command(description="Lista os comandos")
async def ajuda(i: discord.Interaction):
    await i.response.send_message(embed=caixa("📖 Bot da Tropa JC", (
        "**/diario** pega moedas todo dia\n**/saldo** · **/rank**\n**/resgatar** código dos vídeos\n"
        "**/desafiar** x1\n"
        "**/loja** · **/comprar** cargos\n**/painel** (ADM) põe o painel de filas\n\n💵 JC$ é o dinheiro da Tropa: não se compra e não vira dinheiro de verdade.")), ephemeral=True)


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("Falta a variável DISCORD_TOKEN.")
    try:
        bot.run(token)
    except discord.PrivilegedIntentsRequired:
        raise SystemExit("\n⚠️ Liga a chavinha 'Intenção dos membros do servidor' no portal do Discord (aba Bot) e salva. Depois liga o bot de novo.")
