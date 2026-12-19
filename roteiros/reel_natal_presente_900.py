"""Estilo PADRAO + NATAL (neve + sinos, 128 BPM). Versão de Natal do kit: "O presente de Natal de quem quer 900+".
Trilha 100% gerada aqui: batida padrão + melodia de "Jingle Bells" (domínio público, 1857) em sinos sintetizados."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("padrao")
from reel_v2 import *
import wave as _wave

_bg = R.background
_rng = np.random.default_rng(25)
_FLAKES = [(_rng.uniform(0, W), _rng.uniform(0, H), _rng.uniform(3, 9), _rng.uniform(40, 120), _rng.uniform(0, 6)) for _ in range(70)]
def bg_natal(t, flashes):
    fr = _bg(t, flashes)
    d = ImageDraw.Draw(fr)
    for x, y, r, v, ph in _FLAKES:  # neve caindo (branco translúcido, dentro da paleta)
        yy = (y + v * t) % (H + 40) - 20
        xx = x + 18 * math.sin(t * 0.8 + ph)
        d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(255, 255, 255, int(70 + r * 12)))
    return fr
R.background = bg_natal

_music = R.music
def music_natal(total, impacts, cuts, path, drop=None):
    _music(total, impacts, cuts, path, drop)
    with _wave.open(path, "rb") as w:
        sr = w.getframerate(); ch = w.getnchannels()
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    a = a.reshape(-1, ch).mean(axis=1) if ch > 1 else a.copy()
    n = len(a); out = a * 0.75
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    E, F, G, C, D = 76, 77, 79, 72, 74
    mel = [(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(C,1.5),(D,.5),(E,4),
           (F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(D,1),(D,1),(E,1),(D,2),(G,2)]
    t0 = b(6); k = 0
    while t0 < total - 2:
        nota, dur = mel[k % len(mel)]
        tt = np.arange(int(1.2 * sr)) / sr
        f = hz(nota)
        sino = (np.sin(2*np.pi*f*tt) + 0.5*np.sin(2*np.pi*2.76*f*tt)*np.exp(-tt*9) + 0.25*np.sin(2*np.pi*5.4*f*tt)*np.exp(-tt*14)) * np.exp(-tt*3.2) * 0.16
        i = int(t0 * sr); j = min(n, i + len(sino))
        if j > i: out[i:j] += sino[: j - i]
        t0 += b(dur); k += 1
    rng = np.random.default_rng(3)  # guizos nas colcheias
    st = np.arange(int(0.06 * sr)) / sr
    for q in range(int(total / b(0.5))):
        hit = rng.standard_normal(len(st)) * np.exp(-st * 70) * (0.05 if q % 2 else 0.03)
        hit = np.diff(np.concatenate([[0], hit]))
        i = int(q * b(0.5) * sr); j = min(n, i + len(hit))
        if j > i: out[i:j] += hit[: j - i]
    out = out / max(1e-6, np.abs(out).max()) * 0.9
    with _wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())
R.music = music_natal

C = []
e = b(6) - 0.12
C += [
    dict(kind="pop", text="o presente de Natal de quem", font=INTER_BL, size=60, color=MUTED, t0=0.0, t1=e, y=560),
    dict(kind="slam", text="QUER 900+", size=200, color=BLUE, t0=b(1), t1=e, y=760, impact=1.4),
    dict(kind="slam", text="NO ENEM 2027", size=130, t0=b(2), t1=e, y=950, impact=1.0),
    dict(kind="pop", text="abre comigo ↓", font=INTER_B, size=54, color=MUTED, t0=b(3.5), t1=e, y=1110),
]
itens = [
    ("CADERNO DE ERROS", "cada erro anotado vira uma regra sua."),
    ("1 REDAÇÃO POR SEMANA", "constância ganha de maratona em outubro."),
    ("CORREÇÃO DE VERDADE", "sem feedback, você repete o mesmo erro."),
    ("REPERTÓRIO COM O PORQUÊ", "anote como ele se liga ao tema."),
    ("EBOOK “DO 560 AO 940”", "o caminho que eu fiz. grátis no link da bio."),
]
CUTS = [b(6)]
for k, (tit, sub) in enumerate(itens):
    s = b(6 + 6 * k); e = b(12 + 6 * k) - 0.12
    CUTS.append(s)
    C += [
        dict(kind="bar", rect=[140, 1180, 940, 1560], r=40, color=BLUE, w=8, t0=s, t1=e, y=0),
        dict(kind="pop", text=f"PRESENTE {k + 1} DE 5", font=INTER_B, size=48, color=BLUE, t0=s, t1=e, y=460),
        dict(kind="slam", text=tit, size=112, t0=s + b(0.5), t1=e, y=640, impact=1.1),
        dict(kind="pop", text=sub, font=INTER_BL, size=50, color=MUTED, t0=s + b(1.5), t1=e, y=800, maxw=1000),
        dict(kind="pop", text="PRESENTE 2027", font=ANTON, size=90, color=WHITE, t0=s, t1=e, y=1370),
    ]
    for j in range(k + 1):  # o kit vai enchendo
        C.append(dict(kind="pop", text="■", font=INTER_BL, size=70, color=BLUE, x=330 + j * 105, t0=s + (b(3) if j == k else 0.02), t1=e, y=1490))
s = b(36); e = b(41) - 0.12
CUTS.append(s)
C += [
    dict(kind="slam", text="FELIZ NATAL.", size=170, t0=s, t1=e, y=700, impact=1.4),
    dict(kind="pop", text="manda de presente pro amigo que vai fazer ENEM 2027", font=INTER_BL, size=54, color=BLUE, t0=s + b(1.5), t1=e, y=900, maxw=940),
]
s = b(41)
CUTS.append(s)
C += end_card(s, None, "EBOOK GRÁTIS NO LINK DA BIO")
TOTAL = b(48)
IMPACTS = auto_events(C)
NAME = "2026-12-natal-presente-900"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
