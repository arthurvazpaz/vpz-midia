"""Reel/TikTok 28/12/2026 · estilo NOVO `cidade` (trend "In my hood everybody... except me", sem dança e sem som licenciado).
Gancho escrito na tela no frame 0: "nessa cidade todo mundo tá de férias... menos quem quer 900+ no ENEM 2027".
Cena: skyline noturno em azul-marinho, UMA janela acende (a escrivaninha) e a câmera empurra pra dentro dela;
depois, pares "TODO MUNDO:" (painel escuro entra da esquerda) × "EU:" (painel azul entra da direita, no tempo forte).
Tipografia: Montserrat Black + Fira Sans. Som NOVO: city pop noturno 104 bpm (piano elétrico FM em acordes de 7ª,
baixo slap, palma suave), "plim" quando a janela acende e whoosh no zoom. Tudo gerado aqui.
Uso: python3 reel_2026-12-28_nessa_cidade.py [check t1 t2 ...]"""
import sys
from kit_2812 import *

NAME = "2026-12-28-nessa-cidade-todo-mundo-de-ferias"
BPM = 104; BT = 60 / BPM; BAR = 4 * BT
WIN = (618, 1188)            # janela que acende
T_LIGHT, T_ZOOM0, T_ZOOM1 = 2.3, 3.3, 4.05
PAIRS = [("maratonando série", "1 redação por semana"),
         ("dormindo até meio-dia", "5 minutos de rascunho antes de escrever"),
         ("no grupo da praia", "no meu caderno de erros"),
         ("esperando fevereiro pra começar", "já comecei")]
P0 = T_ZOOM1; PD = 2 * BAR * 0.75     # cada par dura 1,5 compasso (~3,46 s)
T_FACT = P0 + len(PAIRS) * PD
T_CARD = T_FACT + 4.4
TOTAL = T_CARD + 4.2

D_BIG = VF(MONT, 82, 900); D_MED = VF(MONT, 58, 900); D_LAB = VF(MONT, 40, 800)
B_TXT = VF(FIRA_B, 44); B_SM = VF(FIRA_M, 38)

def _skyline():
    im = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6):  # céu: degradê sutil pro horizonte
        k = max(0, (y - 500) / 1400)
        d.rectangle([0, y, W, y + 6], fill=mix(NAVY, NAVY2, min(1, k)) + (255,))
    rng = np.random.default_rng(28)
    for _ in range(70):
        x, y = rng.uniform(0, W), rng.uniform(80, 900); r = rng.uniform(1.2, 3.2)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(200, 215, 255, int(70 + 50 * r)))
    lit = []
    x = -20
    while x < W:
        bw = int(rng.uniform(120, 230)); bh = int(rng.uniform(520, 1050))
        if abs(x + bw / 2 - WIN[0]) < 140: bw, bh = 220, 860
        top = H - 140 - bh
        d.rectangle([x, top, x + bw, H], fill=mix(NAVY, NAVY3, rng.uniform(0.25, 0.6)) + (255,))
        for wy in range(top + 40, H - 200, 62):
            for wx in range(x + 22, x + bw - 40, 52):
                on = rng.random() < 0.12
                col = (70, 110, 200, 120) if on else (14, 24, 58, 255)
                d.rectangle([wx, wy, wx + 28, wy + 38], fill=col)
                if on: lit.append((wx, wy))
        x += bw + int(rng.uniform(6, 20))
    d.rectangle([0, H - 140, W, H], fill=(6, 11, 28, 255))
    return im, lit
SKY, LIT = _skyline()

def hero_window(fr, t):
    k = ease_out((t - T_LIGHT) / 0.25)
    if k <= 0: return
    d = ImageDraw.Draw(fr)
    x, y = WIN
    glow = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([60, 60, 240, 240], fill=BLUE + (int(150 * k),))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    fr.alpha_composite(glow, (x - 136, y - 131))
    d.rectangle([x, y, x + 28, y + 38], fill=mix((14, 24, 58), (235, 242, 255), k) + (255,))
    # silhueta: luminária + estudante debruçado (só formas, cor marinho)
    if k > 0.5:
        d.polygon([(x + 4, y + 38), (x + 10, y + 22), (x + 18, y + 22), (x + 24, y + 38)], fill=NAVY2)
        d.ellipse([x + 9, y + 12, x + 19, y + 22], fill=NAVY2)
        d.line([(x + 24, y + 14), (x + 27, y + 30)], fill=BLUE, width=2)

