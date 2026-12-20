"""Reel 23/12/2026 · estilo NOVO `cronometro`: "Você tem 30 segundos pra montar uma tese".
Cronômetro de verdade (30 s em tempo real) num anel azul; 3 perguntas montam a tese (posição + 2 motivos).
Som novo: tique-taque de relógio + pluck em arpejo + sub grave (sem bateria até o "DEU TEMPO"),
últimos 5 s acelerando, sino sintetizado no zero e groove meio-tempo no CTA. Tudo gerado aqui.
Tema de treino (NÃO é tema oficial do Inep): rótulo "TEMA DE TREINO" na tela.
Uso: python3 reel_2026-12-23_tese_30s.py [check t1 t2 ...]"""
import sys
from kit_2612 import *

NAME = "2026-12-23-tese-em-30-segundos"
T_START, T_END = 2.4, 32.4          # cronômetro roda 30 s reais
TOTAL = 43.0
TEMA = "O desafio de reduzir o desperdício de alimentos no Brasil"
STEPS = [  # (início, rótulo, pergunta, resposta)
    (6.4, "PERGUNTA 1", "O que eu defendo?", "Que esse desperdício é evitável."),
    (12.9, "PERGUNTA 2", "Por quê? (motivo 1)", "Falhas na logística jogam fora comida boa."),
    (19.4, "PERGUNTA 3", "E o motivo 2?", "Falta educação para o consumo consciente."),
]
TESE = ("O desperdício de alimentos no Brasil é evitável, mas persiste por falhas na logística "
        "de distribuição e pela falta de educação para o consumo consciente.")
T_TESE = 25.6

_bg = None
def background():
    global _bg
    if _bg is None:
        im = Image.new("RGB", (W, H), NAVY)
        g = Image.new("L", (W, H), 0)
        ImageDraw.Draw(g).ellipse([W / 2 - 520, 120, W / 2 + 520, 1100], fill=255)
        g = g.filter(ImageFilter.GaussianBlur(170))
        im = Image.composite(Image.new("RGB", (W, H), NAVY2), im, g)
        d = ImageDraw.Draw(im)
        for y in range(0, H, 6):  # scanlines bem sutis (textura de display)
            d.line([(0, y), (W, y)], fill=(10, 18, 44))
        _bg = im.convert("RGBA")
    return _bg.copy()

def remaining(t):
    if t < T_START: return 30.0
    return max(0.0, 30.0 - (t - T_START))

def draw_timer(fr, t, cy=560, r=250):
    d = ImageDraw.Draw(fr)
    rem = remaining(t)
    urgent = 0 < rem <= 5
    # anel de fundo + marcas de segundo
    d.ellipse([W / 2 - r, cy - r, W / 2 + r, cy + r], outline=NAVY3, width=26)
    for k in range(30):
        ang = -math.pi / 2 + k * 2 * math.pi / 30
        r1, r2 = r + 30, r + (52 if k % 5 == 0 else 42)
        d.line([(W / 2 + r1 * math.cos(ang), cy + r1 * math.sin(ang)), (W / 2 + r2 * math.cos(ang), cy + r2 * math.sin(ang))],
               fill=MUTED if k % 5 == 0 else NAVY3, width=6 if k % 5 == 0 else 4)
    # arco restante (azul elétrico; no fim pulsa em branco)
    frac = rem / 30.0
    if frac > 0:
        col = BLUE
        if urgent:
            ph = (t - T_START) % 1.0
            col = WHITE if ph < 0.12 else BLUE
        d.arc([W / 2 - r, cy - r, W / 2 + r, cy + r], -90, -90 + 360 * frac, fill=col, width=26)
        ang = math.radians(-90 + 360 * frac)
        hx, hy = W / 2 + r * math.cos(ang), cy + r * math.sin(ang)
        d.ellipse([hx - 20, hy - 20, hx + 20, hy + 20], fill=WHITE)
    # dígitos
    secs = int(math.ceil(rem)) if rem > 0 else 0
    txt = f"00:{secs:02d}"
    sc = 1.0
    if urgent:
        ph = (t - T_START) % 1.0
        sc = 1 + 0.08 * (1 - ease_out(ph / 0.25))
    place(fr, text_block(txt, F(MONO, 124), WHITE), W / 2, cy - 14, sc * r / 250)
    lab = "CRONÔMETRO LIGADO" if t >= T_START and rem > 0 else ("TEMPO!" if rem == 0 else "PREPARA...")
    place(fr, text_block(lab, F(DMSANS, 32, 700), LIGHT if rem > 0 else WHITE), W / 2, cy + int(92 * r / 250), r / 250)

