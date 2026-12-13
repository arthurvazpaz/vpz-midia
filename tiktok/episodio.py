"""Motor de episódios animados VPZ (semana 14/12/2026). 1080x1920 30fps.
Episódios: corretor_ep1 (O Corretor Está Perdendo a Paciência ep.1) e pessoa_ep1 (Se a Redação Fosse uma Pessoa ep.1).
Falas em tiktok/falas/semana_2026-12-14.json; MP3 (ElevenLabs, eleven_multilingual_v2) em $AUDIO_DIR.
Sem os MP3, renderiza PRÉVIA com voz substituída por ruído silábico (para conferir timing e visual).
Uso: python3 episodio.py <ep> render | check t1 t2 ..."""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
OUT = os.path.dirname(os.path.abspath(__file__))
AUD = os.environ.get("AUDIO_DIR", "/mnt/user-data/uploads") + "/"
NAVY = (8, 15, 38); NAVY2 = (14, 26, 62); NAVY3 = (26, 44, 100); BLUE = (23, 107, 255); WHITE = (255, 255, 255)
LIGHT = (120, 175, 255); MUTED = (150, 165, 200); INK = (10, 16, 36); PAPER = (240, 244, 252)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
_f = {}
def F(p, s):
    if (p, s) not in _f: _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]

EP = sys.argv[1]
CFG = json.load(open(f"{OUT}/falas/semana_2026-12-14.json"))[EP]
SR = 44100
PREVIEW = False

def load(path, dur):
    global PREVIEW
    if os.path.exists(path):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
        a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        nz = np.where(np.abs(a) > 0.01)[0]
        return a[max(0, nz[0] - 800): nz[-1] + 1600]
    PREVIEW = True
    t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(int(dur * 100))
    syl = np.clip(np.sin(2 * np.pi * 4.6 * t + rng.uniform(0, 6)) * 0.8 + 0.3, 0, 1)
    return (rng.standard_normal(len(t)) * 0.05 * syl).astype(np.float32)

GAP = 0.32
t = 0.5
CLIPS = []
for who, fn, dur, txt in CFG["falas"]:
    a = load(AUD + fn, dur)
    d = len(a) / SR
    CLIPS.append(dict(who=who, audio=a, text=txt.replace('"', ''), start=t, end=t + d))
    t += d + GAP
SPEECH_END = CLIPS[-1]["end"]
END_CARD = SPEECH_END + 0.5
TOTAL = END_CARD + 3.2

def env(a):
    hop = SR // FPS; n = len(a) // hop + 1
    e = np.array([np.sqrt(np.mean(a[i*hop:(i+1)*hop] ** 2)) if a[i*hop:(i+1)*hop].size else 0 for i in range(n)])
    return np.clip(e / (e.max() + 1e-6) * 1.4, 0, 1)
for c in CLIPS: c["env"] = env(c["audio"])

def talking(who, t):
    for c in CLIPS:
        if c["who"] == who and c["start"] <= t < c["end"]:
            i = int((t - c["start"]) * FPS); return float(c["env"][min(i, len(c["env"]) - 1)])
    return 0.0
def active(t):
    for c in CLIPS:
        if c["start"] - 0.15 <= t < c["end"] + GAP: return c
    return None
def idx_active(t):
    for i, c in enumerate(CLIPS):
        if c["start"] - 0.15 <= t < c["end"] + GAP: return i
    return -1

def word_times(c):
    words = c["text"].split()
    wts = np.array([len(w) + 2 + (6 if w[-1] in ".,!?" else 0) for w in words], float)
    cs = np.concatenate([[0], np.cumsum(wts)]) / wts.sum() * (c["end"] - c["start"])
    return [(w, c["start"] + cs[i], c["start"] + cs[i + 1]) for i, w in enumerate(words)]
CHUNKS = []
for c in CLIPS:
    if c["who"] == "narr": continue
    wt = word_times(c); i = 0
    while i < len(wt):
        grp = wt[i:i + 3]
        for k, g in enumerate(grp):
            if g[0][-1] in ".,!?:" and k < len(grp) - 1: grp = grp[:k + 1]; break
        CHUNKS.append((grp, grp[0][1], grp[-1][2])); i += len(grp)

