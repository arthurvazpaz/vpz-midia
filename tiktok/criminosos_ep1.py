"""Os Criminosos da Redação, ep.1: O Enchedor de Linguiça (repetir a ideia não é aprofundar). 1080x1920 30fps.
Áudios (ElevenLabs, eleven_multilingual_v2) em $AUDIO_DIR: crim1_1.mp3 ... crim1_7.mp3
Delegada = Raquel, Suspeito = Kaique, Narrador = Daniel."""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = os.path.dirname(os.path.abspath(__file__))
UP = os.environ.get("AUDIO_DIR", "/mnt/user-data/uploads/") + "/"
NAVY = (8, 15, 38); NAVY2 = (14, 26, 62); BLUE = (23, 107, 255); WHITE = (255, 255, 255)
RED = (235, 64, 64); MUTED = (150, 165, 200); GOLD = (120, 175, 255)  # destaque: azul claro derivado do #176BFF
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_f = {}
def F(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]

# ---------- falas ----------
LINES = [
    ("delegada", UP + "crim1_1.mp3", "Delegacia da Redação. Trouxeram mais um."),
    ("suspeito", UP + "crim1_2.mp3", "Enchedor de Linguiça. Mas na redação todo mundo me conhece como \"ou seja\"."),
    ("delegada", UP + "crim1_3.mp3", "Você escreveu: a tecnologia isola as pessoas. E logo depois: ou seja, as pessoas ficam isoladas por causa da tecnologia."),
    ("suspeito", UP + "crim1_4.mp3", "Ué! Mas eu aprofundei o argumento!"),
    ("delegada", UP + "crim1_5.mp3", "Não. Você repetiu com outras palavras. Aprofundar é responder: por que isso acontece? E o que isso provoca?"),
    ("suspeito", UP + "crim1_6.mp3", "Posso ligar pro meu advogado? O nome dele é Além Disso."),
    ("narr", UP + "crim1_7.mp3", "Repetir a ideia com outras palavras não é aprofundar. Pergunte por que acontece e o que isso provoca."),
]
SR = 44100
def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

GAP = 0.35
t = 0.45
CLIPS = []
for who, p, txt in LINES:
    a = load(p)
    # corta silêncio no fim/início
    nz = np.where(np.abs(a) > 0.01)[0]
    a = a[max(0, nz[0] - 800): nz[-1] + 1600]
    d = len(a) / SR
    CLIPS.append(dict(who=who, audio=a, text=txt, start=t, end=t + d))
    t += d + GAP
SPEECH_END = CLIPS[-1]["end"]
END_CARD = SPEECH_END + 0.4
TOTAL = END_CARD + 3.2
GAVEL1 = CLIPS[0]["end"] + 0.05      # flash da foto de ficha
GAVEL2 = CLIPS[5]["end"] + 0.1       # "tum-dum" depois da piada do advogado

# energia por frame para a boca
def env(a):
    hop = SR // FPS
    n = len(a) // hop + 1
    e = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop] ** 2)) if a[i*hop:(i+1)*hop].size else 0 for i in range(n)])
    return np.clip(e / (e.max() + 1e-6) * 1.4, 0, 1)
for c in CLIPS:
    c["env"] = env(c["audio"])

def talking(who, t):
    for c in CLIPS:
        if c["who"] == who and c["start"] <= t < c["end"]:
            i = int((t - c["start"]) * FPS)
            return float(c["env"][min(i, len(c["env"]) - 1)])
    return 0.0

def active(t):
    for c in CLIPS:
        if c["start"] - 0.15 <= t < c["end"] + GAP:
            return c
    return None

# legendas: palavras distribuídas pelo tempo, ponderadas pelo tamanho, em blocos de até 3
def word_times(c):
    words = c["text"].split()
    wts = np.array([len(w) + 2 for w in words], float)
    dur = c["end"] - c["start"]
    cs = np.concatenate([[0], np.cumsum(wts)]) / wts.sum() * dur
    out = []
    for i, w in enumerate(words):
        out.append((w, c["start"] + cs[i], c["start"] + cs[i + 1]))
    return out