def frame(t):
    fr = background()
    if t >= 38.6:  # encerramento
        end_card(fr, t, 38.7)
        return fr
    # cronômetro sobe e encolhe quando a tese entra
    cy = 560
    if t >= T_TESE:
        k = ease_out((t - T_TESE) / 0.5); cy = 560 - 170 * k
    tscale_r = 250 if t < T_TESE else int(250 - 80 * ease_out((t - T_TESE) / 0.5))
    if t < 35.2:
        draw_timer(fr, t, int(cy), tscale_r)
    # gancho
    if t < T_START + 0.2:
        s, a, dy = pop(t, 0.0, T_START, dur=0.22)
        place(fr, text_block("VOCÊ TEM", F(ARCHIVO, 96), WHITE), W / 2, 980 + dy, s, a)
        place(fr, text_block("30 SEGUNDOS", F(ARCHIVO, 104), BLUE, maxw=1060), W / 2, 1110 + dy, s, a)
        s, a, dy = pop(t, 0.45, T_START)
        place(fr, text_block("pra montar uma tese.", F(ARCHIVO, 70), WHITE), W / 2, 1250 + dy, s, a)
        s, a, dy = pop(t, 1.1, T_START)
        place(fr, text_block("valendo?", F(DMSANS, 56, 600), MUTED), W / 2, 1370 + dy, s, a)
    # tema de treino (fica visível em cima das perguntas)
    if T_START <= t < T_TESE:
        s, a, dy = pop(t, T_START + 0.1, T_TESE - 0.2)
        if a > 0:
            card = Image.new("RGBA", (940, 250), (0, 0, 0, 0))
            dc = ImageDraw.Draw(card)
            dc.rounded_rectangle([0, 0, 939, 249], 36, fill=WHITE + (255,))
            card.alpha_composite(text_block("TEMA DE TREINO", F(DMSANS, 32, 800), BLUE), (34, 18))
            tb = text_block(TEMA, F(DMSANS, 46, 700), INK, maxw=860, align="left")
            card.alpha_composite(tb, (34, 70))
            place(fr, card, W / 2, 1000 + dy, s, a)
    # perguntas
    for i, (t0, lab, q, ans) in enumerate(STEPS):
        t1 = STEPS[i + 1][0] if i + 1 < len(STEPS) else T_TESE
        if t0 <= t < t1 + 0.2:
            s, a, dy = pop(t, t0, t1 - 0.18)
            place(fr, text_block(lab, F(DMSANS, 40, 800), LIGHT), W / 2, 1200 + dy, s, a)
            place(fr, text_block(q, F(ARCHIVO, 76), WHITE, maxw=960), W / 2, 1290 + dy, s, a)
            s2, a2, dy2 = pop(t, t0 + 1.4, t1 - 0.18)
            if a2 > 0:
                bx = text_block(ans, F(DMSANS, 54, 700), WHITE, maxw=860)
                bw, bh = bx.size
                pill = Image.new("RGBA", (bw + 70, bh + 40), (0, 0, 0, 0))
                ImageDraw.Draw(pill).rounded_rectangle([0, 0, bw + 69, bh + 39], 34, fill=BLUE + (255,))
                pill.alpha_composite(bx, (35, 20))
                place(fr, pill, W / 2, 1460 + dy2, s2, a2)
            # progresso das 3 perguntas
            d = ImageDraw.Draw(fr)
            for k in range(3):
                x = W / 2 - 70 + 70 * k
                on = k <= i
                d.ellipse([x - 14, 1650 - 14, x + 14, 1650 + 14], fill=(BLUE if on else NAVY3) + (int(255 * a),))
    # tese pronta
    if T_TESE <= t < 35.4:
        s, a, dy = pop(t, T_TESE + 0.3, 35.2)
        place(fr, text_block("TESE PRONTA", F(DMSANS, 44, 800), LIGHT), W / 2, 760 + dy, s, a)
        s, a, dy = pop(t, T_TESE + 0.6, 35.2, dur=0.45)
        if a > 0:
            tb = text_block(TESE, F(DMSANS, 58, 700), INK, maxw=880, align="left", lh=1.22,
                            hl=["evitável", "logística", "consumo", "consciente"])
            bw, bh = tb.size
            card = Image.new("RGBA", (bw + 80, bh + 70), (0, 0, 0, 0))
            ImageDraw.Draw(card).rounded_rectangle([0, 0, bw + 79, bh + 69], 40, fill=WHITE + (255,))
            card.alpha_composite(tb, (40, 35))
            place(fr, card, W / 2, 1110 + dy, s, a)
        s, a, dy = pop(t, T_TESE + 2.4, 35.2)
        place(fr, text_block("posição + 2 motivos = tese", F(ARCHIVO, 62), WHITE, hl=["tese"]), W / 2, 1560 + dy, s, a)
    # DEU TEMPO
    if T_END <= t < 35.4:
        s, a, dy = pop(t, T_END, 35.2, dur=0.2)
        d = ImageDraw.Draw(fr)
        if a > 0:
            d.rounded_rectangle([150, 1650 + dy, 930, 1810 + dy], 40, fill=BLUE + (int(255 * a),))
        place(fr, text_block("DEU TEMPO.", F(ARCHIVO, 96), WHITE), W / 2, 1730 + dy, s, a)
    # sua vez
    if 35.2 <= t < 38.7:
        s, a, dy = pop(t, 35.3, 38.5)
        place(fr, text_block("SUA VEZ", F(ARCHIVO, 140), BLUE), W / 2, 620 + dy, s, a)
        s, a, dy = pop(t, 35.7, 38.5)
        place(fr, text_block("monta a tese desse tema de treino nos comentários:", F(DMSANS, 52, 600), WHITE, maxw=900),
              W / 2, 860 + dy, s, a)
        s, a, dy = pop(t, 36.2, 38.5)
        place(fr, text_block("“Os caminhos para combater a evasão escolar no Brasil”", F(DMSANS, 60, 800), LIGHT, maxw=900),
              W / 2, 1060 + dy, s, a)
        s, a, dy = pop(t, 36.8, 38.5)
        place(fr, text_block("eu respondo as melhores ↓", F(DMSANS, 50, 600), MUTED), W / 2, 1260 + dy, s, a)
    return fr

