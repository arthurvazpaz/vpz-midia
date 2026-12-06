"""Estilo LENTE (visor de câmera, trap 96 BPM). Reel 07/12: trend "Wait, let me wipe the lens" adaptada.
Gancho: "SUA REDAÇÃO TÁ EMBAÇADA" -> parágrafo rebuscado desfocado -> pano limpa -> versão clara.
Tema: palavra difícil não é nota alta (Do 560 ao 940 sem decorar palavra difícil)."""
import sys
from PIL import ImageFilter
import reel_v2 as R
import reel_estilos as E
E.usar("lente")
from reel_v2 import *

REBUSCADO = "Hodiernamente, outrossim, urge salientar que a hodierna conjuntura hodierna perpassa a égide da sociedade."
CLARO = "Hoje, muitos idosos vivem sozinhos porque a rotina da família não inclui tempo para eles."

def wrap(txt, size, maxw=900, path=INTER_B):
    f = font(path, size); lines, cur = [], ""
    for w in txt.split():
        tst = (cur + " " + w).strip()
        if f.getlength(tst) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = tst
    return lines + [cur]

def para(txt, size, maxw=900, color=WHITE):
    ims = [text_img(l, INTER_B, size, color, 2000) for l in wrap(txt, size, maxw)]
    gap = int(size * 0.18)
    h = sum(i.size[1] for i in ims) - gap * (len(ims) - 1)
    out = Image.new("RGBA", (max(i.size[0] for i in ims), h), (0, 0, 0, 0)); y = 0
    for i in ims:
        out.alpha_composite(i, ((out.size[0] - i.size[0]) // 2, y)); y += i.size[1] - gap
    return out

def blurred(txt, size, r):
    im = para(txt, size)
    pad = Image.new("RGBA", (im.size[0] + 80, im.size[1] + 80), (0, 0, 0, 0))
    pad.alpha_composite(im, (40, 40))
    return pad.filter(ImageFilter.GaussianBlur(r))

WIPE = b(6)
E.WIPES[:] = [WIPE]
C = []
# GANCHO b0-b6: texto embaçado já no 1º frame
e = WIPE - 0.02
C += [
    dict(kind="slam", text="SUA REDAÇÃO", size=150, t0=0.0, t1=e, y=430, impact=0.8),
    dict(kind="slam", text="TÁ EMBAÇADA", size=150, color=BLUE, t0=b(0.75), t1=e, y=590, impact=1.0),
    dict(kind="img", im=blurred(REBUSCADO, 66, 9), t0=0.0, t1=e, y=930, dur=0.2),
    dict(kind="pop", text="pera, deixa eu limpar a lente", font=INTER_BL, size=58, color=MUTED, t0=b(3.5), t1=e, y=1300),
]
# LIMPOU b6-b13: parágrafo nítido + riscos
s = WIPE; e = b(13) - 0.1
C += [
    dict(kind="pop", text="o que o corretor leu:", font=INTER_B, size=54, color=MUTED, t0=s, t1=e, y=470),
    dict(kind="img", im=para(REBUSCADO, 66), t0=s, t1=e, y=800, dur=0.15),
    dict(kind="slam", text="NINGUÉM", size=170, color=BLUE, t0=s + b(3), t1=e, y=1230, impact=1.2, rot=-3),
    dict(kind="slam", text="FALA ASSIM.", size=170, color=BLUE, t0=s + b(3.75), t1=e, y=1400, impact=1.3, rot=-3),
]
# VERSAO CLARA b13-b19
s = b(13); e = b(19) - 0.1
C += [
    dict(kind="slam", text="VERSÃO CLARA:", size=140, t0=s, t1=e, y=520, impact=1.0),
    dict(kind="box", x0=70, x1=1010, y=840, h=400, t0=s + b(1), t1=e, color=(16, 32, 80)),
] + [dict(kind="type", text=ln, font=INTER_B, size=60, t0=s + b(1.25) + i * 0.75, t1=e, y=760 + i * 82, maxw=2000, cps=34)
      for i, ln in enumerate(wrap(CLARO, 60, 820))] + [
    dict(kind="pop", text="dá pra entender de primeira.", font=INTER_BL, size=58, color=BLUE, t0=s + b(4.5), t1=e, y=1160),
]
# VIRADA b19-b25
s = b(19); e = b(25) - 0.1
C += [
    dict(kind="slam", text="PALAVRA DIFÍCIL", size=150, t0=s, t1=e, y=600, impact=1.1),
    dict(kind="slam", text="NÃO É NOTA ALTA", size=140, color=BLUE, t0=s + b(1), t1=e, y=780, impact=1.4),
    dict(kind="pop", text="o corretor quer entender a sua ideia,", font=INTER_B, size=54, color=MUTED, t0=s + b(2.5), t1=e, y=1010),
    dict(kind="pop", text="não decifrar um enigma.", font=INTER_B, size=54, color=MUTED, t0=s + b(3), t1=e, y=1090),
]
# PROVA PESSOAL b25-b31
s = b(25); e = b(31) - 0.1
C += [
    dict(kind="counter", a=560, b=940, dur=1.6, size=340, t0=s, t1=e, y=640),
    dict(kind="pop", text="sem decorar nenhuma palavra difícil.", font=INTER_BL, size=56, t0=s + b(2.5), t1=e, y=930),
    dict(kind="slam", text="EU ESCREVI CLARO.", size=130, color=BLUE, t0=s + b(3.75), t1=e, y=1110, impact=1.3),
]
# TESTE b31-b35
s = b(31); e = b(35) - 0.1
C += [
    dict(kind="pop", text="TESTE RÁPIDO:", size=110, color=BLUE, t0=s, t1=e, y=600),
    dict(kind="pop", text="leia sua frase em voz alta.", font=INTER_BL, size=62, t0=s + b(0.75), t1=e, y=800),
    dict(kind="slam", text="TRAVOU? REESCREVA.", size=120, t0=s + b(2), t1=e, y=1000, impact=1.1),
]
s = b(35)
C += end_card(s, None, "EBOOK GRÁTIS NO LINK DA BIO")
TOTAL = b(42)
CUTS = [WIPE, b(13), b(19), b(25), b(31), b(35)]
IMPACTS = auto_events(C)
NAME = "2026-12-07-limpa-a-lente"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
