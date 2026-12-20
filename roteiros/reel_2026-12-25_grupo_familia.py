"""Reel 25/12/2026 · estilo NOVO `chat`: "O grupo da família no Natal quando você fala que vai fazer ENEM 2027".
Conversa de grupo animada (balões entram de baixo com ease-out, "digitando..." antes de cada fala, a conversa sobe).
Legenda fixa no topo (gancho no 1º segundo). Som novo: valsa de caixinha de música 3/4 (melodia original),
"pop" de notificação a cada mensagem recebida e "swoosh" a cada mensagem enviada. Tudo gerado aqui.
Ensina: nota alta = ideia clara (não palavra difícil) e conclusão = retoma a tese E o repertório + proposta completa.
Uso: python3 reel_2026-12-25_grupo_familia.py [check t1 t2 ...]"""
import sys
from kit_2612 import *

NAME = "2026-12-25-grupo-da-familia-no-natal"
MSGS = [  # (quem, texto, tempo de leitura em s)
    ("Tia Cida", "e aí, vai fazer ENEM de novo?", 1.9),
    ("eu", "vou! quero 900+ em 2027", 1.8),
    ("Tio Zé", "redação é fácil. é só escrever bonito", 2.2),
    ("Vó", "e usar palavra difícil, meu filho", 2.1),
    ("eu", "vó, nota alta é ideia clara. palavra difícil não salva texto nenhum", 3.0),
    ("Primo Lucas", "eu terminei a minha com \"portanto, conclui-se que...\"", 2.7),
    ("eu", "a conclusão retoma a tese E o repertório que você usou", 2.8),
    ("eu", "e fecha com proposta completa: quem faz, o quê, como, pra quê e um detalhe", 3.4),
    ("Tia Cida", "anotei tudo kkkkk", 1.8),
    ("Tio Zé", "beleza. agora me diz: isso aqui é pavê ou é pra comer?", 3.0),
]
T0 = 0.9            # 1ª mensagem
TYPING = 0.55       # "digitando..." antes de cada fala dos outros
TOP, BOTTOM = 470, 1800   # área do chat
BW = 760            # largura máx. do balão

# linha do tempo
TIMES = []
t = T0
for who, txt, dur in MSGS:
    if who != "eu": t += TYPING
    TIMES.append(t); t += dur
T_END_CHAT = t + 0.4
T_CARD = T_END_CHAT + 0.3
TOTAL = T_CARD + 4.2

F_NAME = F(DMSANS, 30, 800); F_MSG = F(DMSANS, 44, 500)
_bub = {}
def bubble(i):
    if i in _bub: return _bub[i]
    who, txt, _ = MSGS[i]
    mine = who == "eu"
    body = text_block(txt, F_MSG, WHITE, maxw=BW - 60, align="left", lh=1.2)
    bw, bh = body.size
    name_h = 0 if mine else 44
    w, h = bw + 40, bh + 28 + name_h
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 34, fill=(BLUE if mine else NAVY3) + (255,))
    if not mine:
        im.alpha_composite(text_block(who, F_NAME, LIGHT, align="left"), (14, 4))
    im.alpha_composite(body, (8, 4 + name_h))
    _bub[i] = im
    return im

def typing_bubble(t):
    im = Image.new("RGBA", (170, 86), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 169, 85], 34, fill=NAVY3 + (255,))
    for k in range(3):
        ph = (t * 2.2 - k * 0.22) % 1.0
        dy = -10 * math.sin(math.pi * min(ph / 0.5, 1)) if ph < 0.5 else 0
        d.ellipse([40 + k * 36 - 11, 43 + dy - 11, 40 + k * 36 + 11, 43 + dy + 11], fill=MUTED)
    return im

def header(fr):
    d = ImageDraw.Draw(fr)
    d.rectangle([0, 300, W, 440], fill=NAVY2)
    # avatar do grupo: arvorezinha de Natal desenhada (triângulos azuis + estrela branca)
    cx, cy = 110, 370
    d.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], fill=NAVY3)
    for k, (wd, yy) in enumerate([(30, -14), (40, 4), (50, 22)]):
        d.polygon([(cx, cy - 34 + k * 18), (cx - wd, cy + yy + 6), (cx + wd, cy + yy + 6)], fill=BLUE)
    d.rectangle([cx - 6, cy + 28, cx + 6, cy + 38], fill=LIGHT)
    d.regular_polygon((cx, cy - 36, 9), 5, fill=WHITE)
    fr.alpha_composite(text_block("Família", F(DMSANS, 46, 800), WHITE, align="left"), (170, 318))
    fr.alpha_composite(text_block("Tia Cida, Tio Zé, Vó, Primo Lucas, você", F(DMSANS, 30, 500), MUTED, align="left"), (170, 374))

def caption(fr, t):
    s, a, dy = pop(t, 0.0, dur=0.2)
    place(fr, text_block("o grupo da família no Natal quando você fala que vai fazer ENEM 2027",
                         F(ARCHIVO, 54), WHITE, maxw=960, lh=1.12, hl=["ENEM", "2027"]), W / 2, 160 + dy, s, a)

