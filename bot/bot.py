"""Bot da Tropa JC (Discord) — moeda JC só de diversão (não compra nem vira dinheiro).

Comandos (barra /):
  Jogadores: /diario /saldo /rank /desafiar /fila /sairfila /resgatar /loja /comprar /ajuda
  ADM (permissão "Gerenciar servidor" ou cargo ADM): /dar /tirar /resultado /entregar /codigo /cargoloja

Token: variável de ambiente DISCORD_TOKEN (nunca no código).
"""
import os, sqlite3, time, random, string
import discord
from discord import app_commands

BANCO = os.environ.get("JC_BANCO", os.path.join(os.path.dirname(__file__), "tropa.db"))
DIARIO = 500                   # JC$ 5,00 por dia (valores guardados em centavos)
VALORES = [100, 500, 1000, 2000, 5000, 10000]   # filas: JC$ 1 até JC$ 100
MODOS = {"1v1": 2, "2v2": 4, "4v4": 8}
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
""")
db.commit()


def jog(uid):
    db.execute("INSERT OR IGNORE INTO jog (id) VALUES (?)", (uid,))
    return db.execute("SELECT moedas, vit, der, diario FROM jog WHERE id=?", (uid,)).fetchone()


def somar(uid, q):
    jog(uid); db.execute("UPDATE jog SET moedas = MAX(0, moedas + ?) WHERE id=?", (q, uid)); db.commit()


def jc(c):
    """Formata centavos como dinheiro JC: JC$ 1.234,50"""
    return "JC$ " + f"{c / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def caixa(titulo, texto=""):
    return discord.Embed(title=titulo, description=texto, color=COR)


def eh_adm(i: discord.Interaction):
    m = i.user
    return isinstance(m, discord.Member) and (m.guild_permissions.manage_guild or any(r.name.upper() in ("ADM", "ADMIN", "SUPORTE") for r in m.roles))


intents = discord.Intents.default()
bot = discord.Client(intents=intents)
arv = app_commands.CommandTree(bot)


@bot.event
async def on_ready():
    bot.add_view(Painel())
    await arv.sync()
    print(f"Bot ligado como {bot.user}")


# ---------------- moeda ----------------
@arv.command(description="Pega teu JC$ do dia")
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


@arv.command(description="Desafia alguém valendo JC$")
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
@arv.command(description="Entra na fila pra jogar (sem aposta)")
@app_commands.choices(modo=[app_commands.Choice(name=m, value=m) for m in MODOS])
async def fila(i: discord.Interaction, modo: app_commands.Choice[str]):
    db.execute("INSERT OR IGNORE INTO fila VALUES (?,?,?)", (modo.value, i.user.id, time.time())); db.commit()
    ids = [u for (u,) in db.execute("SELECT uid FROM fila WHERE modo=? ORDER BY em", (modo.value,)).fetchall()]
    precisa = MODOS[modo.value]
    if len(ids) < precisa:
        return await i.response.send_message(embed=caixa(f"🎮 Fila {modo.value}", f"{i.user.mention} entrou. **{len(ids)}/{precisa}** jogadores."))
    escolhidos = ids[:precisa]
    db.executemany("DELETE FROM fila WHERE modo=? AND uid=?", [(modo.value, u) for u in escolhidos])
    random.shuffle(escolhidos)
    t1, t2 = escolhidos[:precisa // 2], escolhidos[precisa // 2:]
    c = db.execute("INSERT INTO partida (modo, jogadores, canal, estado, em) VALUES (?,?,?,?,?)",
                   (modo.value, ",".join(map(str, escolhidos)), i.channel_id, "esperando_sala", time.time())); db.commit()
    txt = (f"**Time 1:** {' '.join(f'<@{u}>' for u in t1)}\n**Time 2:** {' '.join(f'<@{u}>' for u in t2)}\n\n"
           f"⏳ Criando a sala… o ID e a senha chegam no teu privado.\n(ADM: `/entregar {c.lastrowid} ID SENHA`)")
    await i.response.send_message(" ".join(f"<@{u}>" for u in escolhidos), embed=caixa(f"✅ Partida #{c.lastrowid} · {modo.value}", txt))


@arv.command(description="Sai da fila")
async def sairfila(i: discord.Interaction):
    db.execute("DELETE FROM fila WHERE uid=?", (i.user.id,)); db.commit()
    await i.response.send_message("Saiu da fila.", ephemeral=True)


@arv.command(description="(ADM ou bot de sala) Manda ID e senha da sala pros jogadores da partida")
async def entregar(i: discord.Interaction, partida: int, sala_id: str, senha: str):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    r = db.execute("SELECT jogadores, modo FROM partida WHERE id=?", (partida,)).fetchone()
    if not r:
        return await i.response.send_message("Partida não encontrada.", ephemeral=True)
    falhou = []
    for u in map(int, r[0].split(",")):
        try:
            await (await bot.fetch_user(u)).send(embed=caixa(f"🎮 Tua sala · Partida #{partida} ({r[1]})", f"**ID:** `{sala_id}`\n**Senha:** `{senha}`\nBoa partida! 🔥"))
        except Exception:
            falhou.append(f"<@{u}>")
    db.execute("UPDATE partida SET estado='sala_entregue' WHERE id=?", (partida,)); db.commit()
    await i.response.send_message("✅ Sala enviada no privado." + (f"\nNão consegui mandar pra: {' '.join(falhou)} (privado fechado)." if falhou else ""), ephemeral=True)



# ---------------- painel de filas com botões (estilo bot de sala) ----------------
# fila em memória: (valor, modo) -> lista de ids
FILAS: dict[tuple[int, str], list[int]] = {}


class Painel(discord.ui.View):
    """Painel fixo: escolhe o modo e o valor (em JC$) e entra na fila. Sem digitar nada."""
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(SelModo())
        self.add_item(SelValor())

    @discord.ui.button(label="Entrar na fila", style=discord.ButtonStyle.success, custom_id="jc_entrar", row=2)
    async def entrar(self, i: discord.Interaction, _):
        esc = ESCOLHA.get(i.user.id, ("1v1", VALORES[0]))
        await entrar_fila(i, esc[0], esc[1])

    @discord.ui.button(label="Sair da fila", style=discord.ButtonStyle.secondary, custom_id="jc_sair", row=2)
    async def sair(self, i: discord.Interaction, _):
        for k, l in FILAS.items():
            if i.user.id in l:
                l.remove(i.user.id); somar(i.user.id, k[0])
        await i.response.send_message("Saiu da fila (o valor voltou pro teu saldo).", ephemeral=True)

    @discord.ui.button(label="Meu saldo", style=discord.ButtonStyle.primary, custom_id="jc_saldo", row=2)
    async def meu_saldo(self, i: discord.Interaction, _):
        m, v, d, _ = jog(i.user.id)
        await i.response.send_message(f"💵 **{jc(m)}** · {v} vitórias · {d} derrotas", ephemeral=True)


ESCOLHA: dict[int, tuple[str, int]] = {}


class SelModo(discord.ui.Select):
    def __init__(self):
        super().__init__(placeholder="Modo: 1v1, 2v2 ou 4v4", custom_id="jc_modo", row=0,
                         options=[discord.SelectOption(label=m, value=m) for m in MODOS])

    async def callback(self, i: discord.Interaction):
        v = ESCOLHA.get(i.user.id, ("1v1", VALORES[0]))[1]
        ESCOLHA[i.user.id] = (self.values[0], v)
        await i.response.send_message(f"Modo **{self.values[0]}** · valor **{jc(v)}**. Toca em *Entrar na fila*.", ephemeral=True)


class SelValor(discord.ui.Select):
    def __init__(self):
        super().__init__(placeholder="Valor da partida (JC$)", custom_id="jc_valor", row=1,
                         options=[discord.SelectOption(label=jc(v), value=str(v)) for v in VALORES])

    async def callback(self, i: discord.Interaction):
        m = ESCOLHA.get(i.user.id, ("1v1", VALORES[0]))[0]
        ESCOLHA[i.user.id] = (m, int(self.values[0]))
        await i.response.send_message(f"Modo **{m}** · valor **{jc(int(self.values[0]))}**. Toca em *Entrar na fila*.", ephemeral=True)


async def entrar_fila(i: discord.Interaction, modo: str, valor: int):
    l = FILAS.setdefault((valor, modo), [])
    if i.user.id in l:
        return await i.response.send_message("Tu já tá nessa fila.", ephemeral=True)
    if jog(i.user.id)[0] < valor:
        return await i.response.send_message(f"Saldo insuficiente. Tu tem {jc(jog(i.user.id)[0])}.", ephemeral=True)
    somar(i.user.id, -valor); l.append(i.user.id)
    precisa = MODOS[modo]
    if len(l) < precisa:
        return await i.response.send_message(f"✅ Entrou na fila **{modo} · {jc(valor)}** ({len(l)}/{precisa}).", ephemeral=True)
    jogadores = l[:precisa]; del l[:precisa]
    random.shuffle(jogadores)
    await i.response.send_message("✅ Fila fechou! Abrindo tua sala…", ephemeral=True)
    await abrir_sala(i.guild, modo, valor, jogadores)


async def abrir_sala(guild: discord.Guild, modo: str, valor: int, jogadores: list[int]):
    c = db.execute("INSERT INTO partida (modo, jogadores, canal, estado, em) VALUES (?,?,?,?,?)",
                   (f"{modo}|{valor}", ",".join(map(str, jogadores)), 0, "aberta", time.time())); db.commit()
    pid = c.lastrowid
    perm = {guild.default_role: discord.PermissionOverwrite(view_channel=False), guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)}
    for r in guild.roles:
        if r.permissions.manage_guild or r.name.upper() in ("ADM", "ADMIN", "SUPORTE", "MEDIADOR"):
            perm[r] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    for u in jogadores:
        m = guild.get_member(u) or await guild.fetch_member(u)
        perm[m] = discord.PermissionOverwrite(view_channel=True, send_messages=True)
    canal = await guild.create_text_channel(f"partida-{pid}-{modo}", overwrites=perm, reason="Sala Tropa JC")
    db.execute("UPDATE partida SET canal=? WHERE id=?", (canal.id, pid)); db.commit()
    metade = len(jogadores) // 2
    t1, t2 = jogadores[:metade], jogadores[metade:]
    txt = (f"**Valor:** {jc(valor)} cada · **Prêmio:** {jc(valor * len(jogadores))} pro time vencedor\n\n"
           f"🔵 **Time 1:** {' '.join(f'<@{u}>' for u in t1)}\n🔴 **Time 2:** {' '.join(f'<@{u}>' for u in t2)}\n\n"
           "Mediador: cria a sala, manda o ID e a senha aqui e, no fim, aperta quem ganhou.")
    await canal.send(" ".join(f"<@{u}>" for u in jogadores), embed=caixa(f"🎮 Partida #{pid} · {modo}", txt), view=Mediador(pid, t1, t2, valor))


class Mediador(discord.ui.View):
    def __init__(self, pid, t1, t2, valor):
        super().__init__(timeout=None); self.pid, self.t1, self.t2, self.valor = pid, t1, t2, valor

    async def fechar(self, i: discord.Interaction, ganhou: list[int] | None):
        if not eh_adm(i):
            return await i.response.send_message("Só o mediador (ADM).", ephemeral=True)
        if db.execute("SELECT estado FROM partida WHERE id=?", (self.pid,)).fetchone()[0] != "aberta":
            return await i.response.send_message("Essa partida já foi fechada.", ephemeral=True)
        todos = self.t1 + self.t2
        if ganhou is None:   # cancelada: devolve
            for u in todos: somar(u, self.valor)
            txt = "❌ Partida cancelada. O valor voltou pra todo mundo."
        else:
            premio = self.valor * len(todos) // len(ganhou)
            for u in ganhou: somar(u, premio); db.execute("UPDATE jog SET vit = vit + 1 WHERE id=?", (u,))
            for u in todos:
                if u not in ganhou: db.execute("UPDATE jog SET der = der + 1 WHERE id=?", (u,))
            txt = f"🏆 Venceu: {' '.join(f'<@{u}>' for u in ganhou)} · **+{jc(premio)}** cada"
        db.execute("UPDATE partida SET estado='fim' WHERE id=?", (self.pid,)); db.commit()
        self.stop()
        await i.response.edit_message(view=None)
        await i.channel.send(embed=caixa(f"Partida #{self.pid} encerrada", txt + "\nEsse canal apaga em 2 minutos."))
        import asyncio; await asyncio.sleep(120)
        try: await i.channel.delete(reason="Partida encerrada")
        except Exception: pass

    @discord.ui.button(label="Time 1 venceu", style=discord.ButtonStyle.primary)
    async def v1(self, i, _): await self.fechar(i, self.t1)

    @discord.ui.button(label="Time 2 venceu", style=discord.ButtonStyle.danger)
    async def v2(self, i, _): await self.fechar(i, self.t2)

    @discord.ui.button(label="Cancelar", style=discord.ButtonStyle.secondary)
    async def cancelar(self, i, _): await self.fechar(i, None)


@arv.command(description="(ADM) Põe o painel de filas neste canal")
async def painel(i: discord.Interaction):
    if not eh_adm(i):
        return await i.response.send_message("Só ADM.", ephemeral=True)
    txt = ("Escolhe o **modo** e o **valor** e toca em **Entrar na fila**.\n"
           "Quando a fila fecha, abre uma sala só pra vocês com o mediador.\n\n"
           "💵 Tudo em **JC$**, o dinheiro da Tropa: ganha no /diario, nos códigos dos vídeos e nos eventos. Não se compra e não vira dinheiro de verdade.")
    # resposta direta do comando: funciona mesmo se o bot não tiver permissão de escrever no canal
    await i.response.send_message(embed=caixa("🎮 FILAS DA TROPA JC", txt), view=Painel())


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
        "**/desafiar** x1 valendo moeda JC\n**/fila** 1v1, 2v2 ou 4v4 (a sala chega no privado) · **/sairfila**\n"
        "**/loja** · **/comprar** cargos\n**/painel** (ADM) põe o painel de filas\n\n💵 JC$ é o dinheiro da Tropa: não se compra e não vira dinheiro de verdade.")), ephemeral=True)


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("Falta a variável DISCORD_TOKEN.")
    bot.run(token)
