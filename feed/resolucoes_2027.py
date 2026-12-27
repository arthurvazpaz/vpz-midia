"""Carrossel de Ano-Novo (01/01/2027): "As resoluções de 2027 das 5 competências do ENEM". 7 slides 1080x1350.
Reaproveita os personagens do carrossel do amigo secreto (melhor post da semana 21–25/12), agora com chapéu de
festa e fogos em vez de gorro e neve. Cada competência faz uma promessa em 1ª pessoa + a dica prática.
Temas escolhidos para NÃO repetir a Retrospectiva de 28/12 (conectivo repetido, primórdios, rascunho, recorte,
revisão): leitura, coletânea, dois argumentos de verdade, ligação entre parágrafos, meio/detalhamento da proposta.
Tipografia: Bitter Black (títulos, clima de cartaz de festa) + Fira Sans (texto). Só paleta da marca.
Uso: python3 resolucoes_2027.py -> feed/2027-01-resolucoes/slide_01.png ..."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import amigo_secreto as A
from amigo_secreto import S, W, H, NAVY, NAVY2, NAVY3, BLUE, WHITE, LIGHT, PALE, INK, PAPER, P, char, wrap, rays, LOGO

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "2027-01-resolucoes")
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
BITTER = f"{GF}/bitter/Bitter[wght].ttf"
FIRA_B = f"{GF}/firasans/FiraSans-Bold.ttf"; FIRA_SB = f"{GF}/firasans/FiraSans-SemiBold.ttf"; FIRA_BL = f"{GF}/firasans/FiraSans-Black.ttf"
_f = {}
def F(p, s, w=None):
    k = (p, s, w)
    if k not in _f:
        f = ImageFont.truetype(p, int(s * S))
        if w is not None:
            try: f.set_variation_by_axes([w])
            except Exception: pass
        _f[k] = f
    return _f[k]
BT = lambda s: F(BITTER, s, 900)

def party_hat(d, cx, top, w, tilt=1):
    """Chapéu de festa: cone azul com listras brancas e pompom."""
    tip = (cx + tilt * w * 0.18, top - w * 0.85)
    base_l, base_r = (cx - w * 0.42, top + 4), (cx + w * 0.42, top + 4)
    d.polygon([tuple(P(*base_l)), tuple(P(*base_r)), tuple(P(*tip))], fill=BLUE, outline=INK)
    for k in (0.33, 0.62):  # listras
        l = (base_l[0] + (tip[0] - base_l[0]) * k, base_l[1] + (tip[1] - base_l[1]) * k)
        r = (base_r[0] + (tip[0] - base_r[0]) * k, base_r[1] + (tip[1] - base_r[1]) * k)
        d.line([tuple(P(*l)), tuple(P(*r))], fill=WHITE, width=int(7 * S))
    d.line([tuple(P(*base_l)), tuple(P(*tip)), tuple(P(*base_r))], fill=INK, width=int(3 * S))
    d.ellipse(P(tip[0] - 16, tip[1] - 16, tip[0] + 16, tip[1] + 16), fill=WHITE, outline=INK, width=int(3 * S))
A.santa_hat = party_hat   # char() chama santa_hat pelo módulo

def background(seed, glow=(540, 520), fw_y=(60, 420), fw_n=4):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    for i in range(0, H, 4):
        k = i / H
        d.rectangle([0, i, W, i + 4], fill=tuple(int(NAVY[j] * (1 - k * 0.5) + NAVY2[j] * k * 0.5) for j in range(3)))
    g = Image.new("L", (W, H), 0); ImageDraw.Draw(g).ellipse(P(glow[0] - 420, glow[1] - 380, glow[0] + 420, glow[1] + 380), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(160 * S))
    im = Image.composite(Image.new("RGB", (W, H), (25, 62, 160)), im, g.point(lambda v: int(v * 0.5)))
    d = ImageDraw.Draw(im, "RGBA")
    rng = np.random.default_rng(seed)
    for _ in range(fw_n):   # fogos de artifício
        fx, fy, r = rng.uniform(80, 1000), rng.uniform(*fw_y), rng.uniform(60, 120)
        n = int(rng.integers(12, 20)); col = (LIGHT, WHITE, BLUE)[int(rng.integers(0, 3))]
        for a in range(n):
            ang = a * 2 * math.pi / n
            x1, y1 = fx + math.cos(ang) * r * 0.35, fy + math.sin(ang) * r * 0.35
            x2, y2 = fx + math.cos(ang) * r, fy + math.sin(ang) * r
            d.line(P(x1, y1, x2, y2), fill=col + (150,), width=int(4 * S))
            d.ellipse(P(x2 - 5, y2 - 5, x2 + 5, y2 + 5), fill=col + (200,))
    for _ in range(70):  # confete
        x, y = rng.uniform(0, 1080), rng.uniform(0, 1350); w, h = rng.uniform(6, 14), rng.uniform(14, 26)
        ang = rng.uniform(0, 180); col = (BLUE, WHITE, LIGHT)[int(rng.integers(0, 3))]
        c = Image.new("RGBA", (int(w * S) + 4, int(h * S) + 4), (0, 0, 0, 0))
        ImageDraw.Draw(c).rectangle([2, 2, w * S + 2, h * S + 2], fill=col + (120,))
        c = c.rotate(ang, expand=True); im.paste(c, (int(x * S), int(y * S)), c)
    return im

def text_block(d, txt, font, x, y, maxw, fill, lh=1.2, align="left"):
    lines = wrap(d, txt, font, maxw); step = font.size * lh
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=font)
        xx = x * S if align == "left" else (x * S + (maxw * S - tw) / 2)
        d.text((xx, y * S + i * step), ln, font=font, fill=fill)
    return y + len(lines) * step / S

def bubble(d, x, y, w, txt, tail_to):
    f = F(FIRA_SB, 38)
    lines = wrap(d, txt, f, w - 64)
    h = 48 + len(lines) * 38 * 1.25 + 8
    d.rounded_rectangle(P(x + 8, y + 8, x + w + 8, y + h + 8), int(36 * S), fill=(4, 8, 22))
    d.rounded_rectangle(P(x, y, x + w, y + h), int(36 * S), fill=WHITE, outline=INK, width=int(4 * S))
    bx = min(max(tail_to[0], x + 60), x + w - 60)
    d.polygon([tuple(P(bx - 30, y + h - 3)), tuple(P(*tail_to)), tuple(P(bx + 26, y + h - 3))], fill=WHITE)
    d.line([tuple(P(bx - 30, y + h - 2)), tuple(P(*tail_to)), tuple(P(bx + 26, y + h - 2))], fill=INK, width=int(4 * S))
    for i, ln in enumerate(lines):
        d.text(P(x + 32, y + 28 + i * 38 * 1.25), ln, font=f, fill=INK)
    return y + h

def save(im, n):
    os.makedirs(OUT, exist_ok=True)
    im.convert("RGB").resize((1080, 1350), Image.LANCZOS).save(f"{OUT}/slide_{n:02d}.png", optimize=True)

def handle(d, i):
    d.text(P(64, 1290), "@vazpazredacoes", font=F(FIRA_B, 26), fill=PALE)
    s = f"{i}/7  arrasta →"; f = F(FIRA_B, 26); tw = d.textlength(s, font=f)
    d.text((1016 * S - tw, 1290 * S), s, font=f, fill=PALE)

NOMES = {"C1": "NORMA CULTA", "C2": "TEMA", "C3": "ARGUMENTAÇÃO", "C4": "COESÃO", "C5": "PROPOSTA"}
RES = [
    ("C1", "Em 2027 eu prometo ler um texto bem escrito por semana. Ouvido treinado erra menos.",
     "Leia um editorial ou artigo por semana e anote 3 construções que você pode usar."),
    ("C2", "Este ano eu leio a coletânea INTEIRA antes de escrever a primeira linha.",
     "Os textos motivadores mostram o recorte. Sublinhe o que eles têm em comum com a frase-tema."),
    ("C3", "Chega de um argumento só, repetido duas vezes com outras palavras.",
     "Planeje dois argumentos diferentes, cada um com causa, consequência e um repertório ligado a ele."),
    ("C4", "Prometo: cada parágrafo vai puxar o próximo pela mão.",
     "Comece o parágrafo retomando a ideia do anterior. A redação vira uma corrente, não uma lista."),
    ("C5", "Em 2027 eu explico COMO a proposta vai acontecer. “Por meio de algo” não vale.",
     "Agente, ação, meio, finalidade e detalhamento. E a conclusão retoma a tese E o repertório."),
]
MOODS = {"C1": "smug", "C2": "happy", "C3": "annoyed", "C4": "wink", "C5": "joy"}

def cover():
    im = background(7, (540, 820), (560, 760), 3).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    d.text(P(64, 90), "VAZ PAZ REDAÇÕES · FELIZ 2027", font=F(FIRA_B, 28), fill=PALE)
    y = 140
    for s, col, sz in (("AS RESOLUÇÕES", WHITE, 104), ("DE 2027 DAS", LIGHT, 88), ("5 COMPETÊNCIAS", WHITE, 98)):
        f = BT(sz); d.text(P(64 + 4, y + 5), s, font=f, fill=(0, 0, 0, 120)); d.text(P(64, y), s, font=f, fill=col); y += sz * 1.14
    rays(im, 540, 900, 440, 22, 55); d = ImageDraw.Draw(im, "RGBA")
    f = BT(220); s = "2027"; tw = d.textlength(s, font=f)
    d.text((540 * S - tw / 2, 990 * S), s, font=f, fill=(23, 107, 255, 90))
    xs = [140, 330, 540, 750, 940]
    for x, kd, yy in zip(xs, ["C1", "C2", "C3", "C4", "C5"], [930, 955, 905, 955, 930]):
        char(d, kd, x, yy, 0.6, "joy" if kd in ("C3", "C5") else "happy", look=(1 if x < 540 else -1), arms="up")
    d.rounded_rectangle(P(200, 1236, 880, 1306), int(35 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    s = "quem vai cumprir? arrasta →"; f = F(FIRA_BL, 32); tw = d.textlength(s, font=f)
    d.text((540 * S - tw / 2, 1252 * S), s, font=f, fill=WHITE)
    save(im, 1)

def slide(i, kd, promessa, dica):
    im = background(30 + i, (300, 640)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    # etiqueta
    d.rounded_rectangle(P(64, 80, 700, 150), int(35 * S), fill=PAPER, outline=INK, width=int(4 * S))
    d.text(P(96, 94), f"{kd} · {NOMES[kd]}", font=BT(40), fill=NAVY)
    d.rounded_rectangle(P(740, 80, 1016, 150), int(35 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    s = "RESOLUÇÃO"; f = F(FIRA_BL, 30); tw = d.textlength(s, font=f); d.text((878 * S - tw / 2, 98 * S), s, font=f, fill=WHITE)
    bottom = bubble(d, 420, 200, 600, promessa, (400, 470))
    char(d, kd, 290, 735, 1.35, MOODS[kd], look=1, arms="up")
    # painel da dica
    ft = F(FIRA_SB, 36)
    nd = len(wrap(d, dica, ft, 900))
    card_h = 90 + nd * 36 * 1.3 + 30
    top = 1250 - card_h
    d.rounded_rectangle(P(40, top, 1040, 1262), int(40 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    d.text(P(84, top + 26), "NA SUA REDAÇÃO:", font=BT(34), fill=PALE)
    text_block(d, dica, ft, 84, top + 80, 900, WHITE, 1.3)
    handle(d, i)
    save(im, i)

def final():
    im = background(99, (540, 640), (1000, 1200), 0).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    y = 110
    for s, col, sz in (("E A SUA", WHITE, 96), ("RESOLUÇÃO PRA", LIGHT, 96), ("REDAÇÃO?", WHITE, 96)):
        f = BT(sz); tw = d.textlength(s, font=f)
        d.text((540 * S - tw / 2 + 5, (y + 5) * S), s, font=f, fill=(0, 0, 0, 120)); d.text((540 * S - tw / 2, y * S), s, font=f, fill=col); y += sz * 1.1
    for x, kd in zip([150, 345, 540, 735, 930], ["C1", "C2", "C3", "C4", "C5"]):
        char(d, kd, x, 640, 0.5, "joy", arms="up")
    d.rounded_rectangle(P(90, 800, 990, 900), int(50 * S), fill=BLUE, outline=WHITE, width=int(3 * S))
    s = "Comenta a sua e marca quem vai junto"; f = F(FIRA_BL, 34); tw = d.textlength(s, font=f)
    d.text((540 * S - tw / 2, 832 * S), s, font=f, fill=WHITE)
    text_block(d, "Feliz 2027! Ebook grátis “Do 560 ao 940” + correção no link da bio", F(FIRA_SB, 32), 140, 930, 800, PALE, 1.25, "center")
    lg = LOGO.resize((int(230 * S), int(230 * S * LOGO.height / LOGO.width)), Image.LANCZOS)
    im.alpha_composite(lg, (int(540 * S - lg.width / 2), int(1030 * S)))
    d = ImageDraw.Draw(im, "RGBA")
    for s, f, col, yy in (("vpzredacoes.com.br", F(FIRA_BL, 34), WHITE, 1238), ("@vazpazredacoes", F(FIRA_B, 30), LIGHT, 1284)):
        tw = d.textlength(s, font=f); d.text((540 * S - tw / 2, yy * S), s, font=f, fill=col)
    save(im, 7)

if __name__ == "__main__":
    cover()
    for i, r in enumerate(RES, 2): slide(i, *r)
    final()
    print(OUT)