def caption(fr, t, y=260, small=False):
    s, a, dy = pop(t, -0.3, dur=0.12)
    f = VF(MONT, 66, 900) if not small else VF(MONT, 42, 900)
    b1 = text_block("nessa cidade todo mundo tá de férias...", f, WHITE, maxw=960, lh=1.06)
    b2 = text_block("menos quem quer 900+ no ENEM 2027", f, LIGHT, maxw=960, lh=1.06, hl=["900+"], hl_color=WHITE)
    place(fr, b1, W / 2, y + b1.size[1] / 2 + dy, s, a)
    s, a, dy = pop(t, 1.25, dur=0.3)
    place(fr, b2, W / 2, y + b1.size[1] + 6 + b2.size[1] / 2 + dy, s, a)

def scene_city(t):
    fr = SKY.copy()
    tw = (t * 1.3) % 6.0  # janelas piscando de leve (as outras pessoas "de férias")
    d = ImageDraw.Draw(fr)
    for i, (wx, wy) in enumerate(LIT[:40]):
        if (i * 0.37 + tw) % 6.0 < 0.5:
            d.rectangle([wx, wy, wx + 28, wy + 38], fill=(14, 24, 58, 255))
    hero_window(fr, t)
    if t >= T_ZOOM0:
        z = 1 + 13 * ease_in((t - T_ZOOM0) / (T_ZOOM1 - T_ZOOM0))
        fr = zoom_frame(fr, WIN[0] + 14, WIN[1] + 19, z)
        if z > 7:  # entra "na luz" da janela
            k = min(1, (z - 7) / 6)
            fr.alpha_composite(Image.new("RGBA", (W, H), (235, 242, 255, int(255 * k))))
        return fr
    caption(fr, t)
    return fr

def panel(txt, label, fill, txt_color, lab_color, w=980):
    body = text_block(txt, D_BIG, txt_color, maxw=w - 110, align="left", lh=1.05)
    lab = text_block(label, D_LAB, lab_color, align="left")
    h = body.size[1] + lab.size[1] + 70
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 46, fill=fill + (255,))
    im.alpha_composite(lab, (40, 26)); im.alpha_composite(body, (40, 26 + lab.size[1]))
    return im

_pc = {}
def pair_imgs(i):
    if i not in _pc:
        a, b = PAIRS[i]
        _pc[i] = (panel(a, "TODO MUNDO:", NAVY3, MUTED, MUTED), panel(b, "EU:", BLUE, WHITE, (210, 228, 255)))
    return _pc[i]

