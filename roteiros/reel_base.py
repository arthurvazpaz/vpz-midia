"""Reel VPZ: 'A introducao que o corretor quer ler, em 3 frases'. 1080x1920, 30 fps."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BPM = 120
BEAT = 60 / BPM
NAVY = (8, 15, 38)
BLUE = (23, 107, 255)
WHITE = (255, 255, 255)
MUTED = (150, 165, 200)
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
INTER_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
LOGO = Image.open("/home/claude/vpz-midia/marca/logo-vpz.png").convert("RGBA")
_a = np.asarray(LOGO).astype(float)
_lum = _a[..., :3].max(axis=2)
_a[..., 3] = np.clip((_lum - 30) * 6, 0, 255)
LOGO = Image.fromarray(_a.astype(np.uint8), "RGBA")
OUT = os.path.dirname(os.path.abspath(__file__))

_fonts = {}
def font(path, size):
    k = (path, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(path, size)
    return _fonts[k]

def ease_out_back(x, s=1.9):
    x = min(max(x, 0), 1) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2

def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def text_img(txt, path, size, color, track=0):
    f = font(path, size)
    l, t, r, b = f.getbbox(txt)
    im = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - l, 10 - t), txt, font=f, fill=color)
    return im

_cache = {}
def cached_text(*a):
    if a not in _cache:
        _cache[a] = text_img(*a)
    return _cache[a]

def paste_pop(frame, im, cx, cy, t, t0, dur=0.28, exit_t=None):
    """Pop in at t0 with overshoot; optional fast exit (slide up + fade) at exit_t."""
    if t < t0:
        return
    p = (t - t0) / dur
    scale = 0.6 + 0.4 * ease_out_back(p) if p < 1 else 1.0
    alpha = ease_out(p * 1.6)
    dy = 0
    if exit_t is not None and t >= exit_t:
        q = ease_out((t - exit_t) / 0.18)
        alpha *= 1 - q
        dy = -60 * q
    if alpha <= 0.01:
        return
    w, h = im.size
    nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
    s = im.resize((nw, nh), Image.LANCZOS) if (nw, nh) != (w, h) else im
    if alpha < 1:
        s = s.copy()
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    frame.alpha_composite(s, (int(cx - nw / 2), int(cy - nh / 2 + dy)))

def background(t):
    fr = Image.new("RGBA", (W, H), NAVY + (255,))
    d = ImageDraw.Draw(fr)
    # notebook lines drifting up slowly
    off = (t * 18) % 96
    for y in np.arange(-off, H, 96):
        d.line([(0, y), (W, y)], fill=(20, 32, 70, 255), width=2)
    d.line([(150, 0), (150, H)], fill=(40, 30, 70, 255), width=2)
    # beat pulse: glow bar at bottom
    ph = (t % BEAT) / BEAT
    k = (1 - ph) ** 3
    bw = int(W * (0.25 + 0.15 * k))
    d.rounded_rectangle([(W - bw) / 2, H - 150, (W + bw) / 2, H - 138], 6, fill=BLUE + (int(120 + 135 * k),))
    return fr

def label(fr, t, active):
    pill = cached_text("REDAÇÃO ENEM", INTER_B, 34, WHITE)
    w, h = pill.size
    x, y = (W - w) // 2, 150
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle([x - 26, y - 14, x + w + 26, y + h + 14], 40, outline=BLUE, width=4)
    fr.alpha_composite(pill, (x, y))
    # progress dots
    for i in range(3):
        cx = W // 2 - 60 + i * 60
        on = i < active
        d.ellipse([cx - 11, 290 - 11, cx + 11, 290 + 11], fill=BLUE if on else (40, 52, 95))

SCENES = [
    ("hook", 0.0, 3.0),
    ("s1", 3.0, 7.0),
    ("s2", 7.0, 11.0),
    ("s3", 11.0, 15.0),
    ("end", 15.0, 18.5),
]
STEPS = {
    "s1": ("1", "CONTEXTUALIZE", ["Abra com um repertório", "ligado ao tema."]),
    "s2": ("2", "APRESENTE O TEMA", ["Mostre o problema usando", "as palavras da proposta."]),
    "s3": ("3", "TESE + 2 ARGUMENTOS", ["Diga o que você defende e", "anuncie os 2 argumentos."]),
}

def draw(name, t, t0, t1):
    fr = background(t)
    ex = t1 - 0.2
    if name == "hook":
        label(fr, t, 0)
        paste_pop(fr, cached_text("PARE DE COMEÇAR", ANTON, 132, WHITE), W / 2, 640, t, t0 + 0.05, exit_t=ex)
        paste_pop(fr, cached_text("SUA REDAÇÃO ASSIM:", ANTON, 108, WHITE), W / 2, 800, t, t0 + 0.5, exit_t=ex)
        q = cached_text("“Desde os primórdios...”", INTER_SB, 78, (255, 90, 90))
        paste_pop(fr, q, W / 2, 1010, t, t0 + 1.0, exit_t=ex)
        if t >= t0 + 1.5 and t < ex + 0.18:
            k = ease_out((t - t0 - 1.5) / 0.25)
            a = 1 - ease_out((t - ex) / 0.18) if t >= ex else 1
            d = ImageDraw.Draw(fr)
            w = q.size[0]
            d.line([(W / 2 - w / 2, 1012), (W / 2 - w / 2 + w * k, 1012)], fill=(255, 90, 90, int(255 * a)), width=10)
        paste_pop(fr, cached_text("faça em 3 frases ↓", INTER_SB, 58, MUTED), W / 2, 1200, t, t0 + 2.0, exit_t=ex)
    elif name in STEPS:
        n, head, body = STEPS[name]
        label(fr, t, int(n))
        paste_pop(fr, cached_text(n, ANTON, 420, BLUE), W / 2, 640, t, t0, exit_t=ex)
        paste_pop(fr, cached_text(head, ANTON, 130 if len(head) < 16 else 112, WHITE), W / 2, 1000, t, t0 + 0.5, exit_t=ex)
        for i, line in enumerate(body):
            paste_pop(fr, cached_text(line, INTER_SB, 60, MUTED), W / 2, 1180 + i * 84, t, t0 + 1.0 + 0.25 * i, exit_t=ex)
    else:
        logo = LOGO.resize((560, int(560 * LOGO.height / LOGO.width)), Image.LANCZOS)
        paste_pop(fr, logo, W / 2, 620, t, t0 + 0.05)
        paste_pop(fr, cached_text("SALVA E TREINA", ANTON, 150, WHITE), W / 2, 1050, t, t0 + 0.5)
        paste_pop(fr, cached_text("na sua próxima redação", INTER_SB, 60, MUTED), W / 2, 1180, t, t0 + 1.0)
        paste_pop(fr, cached_text("vpzredacoes.com.br", INTER_B, 66, WHITE), W / 2, 1360, t, t0 + 1.4)
        paste_pop(fr, cached_text("@vazpazredacoes", INTER_B, 54, BLUE), W / 2, 1460, t, t0 + 1.8)
    return fr

def render_scene(idx, only_frames=None):
    name, t0, t1 = SCENES[idx]
    n = int(round((t1 - t0) * FPS))
    if only_frames is not None:
        for tt in only_frames:
            draw(name, tt, t0, t1).convert("RGB").save(f"{OUT}/check_{name}_{tt:.2f}.png")
        return
    tmp = f"{OUT}/scene{idx}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = t0 + i / FPS
        p.stdin.write(draw(name, t, t0, t1).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/scene{idx}.mp4")

def music(total):
    sr = 44100
    n = int(total * sr)
    t = np.arange(n) / sr
    out = np.zeros(n)
    def add(sig, start):
        i = int(start * sr)
        j = min(n, i + len(sig))
        out[i:j] += sig[: j - i]
    kt = np.arange(int(0.35 * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9) * 0.9
    st = np.arange(int(0.2 * sr)) / sr
    rng = np.random.default_rng(1)
    snare = (rng.standard_normal(len(st)) * 0.5 + np.sin(2 * np.pi * 190 * st) * 0.4) * np.exp(-st * 22) * 0.55
    ht = np.arange(int(0.05 * sr)) / sr
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 90) * 0.12
    roots = [57, 53, 48, 55]  # A F C G (midi)
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    beats = int(total / BEAT)
    for b in range(beats):
        s = b * BEAT
        add(kick, s)
        if b % 2 == 1:
            add(snare, s)
        add(hat, s + BEAT / 2)
        add(hat * 0.6, s)
        bar = (b // 4) % 4
        bt = np.arange(int(BEAT * 0.9 * sr)) / sr
        add(np.sin(2 * np.pi * hz(roots[bar] - 12) * bt) * np.exp(-bt * 3) * 0.35, s)
        if b % 4 == 0:
            ct = np.arange(int(BEAT * 4 * sr)) / sr
            env = np.minimum(1, ct * 8) * np.exp(-ct * 0.6)
            pad = sum(np.sin(2 * np.pi * hz(m) * ct) + 0.3 * np.sin(2 * np.pi * 2 * hz(m) * ct) for m in chords[bar])
            add(pad * env * 0.06, s)
    out = np.tanh(out * 1.2) * 0.85
    pcm = (out * 32767).astype(np.int16)
    import wave
    with wave.open(f"{OUT}/music.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    if sys.argv[1] == "check":
        render_scene(4, [18.0])
    elif sys.argv[1] == "all":
        for i in range(len(SCENES)):
            render_scene(i)
        music(SCENES[-1][2])
        with open(f"{OUT}/list.txt", "w") as f:
            for i in range(len(SCENES)):
                f.write(f"file 'scene{i}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/list.txt",
                        "-c", "copy", f"{OUT}/video_mudo.mp4"], check=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/video_mudo.mp4", "-i", f"{OUT}/music.wav",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                        f"{OUT}/reel_introducao.mp4"], check=True)