def layout(t):
    """Lista (i, y_topo, x) das mensagens visíveis + deslocamento de rolagem suavizado."""
    items, y = [], 0
    for i, ti in enumerate(TIMES):
        if t < ti: break
        im = bubble(i)
        items.append((i, y, ti)); y += im.size[1] + 22
    h_total = y
    # rolagem: mantém o fim da conversa visível (ease-out a partir da chegada da última msg)
    def target(n_items, extra=0):
        hh = sum(bubble(k).size[1] + 22 for k in range(n_items)) + extra
        return max(0, hh - (BOTTOM - TOP - 120))
    n = len(items)
    typing = n < len(MSGS) and MSGS[n][0] != "eu" and t >= TIMES[n] - TYPING
    cur = target(n, 108 if typing else 0)
    prev = target(max(0, n - 1)) if not typing else target(n)
    tk = TIMES[n - 1] if n else 0
    if typing: tk = TIMES[n] - TYPING
    scroll = prev + (cur - prev) * ease_out((t - tk) / 0.35)
    return items, scroll, typing, h_total

def frame(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    if t >= T_CARD:
        end_card(fr, t, T_CARD + 0.05)
        return fr
    # saída da conversa (mais rápida que a entrada)
    out = ease_in((t - T_END_CHAT) / 0.25) if t >= T_END_CHAT else 0
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    header(layer)
    items, scroll, typing, h_total = layout(t)
    chat = Image.new("RGBA", (W, BOTTOM - TOP), (0, 0, 0, 0))
    for i, ytop, ti in items:
        im = bubble(i)
        mine = MSGS[i][0] == "eu"
        p = ease_out((t - ti) / 0.28)
        s = 0.9 + 0.1 * p
        w, h = im.size
        x = W - 50 - w if mine else 50
        y = ytop - scroll + 40 * (1 - p)
        sim = im.resize((int(w * s), int(h * s)), Image.BILINEAR) if s < 0.999 else im
        if p < 0.999:
            sim = sim.copy(); sim.putalpha(sim.getchannel("A").point(lambda v: int(v * p)))
        ox = x + (w - sim.size[0]) * (1 if mine else 0)  # cresce a partir do canto do remetente
        chat.alpha_composite(sim, (int(ox), int(y + (h - sim.size[1]))))
    if typing:
        tb = typing_bubble(t)
        chat.alpha_composite(tb, (50, int(h_total - scroll)))
    layer.alpha_composite(chat, (0, TOP))
    caption(layer, t)
    if out > 0:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * (1 - out))))
        fr.alpha_composite(layer, (0, int(-60 * out)))
    else:
        fr.alpha_composite(layer)
    return fr

def music(path):
    n = int(TOTAL * SR); out = np.zeros(n); add = adder(out)
    tt = lambda s: np.arange(int(s * SR)) / SR
    rng = np.random.default_rng(11)
    bpm = 138; bt = 60 / bpm          # valsa: 3 tempos por compasso
    def box(m, dur=1.2):               # caixinha de música: parcial inarmônica + decaimento rápido
        x = tt(dur); f = hz(m)
        return (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * 4.1 * f * x) * np.exp(-x * 12)) * np.exp(-x * 4.5)
    # melodia original em Dó maior (8 compassos, repete)
    mel = [(76, 2), (79, 1), (77, 2), (74, 1), (72, 2), (74, 1), (76, 3),
           (77, 2), (81, 1), (79, 2), (76, 1), (74, 2), (72, 1), (74, 3)]
    harm = [[48, 55, 64], [43, 50, 59], [45, 52, 60], [41, 48, 57]]
    t = 0.4; k = 0
    while t < TOTAL - 1:
        m, d = mel[k % len(mel)]
        add(box(m), t, 0.16); t += d * bt; k += 1
    bar = 0; t = 0.4
    while t < TOTAL - 1:
        ch = harm[bar % 4]
        add(box(ch[0] - 12, 1.6), t, 0.22)                 # baixo no tempo 1
        for beat in (1, 2):                                # acordes nos tempos 2 e 3
            for m in ch[1:]:
                add(box(m, 0.5), t + beat * bt, 0.05)
        sh = rng.standard_normal(int(0.05 * SR)) * np.exp(-tt(0.05) * 80)   # guizo suave
        for beat in range(3): add(np.diff(np.r_[0, sh]), t + beat * bt, 0.05)
        t += 3 * bt; bar += 1
    # notificação (recebida) e swoosh (enviada)
    x = tt(0.18)
    pop_in = (np.sin(2 * np.pi * 880 * x) * (x < 0.07) + np.sin(2 * np.pi * 1320 * x) * (x >= 0.07)) * np.exp(-x * 22)
    sw = rng.standard_normal(int(0.22 * SR)); sw = np.convolve(sw, np.ones(12) / 12, "same")
    sw *= np.sin(np.pi * np.linspace(0, 1, len(sw))) ** 2
    for i, ti in enumerate(TIMES):
        if MSGS[i][0] == "eu": add(sw, ti - 0.05, 0.35)
        else: add(pop_in, ti, 0.45)
    # final: acorde de caixinha mais longo no cartão
    for m in (72, 76, 79, 84): add(box(m, 3.0), T_CARD + 0.05, 0.12)
    fl = int(1.0 * SR); out[-fl:] *= np.linspace(1, 0, fl)
    write_wav(path, np.tanh(out * 1.6))

if __name__ == "__main__":
    tmp = f"/tmp/claude-0/{NAME}"; os.makedirs(tmp, exist_ok=True)
    if sys.argv[1:] and sys.argv[1] == "check":
        for x in sys.argv[2:]:
            frame(float(x)).convert("RGB").save(f"{tmp}/c_{float(x):05.2f}.png")
        print(tmp, TOTAL)
    else:
        wav = f"{tmp}/m.wav"; music(wav)
        encode(frame, TOTAL, f"{REPO}/reels/{NAME}.mp4", wav)
        print(f"{REPO}/reels/{NAME}.mp4")