def ease_out_back(x, s=1.7):
    x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def ease(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

# ---------- personagens ----------
def face(d, cx, cy, s, mouth, mood="normal", look=0):
    for dx in (-0.22, 0.22):
        ex, ey = cx + dx * s, cy - 0.05 * s
        d.ellipse([ex - 0.1*s, ey - 0.12*s, ex + 0.1*s, ey + 0.12*s], fill=WHITE, outline=INK, width=max(2, int(0.012*s)))
        px = ex + look * 0.03 * s
        d.ellipse([px - 0.05*s, ey - 0.06*s, px + 0.05*s, ey + 0.06*s], fill=INK)
        if mood in ("angry", "furious"):
            inner = dx > 0
            y_in, y_out = ey - 0.14*s, ey - 0.24*s
            x_in, x_out = (ex - 0.13*s, ex + 0.13*s) if inner else (ex + 0.13*s, ex - 0.13*s)
            d.line([x_out, y_out, x_in, y_in], fill=INK, width=int(0.05*s))
        if mood == "worried":
            d.arc([ex - 0.14*s, ey - 0.3*s, ex + 0.14*s, ey - 0.12*s], 200, 340, fill=INK, width=int(0.04*s))
        if mood == "tired":
            d.rectangle([ex - 0.11*s, ey - 0.13*s, ex + 0.11*s, ey - 0.02*s], fill=None)
            d.chord([ex - 0.1*s, ey - 0.12*s, ex + 0.1*s, ey + 0.12*s], 180, 360, fill=(200, 210, 230))
    mw, mh = 0.22 * s, 0.03 * s + mouth * 0.16 * s
    my = cy + 0.2 * s
    if mouth > 0.08:
        d.ellipse([cx - mw/2, my - mh/2, cx + mw/2, my + mh/2], fill=(30, 12, 30))
    elif mood in ("worried", "angry", "furious", "tired"):
        d.arc([cx - mw/2, my - 0.0*s, cx + mw/2, my + 0.1*s], 200, 340, fill=INK, width=int(0.035*s))
    else:
        d.arc([cx - mw/2, my - 0.08*s, cx + mw/2, my + 0.04*s], 20, 160, fill=INK, width=int(0.035*s))

def draw_pen(d, cx, cy, t, mouth, body, cap, mood, shake=0.0, arm=None):
    bob = math.sin(t * 2.0 + cx) * 6
    cy += bob; cx += math.sin(t * 50) * shake
    w, h = 190, 500
    d.rounded_rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2 - 60], 56, fill=body, outline=INK, width=5)
    d.polygon([(cx - w/2 + 12, cy + h/2 - 70), (cx + w/2 - 12, cy + h/2 - 70), (cx, cy + h/2 + 40)], fill=(225, 232, 245), outline=INK)
    d.polygon([(cx - 18, cy + h/2 + 5), (cx + 18, cy + h/2 + 5), (cx, cy + h/2 + 40)], fill=INK)
    d.rounded_rectangle([cx - w/2 - 8, cy - h/2 - 12, cx + w/2 + 8, cy - h/2 + 74], 44, fill=cap, outline=INK, width=5)
    d.rectangle([cx + w/2 - 2, cy - h/2 + 14, cx + w/2 + 18, cy - h/2 + 180], fill=cap, outline=INK, width=3)
    face(d, cx, cy - 40, 210, mouth, mood)
    if arm == "up":  # braço levantado (indignação)
        d.line([cx - w/2, cy + 40, cx - w/2 - 90, cy - 90 + math.sin(t*12)*12], fill=body, width=20)
        d.line([cx + w/2, cy + 40, cx + w/2 + 90, cy - 90 - math.sin(t*12)*12], fill=body, width=20)
    elif arm == "point":
        d.line([cx - w/2, cy + 40, cx - w/2 - 120, cy - 10], fill=body, width=20)
    else:
        d.line([cx - w/2, cy + 40, cx - w/2 - 50, cy + 120], fill=body, width=20)
        d.line([cx + w/2, cy + 40, cx + w/2 + 50, cy + 120], fill=body, width=20)
    return cy

