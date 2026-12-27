"""Kit da semana 28/12/2026–01/01/2027. Reaproveita o motor de kit_2612 (pop, place, encode, áudio)
e acrescenta: fontes variáveis com peso/largura escolhidos (VF), cartão final com fontes por vídeo e
utilidades de câmera. Cada vídeo da semana usa um par tipográfico diferente:
  cidade   -> Montserrat Black + Fira Sans
  detector -> Roboto Condensed Black + Source Sans 3
  um-ano   -> Crimson Text + Gelasio Italic
  mitos    -> Bitter Black + Open Sans
Só paleta da marca: #080F26, #176BFF, branco e tons derivados."""
from kit_2612 import *  # noqa: F401,F403
from kit_2612 import W, H, FPS, SR, NAVY, NAVY2, NAVY3, BLUE, WHITE, MUTED, LIGHT, INK, GF, LOGO, text_block, place, pop

MONT = f"{GF}/montserrat/Montserrat[wght].ttf"
FIRA_B = f"{GF}/firasans/FiraSans-Bold.ttf"
FIRA_M = f"{GF}/firasans/FiraSans-Medium.ttf"
ROBOTO = f"{GF}/roboto/Roboto[wdth,wght].ttf"
SRC3 = f"{GF}/sourcesans3/SourceSans3[wght].ttf"
CRIMSON_B = f"{GF}/crimsontext/CrimsonText-Bold.ttf"
CRIMSON_SB = f"{GF}/crimsontext/CrimsonText-SemiBold.ttf"
GELASIO_I = f"{GF}/gelasio/Gelasio-Italic[wght].ttf"
BITTER = f"{GF}/bitter/Bitter[wght].ttf"
OPENS = f"{GF}/opensans/OpenSans[wdth,wght].ttf"

_vf = {}
def VF(path, size, wght=None, wdth=None):
    """Fonte (variável ou não) com eixo de peso/largura ajustado."""
    k = (path, size, wght, wdth)
    if k in _vf: return _vf[k]
    f = ImageFont.truetype(path, size)
    try:
        axes = f.get_variation_axes()
        vals = []
        for ax in axes:
            nm = ax.get("name", b"")
            nm = nm.decode() if isinstance(nm, bytes) else str(nm)
            v = ax["default"]
            if "eight" in nm and wght is not None: v = wght
            if "idth" in nm and wdth is not None: v = wdth
            vals.append(min(max(v, ax["minimum"]), ax["maximum"]))
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    _vf[k] = f
    return f

def end_card(fr, t, t0, disp, body, cta="EBOOK GRÁTIS + CORREÇÃO NO LINK DA BIO"):
    """Encerramento: logo VPZ + CTA + vpzredacoes.com.br + @vazpazredacoes, nas fontes do vídeo."""
    lg = LOGO.resize((560, int(560 * LOGO.height / LOGO.width)), Image.LANCZOS)
    s, a, dy = pop(t, t0); place(fr, lg, W / 2, 700 + dy, s, a)
    s, a, dy = pop(t, t0 + 0.35)
    place(fr, text_block(cta, disp, WHITE, maxw=900), W / 2, 1040 + dy, s, a)
    s, a, dy = pop(t, t0 + 0.7)
    if a > 0:
        ImageDraw.Draw(fr).rounded_rectangle([140, 1170 + dy, 940, 1300 + dy], 65, fill=BLUE + (int(255 * a),))
    place(fr, text_block("vpzredacoes.com.br", body, WHITE), W / 2, 1235 + dy, s, a)
    s, a, dy = pop(t, t0 + 1.0)
    place(fr, text_block("@vazpazredacoes", body, LIGHT), W / 2, 1380 + dy, s, a)

def lerp(a, b, k): return a + (b - a) * k
def mix(c1, c2, k): return tuple(int(lerp(c1[i], c2[i], k)) for i in range(3))
def zoom_frame(fr, cx, cy, z):
    """Câmera: escala o quadro em torno de (cx, cy) mantendo 1080x1920 (z>=1)."""
    if z <= 1.001: return fr
    w, h = W / z, H / z
    x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return fr.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BILINEAR)