CHUNKS = []
for c in CLIPS:
    wt = word_times(c)
    i = 0
    while i < len(wt):
        grp = wt[i:i + 3]
        # quebra em pontuação
        for k, g in enumerate(grp):
            if g[0][-1] in ".,!?:" and k < len(grp) - 1:
                grp = grp[:k + 1]; break
        CHUNKS.append((grp, grp[0][1], grp[-1][2]))
        i += len(grp)

def ease_out_back(x, s=1.7):
    x = min(max(x, 0), 1) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2
def ease(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

# ---------- personagens (desenhados em camada própria) ----------
def face(d, cx, cy, s, mouth, mood="normal", look=0):
    # olhos
    for dx in (-0.22, 0.22):
        ex, ey = cx + dx * s, cy - 0.05 * s
        d.ellipse([ex - 0.1*s, ey - 0.12*s, ex + 0.1*s, ey + 0.12*s], fill=WHITE)
        px = ex + look * 0.03 * s
        d.ellipse([px - 0.05*s, ey - 0.06*s, px + 0.05*s, ey + 0.06*s], fill=(15, 18, 30))
        if mood == "angry":
            d.line([ex - 0.13*s, ey - 0.2*s - (0.06*s if dx < 0 else -0.0), ex + 0.13*s, ey - 0.2*s + (0.06*s if dx < 0 else 0) - (0.06*s if dx > 0 else 0)], fill=(15, 18, 30), width=int(0.05*s))
        if mood == "scared":
            d.arc([ex - 0.14*s, ey - 0.3*s, ex + 0.14*s, ey - 0.12*s], 200, 340, fill=(15, 18, 30), width=int(0.04*s))
    # boca
    mw, mh = 0.22 * s, 0.03 * s + mouth * 0.16 * s
    my = cy + 0.2 * s
    if mouth > 0.08:
        d.ellipse([cx - mw/2, my - mh/2, cx + mw/2, my + mh/2], fill=(40, 10, 20))
    else:
        if mood == "scared":
            d.arc([cx - mw/2, my - 0.02*s, cx + mw/2, my + 0.1*s], 200, 340, fill=(15, 18, 30), width=int(0.035*s))
        else:
            d.arc([cx - mw/2, my - 0.08*s, cx + mw/2, my + 0.04*s], 20, 160, fill=(15, 18, 30), width=int(0.035*s))

def draw_book(d, cx, cy, t, mouth, scared):
    shake = math.sin(t * 40) * 6 if scared else 0
    bob = math.sin(t * 2.2) * 6
    cx += shake; cy += bob
    w, h = 300, 380
    # capa traseira e páginas
    d.rounded_rectangle([cx - w/2 + 18, cy - h/2 + 14, cx + w/2 + 18, cy + h/2 + 14], 22, fill=(225, 225, 215))
    d.rounded_rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2], 22, fill=(70, 30, 130), outline=(40, 15, 80), width=6)
    d.rectangle([cx - w/2, cy - h/2, cx - w/2 + 34, cy + h/2], fill=(50, 18, 100))
    # etiqueta
    d.rounded_rectangle([cx - 105, cy - h/2 + 30, cx + 125, cy - h/2 + 92], 12, fill=GOLD)
    lab = "CORINGA"
    f = F(ANTON, 44); tw = d.textlength(lab, font=f)
    d.text((cx + 10 - tw/2, cy - h/2 + 34), lab, font=f, fill=(40, 15, 80))
    face(d, cx + 12, cy + 40, 230, mouth, "scared" if scared else "normal", look=-1)
    if scared:  # gota de suor
        d.ellipse([cx + 118, cy - 40, cx + 138, cy - 10], fill=(150, 200, 255))
        d.polygon([(cx + 128, cy - 58), (cx + 119, cy - 34), (cx + 137, cy - 34)], fill=(150, 200, 255))
    # bracinhos
    d.line([cx - w/2, cy + 40, cx - w/2 - 60, cy + 80 + bob], fill=(70, 30, 130), width=16)
    d.line([cx + w/2, cy + 40, cx + w/2 + 60, cy + 80 - bob], fill=(70, 30, 130), width=16)