def draw_sheet(d, cx, cy, t, mouth, mood, scale=1.0, label=None, highlight=None, arms=True, shake=0.0):
    """Folha de redação com rosto."""
    bob = math.sin(t * 2.4 + cy) * 7
    cy += bob; cx += math.sin(t * 45) * shake
    w, h = 430 * scale, 560 * scale
    d.rounded_rectangle([cx - w/2 + 14, cy - h/2 + 14, cx + w/2 + 14, cy + h/2 + 14], 18, fill=(4, 8, 22))
    d.rounded_rectangle([cx - w/2, cy - h/2, cx + w/2, cy + h/2], 18, fill=PAPER, outline=INK, width=5)
    for k in range(9):  # pautas
        y = cy - h/2 + 70*scale + k * 52 * scale
        d.line([cx - w/2 + 30*scale, y, cx + w/2 - 30*scale, y], fill=(190, 205, 235), width=3)
    d.line([cx - w/2 + 60*scale, cy - h/2, cx - w/2 + 60*scale, cy + h/2], fill=(150, 185, 255), width=3)
    if label:
        f = F(ANTON, int(56 * scale)); tw = d.textlength(label, font=f)
        d.rounded_rectangle([cx - tw/2 - 22, cy - h/2 - 40*scale, cx + tw/2 + 22, cy - h/2 + 34*scale], 16, fill=BLUE, outline=INK, width=4)
        d.text((cx - tw/2, cy - h/2 - 34*scale), label, font=f, fill=WHITE)
    face(d, cx, cy - 30*scale, 250 * scale, mouth, mood)
    if highlight:
        f = F(INTER_B, int(28 * scale)); tw = d.textlength(highlight, font=f)
        y = cy + h/2 - 110*scale
        d.rectangle([cx - tw/2 - 10, y - 4, cx + tw/2 + 10, y + 46*scale], fill=LIGHT)
        d.text((cx - tw/2, y), highlight, font=f, fill=INK)
    if arms:
        sw = math.sin(t * 3) * 10
        d.line([cx - w/2, cy + 40*scale, cx - w/2 - 70*scale, cy + 120*scale + sw], fill=PAPER, width=int(18*scale))
        d.line([cx + w/2, cy + 40*scale, cx + w/2 + 70*scale, cy + 120*scale - sw], fill=PAPER, width=int(18*scale))
        d.line([cx - w/2, cy + 40*scale, cx - w/2 - 70*scale, cy + 120*scale + sw], fill=INK, width=3)

# ---------- cenários ----------
def make_bg(kind):
    bg = Image.new("RGB", (W, H), NAVY); bd = ImageDraw.Draw(bg)
    for i in range(H):
        k = i / H
        bd.line([(0, i), (W, i)], fill=tuple(int(NAVY[j] * (1 - k * 0.35) + NAVY2[j] * k * 0.35) for j in range(3)))
    glow = Image.new("L", (W, H), 0); ImageDraw.Draw(glow).ellipse([160, 380, 920, 1100], fill=255)
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    bg = Image.composite(Image.new("RGB", (W, H), (22, 58, 150)), bg, glow.point(lambda v: int(v * 0.5)))
    bd = ImageDraw.Draw(bg)
    if kind == "sala":  # sala de correção: janela, luminária, mesa
        bd.rounded_rectangle([640, 300, 960, 700], 12, fill=(12, 24, 60), outline=NAVY3, width=10)
        bd.line([800, 300, 800, 700], fill=NAVY3, width=8); bd.line([640, 500, 960, 500], fill=NAVY3, width=8)
        for sx, sy in ((700, 360), (880, 420), (740, 600), (910, 640)):
            bd.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=LIGHT)
        bd.ellipse([870, 330, 930, 390], fill=(200, 220, 255))  # lua
        bd.rectangle([0, 1260, W, H], fill=(14, 24, 56))
        bd.rectangle([0, 1250, W, 1290], fill=NAVY3)
        bd.line([0, 1250, W, 1250], fill=BLUE, width=4)
        # pilha de redações à esquerda
        for k in range(14):
            bd.rectangle([60 + (k % 2) * 6, 1238 - k * 16, 300 + (k % 2) * 6, 1252 - k * 16], fill=PAPER if k % 3 else (215, 225, 245), outline=INK, width=2)
    else:  # quarto de estudo: estante, relógio, mesa
        for y in (420, 620):
            bd.rectangle([620, y, 1000, y + 18], fill=NAVY3)
        cols = [BLUE, LIGHT, (60, 100, 200), WHITE, (40, 80, 180)]
        for k in range(7):
            x = 640 + k * 48; hh = 110 + (k * 37) % 50
            bd.rectangle([x, 420 - hh, x + 36, 420], fill=cols[k % 5], outline=INK, width=2)
        for k in range(5):
            x = 660 + k * 60; hh = 120 + (k * 29) % 40
            bd.rectangle([x, 620 - hh, x + 44, 620], fill=cols[(k + 2) % 5], outline=INK, width=2)
        bd.ellipse([120, 300, 330, 510], fill=PAPER, outline=NAVY3, width=10)  # relógio
        bd.line([225, 405, 225, 330], fill=INK, width=8); bd.line([225, 405, 285, 420], fill=INK, width=6)
        bd.rectangle([0, 1300, W, H], fill=(14, 24, 56))
        bd.rectangle([0, 1290, W, 1330], fill=NAVY3); bd.line([0, 1290, W, 1290], fill=BLUE, width=4)
    return bg
