"""Estilo PADRAO (grade + eletrônica 128). TikTok 17/12: trend "montando a cesta" → kit do vestibulando 2027."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("padrao")
from reel_v2 import *

C = []
e = b(6) - 0.12
C += [
    dict(kind="pop", text="montando o kit de quem", font=INTER_BL, size=60, color=MUTED, t0=0.0, t1=e, y=560),
    dict(kind="slam", text="QUER 900+", size=200, color=BLUE, t0=b(1), t1=e, y=760, impact=1.4),
    dict(kind="slam", text="NO ENEM 2027", size=130, t0=b(2), t1=e, y=950, impact=1.0),
    dict(kind="pop", text="item por item ↓", font=INTER_B, size=54, color=MUTED, t0=b(3.5), t1=e, y=1110),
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
        dict(kind="pop", text=f"ITEM {k + 1} DE 5", font=INTER_B, size=48, color=BLUE, t0=s, t1=e, y=460),
        dict(kind="slam", text=tit, size=112, t0=s + b(0.5), t1=e, y=640, impact=1.1),
        dict(kind="pop", text=sub, font=INTER_BL, size=50, color=MUTED, t0=s + b(1.5), t1=e, y=800, maxw=1000),
        dict(kind="pop", text="KIT 2027", font=ANTON, size=96, color=WHITE, t0=s, t1=e, y=1370),
    ]
    for j in range(k + 1):  # o kit vai enchendo
        C.append(dict(kind="pop", text="■", font=INTER_BL, size=70, color=BLUE, x=330 + j * 105, t0=s + (b(3) if j == k else 0.02), t1=e, y=1490))
s = b(36); e = b(41) - 0.12
CUTS.append(s)
C += [
    dict(kind="slam", text="KIT FECHADO.", size=170, t0=s, t1=e, y=700, impact=1.4),
    dict(kind="pop", text="manda pro amigo que vai fazer ENEM 2027", font=INTER_BL, size=54, color=BLUE, t0=s + b(1.5), t1=e, y=900, maxw=940),
]
s = b(41)
CUTS.append(s)
C += end_card(s, None, "EBOOK GRÁTIS NO LINK DA BIO")
TOTAL = b(48)
IMPACTS = auto_events(C)
NAME = "2026-12-17-kit-vestibulando-2027"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
