"""Estilo FUNK (pop/glitch, 130 BPM). TikTok 15/12: "Acha o erro" (quiz de conectivo com função errada)."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("funk")
from reel_v2 import *

C = []
e = b(4) - 0.12
C += [
    dict(kind="slam", text="ACHA O ERRO", size=170, t0=0.0, t1=e, y=640, impact=1.3),
    dict(kind="pop", text="só tem 1. você tem 3 segundos.", font=INTER_BL, size=58, color=MUTED, t0=b(1), t1=e, y=830),
]
rounds = [
    ("A internet aproxima as pessoas.", "No entanto, ela facilita o acesso à informação.",
     "NO ENTANTO", "é OPOSIÇÃO.", "mas a frase SOMA uma ideia.", "use: Além disso / Ademais"),
    ("Muitos idosos vivem sozinhos.", "Portanto, as famílias têm rotinas cada vez mais corridas.",
     "PORTANTO", "é CONCLUSÃO.", "mas a frase explica a CAUSA.", "use: Isso ocorre porque"),
]
CUTS = [b(4)]
for k, (f1, f2, con, func, mas, use) in enumerate(rounds):
    s = b(4 + 20 * k); e = b(14 + 20 * k) - 0.12
    CUTS.append(s)
    C += [
        dict(kind="pop", text=f"RODADA {k + 1}", size=90, color=BLUE, t0=s, t1=e, y=470),
        dict(kind="type", text=f1, font=INTER_B, size=60, t0=s + b(0.5), t1=e, y=660, maxw=960, cps=40),
        dict(kind="type", text=f2, font=INTER_B, size=60, t0=s + b(2.5), t1=e, y=820, maxw=960, cps=40),
    ]
    for j, n in enumerate("321"):
        C.append(dict(kind="slam", text=n, size=260, color=BLUE, t0=s + b(6 + 1.3 * j), t1=s + b(7.2 + 1.3 * j), y=1200, impact=0.7))
    s2 = b(14 + 20 * k); e2 = b(24 + 20 * k) - 0.12
    CUTS.append(s2)
    C += [
        dict(kind="slam", text=con, size=170, color=BLUE, t0=s2, t1=e2, y=560, impact=1.4),
        dict(kind="slam", text=func, size=120, t0=s2 + b(1), t1=e2, y=740, impact=0.9),
        dict(kind="pop", text=mas, font=INTER_BL, size=60, color=MUTED, t0=s2 + b(2.5), t1=e2, y=900),
        dict(kind="box", x0=110, x1=970, y=1080, h=120, t0=s2 + b(4.5), t1=e2, color=BLUE),
        dict(kind="pop", text=use, font=INTER_BL, size=62, t0=s2 + b(4.5) + 0.05, t1=e2, y=1080),
    ]
s = b(44); e = b(50) - 0.12
CUTS.append(s)
C += [
    dict(kind="pop", text="conectivo não é enfeite.", font=INTER_BL, size=66, color=MUTED, t0=s, t1=e, y=640),
    dict(kind="slam", text="ELE TEM FUNÇÃO.", size=160, t0=s + b(1), t1=e, y=840, impact=1.5),
    dict(kind="pop", text="quantas você acertou? comenta ↓", font=INTER_B, size=54, color=BLUE, t0=s + b(3), t1=e, y=1040),
]
s = b(50)
CUTS.append(s)
C += end_card(s, None, "SEGUE PRA RODADA 3")
TOTAL = b(57)
IMPACTS = auto_events(C)
NAME = "2026-12-15-acha-o-erro-conectivo"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