BG = make_bg("sala" if EP == "corretor_ep1" else "quarto")
LOGO = Image.open(f"{OUT}/../marca/logo-vpz.png").convert("RGBA")
_a = np.asarray(LOGO).astype(float); _a[..., 3] = np.clip((_a[..., :3].max(axis=2) - 30) * 6, 0, 255)
LOGO = Image.fromarray(_a.astype(np.uint8), "RGBA")

# ---------- palco por episódio ----------
def patience(t):
    """Barra de paciência do corretor: 100 → 70 → 35 → 5, caindo no fim de cada redação."""
    marks = [(CLIPS[0]["end"] - 0.6, 100, 70), (CLIPS[1]["end"] - 0.6, 70, 35), (CLIPS[2]["start"] + 4.4, 35, 5)]
    v = 100
    for tm, a, b in marks:
        if t >= tm: v = a + (b - a) * ease((t - tm) / 0.35)
    return v

def stage_corretor(t):
    fr = BG.copy(); d = ImageDraw.Draw(fr)
    i = idx_active(t)
    v = patience(t)
    mood = "normal" if v > 80 else ("tired" if v > 50 else ("angry" if v > 20 else "furious"))
    shake = 0 if v > 20 else 4
    arm = "up" if (i == 2 and t > CLIPS[2]["start"] + 4.6) else ("point" if i == 4 else None)
    draw_pen(d, 790, 900, t, talking("corretor", t), BLUE, NAVY3, mood, shake, arm)
    # folha na mesa: cada redação entra deslizando
    for k in range(3):
        c = CLIPS[k]; nxt = CLIPS[k + 1]["start"] if k < 2 else CLIPS[4]["end"] + 0.3
        if c["start"] - 0.4 <= t < nxt:
            p = ease((t - c["start"] + 0.4) / 0.4); q = ease((t - nxt + 0.3) / 0.3) if t > nxt - 0.3 else 0
            x = 420 - (1 - p) * 700 - q * 700
            hl = "Portanto, conclui-se que..." if t > c["start"] + (2.0 if k == 0 else 1.2) else None
            draw_sheet(d, x, 1130, t, 0, "worried" if k == 2 else "normal", 0.78, f"#{312 + k}", hl, arms=False)
    if i >= 3 and t < CLIPS[4]["end"] + 0.3:
        draw_sheet(d, 400, 1120, t, talking("redacao", t), "worried" if i == 4 else "normal", 0.8, "#314", "Portanto, conclui-se que...", arms=True, shake=2 if i == 4 else 0)
    return fr.convert("RGBA")

def stage_pessoa(t):
    fr = BG.copy(); d = ImageDraw.Draw(fr)
    i = idx_active(t)
    who = CLIPS[i]["who"] if i >= 0 else None
    # aluno = lápis branco/azul à direita; redação = folha grande à esquerda
    rmood = "angry" if i in (1, 3) else ("normal" if i >= 5 else "worried")
    draw_sheet(d, 340, 1040, t, talking("redacao", t), rmood, 1.0, "A REDAÇÃO", None, arms=True, shake=3 if i == 1 and t < CLIPS[1]["start"] + 2.1 else 0)
    amood = "normal" if i in (0, 2) else "worried"
    draw_pen(d, 820, 1000, t, talking("aluno", t), WHITE, BLUE, amood, 0, "up" if i == 0 else None)
    f = F(INTER_B, 30); s = "O ALUNO"; tw = d.textlength(s, font=f)
    d.rounded_rectangle([820 - tw/2 - 18, 1330, 820 + tw/2 + 18, 1386], 14, fill=NAVY3, outline=BLUE, width=3)
    d.text((820 - tw/2, 1340), s, font=f, fill=WHITE)
    fr = fr.convert("RGBA")
    return fr

