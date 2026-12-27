"""Reel/TikTok 01/01/2027 · estilo NOVO `swipe`: "Mito ou verdade: redação do ENEM" (o que deixar em 2026).
Pilha de cartas: cada afirmação aparece, uma barra dá 1,5 s pra pessoa chutar, cai o carimbo MITO ou VERDADE,
a explicação sobe e a carta é arrastada (MITO pra esquerda, VERDADE pra direita), com leve rotação, como num swipe.
Fatos: regras da Cartilha do Participante do Inep (título opcional; máximo de 30 linhas e zero para texto com até
7 linhas; letra de forma permitida se maiúsculas e minúsculas forem distinguíveis; fuga total ao tema zera) e a
história real do Arthur (560 no ENEM 2024 -> 940 no ENEM 2025).
Tipografia: Bitter Black (cartas e carimbos) + Open Sans. Som NOVO: marimba saltitante 116 bpm com shaker,
tique na contagem, "ding" na VERDADE, "bonk" grave no MITO e whoosh em cada swipe.
Uso: python3 reel_2027-01-01_mito_ou_verdade.py [check t1 t2 ...]"""
import sys
from kit_2812 import *

NAME = "2027-01-01-mito-ou-verdade-redacao-enem"
CARDS = [
    ("Título é obrigatório na redação do ENEM.", False, "É opcional."),
    ("Você precisa ocupar as 30 linhas.", False, "30 é o máximo. O que zera é texto com até 7 linhas."),
    ("Letra de forma não pode.", False, "Pode, desde que dê pra diferenciar maiúscula de minúscula."),
    ("Fugir totalmente do tema zera a redação.", True, "Zera. Por isso: releia a frase-tema antes de escrever."),
    ("Dá pra sair do 560 pro 940 em um ano.", True, "Eu fiz: 560 no ENEM 2024, 940 no ENEM 2025."),
]
T0 = 0.0; PER = 4.1
TH0, TH1 = 0.35, 1.85     # janela de "chute" dentro de cada carta
T_STAMP, T_EXPL, T_SWIPE = 1.9, 2.15, 3.7
T_CTA = T0 + len(CARDS) * PER; T_CARD = T_CTA + 2.6; TOTAL = T_CARD + 4.2
BIT = lambda s, w=900: VF(BITTER, s, w)
OS = lambda s, w=600: VF(OPENS, s, w)
CW, CH = 820, 760; CX, CY = W / 2, 960

_cc = {}
def card_img(i):
    if i in _cc: return _cc[i]
    txt = CARDS[i][0]
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], 48, fill=(244, 247, 255, 255))
    d.rounded_rectangle([0, 0, CW - 1, 120], 48, fill=NAVY2 + (255,)); d.rectangle([0, 70, CW - 1, 120], fill=NAVY2 + (255,))
    d.text((50, 30), f"{i + 1}/{len(CARDS)}", font=OS(46, 800), fill=LIGHT)
    d.text((CW - 330, 34), "mito ou verdade?", font=OS(38, 600), fill=MUTED)
    tb = text_block(txt, BIT(76), NAVY, maxw=CW - 120, align="left", lh=1.1)
    im.alpha_composite(tb, (48, 190))
    _cc[i] = im
    return im