def draw_pen(d, cx, cy, t, mouth, color, cap, mood, point=False):
    bob = math.sin(t * 2.0 + cx) * 6
    cy += bob
    w, h = 170, 470
    # corpo
    d.rounded_rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2 - 60], 50, fill=color)
    # ponta
    d.polygon([(cx - w/2 + 10, cy + h/2 - 70), (cx + w/2 - 10, cy + h/2 - 70), (cx, cy + h/2 + 40)], fill=(220, 220, 230))
    d.polygon([(cx - 18, cy + h/2 + 5), (cx + 18, cy + h/2 + 5), (cx, cy + h/2 + 40)], fill=(30, 30, 40))
    # tampa / clipe
    d.rounded_rectangle([cx - w/2 - 6, cy - h/2 - 10, cx + w/2 + 6, cy - h/2 + 70], 40, fill=cap)
    d.rectangle([cx + w/2 - 4, cy - h/2 + 10, cx + w/2 + 16, cy - h/2 + 170], fill=cap)
    face(d, cx, cy - 40, 200, mouth, mood)
    if point:
        d.line([cx - w/2, cy + 30, cx - w/2 - 110, cy - 20], fill=color, width=18)
        d.ellipse([cx - w/2 - 125, cy - 35, cx - w/2 - 95, cy - 5], fill=color)

# ---------- cenário ----------
BG = Image.new("RGB", (W, H), NAVY)
bd = ImageDraw.Draw(BG)
for i in range(H):
    k = i / H
    bd.line([(0, i), (W, i)], fill=tuple(int(NAVY[j] * (1 - k * 0.3) + NAVY2[j] * k * 0.3) for j in range(3)))
for x in (90, 300, 780, 990):  # colunas
    bd.rectangle([x - 45, 260, x + 45, 1300], fill=(18, 32, 76))
    bd.rectangle([x - 60, 240, x + 60, 280], fill=(26, 44, 100))
    bd.rectangle([x - 60, 1280, x + 60, 1320], fill=(26, 44, 100))
glow = Image.new("RGB", (W, H), (0, 0, 0))
ImageDraw.Draw(glow).ellipse([200, 300, 880, 900], fill=(23, 60, 150))
BG = Image.blend(BG, Image.composite(glow, BG, glow.convert("L").point(lambda v: 255 if v else 0)).filter(ImageFilter.GaussianBlur(120)), 0.45)
bd = ImageDraw.Draw(BG)
# chão
bd.rectangle([0, 1300, W, H], fill=(12, 20, 48))
for y in range(1320, H, 70):
    bd.line([(0, y), (W, y)], fill=(18, 30, 66), width=2)
LOGO = Image.open("/home/claude/vpz-midia/marca/logo-vpz.png").convert("RGBA")
_a = np.asarray(LOGO).astype(float); _a[..., 3] = np.clip((_a[..., :3].max(axis=2) - 30) * 6, 0, 255)
LOGO = Image.fromarray(_a.astype(np.uint8), "RGBA")
seal = LOGO.resize((170, int(170 * LOGO.height / LOGO.width)))
pass

def bench(d):
    d.rounded_rectangle([170, 820, 910, 1010], 18, fill=(26, 44, 100), outline=BLUE, width=5)
    d.rectangle([170, 820, 910, 850], fill=BLUE)
    f = F(INTER_B, 34); s = "JUÍZA CANETA"; tw = d.textlength(s, font=f)
    d.text((W/2 - tw/2, 920), s, font=f, fill=WHITE)
def stands(d):
    for x, lab in ((300, "RÉU"), (790, "PROMOTOR")):
        d.rounded_rectangle([x - 170, 1430, x + 170, 1560], 16, fill=(26, 44, 100), outline=BLUE, width=4)
        f = F(INTER_B, 32); tw = d.textlength(lab, font=f)
        d.text((x - tw/2, 1475), lab, font=f, fill=WHITE)