if EP == "corretor_ep1":
    STAGE = stage_corretor
    FOCUS = {"corretor": (640, 960, 1.12), "redacao": (460, 1080, 1.22), "narr": (W/2, 960, 1.0), None: (W/2, 960, 1.0)}
    TITLE = ("O CORRETOR ESTÁ PERDENDO A PACIÊNCIA", "EP. 1", "A MESMA CONCLUSÃO", "PELA 3ª VEZ")
    CARD = (("FÓRMULA PRONTA", "NÃO É CONCLUSÃO"), "TESE + PROPOSTA COMPLETA", "SEGUE PRO EP. 2")
else:
    STAGE = stage_pessoa
    FOCUS = {"aluno": (700, 1000, 1.12), "redacao": (520, 1000, 1.08), "narr": (W/2, 960, 1.0), None: (W/2, 960, 1.0)}
    TITLE = ("SE A REDAÇÃO FOSSE UMA PESSOA", "EP. 1", "ELA ODEIA SER", "ESCRITA NO ESCURO")
    CARD = (("PLANEJE", "ANTES DE ESCREVER"), "5 MIN DE RASCUNHO", "SEGUE PRO EP. 2")

def camera(t):
    c = active(t); key = c["who"] if c else None
    tx, ty, z = FOCUS[key]
    if t < 3.2: z = 1.0  # título com plano aberto
    if c and c["who"] != "narr": z += 0.06 * (t - c["start"]) / max(0.1, c["end"] - c["start"])
    return tx, ty, z
_cam = [W/2, 960, 1.0]
def apply_cam(img, t):
    tx, ty, z = camera(t); k = 0.16
    _cam[0] += (tx - _cam[0]) * k; _cam[1] += (ty - _cam[1]) * k; _cam[2] += (z - _cam[2]) * k
    cx, cy, zz = _cam; cw, ch = W / zz, H / zz
    x0 = min(max(cx - cw/2, 0), W - cw); y0 = min(max(cy - ch/2, 0), H - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)

def meter(fr, t):
    if EP != "corretor_ep1" or t < 3.3: return
    v = patience(t)
    # medidor de paciência
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([90, 300, 560, 390], 22, fill=(8, 15, 38, 230), outline=BLUE + (255,), width=4)
    ld.text((114, 312), "PACIÊNCIA", font=F(INTER_B, 30), fill=WHITE)
    ld.rounded_rectangle([114, 352, 536, 374], 11, fill=NAVY3 + (255,))
    fillc = BLUE if v > 50 else (LIGHT if v > 20 else WHITE)
    if v > 1: ld.rounded_rectangle([114, 352, 114 + 422 * v / 100, 374], 11, fill=fillc + (255,))
    s = f"{int(v)}%"; ld.text((536 - ld.textlength(s, font=F(INTER_B, 30)), 312), s, font=F(INTER_B, 30), fill=LIGHT)
    fr.alpha_composite(lay)

def checklist(fr, t):
    if EP != "pessoa_ep1": return
    # checklist do planejamento (fala 6)
    c = CLIPS[5]
    if c["start"] <= t < c["end"] + GAP:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        items = [("TESE EM 1 FRASE", 1.9), ("2 ARGUMENTOS", 3.5), ("1 REPERTÓRIO PRA CADA", 5.0)]
        a0 = ease((t - c["start"]) / 0.3)
        ld.rounded_rectangle([90, 300, 990, 600], 28, fill=(8, 15, 38, int(235 * a0)), outline=BLUE + (int(255 * a0),), width=5)
        ld.text((130, 322), "RASCUNHO · 5 MIN", font=F(INTER_B, 34), fill=LIGHT + (int(255 * a0),))
        for k, (s, tk) in enumerate(items):
            if t >= c["start"] + tk:
                p = ease_out_back((t - c["start"] - tk) / 0.3)
                y = 380 + k * 70
                ld.rounded_rectangle([130, y + 6, 172, y + 48], 8, fill=BLUE)
                ld.line([138, y + 28, 150, y + 40, 166, y + 14], fill=WHITE, width=6)
                fnt = F(ANTON, int(52 * (0.8 + 0.2 * p)))
                ld.text((196, y), s, font=fnt, fill=WHITE)
        fr.alpha_composite(lay)