def music(path):
    n = int(TOTAL * SR); out = np.zeros(n); add = adder(out)
    rng = np.random.default_rng(7)
    tt = lambda s: np.arange(int(s * SR)) / SR
    # tique-taque (clique filtrado, alterna agudo/grave)
    def tick(hi):
        x = tt(0.03); f = 3200 if hi else 2300
        return np.sin(2 * np.pi * f * x) * np.exp(-x * 260) * 0.5 + np.diff(np.r_[0, rng.standard_normal(len(x))]) * np.exp(-x * 400) * 0.08
    t = T_START; k = 0
    while t < T_END - 1e-6:
        rem = 30 - (t - T_START)
        add(tick(k % 2 == 0), t, 0.9 if rem > 5 else 1.4)
        if rem <= 5:  # acelera: tiques extras
            add(tick(True), t + 0.5, 1.1)
        t += 1.0; k += 1
    # pluck em arpejo (Am - F - C - G), 120 BPM em colcheias, só durante o cronômetro
    prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 52, 55, 60], [55, 59, 62, 67]]
    beat = 0.5
    for i in range(int((T_END - T_START) / (beat / 2))):
        t0 = T_START + i * beat / 2
        ch = prog[(i // 16) % 4]; m = ch[i % 4] + 12
        x = tt(0.35)
        pl = (np.sin(2 * np.pi * hz(m) * x) + 0.3 * np.sin(4 * np.pi * hz(m) * x)) * np.exp(-x * 11)
        rem = 30 - (t0 - T_START)
        add(pl, t0, 0.10 if rem > 10 else 0.14)
    # sub grave pulsando nas semínimas
    for i in range(int((T_END - T_START) / beat)):
        t0 = T_START + i * beat; ch = prog[(i // 8) % 4]
        x = tt(0.45)
        add(np.sin(2 * np.pi * hz(ch[0] - 24) * x) * np.exp(-x * 5) * np.minimum(1, x * 60), t0, 0.32)
    # riser nos últimos 5 s
    x = tt(5.0)
    riser = rng.standard_normal(len(x)); riser = np.convolve(riser, np.ones(8) / 8, "same") * (x / 5) ** 2
    add(riser, T_END - 5, 0.18)
    # gancho: "whoosh" + sub no início
    x = tt(0.6); add(np.sin(2 * np.pi * (40 + 70 * np.exp(-x * 8)) * x) * np.exp(-x * 5), 0.0, 0.7)
    # sino no zero
    x = tt(2.5)
    for mult, g, dec in [(1, 1.0, 2.2), (2.76, 0.5, 5), (5.4, 0.25, 9)]:
        add(np.sin(2 * np.pi * hz(81) * mult * x) * np.exp(-x * dec), T_END, 0.4 * g)
    # groove meio-tempo no CTA (kick + clap), 90 BPM
    bt = 60 / 90
    kx = tt(0.4); kick = np.sin(2 * np.pi * (45 + 80 * np.exp(-kx * 28)) * kx) * np.exp(-kx * 8)
    cx = tt(0.2); clap = rng.standard_normal(len(cx)) * np.exp(-cx * 25)
    t0 = T_END + 0.1; i = 0
    while t0 < TOTAL - 0.4:
        add(kick, t0, 0.8)
        if i % 2 == 1: add(clap, t0, 0.35)
        ch = prog[(i // 4) % 4]
        x = tt(bt * 0.95)
        pad = sum(np.sin(2 * np.pi * hz(m) * x) for m in ch[:3]) * np.minimum(1, x * 10) * np.exp(-x * 1.2)
        add(pad, t0, 0.05)
        t0 += bt; i += 1
    fl = int(0.8 * SR); out[-fl:] *= np.linspace(1, 0, fl)
    write_wav(path, np.tanh(out * 1.4))

if __name__ == "__main__":
    tmp = f"/tmp/claude-0/{NAME}"; os.makedirs(tmp, exist_ok=True)
    if sys.argv[1:] and sys.argv[1] == "check":
        for x in sys.argv[2:]:
            frame(float(x)).convert("RGB").save(f"{tmp}/c_{float(x):05.2f}.png")
        print(tmp)
    else:
        wav = f"{tmp}/m.wav"; music(wav)
        encode(frame, TOTAL, f"{REPO}/reels/{NAME}.mp4", wav)
        print(f"{REPO}/reels/{NAME}.mp4")