def gavel_hit(t):
    for g in (GAVEL1, GAVEL2):
        if g <= t < g + 0.35: return 1 - (t - g) / 0.35
    return 0

def stage(t):
    fr = BG.copy()
    d = ImageDraw.Draw(fr)
    jm = talking("juiza", t)
    # juíza atrás da bancada
    draw_pen(d, W/2, 640, t, jm, (240, 240, 245), (30, 30, 40), "normal")
    # toga/peruca simples
    d.rounded_rectangle([W/2 - 120, 395, W/2 + 120, 440], 20, fill=(235, 235, 235))
    # martelo
    hit = gavel_hit(t)
    ang = -0.9 + hit * 0.9 if hit else -0.9
    hx, hy = 830, 790
    ex, ey = hx + math.cos(ang) * 120, hy + math.sin(ang) * 120
    d.line([hx, hy, ex, ey], fill=(140, 90, 50), width=14)
    d.rounded_rectangle([ex - 40, ey - 26, ex + 40, ey + 26], 10, fill=(120, 75, 40))
    bench(d)
    stands(d)
    rc = active(t)
    scared = rc is not None and rc["who"] in ("promotor", "reu") or (CLIPS[3]["start"] <= t < CLIPS[3]["start"] + 1.2)
    draw_book(d, 300, 1240, t, talking("reu", t), scared)
    pm = talking("promotor", t)
    draw_pen(d, 790, 1180, t, pm, (200, 40, 45), (120, 20, 25), "angry", point=rc is not None and rc["who"] == "promotor")
    return fr


# ---------- cenário da delegacia (substitui o tribunal) ----------
BG = Image.new("RGB", (W, H), NAVY2)
bd = ImageDraw.Draw(BG)
for y in range(300, 1320, 100):  # régua de altura da foto de ficha
    bd.line([(0, y), (W, y)], fill=(30, 50, 110), width=4)
    lab = f"{(1320 - y) / 500 + 0.9:.2f}".replace(".", ",")
    bd.text((24, y - 44), lab, font=F(INTER_B, 34), fill=MUTED)
    bd.text((W - 24 - bd.textlength(lab, font=F(INTER_B, 34)), y - 44), lab, font=F(INTER_B, 34), fill=MUTED)
bd.rectangle([0, 1320, W, H], fill=(10, 18, 44))
for y in range(1340, H, 70):
    bd.line([(0, y), (W, y)], fill=(18, 30, 66), width=2)
_g = Image.new("L", (W, H), 0); ImageDraw.Draw(_g).ellipse([60, 380, 760, 1500], fill=255)
_g = _g.filter(ImageFilter.GaussianBlur(140))
BG = Image.composite(Image.blend(BG, Image.new("RGB", (W, H), (40, 80, 170)), 0.35), BG, _g)
bd = ImageDraw.Draw(BG)
bd.text((W/2 - bd.textlength("DELEGACIA DA REDAÇÃO", font=F(ANTON, 54))/2, 200), "DELEGACIA DA REDAÇÃO", font=F(ANTON, 54), fill=(60, 90, 160))