def overlay(fr, t):
    d = ImageDraw.Draw(fr)
    meter(fr, t); checklist(fr, t)
    if t < 3.4:  # título
        a = ease(t / 0.25) * (1 - ease((t - 3.0) / 0.35))
        p = ease_out_back(t / 0.45)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rectangle([0, 110, W, 520], fill=NAVY + (int(200*a),))
        f1 = F(INTER_B, 34 if len(TITLE[0]) > 30 else 40); w1 = ld.textlength(TITLE[0], font=f1)
        ld.rounded_rectangle([W/2 - w1/2 - 24, 140, W/2 + w1/2 + 24, 200], 30, fill=BLUE + (int(255*a),))
        ld.text((W/2 - w1/2, 149), TITLE[0], font=f1, fill=(255, 255, 255, int(255*a)))
        for k, s in enumerate(TITLE[2:]):
            f2 = F(ANTON, int(112 * (0.75 + 0.25 * p))); w2 = ld.textlength(s, font=f2)
            ld.text((W/2 - w2/2 + 4, 236 + k * 132), s, font=f2, fill=(0, 0, 0, int(150*a)))
            ld.text((W/2 - w2/2, 230 + k * 132), s, font=f2, fill=(255, 255, 255, int(255*a)) if k == 0 else LIGHT + (int(255*a),))
        fr.alpha_composite(lay)
    for grp, a0, a1 in CHUNKS:  # legendas palavra a palavra
        if a0 - 0.02 <= t < a1 + 0.05:
            f = F(ANTON, 88); parts = []; x = 0
            for g in grp:
                ww = d.textlength(g[0], font=f); parts.append((g, x, ww)); x += ww + 24
            total = x - 24; p = ease_out_back((t - a0) / 0.18)
            lay = Image.new("RGBA", (int(total) + 60, 160), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for g, xx, ww in parts:
                cur = g[1] <= t < g[2] + 0.05
                for ox, oy in ((-4,0),(4,0),(0,-4),(0,4),(-3,-3),(3,3),(-3,3),(3,-3)):
                    ld.text((30 + xx + ox, 20 + oy), g[0], font=f, fill=(5, 8, 20))
                ld.text((30 + xx, 20), g[0], font=f, fill=LIGHT if cur else WHITE)
            sc = 0.86 + 0.14 * p
            lay = lay.resize((max(1, int(lay.width * sc)), max(1, int(lay.height * sc))))
            fr.alpha_composite(lay, (int(W/2 - lay.width/2), int(1660 - lay.height/2)))
            break
    if PREVIEW:
        s = "PRÉVIA · VOZ ENTRA NA VERSÃO FINAL"; f = F(INTER_B, 28); tw = d.textlength(s, font=f)
        d.rounded_rectangle([W/2 - tw/2 - 16, 40, W/2 + tw/2 + 16, 88], 12, fill=(0, 0, 0))
        d.text((W/2 - tw/2, 48), s, font=f, fill=WHITE)

def narr_card(fr, t):
    c = CLIPS[-1]
    if t < c["start"] - 0.3: return
    a = ease((t - c["start"] + 0.3) / 0.35)
    lay = Image.new("RGBA", (W, H), NAVY + (int(225 * a),)); ld = ImageDraw.Draw(lay)
    f = F(ANTON, 118)
    for k, s in enumerate(CARD[0]):
        ff = f if ld.textlength(s, font=f) < W - 120 else F(ANTON, 96)
        tw = ld.textlength(s, font=ff); ld.text((W/2 - tw/2, 560 + k * 150), s, font=ff, fill=(255, 255, 255, int(255*a)))
    s = CARD[1]; f2 = F(ANTON, 80); tw = ld.textlength(s, font=f2)
    if t > c["start"] + 2.2:
        b = ease((t - c["start"] - 2.2) / 0.3)
        ld.rounded_rectangle([W/2 - tw/2 - 30, 900, W/2 + tw/2 + 30, 1024], 24, fill=BLUE + (int(255*b),))
        ld.text((W/2 - tw/2, 914), s, font=f2, fill=(255, 255, 255, int(255*b)))
    fr.alpha_composite(lay)

def end_card(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(fr); k = t - END_CARD
    lg = LOGO.resize((520, int(520 * LOGO.height / LOGO.width))); p = ease_out_back(k / 0.5)
    s = lg.resize((max(1, int(lg.width * p)), max(1, int(lg.height * p))))
    fr.alpha_composite(s, (int(W/2 - s.width/2), int(640 - s.height/2)))
    if k > 0.4:
        f = F(ANTON, 76); tw = d.textlength(CARD[2], font=f); d.text((W/2 - tw/2, 980), CARD[2], font=f, fill=WHITE)
    if k > 0.8:
        f = F(INTER_B, 66); s2 = "vpzredacoes.com.br"; tw = d.textlength(s2, font=f); d.text((W/2 - tw/2, 1120), s2, font=f, fill=WHITE)
        f = F(INTER_B, 54); s3 = "@vazpazredacoes"; tw = d.textlength(s3, font=f); d.text((W/2 - tw/2, 1220), s3, font=f, fill=BLUE)
    return fr

def frame(t):
    if t >= END_CARD: return end_card(t)
    img = apply_cam(STAGE(t), t).convert("RGBA")
    narr_card(img, t); overlay(img, t)
    if t > END_CARD - 0.3:
        img = Image.blend(img, Image.new("RGBA", (W, H), NAVY + (255,)), ease((t - END_CARD + 0.3) / 0.3))
    return img

def mix(path):
    n = int(TOTAL * SR); out = np.zeros(n)
    for c in CLIPS:
        i = int(c["start"] * SR); out[i:i + len(c["audio"])] += c["audio"]
    rng = np.random.default_rng(5)
    # "whoosh" quando a folha entra / ding de impaciência
    if EP == "corretor_ep1":
        for k in range(3):
            wt = np.arange(int(0.3 * SR)) / SR
            wh = rng.standard_normal(len(wt)) * np.sin(np.pi * wt / 0.3) * 0.12
            i = int(max(0, CLIPS[k]["start"] - 0.4) * SR); out[i:i + len(wh)] += wh
    # trilha: lo-fi 88 bpm (pad + kick suave + hat)
    bed = np.zeros(n); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 60]]
    bar = 60 / 88 * 4
    for b in range(int(TOTAL / bar) + 1):
        s = b * bar; ch = chords[b % 4]; ct = np.arange(int(bar * SR)) / SR
        pad = sum(np.sin(2*np.pi*hz(m)*ct) for m in ch) * np.minimum(1, ct * 3) * np.exp(-ct * 0.5)
        i = int(s * SR); j = min(n, i + len(pad))
        if j > i: bed[i:j] += pad[: j - i] * 0.03
        for q in range(4):
            kt = np.arange(int(0.25 * SR)) / SR
            kick = np.sin(2*np.pi*(45 + 60*np.exp(-kt*25))*kt) * np.exp(-kt*10) * 0.12
            i = int((s + q * bar / 4) * SR); j = min(n, i + len(kick))
            if j > i: bed[i:j] += kick[: j - i]
            ht = np.arange(int(0.04 * SR)) / SR
            hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 90) * 0.03
            i = int((s + q * bar / 4 + bar / 8) * SR); j = min(n, i + len(hat))
            if j > i: bed[i:j] += hat[: j - i]
    duck = np.ones(n)
    for c in CLIPS:
        i = int((c["start"] - 0.1) * SR); j = int((c["end"] + 0.1) * SR); duck[max(0, i):j] = 0.4
    duck = np.convolve(duck, np.ones(2000) / 2000, "same")
    out += bed * duck
    out = out / max(1e-6, np.abs(out).max()) * 0.92
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())

def render(dest):
    wav = f"{OUT}/{EP}.wav"; mix(wav); tmp = dest + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-14:TP=-1.5", "-shortest", "-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, dest)
    os.remove(wav)

if __name__ == "__main__":
    if sys.argv[2] == "check":
        for tt in [float(x) for x in sys.argv[3:]]:
            _cam[:] = list(camera(tt)); _cam[2] = camera(tt)[2]
            frame(tt).convert("RGB").resize((540, 960)).save(f"/tmp/claude-0/chk_{EP}_{tt:.1f}.png")
        print("TOTAL", round(TOTAL, 1), "PREVIEW", PREVIEW, [(c["who"], round(c["start"], 1), round(c["end"], 1)) for c in CLIPS])
    else:
        render(sys.argv[3]); print("ok", TOTAL, "PREVIEW", PREVIEW)
