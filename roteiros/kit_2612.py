"""Kit compartilhado dos Reels da semana 21–25/12/2026 (estilos novos: `cronometro` e `chat`).
Tipografia nova p/ variar dos Reels anteriores (Anton/Inter): Archivo Black (display) + DM Sans (texto)
+ Anonymous Pro (dígitos do cronômetro). Só paleta da marca: #080F26, #176BFF, branco e derivados.
Movimento: entra com ease-out (pop curto), sai mais rápido que entra, só posição/escala/opacidade."""
import math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 44100
NAVY = (8, 15, 38); NAVY2 = (16, 28, 66); NAVY3 = (28, 46, 102); BLUE = (23, 107, 255)
WHITE = (255, 255, 255); MUTED = (160, 178, 215); LIGHT = (130, 180, 255); INK = (10, 16, 36)
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
ARCHIVO = f"{GF}/archivoblack/ArchivoBlack-Regular.ttf"
DMSANS = f"{GF}/dmsans/DMSans[opsz,wght].ttf"
MONO = f"{GF}/anonymouspro/AnonymousPro-Bold.ttf"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def _logo():
    im = Image.open(f"{REPO}/marca/logo-vpz.png").convert("RGBA")
    a = np.asarray(im).astype(float)
    a[..., 3] = np.clip((a[..., :3].max(axis=2) - 30) * 6, 0, 255) * (a[..., 3] / 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")
LOGO = _logo()

_f = {}
def F(path, size, wght=None):
    k = (path, size, wght)
    if k not in _f:
        f = ImageFont.truetype(path, size)
        if wght is not None:
            try:
                f.set_variation_by_axes([min(max(size / 4, 9), 40), wght])
            except Exception:
                pass
        _f[k] = f
    return _f[k]

def ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3
def ease_in(x):
    x = min(max(x, 0.0), 1.0); return x ** 2

def wrap(txt, font, maxw):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    out = []
    for para in txt.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= maxw: cur = t
            else:
                if cur: out.append(cur)
                cur = w
        out.append(cur)
    return out

_tc = {}
def text_block(txt, font, color, maxw=940, align="center", lh=1.18, hl=None, hl_color=BLUE):
    """Bloco de texto RGBA. `hl`: lista de palavras a pintar com hl_color."""
    key = (txt, id(font), color, maxw, align, lh, tuple(hl or []), hl_color)
    if key in _tc: return _tc[key]
    lines = wrap(txt, font, maxw)
    asc, desc = font.getmetrics()
    step = int((asc + desc) * lh)
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    wmax = max(int(d0.textlength(l, font=font)) for l in lines) if lines else 1
    im = Image.new("RGBA", (wmax + 24, step * len(lines) + desc + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hls = {h.lower() for h in (hl or [])}
    for i, ln in enumerate(lines):
        lw = d.textlength(ln, font=font)
        x = 12 + (0 if align == "left" else (wmax - lw) / 2 if align == "center" else wmax - lw)
        y = 12 + i * step
        for wd in ln.split(" "):
            c = hl_color if wd.strip(".,:;!?“”\"'").lower() in hls else color
            d.text((x, y), wd, font=font, fill=c)
            x += d.textlength(wd + " ", font=font)
    _tc[key] = im
    return im

def place(fr, im, cx, cy, scale=1.0, alpha=1.0, anchor="center"):
    if alpha <= 0.01 or scale <= 0.01: return
    w, h = im.size
    if abs(scale - 1) > 0.003:
        im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.BILINEAR)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    w2, h2 = im.size
    x = int(cx - w2 / 2) if anchor == "center" else int(cx)
    fr.alpha_composite(im, (x, int(cy - h2 / 2)))

def pop(t, t0, t1=None, dur=0.32, out=0.16):
    """(escala, alpha, dy) de um elemento que entra em t0 (ease-out) e sai em t1 (mais rápido)."""
    if t < t0: return 0, 0, 0
    p = ease_out((t - t0) / dur)
    s, a, dy = 0.86 + 0.14 * p, p, 26 * (1 - p)
    if t1 is not None and t >= t1:
        q = ease_in((t - t1) / out)
        a *= 1 - q; dy -= 40 * q
    return s, a, dy

def end_card(fr, t, t0):
    """Encerramento padrão: logo VPZ + vpzredacoes.com.br + @vazpazredacoes."""
    lg = LOGO.resize((560, int(560 * LOGO.height / LOGO.width)), Image.LANCZOS)
    s, a, dy = pop(t, t0); place(fr, lg, W / 2, 700 + dy, s, a)
    s, a, dy = pop(t, t0 + 0.35)
    place(fr, text_block("EBOOK GRÁTIS + CORREÇÃO NO LINK DA BIO", F(ARCHIVO, 54), WHITE, maxw=900), W / 2, 1040 + dy, s, a)
    s, a, dy = pop(t, t0 + 0.7)
    if a > 0:
        d = ImageDraw.Draw(fr)
        d.rounded_rectangle([140, 1170 + dy, 940, 1300 + dy], 65, fill=BLUE + (int(255 * a),))
    place(fr, text_block("vpzredacoes.com.br", F(DMSANS, 66, 800), WHITE), W / 2, 1235 + dy, s, a)
    s, a, dy = pop(t, t0 + 1.0)
    place(fr, text_block("@vazpazredacoes", F(DMSANS, 58, 700), LIGHT), W / 2, 1380 + dy, s, a)

def encode(frame_fn, total, out_path, wav_path):
    n = int(round(total * FPS))
    mute = out_path + ".mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                          "-pix_fmt", "yuv420p", mute], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mute, "-i", wav_path, "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_path], check=True)
    os.remove(mute)

def write_wav(path, a):
    a = a / max(1e-6, np.abs(a).max()) * 0.89
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def hz(m): return 440 * 2 ** ((m - 69) / 12)
def adder(buf):
    def add(sig, t0, g=1.0):
        i = int(t0 * SR); j = min(len(buf), i + len(sig))
        if j > i >= 0: buf[i:j] += sig[: j - i] * g
    return add