def scene_pairs(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    # luz da janela "virando" o fundo: flash branco que se dissolve no começo
    caption(fr, 99, y=150, small=True)
    i = min(int((t - P0) / PD), len(PAIRS) - 1); t0 = P0 + i * PD; t1 = t0 + PD
    top, bot = pair_imgs(i)
    tb = t0 + BAR * 0.5      # o "EU" entra meio compasso depois, no tempo forte
    ex = t1 - 0.16
    def slide(im, cy, ts, frm):
        if t < ts: return
        p = ease_out((t - ts) / 0.3)
        x = W / 2 + frm * 700 * (1 - p)
        a = p
        dy = 0
        if t >= ex:
            q = ease_in((t - ex) / 0.16); a *= 1 - q; dy = -70 * q
        place(fr, im, x, cy + dy, 1.0, a)
    slide(top, 760, t0 + 0.02, -1)
    slide(bot, 1220, tb, 1)
    # contador de pares
    d = ImageDraw.Draw(fr)
    for k in range(len(PAIRS)):
        cx = W / 2 - 60 + k * 40
        d.ellipse([cx - 9, 1650 - 9, cx + 9, 1650 + 9], fill=BLUE if k <= i else NAVY3)
    if t < P0 + 0.35:  # dissolve do branco da janela
        fr.alpha_composite(Image.new("RGBA", (W, H), (235, 242, 255, int(255 * (1 - ease_out((t - P0) / 0.35))))))
    return fr

def scene_fact(t):
    fr = SKY.copy(); fr.alpha_composite(Image.new("RGBA", (W, H), (8, 15, 38, 170)))
    hero_window(fr, 99)
    lines = [(0.1, "ENEM 2024: 560", D_BIG, MUTED), (0.9, "ENEM 2025: 940", VF(MONT, 96, 900), WHITE),
             (1.9, "dá pra virar o jogo em um ano.", VF(FIRA_B, 54), LIGHT),
             (2.6, "começa nessas férias.", VF(FIRA_B, 54), WHITE)]
    ex = T_CARD - 0.18
    for k, (dt, s_, f, c) in enumerate(lines):
        s, a, dy = pop(t, T_FACT + dt, ex)
        place(fr, text_block(s_, f, c, maxw=960), W / 2, 520 + k * 170 + dy, s, a)
    return fr

def frame(t):
    if t < P0: return scene_city(t)
    if t < T_FACT: return scene_pairs(t)
    if t < T_CARD: return scene_fact(t)
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    end_card(fr, t, T_CARD + 0.05, VF(MONT, 52, 900), VF(FIRA_B, 62))
    return fr

def music(path):
    n = int(TOTAL * SR); out = np.zeros(n); add = adder(out)
    tt = lambda s: np.arange(int(s * SR)) / SR
    rng = np.random.default_rng(104)
    def ep(m, dur, g=1.0):   # piano elétrico FM (portadora + moduladora com índice decaindo)
        x = tt(dur); f = hz(m); idx = 1.6 * np.exp(-x * 5)
        return np.sin(2 * np.pi * f * x + idx * np.sin(2 * np.pi * f * x)) * np.exp(-x * 1.8) * np.minimum(1, x * 200) * g
    prog = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]   # Fmaj7 Em7 Dm7 Cmaj7
    kick = np.sin(2 * np.pi * (48 + 70 * np.exp(-tt(0.3) * 28)) * tt(0.3)) * np.exp(-tt(0.3) * 10)
    clap = np.convolve(rng.standard_normal(int(0.16 * SR)), np.ones(4) / 4, "same") * np.exp(-tt(0.16) * 26)
    hat = np.diff(np.r_[0, rng.standard_normal(int(0.04 * SR))]) * np.exp(-tt(0.04) * 110)
    start = 0.0; b = 0
    while start + b * BT < TOTAL - 0.5:
        t = start + b * BT; bar = (b // 4) % 4; beat = b % 4
        intro = t < T_LIGHT
        ch = prog[bar]
        if beat == 0:
            for m in ch: add(ep(m, BAR * 0.95), t, 0.09 if intro else 0.12)
        if beat == 2 and not intro:
            for m in ch[1:]: add(ep(m + 12, 0.35), t + BT * 0.5, 0.045)   # stab sincopado
        if not intro:
            if beat in (0, 2): add(kick, t, 0.55)
            if beat in (1, 3): add(clap, t, 0.22)
            add(hat, t + BT / 2, 0.10); add(hat, t, 0.05)
            # baixo slap: fundamental / oitava em colcheias sincopadas
            for off, oc, g in ((0, 0, 0.32), (0.75, 12, 0.18), (1.5, 0, 0.22)):
                if beat in (0, 2):
                    x = tt(0.28); f = hz(ch[0] - 24 + oc)
                    add(np.tanh(3 * np.sin(2 * np.pi * f * x)) * np.exp(-x * 9), t + off * BT, g)
        b += 1
    # "plim" da janela e whoosh do zoom
    x = tt(1.2); add((np.sin(2 * np.pi * hz(84) * x) + 0.5 * np.sin(2 * np.pi * hz(91) * x)) * np.exp(-x * 3.5), T_LIGHT, 0.25)
    sw = np.convolve(rng.standard_normal(int(0.8 * SR)), np.ones(30) / 30, "same")
    sw *= np.linspace(0, 1, len(sw)) ** 2; add(sw, T_ZOOM1 - 0.8, 1.2)
    # "puf" em cada painel "EU"
    for i in range(len(PAIRS)):
        add(ep(81, 0.5), P0 + i * PD + BAR * 0.5, 0.12)
    for m in (65, 69, 72, 76): add(ep(m, 3.2), T_CARD + 0.05, 0.12)
    fl = int(1.2 * SR); out[-fl:] *= np.linspace(1, 0, fl)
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
