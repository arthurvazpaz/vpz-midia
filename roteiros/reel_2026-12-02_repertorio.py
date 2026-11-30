"""Reel 02/12: 'Esse repertório me custou pontos' (antes e depois).
Estilo CADERNO: folha pautada, caneta vermelha, virada de página, lo-fi 86 BPM.
Fatos do ebook Do 560 ao 940."""
import sys
import reel_v2 as R
from reel_estilos import usar
usar("caderno")
from reel_v2 import *

INK = NAVY
GRAY = (95, 105, 135)

def span(txt, fnt, size, pad=-50):
    w = text_img(txt, fnt, size, INK).size[0]
    return W / 2 - w / 2 - pad, W / 2 + w / 2 + pad

C = []
# HOOK 0 - b4
e = b(4) - 0.12
q1, q2 = "“Nunca julgue um", "livro pela capa”"
x0, x1 = span(q1, INTER_BL, 80, pad=-30)
C += [
    dict(kind="slam", text="ESSE REPERTÓRIO", size=150, color=INK, t0=0.0, t1=e, y=560, impact=1.0),
    dict(kind="slam", text="ME CUSTOU PONTOS", size=140, color=RED, t0=b(0.5), t1=e, y=740, impact=1.3, rot=-2),
    dict(kind="type", text=q1, font=INTER_BL, size=80, color=INK, t0=b(1.25), t1=e, y=1010, cps=34),
    dict(kind="type", text=q2, font=INTER_BL, size=80, color=INK, t0=b(2), t1=e, y=1105, cps=34),
    dict(kind="strike", x0=x0, x1=x1, y=1010, t0=b(3), t1=e, w=14),
    dict(kind="strike", x0=x0 + 40, x1=x1 - 40, y=1105, t0=b(3.25), t1=e, w=14),
]
# CONTEXTO b4 - b8
s = b(4); e = b(8) - 0.12
C += [
    dict(kind="pop", text="ENEM 2024", font=INTER_B, size=60, color=GRAY, t0=s, t1=e, y=520),
    dict(kind="slam", text="560", size=420, color=RED, t0=s + b(0.5), t1=e, y=800, impact=1.4, rot=-3),
    dict(kind="pop", text="tema: imigrantes africanos", font=INTER_B, size=60, color=INK, t0=s + b(1.25), t1=e, y=1090),
    dict(kind="pop", text="eu citei o ditado...", font=INTER_SB, size=62, color=GRAY, t0=s + b(2), t1=e, y=1240),
    dict(kind="slam", text="E PRONTO.", size=150, color=INK, t0=s + b(2.75), t1=e, y=1400, impact=1.0),
]
# O ERRO b8 - b12
s = b(8); e = b(12) - 0.12
x0, x1 = span("CITAR NÃO É USAR", ANTON, 128, pad=-60)
C += [
    dict(kind="slam", text="O ERRO", size=200, color=RED, t0=s, t1=e, y=560, impact=1.1),
    dict(kind="box", x0=x0, x1=x1, y=830, h=180, t0=s + b(1), t1=e, color=BLUE),
    dict(kind="slam", text="CITAR NÃO É USAR", size=128, t0=s + b(1) + 0.04, t1=e, y=830, impact=1.2),
    dict(kind="pop", text="o ditado não explicava", font=INTER_B, size=64, color=INK, t0=s + b(2), t1=e, y=1110),
    dict(kind="pop", text="o meu argumento.", font=INTER_B, size=64, color=INK, t0=s + b(2.5), t1=e, y=1195),
    dict(kind="pop", text="só estava lá pra “ter repertório”", font=INTER_SB, size=52, color=GRAY, t0=s + b(3.25), t1=e, y=1350),
]
# A PERGUNTA b12 - b17
s = b(12); e = b(17) - 0.12
C += [
    dict(kind="pop", text="A PERGUNTA QUE EU FAÇO HOJE:", size=96, color=BLUE, t0=s, t1=e, y=560),
    dict(kind="type", text="“Essa referência está", font=INTER_BL, size=76, color=INK, t0=s + b(0.75), t1=e, y=820, cps=30),
    dict(kind="type", text="me ajudando a explicar", font=INTER_BL, size=76, color=INK, t0=s + b(1.75), t1=e, y=915, cps=30),
    dict(kind="type", text="o meu argumento?”", font=INTER_BL, size=76, color=INK, t0=s + b(2.75), t1=e, y=1010, cps=30),
    dict(kind="slam", text="SE NÃO: TIRA.", size=150, color=RED, t0=s + b(4), t1=e, y=1250, impact=1.3, rot=-3),
]
# ANTES x DEPOIS b17 - b22
s = b(17); e = b(22) - 0.12
C += [
    dict(kind="slam", text="ANTES", size=150, color=RED, t0=s, t1=e, y=520, impact=0.9),
    dict(kind="pop", text="cito  →  sigo em frente", font=INTER_B, size=64, color=INK, t0=s + b(0.75), t1=e, y=680),
    dict(kind="slam", text="DEPOIS", size=150, color=BLUE, t0=s + b(2), t1=e, y=920, impact=1.1),
    dict(kind="pop", text="cito  →  explico a relação", font=INTER_B, size=64, color=INK, t0=s + b(2.75), t1=e, y=1080),
    dict(kind="pop", text="→  volto pro argumento", font=INTER_B, size=64, color=INK, t0=s + b(3.5), t1=e, y=1170),
]
# VIRADA b22 - b25.5
s = b(22); e = b(25.5) - 0.12
C += [
    dict(kind="pop", text="no ENEM seguinte:", font=INTER_B, size=64, color=GRAY, t0=s, t1=e, y=600),
    dict(kind="counter", a=560, b=940, dur=1.3, size=460, color=BLUE, t0=s + b(0.5), t1=e, y=900),
    dict(kind="slam", text="MESMO EU. OUTRO MÉTODO.", size=104, color=INK, t0=s + b(2.5), t1=e, y=1240, impact=1.2),
]
# FINAL b25.5 - b30
s = b(25.5)
logo = LOGO.resize((600, int(600 * LOGO.height / LOGO.width)), Image.LANCZOS)
C += [
    dict(kind="box", x0=230, x1=850, y=640, h=620, t0=s, color=NAVY),
    dict(kind="img", im=logo, t0=s + 0.05, y=640),
    dict(kind="pop", text="SALVA E MANDA PRA UM AMIGO", size=90, color=INK, t0=s + b(0.75), y=1020),
    dict(kind="box", x0=110, x1=970, y=1170, h=130, t0=s + b(1.5), color=BLUE),
    dict(kind="pop", text="vpzredacoes.com.br", font=INTER_BL, size=74, t0=s + b(1.5) + 0.05, y=1170),
    dict(kind="pop", text="@vazpazredacoes", font=INTER_B, size=60, color=INK, t0=s + b(2.25), y=1310),
    dict(kind="pop", text="ebook + correção de redação grátis", font=INTER_SB, size=50, color=GRAY, t0=s + b(3), y=1410),
]
TOTAL = b(30)
CUTS = [b(4), b(8), b(12), b(17), b(22), b(25.5)]
IMPACTS = auto_events(C)
NAME = "2026-12-02-repertorio-custou-pontos"

if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "check":
        run(C, TOTAL, NAME, IMPACTS, CUTS, check=[float(x) for x in sys.argv[2:]])
    else:
        run(C, TOTAL, NAME, IMPACTS, CUTS)