def stamp(verdade):
    lab = "VERDADE" if verdade else "MITO"
    f = BIT(110, 900); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); tw = d0.textlength(lab, font=f)
    im = Image.new("RGBA", (int(tw) + 90, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if verdade:
        d.rounded_rectangle([0, 0, im.width - 1, 189], 30, fill=BLUE + (255,))
        d.text((45, 22), lab, font=f, fill=WHITE)
    else:
        d.rounded_rectangle([4, 4, im.width - 5, 185], 30, outline=NAVY + (255,), width=12)
        d.text((45, 22), lab, font=f, fill=NAVY)
    return im.rotate(-8 if verdade else 8, resample=Image.BICUBIC, expand=True)
STAMPS = {True: stamp(True), False: stamp(False)}

def hook(fr, t):
    s, a, dy = pop(t, -0.3, T_CTA - 0.15, dur=0.12)
    place(fr, text_block("MITO OU VERDADE:", BIT(96), WHITE), W / 2, 190 + dy, s, a)
    place(fr, text_block("o que deixar em 2026 na redação do ENEM", OS(46, 700), LIGHT, maxw=960), W / 2, 300 + dy, s, a)

def guides(fr, t):
    d = ImageDraw.Draw(fr)
    a = 0.75
    d.text((70, 1720), "← MITO", font=BIT(54), fill=mix(NAVY, MUTED, a))
    f = BIT(54); tw = d.textlength("VERDADE →", font=f)
    d.text((W - 70 - tw, 1720), "VERDADE →", font=f, fill=mix(NAVY, LIGHT, a))

def frame(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(fr)
    for k in range(9):   # fundo: faixas diagonais sutis
        x0 = -400 + k * 220 + (t * 30) % 220
        d.polygon([(x0, 0), (x0 + 90, 0), (x0 + 90 - 600, H), (x0 - 600, H)], fill=(11, 20, 48))
    if t >= T_CARD:
        end_card(fr, t, T_CARD + 0.05, BIT(56), OS(64, 800)); return fr
    hook(fr, t)
    if t >= T_CTA:
        s, a, dy = pop(t, T_CTA, T_CARD - 0.15)
        place(fr, text_block("quantas você acertou?", BIT(100), WHITE, maxw=960), W / 2, 900 + dy, s, a)
        place(fr, text_block("comenta o placar: 0 a 5", OS(56, 700), LIGHT), W / 2, 1080 + dy, s, a)
        return fr
    guides(fr, t)
    i = min(int((t - T0) / PER), len(CARDS) - 1); lt = t - T0 - i * PER
    # cartas de trás (pilha)
    for k in (2, 1):
        if i + k < len(CARDS):
            back = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
            ImageDraw.Draw(back).rounded_rectangle([0, 0, CW - 1, CH - 1], 48, fill=mix(NAVY3, (244, 247, 255), 0.55 if k == 1 else 0.3) + (255,))
            sc = 1 - 0.05 * k + (0.05 * ease_out((lt - T_SWIPE) / 0.35) if lt > T_SWIPE else 0)
            place(fr, back, CX, CY + 36 * k - (36 * ease_out((lt - T_SWIPE) / 0.35) if lt > T_SWIPE else 0), sc, 1.0)
    verdade = CARDS[i][1]
    c = card_img(i).copy()
    if lt >= T_STAMP:
        st = STAMPS[verdade]; k = ease_out((lt - T_STAMP) / 0.18)
        sc = 1.5 - 0.5 * k
        s2 = st.resize((int(st.width * sc), int(st.height * sc)), Image.BILINEAR)
        s2.putalpha(s2.getchannel("A").point(lambda v: int(v * k)))
        c.alpha_composite(s2, (int(CW / 2 - s2.width / 2), int(650 - s2.height / 2)))
    # entrada da carta
    s_in = 0.94 + 0.06 * ease_out(lt / 0.3)
    x, rot, a = CX, 0.0, 1.0
    if lt >= T_SWIPE:
        k = ease_in((lt - T_SWIPE) / 0.38)
        dirn = 1 if verdade else -1
        x = CX + dirn * 1100 * k; rot = -dirn * 18 * k; a = 1 - 0.3 * k
    cr = c.rotate(rot, resample=Image.BICUBIC, expand=True) if abs(rot) > 0.1 else c
    place(fr, cr, x, CY, s_in, a)
    # barra de "chute"
    if TH0 <= lt < T_STAMP:
        k = (lt - TH0) / (TH1 - TH0)
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle([CX - 300, 1560, CX + 300, 1580], 10, fill=NAVY3)
        d.rounded_rectangle([CX - 300, 1560, CX - 300 + 600 * min(1, k), 1580], 10, fill=BLUE)
        place(fr, text_block("chuta antes do carimbo", OS(36, 700), MUTED), CX, 1515, 1, 1)
    # explicação
    if T_EXPL <= lt < T_SWIPE + 0.2:
        s, a2, dy = pop(lt, T_EXPL, T_SWIPE, dur=0.25)
        tb = text_block(CARDS[i][2], OS(46, 700), WHITE, maxw=900, lh=1.15)
        bg = Image.new("RGBA", (tb.width + 60, tb.height + 36), (0, 0, 0, 0))
        ImageDraw.Draw(bg).rounded_rectangle([0, 0, bg.width - 1, bg.height - 1], 34, fill=(BLUE if verdade else NAVY3) + (255,))
        bg.alpha_composite(tb, (30, 18)); place(fr, bg, CX, 1560 + dy, s, a2)
    return fr

def music(path):
    n = int(TOTAL * SR); out = np.zeros(n); add = adder(out)
    tt = lambda s: np.arange(int(s * SR)) / SR
    rng = np.random.default_rng(101)
    bpm = 116; bt = 60 / bpm
    def marimba(m, dur=0.7):
        x = tt(dur); f = hz(m)
        return (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 3.93 * f * x) * np.exp(-x * 30)) * np.exp(-x * 7)
    riff = [72, None, 76, 79, 77, None, 74, 72, 74, None, 77, 81, 79, 77, 76, 74]   # semicolcheias de 2 tempos
    bass = [48, 48, 53, 55]
    k = 0; t = 0.0
    while t < T_CARD:
        m = riff[k % 16]
        if m is not None: add(marimba(m), t, 0.16)
        if k % 8 == 0: add(marimba(bass[(k // 8) % 4] - 12 + 12, 1.2), t, 0.26)
        sh = rng.standard_normal(int(0.04 * SR)) * np.exp(-tt(0.04) * 70)
        add(sh, t, 0.05 if k % 2 else 0.09)
        if k % 4 == 0: add(np.sin(2 * np.pi * (60 + 50 * np.exp(-tt(0.2) * 30)) * tt(0.2)) * np.exp(-tt(0.2) * 14), t, 0.4)
        t += bt / 2; k += 1
    sw = np.convolve(rng.standard_normal(int(0.4 * SR)), np.ones(25) / 25, "same") * np.sin(np.pi * np.linspace(0, 1, int(0.4 * SR))) ** 2
    for i, (_, verdade, _) in enumerate(CARDS):
        b = T0 + i * PER
        for j in range(3): add(np.sin(2 * np.pi * 2000 * tt(0.03)) * np.exp(-tt(0.03) * 120), b + TH0 + j * 0.5, 0.18)   # tique
        if verdade:
            x = tt(1.2); add((np.sin(2 * np.pi * 1318 * x) + 0.6 * np.sin(2 * np.pi * 1976 * x)) * np.exp(-x * 4), b + T_STAMP, 0.25)
        else:
            x = tt(0.4); add(np.sin(2 * np.pi * (180 * np.exp(-x * 3)) * x) * np.exp(-x * 9), b + T_STAMP, 0.55)
        add(sw * 3, b + T_SWIPE - 0.05, 0.35)
    for m in (72, 76, 79, 84): add(marimba(m, 2.0), T_CARD + 0.05, 0.14)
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
        encode(frame, TOTAL, f"{REPO}/reels/{NAME}.mp4", wav)
        print(f"{REPO}/reels/{NAME}.mp4")
