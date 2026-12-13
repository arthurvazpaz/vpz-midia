"""Estilo LENTE (visor + rack focus, 96 BPM). Reel 18/12: "Eu já fui um 560" (história real, ENEM 2024 → ENEM 2025)."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("lente")
from reel_v2 import *

C = []
e = b(5) - 0.12
C += [
    dict(kind="slam", text="EU JÁ FUI", size=170, t0=0.0, t1=e, y=560, impact=1.2),
    dict(kind="slam", text="UM 560.", size=260, color=BLUE, t0=b(1), t1=e, y=800, impact=1.6),
    dict(kind="pop", text="na redação do ENEM 2024.", font=INTER_BL, size=58, color=MUTED, t0=b(2.5), t1=e, y=1010),
]
s = b(5); e = b(13) - 0.12
CUTS = [s]
C += [
    dict(kind="pop", text="meu repertório era um ditado:", font=INTER_B, size=56, color=MUTED, t0=s, t1=e, y=560),
    dict(kind="slam", text="“NUNCA JULGUE UM", size=120, t0=s + b(1), t1=e, y=720, impact=1.0),
    dict(kind="slam", text="LIVRO PELA CAPA”", size=120, t0=s + b(1.6), t1=e, y=860, impact=1.0),
    dict(kind="pop", text="citado e largado.", font=INTER_BL, size=62, color=WHITE, t0=s + b(3.5), t1=e, y=1040),
    dict(kind="pop", text="sem ligação com o argumento.", font=INTER_BL, size=62, color=BLUE, t0=s + b(4.25), t1=e, y=1130),
]
s = b(13); e = b(21) - 0.12
CUTS.append(s)
C += [
    dict(kind="pop", text="teve dia que eu duvidei de mim.", font=INTER_BL, size=60, t0=s, t1=e, y=640),
    dict(kind="slam", text="MAS EU MUDEI", size=150, t0=s + b(1.5), t1=e, y=840, impact=1.2),
    dict(kind="slam", text="O MÉTODO.", size=150, color=BLUE, t0=s + b(2.25), t1=e, y=1000, impact=1.2),
]
s = b(21); e = b(31) - 0.12
CUTS.append(s)
C += [
    dict(kind="pop", text="ENEM 2025. repertórios:", font=INTER_B, size=56, color=MUTED, t0=s, t1=e, y=520),
    dict(kind="slam", text="“7 YEARS”", size=120, t0=s + b(1), t1=e, y=680, impact=0.9),
    dict(kind="slam", text="O FILME “UP”", size=120, t0=s + b(2), t1=e, y=820, impact=0.9),
    dict(kind="slam", text="TEILHARD DE CHARDIN", size=104, t0=s + b(3), t1=e, y=960, impact=0.9),
    dict(kind="pop", text="cada um LIGADO ao argumento.", font=INTER_BL, size=58, color=BLUE, t0=s + b(5), t1=e, y=1130),
]
s = b(31); e = b(39) - 0.12
CUTS.append(s)
C += [
    dict(kind="pop", text="resultado:", font=INTER_B, size=60, color=MUTED, t0=s, t1=e, y=520),
    dict(kind="counter", a=560, b=940, dur=1.6, size=380, color=BLUE, t0=s + b(0.75), t1=e, y=780),
    dict(kind="pop", text="e aprovado em IA na PUC-Rio.", font=INTER_BL, size=60, t0=s + b(4), t1=e, y=1080),
]
s = b(39); e = b(45) - 0.12
CUTS.append(s)
C += [
    dict(kind="pop", text="se hoje você é um 560,", font=INTER_BL, size=64, t0=s, t1=e, y=660),
    dict(kind="slam", text="DÁ PRA VIRAR.", size=170, color=BLUE, t0=s + b(1.5), t1=e, y=860, impact=1.5),
    dict(kind="pop", text="comenta sua nota de 2025", font=INTER_BL, size=58, color=MUTED, t0=s + b(3), t1=e, y=1060),
    dict(kind="pop", text="que eu te respondo ↓", font=INTER_BL, size=58, color=MUTED, t0=s + b(3.5), t1=e, y=1140),
]
s = b(45)
CUTS.append(s)
C += end_card(s, None, "EBOOK “DO 560 AO 940” GRÁTIS")
TOTAL = b(52)
IMPACTS = auto_events(C)
NAME = "2026-12-18-eu-ja-fui-um-560"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
