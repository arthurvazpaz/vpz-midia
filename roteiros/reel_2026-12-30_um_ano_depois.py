"""Reel/TikTok 30/12/2026 · estilo NOVO `um-ano` (adaptação do trend "Losing Our Baby Faces Together":
foto antiga que se dissolve na nova). Aqui o "antes e depois" é a redação do ENEM do Arthur, só com fatos reais:
ENEM 2024 = 560 (tema oficial "Desafios para a valorização da herança africana no Brasil", repertório
"Nunca julgue um livro pela capa" sem ligação com o argumento) -> ENEM 2025 = 940 (tema oficial "Perspectivas
acerca do envelhecimento na sociedade brasileira", "7 Years" de Lukas Graham, o filme "Up" e Teilhard de Chardin,
cada um ligado ao argumento). O cartão de 2024 é "foto velha" (granulado, inclinado, apagado); a transição é um
vazamento de luz azul com o número rolando de 560 até 940.
Tipografia: Crimson Text (títulos, clima de memória) + Gelasio Italic (citações). Som NOVO: piano solo original
72 bpm, com "fita gasta" (vibrato de afinação) em 2024, swell reverso na transição e piano limpo em 2025.
Uso: python3 reel_2026-12-30_um_ano_depois.py [check t1 t2 ...]"""
import sys
from kit_2812 import *

NAME = "2026-12-30-mesma-pessoa-um-ano-depois"
T_M0, T_M1 = 6.6, 8.4          # transição
T_CH = 14.6; T_CARD = 20.0; TOTAL = T_CARD + 4.2
CRB = lambda s: ImageFont.truetype(CRIMSON_B, s)
CRS = lambda s: ImageFont.truetype(CRIMSON_SB, s)
GI = lambda s, w=500: VF(GELASIO_I, s, w)
CW, CH_ = 920, 1120; CY = 1110

CARDS = {
    2024: [("ENEM 2024", None), ("TEMA", "“Desafios para a valorização da herança africana no Brasil”"),
           ("REPERTÓRIO", "“Nunca julgue um livro pela capa”"), ("LIGAÇÃO COM O ARGUMENTO", "nenhuma")],
    2025: [("ENEM 2025", None), ("TEMA", "“Perspectivas acerca do envelhecimento na sociedade brasileira”"),
           ("REPERTÓRIOS", "“7 Years” (Lukas Graham), o filme “Up” e Teilhard de Chardin"),
           ("LIGAÇÃO COM O ARGUMENTO", "cada um ligado ao argumento")],
}
LINE_T = {2024: [-0.5, 0.7, 1.8, 3.0], 2025: [T_M1 - 0.2, T_M1 + 0.5, T_M1 + 1.7, T_M1 + 3.0]}
NUM_T = {2024: 4.1, 2025: T_M1 + 4.0}

