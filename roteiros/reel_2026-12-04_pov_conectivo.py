"""Estilo FUNK (pop/glitch, 130 BPM). Reel 04/12: 'POV: o corretor lendo Além disso pela 5ª vez' (humor) + conectivos por função."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("funk")
from reel_v2 import *

C = []
# HOOK 0 - b4
e = b(4) - 0.12
C += [
    dict(kind="pop", text="POV:", size=150, color=BLUE, t0=0.0, t1=e, y=520),
    dict(kind="slam", text="VOCÊ É O CORRETOR", size=130, t0=b(0.5), t1=e, y=700, impact=1.1),
    dict(kind="pop", text="e chega o 5º “Além disso”", font=INTER_BL, size=64, t0=b(1.5), t1=e, y=880),
    dict(kind="pop", text="do mesmo parágrafo", font=INTER_BL, size=64, t0=b(2), t1=e, y=965),
]
# A REDACAO: linhas "Além disso" empilhando com contador, cada vez mais tremido  b4 - b16
s = b(4); e = b(16) - 0.12
lines = ["Além disso, a sociedade...", "Além disso, o governo...", "Além disso, a escola...",
         "Além disso, a mídia...", "Além disso, além disso..."]
for i, ln in enumerate(lines):
    t = s + b(2 * i)
    C.append(dict(kind="slam", text=ln, font=INTER_B, size=68, color=WHITE if i < 4 else BLUE,
                  t0=t, t1=e, y=560 + i * 130, impact=0.5 + 0.35 * i))
    C.append(dict(kind="slam", text=f"{i + 1}x", size=120, color=BLUE, x=W - 130, t0=t + 0.05, t1=t + b(2) - 0.12 if i < 4 else e,
                  y=1230, impact=0.0))
C += [dict(kind="slam", text="CHEGA.", size=260, color=WHITE, t0=b(14), t1=e, y=1440, impact=2.2, rot=-4)]
# A DICA b16 - b20
s = b(16); e = b(20) - 0.12
C += [
    dict(kind="pop", text="o conectivo não é o problema.", font=INTER_B, size=60, color=MUTED, t0=s, t1=e, y=620),
    dict(kind="slam", text="REPETIR É.", size=220, t0=s + b(1), t1=e, y=820, impact=1.4),
    dict(kind="pop", text="troque pela FUNÇÃO ↓", font=INTER_BL, size=70, color=BLUE, t0=s + b(2.5), t1=e, y=1060),
]
# FUNCOES b20 - b36 (4 blocos de 4 batidas)
blocks = [("ADIÇÃO", ["Ademais", "Também", "Somado a isso"]),
          ("OPOSIÇÃO", ["No entanto", "Contudo", "Entretanto"]),
          ("CAUSA", ["Isso ocorre porque", "Visto que", "Uma vez que"]),
          ("CONCLUSÃO", ["Portanto", "Dessa forma", "Logo"])]
for k, (title, words) in enumerate(blocks):
    s = b(20 + 4 * k); e = b(24 + 4 * k) - 0.12
    C.append(dict(kind="slam", text=title, size=190, color=BLUE, t0=s, t1=e, y=600, impact=1.0))
    for j, w in enumerate(words):
        C.append(dict(kind="pop", text=w, font=INTER_BL, size=74, t0=s + b(1 + j * 0.75), t1=e, y=840 + j * 120))
# REGRA b36 - b41
s = b(36); e = b(41) - 0.12
C += [
    dict(kind="pop", text="REGRA DE OURO:", size=110, color=BLUE, t0=s, t1=e, y=620),
    dict(kind="slam", text="NÃO REPITA", size=190, t0=s + b(1), t1=e, y=820, impact=1.1),
    dict(kind="slam", text="O MESMO CONECTIVO", size=130, t0=s + b(1.75), t1=e, y=990, impact=1.1),
    dict(kind="pop", text="no mesmo parágrafo", font=INTER_SB, size=52, color=MUTED, t0=s + b(3), t1=e, y=1140),
]
s = b(41)
C += end_card(s, None, "MANDA PRO AMIGO DO “ALÉM DISSO”")
TOTAL = b(48)
CUTS = [b(4), b(16), b(20), b(24), b(28), b(32), b(36), b(41)]
IMPACTS = auto_events(C)
NAME = "2026-12-04-pov-alem-disso"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
