"""Reel 30/11: 'Tirei 940 no ENEM citando um filme da Pixar'. Fatos do ebook Do 560 ao 940."""
import sys
from reel_v2 import *

def span(txt, fnt, size, cx=W / 2, pad=-10):
    w = text_img(txt, fnt, size, WHITE).size[0]
    return cx - w / 2 - pad, cx + w / 2 + pad

C = []
# HOOK 0 - b6
C += [
    dict(kind="slam", text="TIREI 940", size=270, t0=0.0, t1=b(6) - 0.12, y=720, impact=1.3),
    dict(kind="slam", text="NO ENEM", size=180, color=BLUE, t0=b(1), t1=b(6) - 0.12, y=960),
    dict(kind="box", x0=120, x1=960, y=1150, h=120, t0=b(2), t1=b(6) - 0.12, color=WHITE),
    dict(kind="pop", text="citando um filme da Pixar", font=INTER_BL, size=64, color=NAVY, t0=b(2) + 0.05, t1=b(6) - 0.12, y=1150),
    dict(kind="pop", text="(e mais 2 repertórios)", font=INTER_SB, size=52, color=MUTED, t0=b(4), t1=b(6) - 0.12, y=1290),
]
# CONTEXTO b6 - b12
s = b(6)
C += [
    dict(kind="pop", text="ENEM 2025 · tema sobre IDOSOS", font=INTER_B, size=56, t0=s, t1=b(12) - 0.12, y=560),
    dict(kind="pop", text="ano anterior: 560", font=INTER_SB, size=58, color=MUTED, t0=s + b(0.5), t1=b(12) - 0.12, y=700),
    dict(kind="counter", a=560, b=940, dur=1.3, size=430, t0=s + b(1), t1=b(12) - 0.12, y=1020),
    dict(kind="slam", text="+380 PONTOS", size=120, color=WHITE, t0=s + b(4), t1=b(12) - 0.12, y=1330, impact=1.2),
]
# REPERTORIO 1: 7 YEARS  b12 - b20
s = b(12); e = b(20) - 0.12
C += [
    dict(kind="slam", text="1", size=300, color=BLUE, t0=s, t1=e, y=560, impact=0.8),
    dict(kind="slam", text="“7 YEARS”", size=200, t0=s + b(1), t1=e, y=860, impact=1.0),
    dict(kind="pop", text="música de Lukas Graham", font=INTER_SB, size=56, color=MUTED, t0=s + b(2), t1=e, y=1040),
    dict(kind="pop", text="na introdução: a vida da", font=INTER_B, size=60, t0=s + b(3), t1=e, y=1230),
    dict(kind="pop", text="infância até a velhice", font=INTER_B, size=60, t0=s + b(3.5), t1=e, y=1310),
    dict(kind="pop", text="→ já abre falando de envelhecer", font=INTER_B, size=54, color=BLUE, t0=s + b(5), t1=e, y=1460),
]
# REPERTORIO 2: TEILHARD b20 - b28
s = b(20); e = b(28) - 0.12
C += [
    dict(kind="slam", text="2", size=300, color=BLUE, t0=s, t1=e, y=560, impact=0.8),
    dict(kind="slam", text="TEILHARD DE CHARDIN", size=150, t0=s + b(1), t1=e, y=860, impact=1.0),
    dict(kind="pop", text="padre e filósofo francês", font=INTER_SB, size=56, color=MUTED, t0=s + b(2), t1=e, y=1020),
    dict(kind="type", text="“a humanidade está em", font=INTER_B, size=62, t0=s + b(3), t1=e, y=1210, cps=40),
    dict(kind="type", text="perpétua evolução”", font=INTER_B, size=62, t0=s + b(4), t1=e, y=1295, cps=40),
    dict(kind="pop", text="→ idosos e a adaptação às mudanças", font=INTER_B, size=50, color=BLUE, t0=s + b(5.5), t1=e, y=1460),
]
# REPERTORIO 3: UP b28 - b36
s = b(28); e = b(36) - 0.12
C += [
    dict(kind="slam", text="3", size=260, color=BLUE, t0=s, t1=e, y=470, impact=0.8),
    dict(kind="slam", text="“UP”", size=440, t0=s + b(1), t1=e, y=900, impact=1.6),
    dict(kind="pop", text="o filme da Pixar", font=INTER_SB, size=58, color=MUTED, t0=s + b(2), t1=e, y=1150),
    dict(kind="pop", text="no 2º argumento: o abandono", font=INTER_B, size=58, t0=s + b(3), t1=e, y=1300),
    dict(kind="pop", text="e a omissão com os idosos", font=INTER_B, size=58, t0=s + b(3.5), t1=e, y=1380),
]
# SEGREDO b36 - b42
s = b(36); e = b(42) - 0.12
x0, x1 = span("1 repertório = 1 argumento", ANTON, 104, pad=-30)
C += [
    dict(kind="slam", text="O SEGREDO?", size=190, t0=s, t1=e, y=720, impact=1.4),
    dict(kind="box", x0=x0, x1=x1, y=960, h=150, t0=s + b(1.5), t1=e, color=BLUE),
    dict(kind="pop", text="1 repertório = 1 argumento", size=104, t0=s + b(1.5) + 0.05, t1=e, y=960),
    dict(kind="pop", text="não foi palavra difícil.", font=INTER_B, size=60, color=MUTED, t0=s + b(3), t1=e, y=1140),
    dict(kind="slam", text="FOI LIGAÇÃO.", size=130, color=BLUE, t0=s + b(4), t1=e, y=1290, impact=1.1),
]
# FINAL b42 - b49
s = b(42)
C += end_card(s, None, "O EBOOK GRÁTIS TÁ NA BIO")
TOTAL = b(49)
CUTS = [b(6), b(12), b(20), b(28), b(36), b(42)]
IMPACTS = auto_events(C)

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, "2026-11-30-940-pixar", IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, "2026-11-30-940-pixar", IMPACTS, CUTS)
