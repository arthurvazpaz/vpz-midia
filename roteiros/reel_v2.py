"""Motor de Reels VPZ v2: mais energia, tudo na batida.

Uso: um roteiro define CLIPS (lista de dicts) e DURACAO, e chama run(clips, duracao, saida).
Tipos de clip: slam (cai grande e treme a tela), pop, type (maquina de escrever), strike (risco),
counter (contador de nota), box (marca-texto atras), img, flash (troca de cena).
1080x1920, 30 fps, batida original gerada aqui (nunca musica de terceiros).
"""
import math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BPM = 128
BEAT = 60 / BPM
NAVY = (8, 15, 38)
BLUE = (23, 107, 255)
WHITE = (255, 255, 255)
MUTED = (160, 175, 210)
RED = (255, 77, 77)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
INTER_BL = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def b(n):
    return n * BEAT

def _logo():
    im = Image.open(f"{REPO}/marca/logo-vpz.png").convert("RGBA")
    a = np.asarray(im).astype(float)
    lum = a[..., :3].max(axis=2)
    a[..., 3] = np.minimum(a[..., 3], np.clip((lum - 30) * 6, 0, 255))
    return Image.fromarray(a.astype(np.uint8), "RGBA")
LOGO = _logo()

_fonts, _cache = {}, {}
def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]