def draw_suspect(d, cx, cy, t, mouth, scared):
    shake = math.sin(t * 40) * 6 if scared else 0
    bob = math.sin(t * 2.2) * 6
    cx += shake; cy += bob
    w, h = 320, 420
    d.rounded_rectangle([cx - w/2 + 16, cy - h/2 + 14, cx + w/2 + 16, cy + h/2 + 14], 22, fill=(160, 175, 210))
    d.rounded_rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2], 22, fill=(235, 240, 252), outline=BLUE, width=6)
    for ly in range(int(cy - h/2 + 40), int(cy + h/2 - 20), 34):
        d.line([cx - w/2 + 20, ly, cx + w/2 - 20, ly], fill=(190, 205, 235), width=3)
    face(d, cx, cy - 40, 240, mouth, "scared" if scared else "normal", look=1)
    # placa da ficha
    pw, ph = 500, 150; py = cy + h/2 - 30
    d.line([cx - w/2 + 10, cy + 60, cx - pw/2 + 30, py + 20], fill=BLUE, width=16)
    d.line([cx + w/2 - 10, cy + 60, cx + pw/2 - 30, py + 20], fill=BLUE, width=16)
    d.rounded_rectangle([cx - pw/2, py, cx + pw/2, py + ph], 14, fill=NAVY, outline=WHITE, width=5)
    for i, (txt, f) in enumerate((("ENCHEDOR DE LINGUIÇA", F(ANTON, 46)), ("FICHA Nº 001 · VULGO “OU SEJA”", F(INTER_B, 25)))):
        tw = d.textlength(txt, font=f); d.text((cx - tw/2, py + 18 + i * 70), txt, font=f, fill=WHITE if i == 0 else MUTED)
    if scared:
        d.ellipse([cx + 128, cy - 110, cx + 148, cy - 80], fill=(150, 200, 255))
        d.polygon([(cx + 138, cy - 128), (cx + 129, cy - 104), (cx + 147, cy - 104)], fill=(150, 200, 255))

def stage(t):
    fr = BG.copy()
    d = ImageDraw.Draw(fr)
    rc = active(t)
    scared = rc is not None and rc["who"] == "delegada" and rc is not CLIPS[0]
    draw_suspect(d, 380, 980, t, talking("suspeito", t), scared)
    # mesa da delegada
    d.rounded_rectangle([560, 1380, 1080, 1560], 16, fill=(26, 44, 100), outline=BLUE, width=4)
    f = F(INTER_B, 32); tw = d.textlength("DELEGADA CANETA", font=f)
    d.text((820 - tw/2, 1445), "DELEGADA CANETA", font=f, fill=WHITE)
    draw_pen(d, 820, 1130, t, talking("delegada", t), WHITE, NAVY, "angry" if (rc and rc["who"] == "delegada" and rc is CLIPS[4]) else "normal",
             point=rc is not None and rc["who"] == "delegada" and rc is not CLIPS[0])
    # distintivo
    d.regular_polygon((850, 1180, 34), 5, fill=BLUE)
    # flash da foto de ficha
    return fr

FOCUS = {"delegada": (820, 1200, 1.3), "suspeito": (380, 1050, 1.3), "narr": (W/2, 960, 1.0), None: (W/2, 960, 1.0)}

def camera(t):
    c = active(t)
    key = c["who"] if c else None
    tx, ty, z = FOCUS[key]
    if c and c["who"] == "delegada" and c is CLIPS[4]:  # bronca: aproxima devagar
        z += 0.08 * (t - c["start"]) / (c["end"] - c["start"])
    return tx, ty, z
_cam = [W/2, 960, 1.0]
def apply_cam(img, t):
    tx, ty, z = camera(t)
    k = 0.18
    _cam[0] += (tx - _cam[0]) * k; _cam[1] += (ty - _cam[1]) * k; _cam[2] += (z - _cam[2]) * k
    cx, cy, zz = _cam
    hit = gavel_hit(t)
    sx = math.sin(t * 90) * 14 * hit; sy = math.cos(t * 80) * 14 * hit
    cw, ch = W / zz, H / zz
    x0 = min(max(cx - cw/2, 0), W - cw) + sx; y0 = min(max(cy - ch/2, 0), H - ch) + sy
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)