def card(year, t, number=None):
    old = year == 2024
    bg = (20, 30, 62) if old else (14, 26, 70)
    im = Image.new("RGBA", (CW, CH_), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH_ - 1], 22, fill=(236, 240, 250) if not old else (200, 207, 224))
    d.rounded_rectangle([26, 26, CW - 27, CH_ - 160], 12, fill=bg)
    y = 70
    for k, (lab, val) in enumerate(CARDS[year]):
        a = ease_out((t - LINE_T[year][k]) / 0.4)
        if a <= 0: continue
        layer = Image.new("RGBA", (CW, 330), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        if val is None:
            ld.text((70, 0), lab, font=CRB(96), fill=WHITE if not old else (205, 212, 232)); h = 130
        else:
            ld.text((70, 0), lab, font=VF(SRC3, 30, 700), fill=LIGHT if not old else (140, 155, 190))
            tb = text_block(val, GI(50 if len(val) < 60 else 46), WHITE if not old else (215, 220, 236), maxw=760, align="left", lh=1.12)
            layer.alpha_composite(tb, (58, 40)); h = 40 + tb.size[1] + 34
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(layer, (0, int(y + 20 * (1 - a)))); y += h
    # número da nota no rodapé (faixa de papel)
    if number is not None:
        f = CRB(150); s = str(number); tw = d.textlength(s, font=f)
        d.text((CW - 70 - tw, CH_ - 190), s, font=f, fill=NAVY if not old else (70, 80, 110))
        d.text((70, CH_ - 115), "nota da redação", font=VF(SRC3, 36, 700), fill=(60, 75, 120))
    if old:  # granulado de foto antiga
        rng = np.random.default_rng(int(t * 12))
        g = (rng.random((CH_ // 4, CW // 4)) * 60).astype(np.uint8)
        gi = Image.fromarray(g, "L").resize((CW, CH_), Image.NEAREST)
        im.alpha_composite(Image.merge("RGBA", (gi, gi, gi, gi.point(lambda v: v // 3))))
        im.putalpha(Image.composite(im.getchannel("A"), im.getchannel("A"), im.getchannel("A")))
    return im

def number_at(t):
    if t < NUM_T[2024]: return None
    if t < T_M0: return 560
    k = ease_out((t - T_M0) / (T_M1 - T_M0)); return int(round((560 + 380 * k) / 10) * 10) if k < 1 else 940

def hook(fr, t):
    s, a, dy = pop(t, -0.3, T_CH - 0.2, dur=0.12)
    place(fr, text_block("mesma pessoa. um ano de diferença.", CRB(84), WHITE, maxw=980, lh=1.0), W / 2, 205 + dy, s, a)
    s, a, dy = pop(t, -0.3, T_CH - 0.2, dur=0.12)
    place(fr, text_block("minha redação do ENEM: 2024 → 2025", VF(SRC3, 44, 700), LIGHT, maxw=980), W / 2, 330 + dy, s, a)

def frame(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    if t >= T_CARD:
        end_card(fr, t, T_CARD + 0.05, CRB(62), VF(SRC3, 64, 800)); return fr
    if t < T_CH:
        hook(fr, t)
        num = number_at(t)
        if t < T_M1:
            c = card(2024, t, num if t < T_M0 else None)
            k = ease_in((t - T_M0) / (T_M1 - T_M0)) if t > T_M0 else 0
            c = c.rotate(-3 + 3 * k, resample=Image.BICUBIC, expand=True)
            place(fr, c, W / 2, CY, 1 + 0.03 * k, 1 - k)
        if t >= T_M0:
            k = ease_out((t - T_M0) / (T_M1 - T_M0))
            c = card(2025, t, num if num is not None else None)
            c = c.rotate(2 * k, resample=Image.BICUBIC, expand=True)
            place(fr, c, W / 2, CY, 0.97 + 0.03 * k, k)
            if t < T_M1 + 0.3:   # vazamento de luz
                leak = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(leak)
                ph = (t - T_M0) / (T_M1 + 0.3 - T_M0); cx = -200 + 1500 * ph
                ld.ellipse([cx - 500, 500, cx + 500, 1700], fill=(120, 170, 255, int(150 * math.sin(math.pi * min(1, ph)))))
                fr.alpha_composite(leak.filter(ImageFilter.GaussianBlur(120)))
        if t >= T_M0 and num is not None:  # número rolando grande no centro durante a transição
            if t < T_M1:
                a = math.sin(math.pi * (t - T_M0) / (T_M1 - T_M0))
                place(fr, text_block(str(num), CRB(300), WHITE), W / 2, CY, 1.0, a)
        return fr
    # o que mudou
    out = T_CARD - 0.2
    rows = [(T_CH + 0.0, "O que mudou?", CRB(110), WHITE),
            (T_CH + 0.9, "o repertório parou de ser enfeite e virou argumento.", GI(64, 600), LIGHT),
            (T_CH + 2.6, "e a conclusão fecha retomando a tese E o repertório, com proposta completa.", VF(SRC3, 50, 600), WHITE),
            (T_CH + 4.0, "daqui a um ano, qual vai ser a sua?", CRS(66), MUTED)]
    y = 470
    for t0, txt, f, c in rows:
        s, a, dy = pop(t, t0, out)
        tb = text_block(txt, f, c, maxw=920, lh=1.12)
        place(fr, tb, W / 2, y + tb.size[1] / 2 + dy, s, a); y += tb.size[1] + 90
    return fr

def music(path):
    n = int(TOTAL * SR); out = np.zeros(n); add = adder(out)
    tt = lambda s: np.arange(int(s * SR)) / SR
    bpm = 72; bt = 60 / bpm
    def piano(m, dur=2.4, wob=0.0):
        x = tt(dur); f = hz(m) * (1 + wob * np.sin(2 * np.pi * 0.9 * x))
        ph = 2 * np.pi * np.cumsum(f) / SR
        s = np.sin(ph) + 0.45 * np.sin(2 * ph) * np.exp(-x * 2) + 0.2 * np.sin(3 * ph) * np.exp(-x * 4)
        return s * np.exp(-x * 1.6) * np.minimum(1, x * 300)
    prog = [[50, 57, 62, 66], [47, 54, 59, 62], [43, 50, 55, 59], [45, 52, 57, 61]]   # D Bm G A
    mel = [74, 73, 71, 69, 71, 73, 74, 76, 78, 76, 74, 73, 71, 69, 66, 69]
    t = 0.0; b = 0
    while t < T_CARD + 3:
        bar = (b // 4) % 4; ch = prog[bar]; beat = b % 4
        wob = 0.006 if t < T_M0 else 0.0
        g = 0.75 if t < T_M0 else 1.0
        if beat == 0: add(piano(ch[0] - 12, 3.5, wob), t, 0.28 * g)
        for j, m in enumerate(ch[1:]):   # arpejo em colcheias
            add(piano(m, 1.6, wob), t + (j * 0.5 if beat % 2 == 0 else 0.25 + j * 0.25) * bt, 0.08 * g)
        if t >= T_M1 and beat in (0, 2):
            add(piano(mel[(b // 2) % len(mel)], 2.0), t, 0.16)
        t += bt; b += 1
    # swell reverso na transição
    rng = np.random.default_rng(30)
    sw = np.convolve(rng.standard_normal(int((T_M1 - T_M0 + 0.4) * SR)), np.ones(20) / 20, "same")
    env = np.linspace(0, 1, len(sw)) ** 3; add(sw * env * 3, T_M0 - 0.4, 0.5)
    for m in (62, 66, 69, 74, 78): add(piano(m, 4.0), T_M1 - 0.05, 0.12)
    for m in (62, 69, 74, 78): add(piano(m, 4.0), T_CARD + 0.05, 0.12)
    fl = int(1.4 * SR); out[-fl:] *= np.linspace(1, 0, fl)
    write_wav(path, np.tanh(out * 1.3))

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