def text_img(txt, path, size, color, maxw=980):
    key = (txt, path, size, color, maxw)
    if key in _cache:
        return _cache[key]
    while True:
        f = font(path, size)
        l, t, r, bt = f.getbbox(txt)
        if r - l <= maxw or size < 20:
            break
        size = int(size * 0.94)
    pad = 24
    im = Image.new("RGBA", (r - l + 2 * pad, bt - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # sombra suave para leitura
    d.text((pad - l + 6, pad - t + 8), txt, font=f, fill=(0, 0, 0, 120))
    im = im.filter(ImageFilter.GaussianBlur(4))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=f, fill=color)
    _cache[key] = im
    return im

def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def ease_out_back(x, s=2.2):
    x = min(max(x, 0), 1) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

def place(frame, im, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if alpha <= 0.01 or scale <= 0.01:
        return None
    w, h = im.size
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    s = im.resize((nw, nh), Image.BILINEAR) if (nw, nh) != (w, h) else im
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
        nw, nh = s.size
    if alpha < 1:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx - nw / 2), int(cy - nh / 2)
    frame.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
    return (x, y, x + nw, y + nh)

def exit_k(t, t1):
    """Saida rapida (0,12 s): encolhe e some."""
    if t1 is None or t < t1:
        return 1.0, 1.0
    q = ease_out((t - t1) / 0.12)
    return 1 - q, 1 - 0.15 * q

def clip_img(c):
    if c["kind"] == "img":
        return c["im"]
    return text_img(c["text"], c.get("font", ANTON), c.get("size", 120), c.get("color", WHITE), c.get("maxw", 980))

def draw_clip(fr, c, t):
    t0, t1 = c["t0"], c.get("t1")
    if t < t0 or (t1 is not None and t > t1 + 0.12):
        return
    a_ex, s_ex = exit_k(t, t1)
    p = (t - t0)
    k = c["kind"]
    cx, cy = c.get("x", W / 2), c["y"]
    if k == "slam":
        q = ease_out(p / 0.13)
        scale = (2.4 - 1.4 * q) * s_ex
        alpha = min(1, p / 0.06) * a_ex
        place(fr, clip_img(c), cx, cy, scale, alpha, c.get("rot", 0))
    elif k in ("pop", "img"):
        q = p / c.get("dur", 0.26)
        scale = (0.55 + 0.45 * ease_out_back(q)) * s_ex
        alpha = ease_out(q * 1.8) * a_ex
        dy = 40 * (1 - ease_out(q))
        place(fr, clip_img(c), cx, cy + dy, scale, alpha, c.get("rot", 0))
    elif k == "type":
        txt = c["text"]
        n = int(min(len(txt), p * c.get("cps", 38)))
        full = clip_img(c)
        part = text_img(txt[:n] + ("|" if n < len(txt) and int(p * 8) % 2 == 0 else ""), c.get("font", INTER_B),
                        c.get("size", 64), c.get("color", WHITE), c.get("maxw", 980)) if n else None
        if part is not None:
            # alinha pela esquerda do texto completo
            x0 = cx - full.size[0] / 2
            place(fr, part, x0 + part.size[0] / 2, cy, 1 * s_ex, a_ex)
    elif k == "counter":
        a0, a1, dur = c["a"], c["b"], c.get("dur", 1.2)
        q = ease_out(p / dur)
        v = int(round(a0 + (a1 - a0) * q))
        im = text_img(str(v), ANTON, c.get("size", 380), c.get("color", BLUE))
        bump = 1 + 0.08 * (1 - ease_out((p - dur) / 0.25)) if p >= dur else 1
        place(fr, im, cx, cy, bump * s_ex, a_ex)
    elif k == "strike":
        q = ease_out(p / c.get("dur", 0.22))
        x0, x1 = c["x0"], c["x1"]
        d = ImageDraw.Draw(fr)
        col = c.get("color", BLUE) + (int(255 * a_ex),)
        d.line([(x0, cy + 6), (x0 + (x1 - x0) * q, cy - 6)], fill=col, width=c.get("w", 14))
    elif k == "box":
        q = ease_out(p / c.get("dur", 0.2))
        x0, x1, hh = c["x0"], c["x1"], c.get("h", 110)
        d = ImageDraw.Draw(fr)
        col = c.get("color", BLUE) + (int(255 * a_ex),)
        d.rounded_rectangle([x0, cy - hh / 2, x0 + max(4, (x1 - x0) * q), cy + hh / 2], 18, fill=col)
    elif k == "bar":  # barra/selo decorativo fixo
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle(c["rect"], c.get("r", 40), outline=c.get("color", BLUE), width=c.get("w", 5))

def background(t, flashes):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(fr)
    off = (t * 40) % 120
    for y in np.arange(-off, H, 120):
        d.line([(0, y), (W, y)], fill=(18, 30, 66, 255), width=2)
    for x in range(0, W + 1, 120):
        d.line([(x, 0), (x, H)], fill=(14, 24, 56, 255), width=2)
    ph = (t % BEAT) / BEAT
    k = (1 - ph) ** 4
    # brilho que pulsa na batida
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    r = 520 + 80 * k
    gx = W / 2 + 160 * math.sin(t * 0.7)
    gd.ellipse([gx - r, 900 - r, gx + r, 900 + r], fill=BLUE + (int(40 + 40 * k),))
    g = g.resize((W // 8, H // 8)).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
    fr.alpha_composite(g)
    d = ImageDraw.Draw(fr)
    bw = int(W * (0.18 + 0.2 * k))
    d.rounded_rectangle([(W - bw) / 2, H - 170, (W + bw) / 2, H - 156], 7, fill=BLUE + (int(110 + 145 * k),))
    # marca fixa no topo
    tag = text_img("VPZ REDAÇÕES", ANTON, 44, WHITE)
    fr.alpha_composite(tag, ((W - tag.size[0]) // 2, 120))
    return fr

def camera(fr, t, impacts):
    """Zoom-soco e tremida nos impactos + respiracao na batida."""
    z, sx, sy, rot = 1.0, 0.0, 0.0, 0.0
    ph = (t % BEAT) / BEAT
    z += 0.012 * (1 - ph) ** 3
    for ti, amt in impacts:
        dt = t - ti
        if 0 <= dt < 0.4:
            e = math.exp(-dt * 11)
            z += 0.07 * amt * e
            sx += amt * 26 * e * math.sin(dt * 95)
            sy += amt * 20 * e * math.cos(dt * 77)
            rot += amt * 1.2 * e * math.sin(dt * 60)
    if z == 1.0 and not sx and not sy:
        return fr
    nw, nh = int(W * z), int(H * z)
    big = fr.resize((nw, nh), Image.BILINEAR)
    if rot:
        big = big.rotate(rot, resample=Image.BILINEAR)
    x = int((nw - W) / 2 + sx)
    y = int((nh - H) / 2 + sy)
    x = min(max(x, 0), nw - W); y = min(max(y, 0), nh - H)
    return big.crop((x, y, x + W, y + H))

def scene_flash(fr, t, cuts):
    for tc in cuts:
        dt = t - tc
        if -0.03 <= dt < 0.16:
            a = 1 - ease_out(max(dt, 0) / 0.16)
            ov = Image.new("RGBA", (W, H), WHITE + (int(150 * a),))
            fr.alpha_composite(ov)
    return fr

def render_frame(clips, t, impacts, cuts):
    fr = background(t, cuts)
    for c in clips:
        draw_clip(fr, c, t)
    fr = camera(fr, t, impacts)
    fr = scene_flash(fr, t, cuts)
    return fr.convert("RGB")

# ---------------- audio ----------------
SR = 44100
def music(total, impacts, cuts, path, drop=None):
    n = int((total + 0.5) * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(7)
    def add(sig, start, g=1.0):
        i = int(start * SR)
        if i >= n or i < 0:
            return
        j = min(n, i + len(sig))
        out[i:j] += sig[: j - i] * g
    tt = lambda d: np.arange(int(d * SR)) / SR
    kt = tt(0.4)
    kick = np.sin(2 * np.pi * (45 + 110 * np.exp(-kt * 32)) * kt) * np.exp(-kt * 8) * 1.0
    st = tt(0.22)
    snare = (rng.standard_normal(len(st)) * 0.55 + np.sin(2 * np.pi * 200 * st) * 0.35) * np.exp(-st * 20) * 0.6
    clap = rng.standard_normal(len(st)) * np.exp(-st * 30) * 0.35
    ht = tt(0.05)
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 95) * 0.13
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    roots = [45, 41, 48, 43]  # A F C G
    chords = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]]
    drop = drop if drop is not None else b(4)
    beats = int(total / BEAT) + 1
    for i in range(beats):
        s = i * BEAT
        bar = (i // 4) % 4
        if s >= drop:
            add(kick, s)
            if i % 2 == 1:
                add(snare, s); add(clap, s + 0.01)
            for k16 in range(4):
                add(hat, s + k16 * BEAT / 4, 1.0 if k16 % 2 else 0.6)
            bt = tt(BEAT * 0.48)
            for half in (0, 1):
                f = hz(roots[bar] - (0 if half == 0 else -12))
                sq = np.sign(np.sin(2 * np.pi * f * bt)) * 0.5 + np.sin(2 * np.pi * f * bt) * 0.5
                add(sq * np.exp(-bt * 6) * 0.22, s + half * BEAT / 2)
        else:
            if i % 2 == 0:
                add(kick, s, 0.7)
            add(hat, s + BEAT / 2, 0.8)
        if i % 4 == 0:
            ct = tt(BEAT * 4)
            env = np.minimum(1, ct * 10) * np.exp(-ct * 0.7)
            pad = sum(np.sign(np.sin(2 * np.pi * hz(m) * ct)) * 0.25 + np.sin(2 * np.pi * hz(m) * ct) for m in chords[bar])
            add(pad * env * 0.045, s)
        # pluck melodico em colcheias
        if s >= drop and i % 1 == 0:
            pt = tt(0.18)
            mel = chords[bar][(i * 3) % 3] + 12
            add(np.sin(2 * np.pi * hz(mel) * pt) * np.exp(-pt * 18) * 0.08, s + BEAT / 2)
    # riser antes do drop
    rt = tt(drop)
    if len(rt):
        noise = rng.standard_normal(len(rt))
        sweep = np.convolve(noise, np.ones(8) / 8, "same") * (rt / max(rt[-1], 1e-3)) ** 2 * 0.25
        add(sweep, 0)
    # impactos (boom) e whooshes nos cortes
    it = tt(0.9)
    boom = np.sin(2 * np.pi * (38 + 60 * np.exp(-it * 9)) * it) * np.exp(-it * 4) * 0.9
    for ti, amt in impacts:
        add(boom, ti, 0.5 * amt)
        add(clap, ti, 0.6 * amt)
    wt = tt(0.25)
    for tc in cuts:
        nz = rng.standard_normal(len(wt))
        nz = np.convolve(nz, np.ones(5) / 5, "same")
        env = np.sin(np.pi * wt / wt[-1]) ** 2
        add(nz * env * 0.35, tc - 0.2)
    fade = np.ones(n); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
    out = np.tanh(out * 1.3) * 0.9 * fade
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())

def end_card(t0, t1, cta="EBOOK GRÁTIS NO LINK DA BIO"):
    logo = LOGO.resize((600, int(600 * LOGO.height / LOGO.width)), Image.LANCZOS)
    return [
        dict(kind="img", im=logo, t0=t0 + 0.02, y=640),
        dict(kind="pop", text=cta, font=ANTON, size=92, t0=t0 + b(1), y=1000),
        dict(kind="box", x0=110, x1=970, y=1160, h=130, t0=t0 + b(2), color=BLUE),
        dict(kind="pop", text="vpzredacoes.com.br", font=INTER_BL, size=74, t0=t0 + b(2) + 0.05, y=1160),
        dict(kind="pop", text="@vazpazredacoes", font=INTER_B, size=60, color=MUTED, t0=t0 + b(3), y=1300),
        dict(kind="pop", text="correção de redação grátis", font=INTER_SB, size=50, color=MUTED, t0=t0 + b(4), y=1400),
    ]

def run(clips, total, out_name, impacts, cuts, check=None):
    tmpdir = f"/tmp/reel_{out_name}"
    os.makedirs(tmpdir, exist_ok=True)
    if check:
        for t in check:
            render_frame(clips, t, impacts, cuts).save(f"{tmpdir}/check_{t:05.2f}.png")
        print(tmpdir)
        return
    n = int(round(total * FPS))
    mute = f"{tmpdir}/mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", mute], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(render_frame(clips, i / FPS, impacts, cuts).tobytes())
    p.stdin.close(); p.wait()
    wav = f"{tmpdir}/musica.wav"
    music(total, impacts, cuts, wav)
    os.makedirs(f"{REPO}/reels", exist_ok=True)
    final = f"{REPO}/reels/{out_name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mute, "-i", wav, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", final], check=True)
    print(final)

def auto_events(clips):
    impacts = sorted({(c["t0"], c.get("impact", 1.0)) for c in clips if c["kind"] == "slam"})
    return impacts
