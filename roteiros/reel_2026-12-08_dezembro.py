"""Estilo PADRAO (grade + eletrônica 128). TikTok 08/12: meme "correria de fim de ano" adaptado.
Eu em dezembro: "ano que vem eu começo" -> eu na véspera do ENEM 2027 -> a saída: começar pequeno agora."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("padrao")
from reel_v2 import *

C = []
e = b(6) - 0.1
C += [
    dict(kind="slam", text="EU EM DEZEMBRO:", size=140, t0=0.0, t1=e, y=560, impact=0.9),
    dict(kind="pop", text="“ano que vem eu começo", font=INTER_BL, size=66, t0=b(0.75), t1=e, y=780),
    dict(kind="pop", text="a treinar redação”", font=INTER_BL, size=66, t0=b(1.25), t1=e, y=870),
    dict(kind="pop", text="(férias, Natal, Réveillon, Carnaval...)", font=INTER_SB, size=46, color=MUTED, t0=b(3), t1=e, y=1010),
]
s = b(6); e = b(12) - 0.1
C += [
    dict(kind="slam", text="EU NA VÉSPERA", size=150, t0=s, t1=e, y=560, impact=1.0),
    dict(kind="slam", text="DO ENEM 2027:", size=150, color=BLUE, t0=s + b(0.75), t1=e, y=730, impact=1.1),
    dict(kind="slam", text="0 REDAÇÕES", size=200, t0=s + b(2.5), t1=e, y=1000, impact=1.8, rot=-3),
    dict(kind="slam", text="ESCRITAS.", size=200, t0=s + b(3.25), t1=e, y=1200, impact=1.5, rot=-3),
]
s = b(12); e = b(20) - 0.1
C += [
    dict(kind="pop", text="não precisa virar a chave", font=INTER_B, size=60, color=MUTED, t0=s, t1=e, y=520),
    dict(kind="pop", text="no dia 1º de janeiro.", font=INTER_B, size=60, color=MUTED, t0=s + b(0.5), t1=e, y=600),
    dict(kind="slam", text="1 REDAÇÃO", size=210, color=BLUE, t0=s + b(2), t1=e, y=820, impact=1.3),
    dict(kind="slam", text="POR SEMANA.", size=170, t0=s + b(3), t1=e, y=1010, impact=1.2),
    dict(kind="pop", text="com correção. guardando os erros.", font=INTER_BL, size=54, t0=s + b(5), t1=e, y=1200),
]
s = b(20); e = b(24) - 0.1
C += [
    dict(kind="slam", text="COMEÇA", size=200, t0=s, t1=e, y=740, impact=1.2),
    dict(kind="slam", text="HOJE.", size=260, color=BLUE, t0=s + b(1), t1=e, y=960, impact=1.8),
]
s = b(24)
C += end_card(s, None, "MANDA PRO AMIGO DO “ANO QUE VEM”")
TOTAL = b(31)
CUTS = [b(6), b(12), b(20), b(24)]
IMPACTS = auto_events(C)
NAME = "2026-12-08-dezembro-ano-que-vem"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