# ---------- sobreposições ----------
def overlay(fr, t):
    d = ImageDraw.Draw(fr)
    # título da série (primeiros 3.2 s)
    if t < 3.4:
        a = ease(t / 0.3) * (1 - ease((t - 3.0) / 0.4))
        p = ease_out_back(t / 0.45)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        f1 = F(INTER_B, 40); f2 = F(ANTON, int(118 * (0.7 + 0.3 * p)))
        s1 = "OS CRIMINOSOS DA REDAÇÃO · EP. 1"; s2 = "ENCHEDOR DE LINGUIÇA"
        w1 = ld.textlength(s1, font=f1); w2 = ld.textlength(s2, font=f2)
        ld.rounded_rectangle([W/2 - w1/2 - 26, 150, W/2 + w1/2 + 26, 214], 30, fill=BLUE + (int(255*a),))
        ld.text((W/2 - w1/2, 158), s1, font=f1, fill=(255, 255, 255, int(255*a)))
        ld.text((W/2 - w2/2 + 4, 244), s2, font=f2, fill=(0, 0, 0, int(140*a)))
        ld.text((W/2 - w2/2, 238), s2, font=f2, fill=(255, 255, 255, int(255*a)))
        ld.text((W/2 - ld.textlength("FOI PRESO", font=F(ANTON, 72))/2, 380), "FOI PRESO", font=F(ANTON, 72), fill=GOLD + (int(255*a),))
        fr.alpha_composite(lay)
    # legendas
    for grp, a0, a1 in CHUNKS:
        if a0 - 0.02 <= t < a1 + 0.05:
            words = [g[0] for g in grp]
            f = F(ANTON, 92)
            parts = []; x = 0
            for w in words:
                ww = d.textlength(w, font=f); parts.append((w, x, ww)); x += ww + 26
            total = x - 26
            p = ease_out_back((t - a0) / 0.18)
            y = 1640 if t < SPEECH_END - 5.2 else 1180
            lay = Image.new("RGBA", (int(total) + 60, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for (w, xx, ww), g in zip(parts, grp):
                cur = g[1] <= t < g[2] + 0.05
                col = GOLD if cur else WHITE
                for ox, oy in ((-4,0),(4,0),(0,-4),(0,4),(-3,-3),(3,3),(-3,3),(3,-3)):
                    ld.text((30 + xx + ox, 20 + oy), w, font=f, fill=(5, 8, 20))
                ld.text((30 + xx, 20), w, font=f, fill=col)
            sc = 0.85 + 0.15 * p
            lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))))
            fr.alpha_composite(lay, (int(W/2 - lay.width/2), int(y - lay.height/2)))
            break

def narr_card(fr, t):
    c = CLIPS[6]
    if t < c["start"] - 0.3: return
    a = ease((t - c["start"] + 0.3) / 0.4)
    lay = Image.new("RGBA", (W, H), NAVY + (int(215 * a),))
    ld = ImageDraw.Draw(lay)
    f = F(ANTON, 120)
    for i, s in enumerate(("REPETIR NÃO É", "APROFUNDAR.")):
        tw = ld.textlength(s, font=f); ld.text((W/2 - tw/2, 560 + i * 150), s, font=f, fill=(255, 255, 255, int(255*a)))
    s = "POR QUÊ? O QUE PROVOCA?"; f2 = F(ANTON, 78); tw = ld.textlength(s, font=f2)
    if t > c["start"] + 3.3:
        b = ease((t - c["start"] - 3.3) / 0.3)
        ld.rounded_rectangle([W/2 - tw/2 - 30, 900, W/2 + tw/2 + 30, 1040], 24, fill=BLUE + (int(255*b),))
        ld.text((W/2 - tw/2, 912), s, font=f2, fill=(255, 255, 255, int(255*b)))
    fr.alpha_composite(lay)

