"""Carrossel de Natal: Amigo Secreto das Competências do ENEM. 7 slides 1080x1350 (4:5).
Personagens das 5 competências (mesmo traço dos episódios), gorro de Natal azul, neve, presentes.
Só paleta da marca: #080F26, #176BFF, branco e tons derivados. Desenha em 2x e reduz (antialiasing).
Uso: python3 amigo_secreto.py  -> feed/2026-12-amigo-secreto/slide_01.png ..."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W, H = 1080 * S, 1350 * S
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = f"{HERE}/2026-12-amigo-secreto"
NAVY = (8, 15, 38); NAVY2 = (14, 26, 62); NAVY3 = (26, 44, 100); BLUE = (23, 107, 255); WHITE = (255, 255, 255)
LIGHT = (120, 175, 255); PALE = (200, 222, 255); INK = (10, 16, 36); PAPER = (240, 244, 252); MID = (60, 110, 210)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
IB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
ISB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
IBL = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
_f = {}
def F(p, s):
    k = (p, int(s * S))
    if k not in _f: _f[k] = ImageFont.truetype(p, int(s * S))
    return _f[k]
def P(*v): return [x * S for x in v]

# ---------- texto ----------
def wrap(d, txt, font, maxw):
    lines, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw * S: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
def text_block(d, txt, font, x, y, maxw, fill, lh=1.18, align="left"):
    lines = wrap(d, txt, font, maxw)
    asc = font.size * lh
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=font)
        xx = x * S if align == "left" else (x * S + (maxw * S - tw) / 2 if align == "center" else x * S + maxw * S - tw)
        d.text((xx, y * S + i * asc), ln, font=font, fill=fill)
    return y + len(lines) * asc / S

# ---------- fundo ----------
def background(seed, top_glow=(540, 520)):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    for i in range(0, H, 4):
        k = i / H
        d.rectangle([0, i, W, i + 4], fill=tuple(int(NAVY[j] * (1 - k * 0.5) + NAVY2[j] * k * 0.5) for j in range(3)))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse(P(top_glow[0] - 420, top_glow[1] - 380, top_glow[0] + 420, top_glow[1] + 380), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(160 * S))
    im = Image.composite(Image.new("RGB", (W, H), (25, 62, 160)), im, g.point(lambda v: int(v * 0.55)))
    d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(seed)
    for _ in range(90):  # neve
        x, y, r = rng.uniform(0, 1080), rng.uniform(0, 1350), rng.uniform(1.5, 5)
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(60 + r * 30)))
    for _ in range(7):  # flocos maiores
        x, y, r = rng.uniform(40, 1040), rng.uniform(40, 1300), rng.uniform(10, 18)
        snowflake(d, x, y, r, (255, 255, 255, 110))
    return im

def snowflake(d, x, y, r, col):
    for a in range(6):
        ang = a * math.pi / 3
        x2, y2 = x + math.cos(ang) * r, y + math.sin(ang) * r
        d.line(P(x, y, x2, y2), fill=col, width=int(2.2 * S))
        for k in (0.55,):
            bx, by = x + math.cos(ang) * r * k, y + math.sin(ang) * r * k
            for s2 in (-1, 1):
                a2 = ang + s2 * 0.7
                d.line(P(bx, by, bx + math.cos(a2) * r * 0.3, by + math.sin(a2) * r * 0.3), fill=col, width=int(2 * S))

def lights(d, y0, amp=26):
    """Varal de luzinhas azul/branco no topo."""
    pts = [(x, y0 + amp * math.sin(x / 1080 * math.pi * 2.0) ** 2) for x in range(-20, 1110, 10)]
    d.line([(x * S, y * S) for x, y in pts], fill=NAVY3, width=int(3 * S))
    for i, x in enumerate(range(30, 1080, 75)):
        y = y0 + amp * math.sin(x / 1080 * math.pi * 2.0) ** 2
        col = (BLUE, WHITE, LIGHT)[i % 3]
        glow = Image.new("RGBA", (int(60 * S), int(60 * S)), (0, 0, 0, 0))
        d.ellipse(P(x - 16, y + 2, x + 16, y + 34), fill=col + (40,))
        d.rounded_rectangle(P(x - 5, y, x + 5, y + 8), int(2 * S), fill=NAVY3)
        d.ellipse(P(x - 8, y + 6, x + 8, y + 28), fill=col)

# ---------- personagens ----------
def face(d, cx, cy, s, mood="happy", look=0, blush=True):
    for dx in (-0.21, 0.21):
        ex, ey = cx + dx * s, cy - 0.04 * s
        if mood == "wink" and dx > 0:
            d.arc(P(ex - 0.09 * s, ey - 0.06 * s, ex + 0.09 * s, ey + 0.08 * s), 200, 340, fill=INK, width=int(0.035 * s * S)); continue
        if mood == "joy":
            d.arc(P(ex - 0.09 * s, ey - 0.02 * s, ex + 0.09 * s, ey + 0.12 * s), 200, 340, fill=INK, width=int(0.04 * s * S)); continue
        d.ellipse(P(ex - 0.095 * s, ey - 0.115 * s, ex + 0.095 * s, ey + 0.115 * s), fill=WHITE, outline=INK, width=int(max(2, 0.012 * s) * S))
        px = ex + look * 0.03 * s
        d.ellipse(P(px - 0.05 * s, ey - 0.055 * s, px + 0.05 * s, ey + 0.065 * s), fill=INK)
        d.ellipse(P(px - 0.01 * s, ey - 0.04 * s, px + 0.025 * s, ey - 0.005 * s), fill=WHITE)
        if mood in ("smug", "annoyed"):
            inner = dx > 0
            y_in, y_out = ey - 0.13 * s, ey - 0.2 * s
            if mood == "smug": y_in, y_out = y_out, y_in
            x_in, x_out = (ex - 0.12 * s, ex + 0.12 * s) if inner else (ex + 0.12 * s, ex - 0.12 * s)
            d.line(P(x_out, y_out, x_in, y_in), fill=INK, width=int(0.04 * s * S))
    if blush:
        for dx in (-0.34, 0.34):
            d.ellipse(P(cx + dx * s - 0.06 * s, cy + 0.1 * s, cx + dx * s + 0.06 * s, cy + 0.15 * s), fill=PALE)
    my = cy + 0.2 * s; mw = 0.24 * s
    if mood in ("happy", "wink", "joy"):
        d.chord(P(cx - mw / 2, my - 0.1 * s, cx + mw / 2, my + 0.1 * s), 0, 180, fill=(30, 12, 40), outline=INK, width=int(0.02 * s * S))
    elif mood == "wow":
        d.ellipse(P(cx - 0.06 * s, my - 0.05 * s, cx + 0.06 * s, my + 0.09 * s), fill=(30, 12, 40))
    elif mood == "annoyed":
        d.line(P(cx - mw / 2.5, my + 0.03 * s, cx + mw / 2.5, my + 0.01 * s), fill=INK, width=int(0.035 * s * S))
    else:  # smug
        d.arc(P(cx - mw / 2, my - 0.06 * s, cx + mw / 2, my + 0.05 * s), 10, 150, fill=INK, width=int(0.035 * s * S))

def santa_hat(d, cx, top, w, tilt=1):
    """Gorro de Natal azul com barra e pompom brancos."""
    tip = (cx + tilt * w * 0.55, top - w * 0.55)
    d.polygon([(P(cx - w / 2, top)[0], P(0, top)[1]), (P(cx + w / 2, top)[0], P(0, top)[1]), (tip[0] * S, tip[1] * S)], fill=BLUE, outline=INK)
    d.line([(P(cx - w / 2, top)[0], P(0, top)[1]), (tip[0] * S, tip[1] * S), (P(cx + w / 2, top)[0], P(0, top)[1])], fill=INK, width=int(3 * S))
    d.rounded_rectangle(P(cx - w / 2 - 12, top - 14, cx + w / 2 + 12, top + 26), int(20 * S), fill=WHITE, outline=INK, width=int(3 * S))
    d.ellipse(P(tip[0] - 22, tip[1] - 22, tip[0] + 22, tip[1] + 22), fill=WHITE, outline=INK, width=int(3 * S))

def badge(d, cx, cy, label, r=34):
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=NAVY, outline=WHITE, width=int(4 * S))
    f = F(ANTON, r * 1.05); tw = d.textlength(label, font=f)
    d.text((cx * S - tw / 2, (cy - r * 0.62) * S), label, font=f, fill=WHITE)

def char(d, kind, cx, cy, s=1.0, mood="happy", look=0, arms="down"):
    """Desenha uma competência. (cx, cy) = centro do corpo. s=1 -> ~300 px de altura."""
    k = s
    if kind == "C1":  # Norma culta: caneta-tinteiro com monóculo
        w, h = 150 * k, 300 * k
        d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2 - 40 * k), int(60 * k * S), fill=BLUE, outline=INK, width=int(4 * S))
        d.polygon([tuple(P(cx - w / 2 + 14 * k, cy + h / 2 - 50 * k)), tuple(P(cx + w / 2 - 14 * k, cy + h / 2 - 50 * k)), tuple(P(cx, cy + h / 2 + 50 * k))], fill=PALE, outline=INK)
        d.line(P(cx, cy + h / 2 - 20 * k, cx, cy + h / 2 + 40 * k), fill=INK, width=int(3 * S))
        d.ellipse(P(cx - 7 * k, cy + h / 2 - 4 * k, cx + 7 * k, cy + h / 2 + 10 * k), fill=INK)
        fy = cy - 30 * k; face(d, cx, fy, 150 * k, mood, look)
        mx, my = cx + 0.21 * 150 * k, fy - 0.04 * 150 * k  # monóculo
        d.ellipse(P(mx - 20 * k, my - 20 * k, mx + 20 * k, my + 20 * k), outline=WHITE, width=int(4 * S))
        d.line(P(mx + 14 * k, my + 14 * k, mx + 30 * k, my + 70 * k), fill=WHITE, width=int(2 * S))
        top = cy - h / 2; hw = w
    elif kind == "C2":  # Tema: folha de redação
        w, h = 230 * k, 300 * k
        d.rounded_rectangle(P(cx - w / 2 + 10 * k, cy - h / 2 + 10 * k, cx + w / 2 + 10 * k, cy + h / 2 + 10 * k), int(14 * S), fill=(4, 8, 22))
        d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(14 * S), fill=PAPER, outline=INK, width=int(4 * S))
        for i in range(7):
            y = cy - h / 2 + 40 * k + i * 36 * k
            d.line(P(cx - w / 2 + 18 * k, y, cx + w / 2 - 18 * k, y), fill=(190, 205, 235), width=int(2 * S))
        d.line(P(cx - w / 2 + 38 * k, cy - h / 2, cx - w / 2 + 38 * k, cy + h / 2), fill=LIGHT, width=int(2 * S))
        face(d, cx, cy - 10 * k, 170 * k, mood, look)
        top = cy - h / 2; hw = w * 0.8
    elif kind == "C3":  # Argumentação: balão de fala
        w, h = 260 * k, 220 * k
        d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(70 * k * S), fill=WHITE, outline=INK, width=int(4 * S))
        tail = [P(cx - 40 * k, cy + h / 2 - 4), P(cx - 90 * k, cy + h / 2 + 60 * k), P(cx + 10 * k, cy + h / 2 - 4)]
        d.polygon([tuple(p) for p in tail], fill=WHITE)
        d.line([tuple(tail[0]), tuple(tail[1]), tuple(tail[2])], fill=INK, width=int(4 * S))
        face(d, cx, cy - 4 * k, 170 * k, mood, look)
        f = F(ANTON, 40 * k); d.text(P(cx + w / 2 - 54 * k, cy - h / 2 + 14 * k), "?!", font=f, fill=BLUE)
        top = cy - h / 2; hw = w * 0.7
    elif kind == "C4":  # Coesão: peça de quebra-cabeça
        w, h = 220 * k, 220 * k
        x0, y0 = cx - w / 2, cy - h / 2
        for shape, fillc in ((1, (4, 8, 22)), (0, LIGHT)):
            o = 10 * k if shape else 0
            d.rounded_rectangle(P(x0 + o, y0 + o, x0 + w + o, y0 + h + o), int(26 * S), fill=fillc)
            d.ellipse(P(cx - 38 * k + o, y0 - 58 * k + o, cx + 38 * k + o, y0 + 18 * k + o), fill=fillc)  # encaixe de cima
            d.ellipse(P(x0 + w - 18 * k + o, cy - 38 * k + o, x0 + w + 58 * k + o, cy + 38 * k + o), fill=fillc)  # lateral
        d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), int(26 * S), outline=INK, width=int(4 * S))
        d.arc(P(cx - 38 * k, y0 - 58 * k, cx + 38 * k, y0 + 18 * k), 160, 20, fill=INK, width=int(4 * S))
        d.arc(P(x0 + w - 18 * k, cy - 38 * k, x0 + w + 58 * k, cy + 38 * k), 250, 110, fill=INK, width=int(4 * S))
        d.rectangle(P(cx - 34 * k, y0 - 3 * k, cx + 34 * k, y0 + 6 * k), fill=LIGHT)
        d.rectangle(P(x0 + w - 6 * k, cy - 34 * k, x0 + w + 3 * k, cy + 34 * k), fill=LIGHT)
        face(d, cx, cy + 6 * k, 170 * k, mood, look)
        top = y0 - 40 * k; hw = w * 0.62
    else:  # C5 Proposta: prancheta
        w, h = 220 * k, 300 * k
        d.rounded_rectangle(P(cx - w / 2 + 10 * k, cy - h / 2 + 10 * k, cx + w / 2 + 10 * k, cy + h / 2 + 10 * k), int(20 * S), fill=(4, 8, 22))
        d.rounded_rectangle(P(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), int(20 * S), fill=MID, outline=INK, width=int(4 * S))
        d.rounded_rectangle(P(cx - w / 2 + 18 * k, cy - h / 2 + 30 * k, cx + w / 2 - 18 * k, cy + h / 2 - 18 * k), int(8 * S), fill=PAPER, outline=INK, width=int(2 * S))
        d.rounded_rectangle(P(cx - 50 * k, cy - h / 2 - 16 * k, cx + 50 * k, cy - h / 2 + 34 * k), int(10 * S), fill=PALE, outline=INK, width=int(3 * S))
        for i in range(3):
            y = cy + 70 * k + i * 26 * k
            d.rounded_rectangle(P(cx - 74 * k, y - 8 * k, cx - 58 * k, y + 8 * k), int(3 * S), outline=BLUE, width=int(3 * S))
            d.line(P(cx - 50 * k, y, cx + 70 * k, y), fill=(170, 190, 230), width=int(3 * S))
        face(d, cx, cy - 40 * k, 160 * k, mood, look)
        top = cy - h / 2 - 16 * k; hw = w * 0.6
    # bracinhos
    bc = INK
    if arms == "up":
        for sgn in (-1, 1):
            d.line(P(cx + sgn * 95 * k, cy + 20 * k, cx + sgn * 150 * k, cy - 70 * k), fill=bc, width=int(9 * k * S))
            d.ellipse(P(cx + sgn * 150 * k - 13 * k, cy - 83 * k, cx + sgn * 150 * k + 13 * k, cy - 57 * k), fill=WHITE, outline=INK, width=int(3 * S))
    elif arms == "hold":
        for sgn in (-1, 1):
            d.line(P(cx + sgn * 95 * k, cy + 20 * k, cx + sgn * 60 * k, cy + 110 * k), fill=bc, width=int(9 * k * S))
    else:
        for sgn in (-1, 1):
            d.line(P(cx + sgn * 95 * k, cy + 20 * k, cx + sgn * 135 * k, cy + 100 * k), fill=bc, width=int(9 * k * S))
            d.ellipse(P(cx + sgn * 135 * k - 13 * k, cy + 87 * k, cx + sgn * 135 * k + 13 * k, cy + 113 * k), fill=WHITE, outline=INK, width=int(3 * S))
    santa_hat(d, cx - 6 * k, top + 6 * k, hw, tilt=1 if kind in ("C1", "C3", "C5") else -1)
    badge(d, cx + (0 if kind != "C1" else 0), cy + (150 if kind in ("C1", "C2", "C5") else 125) * k + 30 * k, kind, 30 * k)

def gift(d, cx, cy, w, h, open_=False, q=False, body=BLUE, ribbon=WHITE):
    x0, y0 = cx - w / 2, cy - h / 2
    d.rounded_rectangle(P(x0 + 8, y0 + 8, x0 + w + 8, y0 + h + 8), int(10 * S), fill=(4, 8, 22))
    d.rounded_rectangle(P(x0, y0, x0 + w, y0 + h), int(10 * S), fill=body, outline=INK, width=int(4 * S))
    d.rectangle(P(cx - w * 0.08, y0, cx + w * 0.08, y0 + h), fill=ribbon)
    d.line(P(cx - w * 0.08, y0, cx - w * 0.08, y0 + h), fill=INK, width=int(2 * S)); d.line(P(cx + w * 0.08, y0, cx + w * 0.08, y0 + h), fill=INK, width=int(2 * S))
    lw, lh = w * 1.1, h * 0.24
    if open_:
        lid = Image.new("RGBA", (int(lw * S) + 40, int(lh * S) + 40), (0, 0, 0, 0)); ld = ImageDraw.Draw(lid)
        ld.rounded_rectangle([20, 20, 20 + lw * S, 20 + lh * S], int(10 * S), fill=body, outline=INK, width=int(4 * S))
        ld.rectangle([20 + lw * S / 2 - w * 0.08 * S, 20, 20 + lw * S / 2 + w * 0.08 * S, 20 + lh * S], fill=ribbon)
        return lid, (cx - lw / 2 - 60, y0 - lh - 120)
    d.rounded_rectangle(P(cx - lw / 2, y0 - lh, cx + lw / 2, y0 + 6), int(10 * S), fill=body, outline=INK, width=int(4 * S))
    d.rectangle(P(cx - w * 0.08, y0 - lh, cx + w * 0.08, y0 + 4), fill=ribbon)
    for sgn in (-1, 1):  # laço
        d.ellipse(P(cx + sgn * w * 0.2 - w * 0.17, y0 - lh - w * 0.2, cx + sgn * w * 0.2 + w * 0.17, y0 - lh + w * 0.04), fill=ribbon, outline=INK, width=int(3 * S))
    d.ellipse(P(cx - w * 0.07, y0 - lh - w * 0.1, cx + w * 0.07, y0 - lh + w * 0.04), fill=PALE, outline=INK, width=int(3 * S))
    if q:
        f = F(ANTON, h * 0.5); tw = d.textlength("?", font=f)
        d.text((cx * S - tw / 2 - w * 0.25 * S, (y0 + h * 0.18) * S), "?", font=f, fill=WHITE)
    return None, None

def tag(d, x, y, de, para, idx):
    """Etiqueta de presente DE/PARA (com furinho e barbante)."""
    w, h = 600, 150
    d.polygon([tuple(P(x, y + 30)), tuple(P(x + 40, y)), tuple(P(x + w, y)), tuple(P(x + w, y + h)), tuple(P(x + 40, y + h)), tuple(P(x, y + h - 30))], fill=PAPER, outline=INK)
    d.line([tuple(P(x, y + 30)), tuple(P(x + 40, y)), tuple(P(x + w, y)), tuple(P(x + w, y + h)), tuple(P(x + 40, y + h)), tuple(P(x, y + h - 30)), tuple(P(x, y + 30))], fill=INK, width=int(4 * S))
    d.ellipse(P(x + 22, y + h / 2 - 11, x + 44, y + h / 2 + 11), fill=NAVY, outline=INK, width=int(3 * S))
    d.line(P(x + 33, y + h / 2, x - 40, y - 30), fill=PALE, width=int(3 * S))
    d.text(P(x + 64, y + 18), "DE:", font=F(IBL, 30), fill=BLUE)
    d.text(P(x + 130, y + 18), de, font=F(IB, 30), fill=INK)
    d.text(P(x + 64, y + 80), "PARA:", font=F(IBL, 30), fill=BLUE)
    d.text(P(x + 170, y + 80), para, font=F(IB, 30), fill=INK)
    f = F(ANTON, 30); s = f"{idx}/5"; tw = d.textlength(s, font=f)
    d.rounded_rectangle(P(x + w - 86, y - 22, x + w + 14, y + 22), int(22 * S), fill=BLUE, outline=INK, width=int(3 * S))
    d.text((P(x + w - 36, 0)[0] - tw / 2, P(0, y - 21)[1]), s, font=f, fill=WHITE)

def bubble(d, x, y, w, txt, tail_to):
    f = F(ISB, 36)
    lines = wrap(d, txt, f, w - 64)
    h = 44 + len(lines) * 36 * 1.25 + 10
    d.rounded_rectangle(P(x + 8, y + 8, x + w + 8, y + h + 8), int(36 * S), fill=(4, 8, 22))
    d.rounded_rectangle(P(x, y, x + w, y + h), int(36 * S), fill=WHITE, outline=INK, width=int(4 * S))
    bx = min(max(tail_to[0], x + 60), x + w - 60)
    d.polygon([tuple(P(bx - 30, y + h - 3)), tuple(P(tail_to[0], tail_to[1])), tuple(P(bx + 26, y + h - 3))], fill=WHITE)
    d.line([tuple(P(bx - 30, y + h - 2)), tuple(P(tail_to[0], tail_to[1])), tuple(P(bx + 26, y + h - 2))], fill=INK, width=int(4 * S))
    for i, ln in enumerate(lines):
        d.text(P(x + 32, y + 26 + i * 36 * 1.25), ln, font=f, fill=INK)
    return y + h

def rays(im, cx, cy, r=330, n=16, alpha=70):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    for i in range(n):
        a0 = i * 2 * math.pi / n; a1 = a0 + math.pi / n * 0.55
        ld.polygon([tuple(P(cx, cy)), tuple(P(cx + math.cos(a0) * r, cy + math.sin(a0) * r)), tuple(P(cx + math.cos(a1) * r, cy + math.sin(a1) * r))], fill=LIGHT + (alpha,))
    lay = lay.filter(ImageFilter.GaussianBlur(6 * S))
    im.alpha_composite(lay)

LOGO = Image.open(f"{HERE}/../marca/logo-vpz.png").convert("RGBA")
_a = np.asarray(LOGO).astype(float); _a[..., 3] = np.clip((_a[..., :3].max(axis=2) - 30) * 6, 0, 255)
LOGO = Image.fromarray(_a.astype(np.uint8), "RGBA")

def handle(d, dark=False):
    s = "@vazpazredacoes"; f = F(IB, 26)
    d.text(P(64, 1290), s, font=f, fill=PALE if not dark else NAVY)

def save(im, n):
    os.makedirs(OUT, exist_ok=True)
    im.convert("RGB").resize((1080, 1350), Image.LANCZOS).save(f"{OUT}/slide_{n:02d}.png", optimize=True)

# ---------- slides ----------
NOMES = {"C1": "NORMA CULTA", "C2": "TEMA", "C3": "ARGUMENTAÇÃO", "C4": "COESÃO", "C5": "PROPOSTA"}
PARES = [
    ("C1", "C4", "Meu amigo secreto repete a mesma palavra o ano inteiro. Além disso, além disso, além disso…",
     "UMA LISTA DE CONECTIVOS POR FUNÇÃO", "Escolha o conectivo pela função: adição, oposição, causa ou conclusão. E não repita o mesmo no parágrafo."),
    ("C4", "C2", "Minha amiga secreta fala de tudo… menos do tema.",
     "UM GPS PRA NÃO SAIR DO TEMA", "No fim de cada parágrafo, volte à frase-tema: este trecho responde ao que ela pede?"),
    ("C2", "C3", "Meu amigo secreto afirma um monte de coisa e não explica nada.",
     "UM ESTOQUE INFINITO DE “POR QUÊ?”", "Depois de cada afirmação, responda: por que isso acontece? E o que isso provoca?"),
    ("C3", "C5", "Minha amiga secreta sempre termina com “o governo deve fazer algo”.",
     "AGENTE, MEIO E DETALHAMENTO. FINALMENTE.", "Agente, ação, meio, finalidade e detalhamento. E, no fim, retome a tese e o repertório."),
    ("C5", "C1", "Meu amigo secreto implica com cada crase. Cada. Uma.",
     "UMA FOLGA NO DIA 25. SÓ NO DIA 25.", "No dia 26 ela volta: revise crase, concordância e vírgula antes de entregar."),
]
MOODS = {"C1": "smug", "C2": "happy", "C3": "wink", "C4": "happy", "C5": "smug"}

def cover():
    im = background(1, (540, 760)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    lights(d, 30)
    d.text(P(64, 110), "VAZ PAZ REDAÇÕES · ESPECIAL DE NATAL", font=F(IB, 28), fill=PALE)
    y = 160
    for i, (s, col, sz) in enumerate((("AMIGO SECRETO", WHITE, 128), ("DAS COMPETÊNCIAS", LIGHT, 92), ("DO ENEM", WHITE, 92))):
        f = F(ANTON, sz)
        d.text(P(64 + 4, y + 5), s, font=f, fill=(0, 0, 0, 120)); d.text(P(64, y), s, font=f, fill=col)
        y += sz * 1.12
    rays(im, 540, 960, 420, 20, 55); d = ImageDraw.Draw(im, "RGBA")
    xs = [140, 330, 540, 750, 940]
    for x, kd, yy in zip(xs, ["C1", "C2", "C3", "C4", "C5"], [905, 930, 885, 930, 905]):
        char(d, kd, x, yy, 0.62, "happy" if kd != "C1" else "smug", look=(1 if x < 540 else -1), arms="up" if kd in ("C3",) else "down")
    for x, w, h in ((300, 170, 130), (560, 220, 170), (810, 160, 120)):
        gift(d, x, 1150, w, h, q=False, body=BLUE if x != 560 else WHITE, ribbon=WHITE if x != 560 else BLUE)
    f = F(ANTON, 110); tw = d.textlength("?", font=f)
    d.text((560 * S - tw / 2, 1075 * S), "?", font=f, fill=BLUE)
    d.rounded_rectangle(P(240, 1236, 840, 1306), int(35 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    s = "quem tirou quem? arrasta →"; f = F(IBL, 32); tw = d.textlength(s, font=f)
    d.text((540 * S - tw / 2, 1252 * S), s, font=f, fill=WHITE)
    save(im, 1)

def reveal(i, de, para, fala, presente, dica):
    im = background(10 + i, (330, 520)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    lights(d, 20, 18)
    tag(d, 70, 92, f"{de} · {NOMES[de]}", f"{para} · {NOMES[para]}", i)
    # quem dá (esquerda) com o presente; quem recebe (direita) espiando
    bottom = bubble(d, 420, 280, 600, fala, (345, 575))
    char(d, de, 250, 640, 0.95, MOODS[de], look=1, arms="hold")
    gift(d, 250, 790, 170, 120)
    rays(im, 860, 690, 190, 14, 50); d = ImageDraw.Draw(im, "RGBA")
    char(d, para, 860, 700, 0.62, "wow", look=-1, arms="up")
    # painel do presente (altura calculada pelo texto)
    ft, fd = F(ANTON, 62), F(ISB, 31)
    nt = len(wrap(d, presente, ft, 920)); nd = len(wrap(d, dica, fd, 880))
    card_h = 66 + nd * 31 * 1.25 + 22
    top = 1262 - (60 + nt * 62 * 1.1 + 14 + card_h + 16)
    d.rounded_rectangle(P(40, top, 1040, 1270), int(40 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    d.text(P(84, top + 28), "PRESENTE REVELADO", font=F(IBL, 26), fill=PALE)
    yb = text_block(d, presente, ft, 84, top + 66, 920, WHITE, 1.1)
    d.rounded_rectangle(P(70, yb + 14, 1010, yb + 14 + card_h), int(26 * S), fill=NAVY + (235,))
    d.text(P(100, yb + 34), "NA REDAÇÃO DE VERDADE:", font=F(IBL, 24), fill=LIGHT)
    text_block(d, dica, fd, 100, yb + 72, 880, WHITE, 1.25)
    handle(d)
    f = F(IB, 26); s = "arrasta →"; tw = d.textlength(s, font=f); d.text((1016 * S - tw, 1290 * S), s, font=f, fill=PALE)
    save(im, i + 1)

def final():
    im = background(99, (540, 640)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    lights(d, 30)
    y = 120
    for s, col, sz in (("E VOCÊ,", WHITE, 100), ("QUAL COMPETÊNCIA", LIGHT, 100), ("TIRARIA?", WHITE, 100)):
        f = F(ANTON, sz); tw = d.textlength(s, font=f)
        d.text((540 * S - tw / 2 + 5, (y + 5) * S), s, font=f, fill=(0, 0, 0, 120)); d.text((540 * S - tw / 2, y * S), s, font=f, fill=col)
        y += sz * 1.08
    xs = [150, 345, 540, 735, 930]
    for x, kd in zip(xs, ["C1", "C2", "C3", "C4", "C5"]):
        char(d, kd, x, 640, 0.5, "joy", arms="up")
    d.rounded_rectangle(P(90, 800, 990, 900), int(50 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    s = "Comenta e marca seu amigo secreto"; f = F(IBL, 36); tw = d.textlength(s, font=f)
    d.text((540 * S - tw / 2, 830 * S), s, font=f, fill=WHITE)
    s = "Feliz Natal! Ebook grátis “Do 560 ao 940” + correção no link da bio"
    text_block(d, s, F(ISB, 32), 140, 930, 800, PALE, 1.25, "center")
    lg = LOGO.resize((int(230 * S), int(230 * S * LOGO.height / LOGO.width)), Image.LANCZOS)
    im.alpha_composite(lg, (int(540 * S - lg.width / 2), int(1030 * S)))
    d = ImageDraw.Draw(im, "RGBA")
    for s, f, col, yy in (("vpzredacoes.com.br", F(IBL, 34), WHITE, 1238), ("@vazpazredacoes", F(IB, 30), LIGHT, 1284)):
        tw = d.textlength(s, font=f); d.text((540 * S - tw / 2, yy * S), s, font=f, fill=col)
    save(im, 7)

if __name__ == "__main__":
    cover()
    for i, p in enumerate(PARES, 1): reveal(i, *p)
    final()
    print(OUT)
