"""TikTok 29/12/2026 · estilo NOVO `detector`: "Sua introdução tá só copiando o tema?".
Uma folha de redação (exemplo de treino, tema de treino) passa por um scanner: a barra de luz desce, e cada sinal
é marcado com caixa azul + etiqueta. 3 sinais de introdução copia-e-cola -> veredito -> o conserto em 3 frases.
Tipografia: Roboto Condensed Black (HUD/títulos) + Source Sans 3 (texto da folha).
Som NOVO: arpejo synthwave 100 bpm (dente-de-serra filtrado), zumbido do scanner, "ping" de sonar em cada sinal
e bipe duplo no veredito. Tudo gerado aqui.
Uso: python3 tiktok_2026-12-29_detector_introducao.py [check t1 t2 ...]"""
import sys
from kit_2812 import *

NAME = "2026-12-29-detector-de-introducao-copia-e-cola"
TEMA = "Os caminhos para combater a evasão escolar no Brasil"
INTRO = ("A evasão escolar no Brasil é um problema que precisa de caminhos para ser combatido. Nesse sentido, "
         "é importante discutir os caminhos para combater a evasão escolar no Brasil, pois esse é um tema "
         "muito importante na sociedade atual.")
H_DISP = lambda s: VF(ROBOTO, s, 900, 75)
F_PAPER = VF(SRC3, 46, 500); F_PAPER_B = VF(SRC3, 46, 700)
PX, PY, PW = 90, 640, 900          # folha
T_SCAN0, T_SCAN1 = 1.9, 3.7
SIG = [(3.8, "SINAL 1", "copia a frase-tema"), (6.9, "SINAL 2", "zero repertório"), (9.9, "SINAL 3", "sem tese: o que você defende?")]
T_VERD = 12.9; T_FIX = 14.6; T_CARD = 21.4; TOTAL = T_CARD + 4.2

# layout palavra a palavra (para poder marcar trechos)
def _layout():
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    words = INTRO.split(" "); pos = []; x = y = 0; lh = 64; sp = d.textlength(" ", font=F_PAPER_B)
    for w in words:
        wl = d.textlength(w, font=F_PAPER_B)
        if x + wl > PW - 120: x = 0; y += lh
        pos.append((x, y, wl)); x += wl + sp
    return words, pos, y + lh
WORDS, POS, TXT_H = _layout()
def find(seq):
    s = seq.split(" ")
    for i in range(len(WORDS) - len(s) + 1):
        if [w.strip(".,").lower() for w in WORDS[i:i + len(s)]] == [w.lower() for w in s]: return list(range(i, i + len(s)))
    return []
MARK1 = find("A evasão escolar no Brasil") + find("os caminhos para combater a evasão escolar no Brasil")
MARK3 = find("esse é um tema muito importante na sociedade atual")
PAPER_H = TXT_H + 170

def paper(t):
    im = Image.new("RGBA", (PW, PAPER_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, PW - 1, PAPER_H - 1], 28, fill=(240, 244, 252, 255))
    d.text((60, 34), "INTRODUÇÃO · exemplo de treino", font=VF(SRC3, 30, 700), fill=(110, 125, 165))
    for k in range(0, TXT_H + 10, 64):
        d.line([(50, 120 + k + 54), (PW - 50, 120 + k + 54)], fill=(205, 215, 238), width=2)
    def hl(idxs, k, col):
        for i in idxs:
            x, y, wl = POS[i]
            d.rounded_rectangle([60 + x - 6, 120 + y - 2, 60 + x - 6 + (wl + 12) * k, 120 + y + 56], 10, fill=col)
    if t >= SIG[0][0]: hl(MARK1, ease_out((t - SIG[0][0]) / 0.5), (150, 190, 255, 255))
    if t >= SIG[2][0]: hl(MARK3, ease_out((t - SIG[2][0]) / 0.5), (150, 190, 255, 255))
    for i, w in enumerate(WORDS):
        x, y, _ = POS[i]
        d.text((60 + x, 120 + y), w, font=F_PAPER_B if (i in MARK1 and t >= SIG[0][0]) or (i in MARK3 and t >= SIG[2][0]) else F_PAPER, fill=INK)
    return im

def hud(fr, t):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([60, 470, W - 60, 570], 26, outline=BLUE, width=4, fill=NAVY2)
    found = sum(1 for s in SIG if t >= s[0])
    status = "ANALISANDO..." if t < T_VERD else "ANÁLISE CONCLUÍDA"
    if t < T_SCAN0: status = "PRONTO"
    d.text((96, 492), "DETECTOR DE INTRO COPIA-E-COLA", font=H_DISP(40), fill=WHITE)
    lab = f"{found}/3"
    f = H_DISP(52); tw = d.textlength(lab, font=f)
    d.text((W - 100 - tw, 484), lab, font=f, fill=LIGHT if found < 3 else WHITE)
    d.text((96, 580), f"tema de treino: {TEMA}", font=VF(SRC3, 30, 600), fill=MUTED)
    blink = (t * 2) % 1 < 0.6
    if blink or t >= T_VERD:
        d.ellipse([W - 230, 506, W - 206, 530], fill=BLUE if t < T_VERD else WHITE)
    return status

