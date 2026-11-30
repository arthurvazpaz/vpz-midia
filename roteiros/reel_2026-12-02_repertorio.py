"""Reel 02/12: 'Esse repertório me custou pontos' (antes e depois). Fatos do ebook Do 560 ao 940."""
import sys
from reel_v2 import *

def span(txt, fnt, size, pad=-14):
    w = text_img(txt, fnt, size, WHITE).size[0]
    return W / 2 - w / 2 - pad, W / 2 + w / 2 + pad

C = []
# HOOK 0 - b6
e = b(6) - 0.12
q1, q2 = "“Nunca julgue um", "livro pela capa”"
x0, x1 = span(q1, INTER_BL, 80)
C += [
    dict(kind="slam", text="ESSE REPERTÓRIO", size=150, t0=0.0, t1=e, y=560, impact=1.2),
    dict(kind="slam", text="ME CUSTOU PONTOS", size=140, color=RED, t0=b(1), t1=e, y=740, impact=1.4),
    dict(kind="type", text=q1, font=INTER_BL, size=80, t0=b(2), t1=e, y=1000, cps=30),
    dict(kind="type", text=q2, font=INTER_BL, size=80, t0=b(3), t1=e, y=1100, cps=30),
    dict(kind="strike", x0=x0, x1=x1, y=1000, t0=b(4.5), t1=e, w=16),
    dict(kind="strike", x0=x0 + 40, x1=x1 - 40, y=1100, t0=b(4.75), t1=e, w=16),
]
# CONTEXTO b6 - b12
s = b(6); e = b(12) - 0.12
C += [
    dict(kind="pop", text="ENEM 2024", font=INTER_B, size=60, color=MUTED, t0=s, t1=e, y=520),
    dict(kind="slam", text="560", size=420, color=RED, t0=s + b(0.5), t1=e, y=800, impact=1.5),
    dict(kind="pop", text="tema: imigrantes africanos", font=INTER_B, size=60, t0=s + b(2), t1=e, y=1090),
    dict(kind="pop", text="eu citei o ditado...", font=INTER_SB, size=62, color=MUTED, t0=s + b(3), t1=e, y=1240),
    dict(kind="slam", text="E PRONTO.", size=150, t0=s + b(4), t1=e, y=1400, impact=1.0),
]
# O ERRO b12 - b20
s = b(12); e = b(20) - 0.12
x0, x1 = span("CITAR NÃO É USAR", ANTON, 128, pad=-60)
C += [
    dict(kind="slam", text="O ERRO", size=200, color=RED, t0=s, t1=e, y=560, impact=1.2),
    dict(kind="box", x0=x0, x1=x1, y=830, h=180, t0=s + b(1.5), t1=e, color=BLUE),
    dict(kind="slam", text="CITAR NÃO É USAR", size=128, t0=s + b(1.5) + 0.04, t1=e, y=830, impact=1.3),
    dict(kind="pop", text="o ditado não explicava", font=INTER_B, size=64, t0=s + b(3.5), t1=e, y=1120),
    dict(kind="pop", text="o meu argumento.", font=INTER_B, size=64, t0=s + b(4), t1=e, y=1205),
    dict(kind="pop", text="só estava lá pra “ter repertório”", font=INTER_SB, size=52, color=MUTED, t0=s + b(5.5), t1=e, y=1360),
]
# A PERGUNTA b20 - b28
s = b(20); e = b(28) - 0.12
C += [
    dict(kind="pop", text="A PERGUNTA QUE EU FAÇO HOJE:", size=96, color=BLUE, t0=s, t1=e, y=560),
    dict(kind="type", text="“Essa referência está", font=INTER_BL, size=76, t0=s + b(1), t1=e, y=820, cps=34),
    dict(kind="type", text="me ajudando a explicar", font=INTER_BL, size=76, t0=s + b(2.2), t1=e, y=915, cps=34),
    dict(kind="type", text="o meu argumento?”", font=INTER_BL, size=76, t0=s + b(3.4), t1=e, y=1010, cps=34),
    dict(kind="slam", text="SE NÃO: TIRA.", size=150, color=RED, t0=s + b(5.5), t1=e, y=1250, impact=1.3),
]
# ANTES x DEPOIS b28 - b36
s = b(28); e = b(36) - 0.12
C += [
    dict(kind="slam", text="ANTES", size=150, color=RED, x=W / 2, t0=s, t1=e, y=520, impact=1.0),
    dict(kind="pop", text="cito  →  sigo em frente", font=INTER_B, size=64, t0=s + b(1), t1=e, y=680),
    dict(kind="slam", text="DEPOIS", size=150, color=BLUE, t0=s + b(3), t1=e, y=920, impact=1.2),
    dict(kind="pop", text="cito  →  explico a relação", font=INTER_B, size=64, t0=s + b(4), t1=e, y=1080),
    dict(kind="pop", text="→  volto pro argumento", font=INTER_B, size=64, t0=s + b(5), t1=e, y=1170),
]
# VIRADA b36 - b42
s = b(36); e = b(42) - 0.12
C += [
    dict(kind="pop", text="no ENEM seguinte:", font=INTER_B, size=64, color=MUTED, t0=s, t1=e, y=600),
    dict(kind="counter", a=560, b=940, dur=1.4, size=460, t0=s + b(0.5), t1=e, y=900),
    dict(kind="slam", text="MESMO EU. OUTRO MÉTODO.", size=104, t0=s + b(4), t1=e, y=1240, impact=1.3),
]
s = b(42)
C += end_card(s, None, "SALVA E MANDA PRA UM AMIGO")
TOTAL = b(49)
CUTS = [b(6), b(12), b(20), b(28), b(36), b(42)]
IMPACTS = auto_events(C)
NAME = "2026-12-02-repertorio-custou-pontos"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
