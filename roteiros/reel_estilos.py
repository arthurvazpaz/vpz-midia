"""Estilos alternativos para o motor reel_v2 (visual + batida), para variar os Reels a cada semana.

Uso no roteiro, ANTES de montar os clips:
    import reel_v2 as R
    from reel_estilos import usar
    usar("caderno")   # ou "funk"
    from reel_v2 import *

Estilos:
- "padrao":  grade azul, flash branco, batida eletronica 128 BPM (motor original)
- "caderno": caderno noturno (pauta sobre azul-marinho, margem azul eletrico, tinta branca), troca de pagina, lo-fi boom bap 86 BPM
- "lente":   visor de camera (REC, cantos, grade), rack focus nos cortes, "limpa a lente" com faixa de brilho, trap 96 BPM
- "funk":    pop/glitch com faixas diagonais e strobe azul, corte com glitch RGB, batida estilo funk 130 BPM
Toda batida e gerada por codigo aqui (original, sem musica de terceiros).
"""
import math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import reel_v2 as R

PAPER = (8, 15, 38)      # azul-marinho da marca (#080F26)
LINE = (24, 44, 100)     # pauta: marinho mais claro
MARGIN = (23, 107, 255)  # margem: azul eletrico da marca (#176BFF)

# ---------------------------------------------------------------- CADERNO
_paper_cache = {}
def _paper_base():
    if "p" not in _paper_cache:
        rng = np.random.default_rng(3)
        base = np.ones((R.H, R.W, 3)) * np.array(PAPER)
        noise = rng.normal(0, 2.5, (R.H // 4, R.W // 4, 1))
        noise = np.kron(noise, np.ones((4, 4, 1)))
        base = np.clip(base + noise, 0, 255).astype(np.uint8)
        im = Image.fromarray(base, "RGB").convert("RGBA")
        d = ImageDraw.Draw(im)
        for y in range(260, R.H, 92):
            d.line([(0, y), (R.W, y)], fill=LINE + (255,), width=3)
        d.line([(130, 0), (130, R.H)], fill=MARGIN + (255,), width=4)
        for y in (420, 960, 1500):  # furos do fichario
            d.ellipse([40, y - 26, 92, y + 26], fill=(3, 7, 20, 255), outline=(24, 44, 100, 255), width=3)
        _paper_cache["p"] = im
    return _paper_cache["p"]

def bg_caderno(t, cuts):
    fr = _paper_base().copy()
    tag = R.text_img("VPZ REDAÇÕES", R.ANTON, 44, R.WHITE)
    fr.alpha_composite(tag, ((R.W - tag.size[0]) // 2, 120))
    # marcador de batida: bolinha de caneta azul que pulsa
    ph = (t % R.BEAT) / R.BEAT
    k = (1 - ph) ** 3
    d = ImageDraw.Draw(fr)
    r = 10 + 8 * k
    d.ellipse([R.W / 2 - r, R.H - 165 - r, R.W / 2 + r, R.H - 165 + r], fill=R.BLUE + (255,))
    return fr

def cam_caderno(fr, t, impacts):
    """Camera de mao: deriva lenta + pancada curta nos impactos (mais suave que o padrao)."""
    sx = 6 * math.sin(t * 0.9) ; sy = 5 * math.sin(t * 1.3 + 1)
    rot = 0.35 * math.sin(t * 0.6)
    z = 1.03
    for ti, amt in impacts:
        dt = t - ti
        if 0 <= dt < 0.3:
            e = math.exp(-dt * 14)
            z += 0.035 * amt * e
            sy += amt * 14 * e
    nw, nh = int(R.W * z), int(R.H * z)
    big = fr.resize((nw, nh), Image.BILINEAR).rotate(rot, resample=Image.BILINEAR)
    x = int((nw - R.W) / 2 + sx); y = int((nh - R.H) / 2 + sy)
    x = min(max(x, 0), nw - R.W); y = min(max(y, 0), nh - R.H)
    return big.crop((x, y, x + R.W, y + R.H))

def trans_pagina(fr, t, cuts):
    """Virar a pagina: a cena nova entra deslizando da direita com sombra."""
    for tc in cuts:
        dt = t - tc
        if 0 <= dt < 0.22:
            q = R.ease_out(dt / 0.22)
            off = int(R.W * (1 - q))
            out = Image.new("RGBA", (R.W, R.H), R.BLUE + (255,))
            out.alpha_composite(fr, (off, 0))
            d = ImageDraw.Draw(out)
            for i in range(40):
                d.line([(off - i, 0), (off - i, R.H)], fill=(0, 0, 0, int(90 * (1 - i / 40))))
            return out
    return fr

def musica_lofi(total, impacts, cuts, path, drop=None):
    SR = R.SR
    n = int((total + 0.6) * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(11)
    B = R.BEAT
    def add(sig, start, g=1.0):
        i = int(start * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(sig)); out[i:j] += sig[: j - i] * g
    tt = lambda d: np.arange(int(d * SR)) / SR
    def lowpass(x, k=12):
        return np.convolve(x, np.ones(k) / k, "same")
    kt = tt(0.45)
    kick = np.sin(2 * np.pi * (48 + 70 * np.exp(-kt * 25)) * kt) * np.exp(-kt * 7)
    st = tt(0.3)
    snare = lowpass(rng.standard_normal(len(st)), 6) * np.exp(-st * 14) * 0.7 + np.sin(2 * np.pi * 180 * st) * np.exp(-st * 20) * 0.3
    ht = tt(0.06)
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 70) * 0.09
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    # Dm9 - G13 - Cmaj9 - Am9 (jazz lo-fi)
    chords = [[50, 57, 60, 64, 65], [43, 53, 59, 64, 65], [48, 55, 59, 62, 64], [45, 55, 60, 64, 67]]
    beats = int(total / B) + 2
    for i in range(beats):
        s = i * B
        bar = (i // 4) % 4
        pos = i % 4
        if pos in (0,):
            add(kick, s)
        if pos == 2:
            add(kick, s + B / 2, 0.8)
        if pos in (1, 3):
            add(snare, s, 0.9)
        for e8 in (0, 1):
            swing = 0.0 if e8 == 0 else B * 0.58
            add(hat, s + swing, 0.9 if e8 else 0.6)
        if pos == 0:
            ct = tt(B * 4)
            env = np.minimum(1, ct * 6) * np.exp(-ct * 0.45)
            rh = sum(np.sin(2 * np.pi * hz(m + 12) * ct) * (1 + 0.25 * np.sin(2 * np.pi * 5 * ct)) +
                     0.18 * np.sin(2 * np.pi * 2 * hz(m + 12) * ct) * np.exp(-ct * 3) for m in chords[bar][1:])
            add(rh * env * 0.035, s)
            bt = tt(B * 1.8)
            add(np.sin(2 * np.pi * hz(chords[bar][0] - 12) * bt) * np.exp(-bt * 1.6) * 0.33, s)
            add(np.sin(2 * np.pi * hz(chords[bar][0] - 12) * bt) * np.exp(-bt * 1.6) * 0.22, s + B * 2.5)
    # chiado de vinil
    crack = rng.standard_normal(n) * 0.006
    pops = rng.random(n) < 0.00012
    crack[pops] += rng.choice([-1, 1], pops.sum()) * 0.25
    out += lowpass(crack, 3)
    # impactos: baque abafado; cortes: virada de pagina (ruido curto filtrado)
    it = tt(0.5)
    thud = np.sin(2 * np.pi * (55 + 40 * np.exp(-it * 12)) * it) * np.exp(-it * 9) * 0.7
    for ti, amt in impacts:
        add(thud, ti, 0.45 * amt)
    pt = tt(0.18)
    for tc in cuts:
        flip = lowpass(rng.standard_normal(len(pt)), 4) * np.sin(np.pi * pt / pt[-1]) ** 2 * 0.3
        add(flip, tc - 0.05)
    out = lowpass(out, 2)
    fade = np.ones(n); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
    out = np.tanh(out * 1.4) * 0.9 * fade
    _write(path, out)

# ---------------------------------------------------------------- FUNK / POP GLITCH
def bg_funk(t, cuts):
    ph = (t % R.BEAT) / R.BEAT
    k = (1 - ph) ** 5
    base = tuple(int(R.NAVY[c] + (R.BLUE[c] - R.NAVY[c]) * 0.22 * k) for c in range(3))
    fr = Image.new("RGBA", (R.W, R.H), base + (255,))
    d = ImageDraw.Draw(fr)
    # faixas diagonais correndo
    off = (t * 260) % 240
    for x0 in np.arange(-R.H - 240 + off, R.W + 240, 240):
        d.polygon([(x0, R.H), (x0 + 70, R.H), (x0 + 70 + R.H * 0.6, 0), (x0 + R.H * 0.6, 0)], fill=(14, 28, 72, 255))
    # meio-tom nos cantos
    for yy in range(0, 340, 34):
        for xx in range(0, 340, 34):
            r = max(0, 9 - (xx + yy) / 60)
            if r > 0.5:
                d.ellipse([R.W - xx - r, R.H - 260 - yy - r, R.W - xx + r, R.H - 260 - yy + r], fill=R.BLUE + (255,))
                d.ellipse([xx - r, 260 + yy - r, xx + r, 260 + yy + r], fill=R.BLUE + (255,))
    tag = R.text_img("VPZ REDAÇÕES", R.ANTON, 44, R.WHITE)
    fr.alpha_composite(tag, ((R.W - tag.size[0]) // 2, 120))
    bw = int(R.W * (0.1 + 0.5 * k))
    d.rectangle([(R.W - bw) / 2, R.H - 170, (R.W + bw) / 2, R.H - 158], fill=R.BLUE + (255,))
    return fr

def cam_funk(fr, t, impacts):
    fr = R._camera_padrao(fr, t, impacts)
    # separacao RGB curta nos impactos
    for ti, amt in impacts:
        dt = t - ti
        if 0 <= dt < 0.12 and amt > 0:
            s = int(18 * amt * (1 - dt / 0.12))
            r, g, b = fr.convert("RGB").split()
            r = ImageChops.offset(r, s, 0); b = ImageChops.offset(b, -s, 0)
            return Image.merge("RGB", (r, g, b)).convert("RGBA")
    return fr

def trans_glitch(fr, t, cuts):
    for tc in cuts:
        dt = t - tc
        if 0 <= dt < 0.14:
            rng = np.random.default_rng(int(tc * 1000) + int(dt * 300))
            a = np.asarray(fr.convert("RGB")).copy()
            for _ in range(9):
                y = rng.integers(0, R.H - 80); h = rng.integers(20, 120)
                a[y:y + h] = np.roll(a[y:y + h], rng.integers(-160, 160), axis=1)
            im = Image.fromarray(a, "RGB").convert("RGBA")
            if dt < 0.05:
                im.alpha_composite(Image.new("RGBA", (R.W, R.H), R.BLUE + (110,)))
            return im
    return fr

def musica_funk(total, impacts, cuts, path, drop=None):
    SR = R.SR
    n = int((total + 0.6) * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(21)
    B = R.BEAT; S16 = B / 4
    def add(sig, start, g=1.0):
        i = int(start * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(sig)); out[i:j] += sig[: j - i] * g
    tt = lambda d: np.arange(int(d * SR)) / SR
    kt = tt(0.5)
    k808 = np.sin(2 * np.pi * (42 + 90 * np.exp(-kt * 35)) * kt) * np.exp(-kt * 4.5)
    ct = tt(0.16)
    clap = sum(np.concatenate([np.zeros(int(o * SR)), rng.standard_normal(len(ct)) * np.exp(-ct * 35)])[: len(ct)]
               for o in (0, 0.008, 0.017)) * 0.4
    tom_t = tt(0.22)
    tom = lambda f: np.sin(2 * np.pi * (f + f * 0.6 * np.exp(-tom_t * 30)) * tom_t) * np.exp(-tom_t * 13) * 0.45
    ht = tt(0.04)
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 110) * 0.1
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    # padrao estilo tamborzao em semicolcheias (16 passos por compasso)
    kick_steps = [0, 3, 6, 10]
    clap_steps = [4, 12]
    tom_steps = {7: 180, 9: 150, 11: 210, 14: 160, 15: 130}
    lead = [64, 67, 69, 67, 64, 62, 64, 0]  # stabs (0 = pausa)
    bars = int(total / (4 * B)) + 1
    intro = 2 * B
    for bar in range(bars):
        s0 = bar * 4 * B
        for st in range(16):
            ts = s0 + st * S16
            if ts < intro:
                if st % 4 == 0:
                    add(clap, ts, 0.6)
                continue
            if st in kick_steps:
                add(k808, ts)
            if st in clap_steps:
                add(clap, ts)
            if st in tom_steps:
                add(tom(tom_steps[st]), ts)
            if st % 2 == 1:
                add(hat, ts)
            if st % 2 == 0:
                m = lead[(bar * 8 + st // 2) % 8]
                if m:
                    lt = tt(S16 * 1.6)
                    f = hz(m + 12)
                    saw = 2 * ((lt * f) % 1) - 1
                    add(np.convolve(saw, np.ones(6) / 6, "same") * np.exp(-lt * 16) * 0.07, ts)
    it = tt(0.6)
    boom = np.sin(2 * np.pi * (36 + 70 * np.exp(-it * 10)) * it) * np.exp(-it * 5) * 0.8
    for ti, amt in impacts:
        if amt > 0:
            add(boom, ti, 0.45 * amt)
    zt = tt(0.12)
    for tc in cuts:
        zap = np.sin(2 * np.pi * (2400 * np.exp(-zt * 25) + 200) * zt) * np.exp(-zt * 18) * 0.25
        add(zap, tc - 0.02)
    fade = np.ones(n); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
    out = np.tanh(out * 1.5) * 0.9 * fade
    _write(path, out)

def _write(path, out):
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R.SR); w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- LENTE (visor de camera + "limpa a lente" + trap 96 BPM)
WIPES = []  # tempos em que o "pano" passa limpando a tela (o roteiro preenche)
def bg_lente(t, cuts):
    fr = Image.new("RGBA", (R.W, R.H), R.NAVY + (255,))
    d = ImageDraw.Draw(fr)
    # grade de terços bem sutil
    for x in (R.W / 3, 2 * R.W / 3):
        d.line([(x, 0), (x, R.H)], fill=(16, 28, 64, 255), width=2)
    for y in (R.H / 3, 2 * R.H / 3):
        d.line([(0, y), (R.W, y)], fill=(16, 28, 64, 255), width=2)
    # cantos do visor
    L, m = 90, 60
    for (x, y, sx, sy) in ((m, 220, 1, 1), (R.W - m, 220, -1, 1), (m, R.H - 230, 1, -1), (R.W - m, R.H - 230, -1, -1)):
        d.line([(x, y), (x + sx * L, y)], fill=R.WHITE + (230,), width=6)
        d.line([(x, y), (x, y + sy * L)], fill=R.WHITE + (230,), width=6)
    # REC piscando (azul da marca) + timecode
    if int(t * 2) % 2 == 0:
        d.ellipse([m + 4, 150, m + 34, 180], fill=R.BLUE + (255,))
    rec = R.text_img("REC", R.INTER_B, 34, R.WHITE)
    fr.alpha_composite(rec, (m + 48, 146))
    tc = R.text_img(f"00:{int(t) // 60:02d}:{int(t) % 60:02d}:{int((t % 1) * 30):02d}", R.INTER_SB, 32, R.MUTED)
    fr.alpha_composite(tc, (R.W - m - tc.size[0], 148))
    tag = R.text_img("VPZ REDAÇÕES", R.ANTON, 40, R.WHITE)
    fr.alpha_composite(tag, ((R.W - tag.size[0]) // 2, 140))
    # nivel de audio pulsando na batida
    ph = (t % R.BEAT) / R.BEAT; k = (1 - ph) ** 3
    for i in range(12):
        on = i < 3 + int(9 * k)
        d.rectangle([R.W / 2 - 150 + i * 26, R.H - 175, R.W / 2 - 132 + i * 26, R.H - 160],
                    fill=(R.BLUE if on else (22, 36, 80)) + (255,))
    return fr

def cam_lente(fr, t, impacts):
    # foco "respirando" + soco curto nos impactos (sem rotacao: camera de visor)
    z, sx, sy = 1.0, 0.0, 0.0
    for ti, amt in impacts:
        dt = t - ti
        if 0 <= dt < 0.3:
            e = math.exp(-dt * 13)
            z += 0.05 * amt * e; sx += amt * 16 * e * math.sin(dt * 90); sy += amt * 12 * e * math.cos(dt * 70)
    if z == 1.0:
        return fr
    nw, nh = int(R.W * z), int(R.H * z)
    big = fr.resize((nw, nh), Image.BILINEAR)
    x = min(max(int((nw - R.W) / 2 + sx), 0), nw - R.W); y = min(max(int((nh - R.H) / 2 + sy), 0), nh - R.H)
    return big.crop((x, y, x + R.W, y + R.H))

def trans_lente(fr, t, cuts):
    # cortes normais: "rack focus" (desfoca e volta em 0.18 s)
    for tc in cuts:
        dt = t - tc
        if -0.06 <= dt < 0.18 and tc not in WIPES:
            r = 14 * (1 - abs(dt - 0.03) / 0.15)
            if r > 0.5:
                return fr.filter(ImageFilter.GaussianBlur(r))
    # limpa a lente: faixa de brilho diagonal varrendo a tela
    for tw in WIPES:
        dt = t - tw
        if -0.05 <= dt < 0.4:
            p = R.ease_out(max(dt, 0) / 0.4)
            band = Image.new("RGBA", (R.W, R.H), (0, 0, 0, 0))
            bd = ImageDraw.Draw(band)
            cx = -500 + (R.W + 1000) * p
            bd.polygon([(cx - 160, R.H), (cx + 160, R.H), (cx + 160 + R.H * 0.35, 0), (cx - 160 + R.H * 0.35, 0)],
                       fill=(255, 255, 255, 90))
            band = band.filter(ImageFilter.GaussianBlur(40))
            fr.alpha_composite(band)
            return fr
    return fr

def musica_lente(total, impacts, cuts, path, drop=None):
    SR = R.SR
    n = int((total + 0.6) * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(42)
    B = R.BEAT; S16 = B / 4
    def add(sig, start, g=1.0):
        i = int(start * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(sig)); out[i:j] += sig[: j - i] * g
    tt = lambda d: np.arange(int(d * SR)) / SR
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def b808(m, dur):
        x = tt(dur); f = hz(m)
        return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-x * 30))) / SR) * np.exp(-x * 1.8) * 0.55
    st = tt(0.25)
    snare = (rng.standard_normal(len(st)) * 0.5 + np.sin(2 * np.pi * 190 * st)) * np.exp(-st * 18) * 0.35
    ht = tt(0.035)
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 120) * 0.09
    roots = [45, 45, 41, 43]  # Am - F - G
    pad_notes = [[57, 60, 64], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
    bars = int(total / (4 * B)) + 1
    for bar in range(bars):
        s0 = bar * 4 * B
        pt = tt(4 * B)
        pad = sum(np.sin(2 * np.pi * hz(m) * pt) + 0.3 * np.sin(4 * np.pi * hz(m) * pt) for m in pad_notes[bar % 4])
        add(pad * np.minimum(1, pt * 2) * np.exp(-pt * 0.25) * 0.022, s0)
        if bar == 0:
            continue  # intro: so o pad
        add(b808(roots[bar % 4], 1.4 * B), s0)
        add(b808(roots[bar % 4], 0.9 * B), s0 + 2.5 * B, 0.8)
        add(snare, s0 + 2 * B)
        for s in range(16):
            roll = (bar % 2 == 1 and s >= 12)
            if roll:
                for r in range(3):
                    add(hat, s0 + s * S16 + r * S16 / 3, 0.8)
            elif s % 2 == 0:
                add(hat, s0 + s * S16, 1.0 if s % 4 == 0 else 0.7)
    it = tt(0.5)
    boom = np.sin(2 * np.pi * (34 + 60 * np.exp(-it * 12)) * it) * np.exp(-it * 6) * 0.8
    for ti, amt in impacts:
        if amt > 0:
            add(boom, ti, 0.4 * amt)
    wt = tt(0.45)
    for tw in WIPES:  # "shhh" do pano
        sw = np.convolve(rng.standard_normal(len(wt)), np.ones(8) / 8, "same") * np.sin(np.pi * wt / 0.45) * 0.35
        add(sw, tw - 0.05)
    fade = np.ones(n); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
    out = np.tanh(out * 1.4) * 0.9 * fade
    _write(path, out)

# ---------------------------------------------------------------- seletor
R._camera_padrao = R.camera
ESTILOS = {
    "padrao": dict(bpm=128),
    "caderno": dict(bpm=86, background=bg_caderno, camera=cam_caderno, scene_flash=trans_pagina, music=musica_lofi),
    "funk": dict(bpm=130, background=bg_funk, camera=cam_funk, scene_flash=trans_glitch, music=musica_funk),
    "lente": dict(bpm=96, background=bg_lente, camera=cam_lente, scene_flash=trans_lente, music=musica_lente),
}

def usar(nome):
    cfg = ESTILOS[nome]
    R.BPM = cfg["bpm"]; R.BEAT = 60 / R.BPM
    for k in ("background", "camera", "scene_flash", "music"):
        if k in cfg:
            setattr(R, k, cfg[k])