def end_card(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(fr)
    k = t - END_CARD
    lg = LOGO.resize((520, int(520 * LOGO.height / LOGO.width)))
    p = ease_out_back(k / 0.5)
    s = lg.resize((max(1, int(lg.width * p)), max(1, int(lg.height * p))))
    fr.alpha_composite(s, (int(W/2 - s.width/2), int(640 - s.height/2)))
    if k > 0.4:
        f = F(ANTON, 96); s1 = "SEGUE PRO PRÓXIMO CRIMINOSO"
        f = F(ANTON, 72); tw = d.textlength(s1, font=f); d.text((W/2 - tw/2, 980), s1, font=f, fill=WHITE)
    if k > 0.8:
        f = F(INTER_B, 66); s2 = "vpzredacoes.com.br"; tw = d.textlength(s2, font=f); d.text((W/2 - tw/2, 1120), s2, font=f, fill=WHITE)
        f = F(INTER_B, 54); s3 = "@vazpazredacoes"; tw = d.textlength(s3, font=f); d.text((W/2 - tw/2, 1220), s3, font=f, fill=BLUE)
    return fr

def frame(t):
    if t >= END_CARD:
        return end_card(t)
    img = apply_cam(stage(t), t).convert("RGBA")
    if GAVEL1 <= t < GAVEL1 + 0.25:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(220 * (1 - (t - GAVEL1) / 0.25)))))
    narr_card(img, t)
    overlay(img, t)
    if t > END_CARD - 0.3:  # fade para o final
        a = ease((t - END_CARD + 0.3) / 0.3)
        img = Image.blend(img, Image.new("RGBA", (W, H), NAVY + (255,)), a)
    return img

# ---------- áudio ----------
def mix():
    n = int(TOTAL * SR); out = np.zeros(n)
    for c in CLIPS:
        i = int(c["start"] * SR); out[i:i + len(c["audio"])] += c["audio"] * 1.0
    # martelo
    gt = np.arange(int(0.4 * SR)) / SR
    rng = np.random.default_rng(3)
    bang = (np.sin(2*np.pi*95*gt) * 0.9 + rng.standard_normal(len(gt)) * 0.35) * np.exp(-gt * 18) * 0.55
    for g in (GAVEL1, GAVEL2):
        i = int(g * SR); out[i:i + len(bang)] += bang[: n - i]
    # trilha baixinha: pulso grave + acordes suaves, 96 bpm
    t = np.arange(n) / SR; bed = np.zeros(n)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[50, 57, 62], [46, 53, 58], [48, 55, 60], [45, 52, 57]]
    bar = 60 / 96 * 4
    for b in range(int(TOTAL / bar) + 1):
        s = b * bar; ch = chords[b % 4]
        ct = np.arange(int(bar * SR)) / SR
        pad = sum(np.sin(2*np.pi*hz(m)*ct) for m in ch) * np.minimum(1, ct * 3) * np.exp(-ct * 0.4)
        i = int(s * SR); j = min(n, i + len(pad))
        if j > i: bed[i:j] += pad[: j - i] * 0.035
        for q in range(4):
            kt = np.arange(int(0.25 * SR)) / SR
            kick = np.sin(2*np.pi*(45 + 60*np.exp(-kt*25))*kt) * np.exp(-kt*10) * 0.12
            i = int((s + q * bar / 4) * SR); j = min(n, i + len(kick))
            if j > i: bed[i:j] += kick[: j - i]
    # abaixa a trilha durante as falas
    duck = np.ones(n)
    for c in CLIPS:
        i = int((c["start"] - 0.1) * SR); j = int((c["end"] + 0.1) * SR); duck[max(0, i):j] = 0.45
    duck = np.convolve(duck, np.ones(2000) / 2000, "same")
    out += bed * duck
    out = out / max(1e-6, np.abs(out).max()) * 0.92
    with wave.open("/tmp/mix_crim1.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

def render():
    tmp = "/tmp/video_crim1.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", "/tmp/mix_crim1.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, f"{OUT}/2026-12-09-criminosos-ep1-enchedor-de-linguica.mp4")

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        for tt in [float(x) for x in sys.argv[2:]]:
            # avança a câmera até o instante
            for i in range(int(tt * FPS)): camera(i / FPS); apply_cam(BG, i / FPS) if False else None
            _cam[:] = list(camera(tt))
            frame(tt).convert("RGB").save(f"/tmp/chk_crim1_{tt:05.1f}.png")
        print("TOTAL", TOTAL, [(c["who"], round(c["start"], 2), round(c["end"], 2)) for c in CLIPS])
    else:
        mix(); render(); print("ok", TOTAL)
