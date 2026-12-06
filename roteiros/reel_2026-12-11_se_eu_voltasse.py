"""Estilo CADERNO (caderno noturno + lo-fi 86). Reel 11/12: "Se eu voltasse pros 560, faria isso" (4 lições, história real)."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("caderno")
from reel_v2 import *

C = []
e = b(5) - 0.1
C += [
    dict(kind="pop", text="se eu voltasse pros", font=INTER_BL, size=64, color=MUTED, t0=0.0, t1=e, y=520),
    dict(kind="slam", text="560", size=360, color=BLUE, t0=b(0.5), t1=e, y=760, impact=1.4),
    dict(kind="slam", text="EU FARIA ISSO:", size=130, t0=b(1.75), t1=e, y=1030, impact=1.0),
    dict(kind="pop", text="(o que eu queria ter sabido antes)", font=INTER_SB, size=46, color=MUTED, t0=b(3), t1=e, y=1160),
]
itens = [
    ("1", "ESCREVER COM CORREÇÃO", "redação sem correção é treino no escuro."),
    ("2", "GUARDAR OS ERROS", "erro anotado é erro que não se repete."),
    ("3", "ESTUDAR APROFUNDAMENTO CEDO", "citar não basta: explique e ligue ao argumento."),
    ("4", "COMPARAR REDAÇÕES", "a sua de antes × a de agora."),
]
CUTS = [b(5)]
for k, (n, tit, sub) in enumerate(itens):
    s = b(5 + 6 * k); e = b(11 + 6 * k) - 0.1
    CUTS.append(s)
    C += [
        dict(kind="slam", text=n, size=300, color=BLUE, t0=s, t1=e, y=560, impact=1.2),
        dict(kind="slam", text=tit, size=110, t0=s + b(0.75), t1=e, y=820, impact=0.9),
        dict(kind="pop", text=sub, font=INTER_B, size=50, color=MUTED, t0=s + b(2), t1=e, y=980, maxw=960),
    ]
s = b(29); e = b(34) - 0.1
CUTS.append(s)
C += [
    dict(kind="pop", text="nada disso é talento.", font=INTER_BL, size=66, t0=s, t1=e, y=640),
    dict(kind="slam", text="É MÉTODO.", size=200, color=BLUE, t0=s + b(1), t1=e, y=860, impact=1.5),
    dict(kind="pop", text="salva pra começar 2027 do jeito certo", font=INTER_B, size=50, color=MUTED, t0=s + b(2.5), t1=e, y=1060),
]
s = b(34)
CUTS.append(s)
C += end_card(s, None, "EBOOK “DO 560 AO 940” GRÁTIS")
TOTAL = b(41)
IMPACTS = auto_events(C)
NAME = "2026-12-11-se-eu-voltasse-pros-560"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