def tag(fr, t, t0, title, sub, cy):
    s, a, dy = pop(t, t0 + 0.25, T_VERD - 0.15)
    if a <= 0: return
    im = Image.new("RGBA", (900, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, 899, 109], 55, fill=BLUE)
    d.text((40, 22), title, font=H_DISP(54), fill=WHITE)
    tw = d.textlength(title + "  ", font=H_DISP(54))
    d.text((40 + tw, 34), sub, font=VF(SRC3, 40, 700), fill=(225, 236, 255))
    place(fr, im, W / 2, cy + dy, s, a)

def frame(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(fr)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(12, 22, 52), width=1)   # grade de fundo
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(12, 22, 52), width=1)
    if t >= T_CARD:
        end_card(fr, t, T_CARD + 0.05, H_DISP(58), VF(SRC3, 64, 800)); return fr
    # gancho (frame 0)
    hk_out = T_FIX - 0.2
    s, a, dy = pop(t, -0.3, hk_out, dur=0.12)
    place(fr, text_block("SUA INTRODUÇÃO TÁ SÓ COPIANDO O TEMA?", H_DISP(92), WHITE, maxw=980, lh=1.0, hl=["COPIANDO", "TEMA?"], hl_color=LIGHT), W / 2, 250 + dy, s, a)
    if t < T_FIX:
        out = ease_in((t - (T_FIX - 0.2)) / 0.2) if t > T_FIX - 0.2 else 0
        hud(fr, t)
        pp = paper(t)
        ps, pa, pdy = pop(t, 0.15, dur=0.35)
        place(fr, pp, W / 2, PY + 40 + PAPER_H / 2 + pdy - 60 * out, ps, pa * (1 - out))
        # barra do scanner
        if T_SCAN0 <= t < T_SCAN1 + 0.2:
            k = ease_out((t - T_SCAN0) / (T_SCAN1 - T_SCAN0))
            y = PY + 40 + PAPER_H * k
            glow = Image.new("RGBA", (W, 160), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
            for j in range(80):
                g.line([(PX - 20, 80 - j), (PX + PW + 20, 80 - j)], fill=BLUE + (int(110 * (1 - j / 80)),))
            g.line([(PX - 20, 80), (PX + PW + 20, 80)], fill=(200, 220, 255, 255), width=6)
            fr.alpha_composite(glow, (0, int(y - 80)))
        # sinal 2: radar procurando repertório
        if SIG[1][0] <= t < T_VERD:
            cx, cy = W / 2, PY + 40 + PAPER_H / 2
            for r0 in (0, 0.33, 0.66):
                ph = ((t - SIG[1][0]) * 0.9 + r0) % 1
                rr = 60 + 420 * ph
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=BLUE + (int(220 * (1 - ph)),), width=5)
            s, a, dy = pop(t, SIG[1][0] + 0.6, T_VERD - 0.15)
            box = text_block("repertório encontrado: 0", H_DISP(62), WHITE)
            bg = Image.new("RGBA", (box.size[0] + 60, box.size[1] + 30), (0, 0, 0, 0))
            ImageDraw.Draw(bg).rounded_rectangle([0, 0, bg.size[0] - 1, bg.size[1] - 1], 30, fill=NAVY + (235,), outline=BLUE, width=4)
            bg.alpha_composite(box, (30, 15)); place(fr, bg, cx, cy + dy, s, a)
        ytag = PY + 40 + PAPER_H + 90
        for k, (t0, ti, su) in enumerate(SIG):
            tag(fr, t, t0, ti, su, ytag + k * 128)
        # veredito
        s, a, dy = pop(t, T_VERD, T_FIX - 0.2, dur=0.22)
        if a > 0:
            v = text_block("3 SINAIS: INTRODUÇÃO COPIA-E-COLA", H_DISP(84), WHITE, maxw=960, lh=1.0)
            bg = Image.new("RGBA", (1000, v.size[1] + 60), (0, 0, 0, 0))
            ImageDraw.Draw(bg).rounded_rectangle([0, 0, 999, bg.size[1] - 1], 40, fill=BLUE + (255,), outline=WHITE, width=5)
            bg.alpha_composite(v, ((1000 - v.size[0]) // 2, 30))
            place(fr, bg, W / 2, 1000 + dy, 1.25 - 0.25 * min(1, (t - T_VERD) / 0.22) if t < T_VERD + 0.22 else 1.0, a)
        return fr
    # conserto
    s, a, dy = pop(t, T_FIX, T_CARD - 0.18)
    place(fr, text_block("O CONSERTO EM 3 FRASES", H_DISP(96), WHITE), W / 2, 330 + dy, s, a)
    rows = [("1", "Abra com um repertório", "LIGADO ao tema (não só citado)"),
            ("2", "Apresente o problema", "com o recorte que a frase-tema pede"),
            ("3", "Diga o que você defende", "tese + anúncio dos 2 argumentos")]
    for k, (n, a1, a2) in enumerate(rows):
        s, a, dy = pop(t, T_FIX + 0.6 + k * 1.1, T_CARD - 0.18)
        if a <= 0: continue
        im = Image.new("RGBA", (960, 230), (0, 0, 0, 0)); g = ImageDraw.Draw(im)
        g.rounded_rectangle([0, 0, 959, 229], 40, fill=NAVY2, outline=BLUE, width=4)
        g.ellipse([36, 55, 156, 175], fill=BLUE); fn = H_DISP(90); tw = g.textlength(n, font=fn)
        g.text((96 - tw / 2, 58), n, font=fn, fill=WHITE)
        g.text((190, 52), a1, font=H_DISP(62), fill=WHITE)
        g.text((190, 136), a2, font=VF(SRC3, 40, 600), fill=LIGHT)
        place(fr, im, W / 2, 640 + k * 270 + dy, s, a)
    s, a, dy = pop(t, T_FIX + 4.2, T_CARD - 0.18)
    place(fr, text_block("comenta \"DETECTOR\" que eu passo a sua", VF(SRC3, 46, 700), MUTED, maxw=900), W / 2, 1520 + dy, s, a)
    return fr

def music(path):
    n = int(TOTAL * SR); out = np.zeros(n); add = adder(out)
    tt = lambda s: np.arange(int(s * SR)) / SR
    rng = np.random.default_rng(29)
    bpm = 100; bt = 60 / bpm; six = bt / 4
    def saw(m, dur, cut=8):
        x = tt(dur); f = hz(m); s = 2 * ((x * f) % 1) - 1
        s = np.convolve(s, np.ones(cut) / cut, "same")        # filtro passa-baixa simples
        return s * np.exp(-x * 7) * np.minimum(1, x * 400)
    chords = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]   # Am F G Em
    arp = [0, 1, 2, 1, 0, 2, 1, 2]
    k = 0; t = 0.2
    while t < T_CARD:
        bar = int(t / (4 * bt)) % 4; ch = chords[bar]
        m = ch[arp[k % 8]] + (12 if (k // 8) % 2 else 0)
        add(saw(m, six * 1.6), t, 0.10 if t > T_SCAN0 else 0.06)
        if k % 16 == 0:
            x = tt(4 * bt); add(np.sin(2 * np.pi * hz(ch[0] - 24) * x) * np.exp(-x * 0.7), t, 0.28)   # baixo longo
        if t > T_SCAN0 and k % 4 == 0:
            add(np.sin(2 * np.pi * (45 + 60 * np.exp(-tt(0.25) * 30)) * tt(0.25)) * np.exp(-tt(0.25) * 12), t, 0.5)
        if t > T_SCAN0 and k % 8 == 4:
            add(rng.standard_normal(int(0.12 * SR)) * np.exp(-tt(0.12) * 30), t, 0.12)
        t += six; k += 1
    # zumbido do scanner (ruído filtrado subindo)
    hum = np.convolve(rng.standard_normal(int((T_SCAN1 - T_SCAN0) * SR)), np.ones(60) / 60, "same")
    hum *= np.sin(np.pi * np.linspace(0, 1, len(hum))); add(hum * 6, T_SCAN0, 0.5)
    ping = lambda: np.sin(2 * np.pi * 1560 * tt(1.0)) * np.exp(-tt(1.0) * 5) + 0.3 * np.sin(2 * np.pi * 3120 * tt(1.0)) * np.exp(-tt(1.0) * 9)
    for t0, _, _ in SIG: add(ping(), t0, 0.28)
    for j in range(3): add(np.sin(2 * np.pi * 1100 * tt(0.5)) * np.exp(-tt(0.5) * 9), SIG[1][0] + 0.3 + j * 1.1, 0.12)   # sonar
    for j, f in enumerate((880, 660)): add(np.sign(np.sin(2 * np.pi * f * tt(0.14))) * 0.5 * np.exp(-tt(0.14) * 8), T_VERD + j * 0.16, 0.2)
    for j in range(3): add(saw(72 + 4 * j, 0.4, 4), T_FIX + 0.6 + j * 1.1, 0.12)
    for m in (69, 72, 76, 81): add(saw(m, 2.5, 6), T_CARD + 0.05, 0.1)
    fl = int(1.0 * SR); out[-fl:] *= np.linspace(1, 0, fl)
    write_wav(path, np.tanh(out * 1.5))

if __name__ == "__main__":
    tmp = f"/tmp/claude-0/{NAME}"; os.makedirs(tmp, exist_ok=True)
    if sys.argv[1:] and sys.argv[1] == "check":
        for x in sys.argv[2:]:
            frame(float(x)).convert("RGB").save(f"{tmp}/c_{float(x):05.2f}.png")
        print(tmp, TOTAL)
    else:
        wav = f"{tmp}/m.wav"; music(wav)
        encode(frame, TOTAL, f"{REPO}/tiktok/{NAME}.mp4", wav)
        print(f"{REPO}/tiktok/{NAME}.mp4")
