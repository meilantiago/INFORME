"""Circuito de la electrónica del eje (Desarrollo experimental).

Pines según firmware/src/hw_config.h (rama Firmware-para-usuarios) y el cuaderno (21/8):
AIN1→GP2, AIN2→GP3, PWMA→GP4, BIN1→GP5, BIN2→GP6, PWMB→GP7, STBY→GP8; SPI0 del MT6835 en
CSN→GP17, SCK→GP18, MOSI→GP19, MISO→GP20. El PWM va en AIN/BIN (decaimiento lento) y PWMA/PWMB
quedan fijos en alto. Motor con fuente de 12 V (limitada a 2 A); lógica a 3,3 V desde la Pico.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, FancyArrowPatch

from estilo import aplicar_estilo, guardar, COLORES, ANCHO_TEXTO

GRIS = "#d9d9d9"
CHIP = "#efefef"
ALIM = COLORES["rojo"]      # tensiones de alimentación
MASA = "#555555"            # masa común
SENAL = "black"
FS = 7
LW = 0.8

DY = 0.30                   # separación entre pines
X_PICO = (0.0, 2.4)         # bordes de la Pico
X_CHIP = (5.0, 8.1)         # bordes del TB6612 y del MT6835
X_3V3, X_GND = 3.55, 4.05   # barras de 3,3 V y masa


def texto(ax, x, y, s, **kw):
    kw.setdefault("fontsize", FS)
    kw.setdefault("linespacing", 1.0)
    ax.text(x, y, s, **kw)


def bloque(ax, x0, x1, y0, y1, fc):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                                boxstyle="round,pad=0,rounding_size=0.08",
                                fc=fc, ec="black", lw=0.9, zorder=3))


def linea(ax, xs, ys, color=SENAL, lw=LW, z=2):
    ax.plot(xs, ys, color=color, lw=lw, zorder=z, solid_capstyle="butt")


def union(ax, x, y, color):
    ax.add_patch(Circle((x, y), 0.045, fc=color, ec="none", zorder=5))


def bobina(ax, x, y_arriba, y_abajo, n=4):
    """Inductor vertical: n semicírculos hacia la derecha."""
    r = (y_arriba - y_abajo) / (2 * n)
    for k in range(n):
        yc = y_arriba - r * (2 * k + 1)
        t = np.linspace(np.pi / 2, -np.pi / 2, 30)
        linea(ax, x + r * np.cos(t), yc + r * np.sin(t), z=4)


def circuito():
    fig, ax = plt.subplots(figsize=(ANCHO_TEXTO, 2.55))
    ax.set_xlim(-2.15, 12.95)
    ax.set_ylim(-0.15, 5.85)
    ax.set_aspect("equal")
    ax.axis("off")

    # --- posiciones de los pines ---
    tb_izq = ["AIN1", "AIN2", "PWMA", "BIN1", "BIN2", "PWMB", "STBY", "VCC", "GND"]
    y_tb = {p: 4.9 - k * DY for k, p in enumerate(tb_izq)}
    mt_izq = ["CSN", "SCK", "MOSI", "MISO", "VDD", "GND"]
    y_mt = {p: 1.7 - k * DY for k, p in enumerate(mt_izq)}
    pico = [("GP2", y_tb["AIN1"]), ("GP3", y_tb["AIN2"]), ("GP4", y_tb["PWMA"]),
            ("GP5", y_tb["BIN1"]), ("GP6", y_tb["BIN2"]), ("GP7", y_tb["PWMB"]),
            ("GP8", y_tb["STBY"]), ("GP17", y_mt["CSN"]), ("GP18", y_mt["SCK"]),
            ("GP19", y_mt["MOSI"]), ("GP20", y_mt["MISO"]), ("3V3", y_mt["VDD"]),
            ("GND", y_mt["GND"])]

    # --- bloques ---
    tb = (y_tb["GND"] - 0.3, y_tb["AIN1"] + 0.3)
    mt = (y_mt["GND"] - 0.3, y_mt["CSN"] + 0.3)
    bloque(ax, *X_PICO, mt[0], tb[1], GRIS)
    bloque(ax, *X_CHIP, *tb, CHIP)
    bloque(ax, *X_CHIP, *mt, CHIP)
    texto(ax, 0.8, (mt[0] + tb[1]) / 2, "Raspberry\nPi Pico W\n(RP2040)",
          ha="center", va="center", fontsize=8.5, zorder=4)
    texto(ax, 6.85, (tb[0] + tb[1]) / 2, "TB6612",
          ha="center", va="center", fontsize=8, zorder=4)
    texto(ax, 7.0, (mt[0] + mt[1]) / 2, "MT6835\nencoder\nmagnético",
          ha="center", va="center", fontsize=8, zorder=4)

    for nombre, y in pico:
        texto(ax, X_PICO[1] - 0.08, y, nombre, ha="right", va="center", zorder=4)
    for p, y in y_tb.items():
        texto(ax, X_CHIP[0] + 0.08, y, p, ha="left", va="center", zorder=4)
    for p, y in y_mt.items():
        texto(ax, X_CHIP[0] + 0.08, y, p, ha="left", va="center", zorder=4)

    # --- señales: Pico -> TB6612 y Pico <-> MT6835 (SPI) ---
    for p in tb_izq[:7]:
        linea(ax, [X_PICO[1], X_CHIP[0]], [y_tb[p]] * 2)
    for p in mt_izq[:4]:
        linea(ax, [X_PICO[1], X_CHIP[0]], [y_mt[p]] * 2)
    texto(ax, 3.7, y_tb["AIN1"] + 0.12, "PWM 20 kHz", ha="center", va="bottom", fontsize=6)
    texto(ax, 3.02, y_mt["CSN"] + 0.12, "SPI 8 MHz", ha="center", va="bottom", fontsize=6)

    # --- alimentación lógica (3,3 V de la Pico) y masa común ---
    linea(ax, [X_PICO[1], X_CHIP[0]], [y_mt["VDD"]] * 2, ALIM)
    linea(ax, [X_3V3] * 2, [y_mt["VDD"], y_tb["VCC"]], ALIM)
    linea(ax, [X_3V3, X_CHIP[0]], [y_tb["VCC"]] * 2, ALIM)
    union(ax, X_3V3, y_mt["VDD"], ALIM)
    linea(ax, [X_PICO[1], X_CHIP[0]], [y_mt["GND"]] * 2, MASA)
    linea(ax, [X_GND] * 2, [y_mt["GND"], y_tb["GND"]], MASA)
    linea(ax, [X_GND, X_CHIP[0]], [y_tb["GND"]] * 2, MASA)
    union(ax, X_GND, y_mt["GND"], MASA)

    # --- PC por USB ---
    y_usb = (mt[0] + tb[1]) / 2
    bloque(ax, -2.1, -0.85, y_usb - 0.4, y_usb + 0.4, "white")
    texto(ax, -1.475, y_usb, "PC", ha="center", va="center", fontsize=8.5, zorder=4)
    ax.add_patch(FancyArrowPatch((-0.85, y_usb), (0, y_usb), arrowstyle="<|-|>",
                                 mutation_scale=6, color="black", lw=LW, zorder=2,
                                 shrinkA=0, shrinkB=0))
    texto(ax, -0.425, y_usb + 0.12, "USB", ha="center", va="bottom", fontsize=6.5)
    texto(ax, -0.425, y_usb - 0.12, "5 V", ha="center", va="top", fontsize=6.5, color=ALIM)

    # --- salidas del TB6612 y alimentación del motor ---
    der = {"VM": 4.9, "GND ": 4.6, "AO1": 4.0, "AO2": 3.4, "BO1": 3.1, "BO2": 2.5}
    for p, y in der.items():
        texto(ax, X_CHIP[1] - 0.08, y, p.strip(), ha="right", va="center", zorder=4)

    # fuente de 12 V
    xf0, xf1, yf0 = 8.45, 10.75, 5.3
    bloque(ax, xf0, xf1, yf0, yf0 + 0.45, "white")
    texto(ax, (xf0 + xf1) / 2, yf0 + 0.225, "fuente 12 V, 2 A", ha="center", va="center",
          zorder=4)
    xp, xm = 8.7, 9.15
    texto(ax, xp + 0.06, yf0 - 0.04, "+", ha="left", va="top", color=ALIM, fontsize=6.5)
    texto(ax, xm + 0.06, yf0 - 0.04, "−", ha="left", va="top", color=MASA, fontsize=6.5)
    linea(ax, [xp, xp, X_CHIP[1]], [yf0, der["VM"], der["VM"]], ALIM)
    linea(ax, [xm, xm, X_CHIP[1]], [yf0, der["GND "], der["GND "]], MASA)

    # motor: dos bobinas y el rotor
    xb = 9.55
    bloque(ax, 9.3, 11.6, 2.25, 4.35, GRIS)
    for (p1, p2), letra in ((("AO1", "AO2"), "A"), (("BO1", "BO2"), "B")):
        linea(ax, [X_CHIP[1], xb], [der[p1]] * 2)
        linea(ax, [X_CHIP[1], xb], [der[p2]] * 2)
        bobina(ax, xb, der[p1], der[p2])
        texto(ax, xb + 0.22, (der[p1] + der[p2]) / 2, letra, ha="left", va="center",
              fontsize=7.5, zorder=4)
    x_eje = 10.85
    ax.add_patch(Circle((x_eje, 2.95), 0.3, fc="white", ec="black", lw=LW, zorder=4))
    texto(ax, x_eje, 2.95, "rotor", ha="center", va="center", fontsize=6, zorder=5)
    texto(ax, x_eje, 3.85, "motor paso\na paso", ha="center", va="center", fontsize=7,
          zorder=4)

    # rueda de imanes sobre el mismo eje, leída por el MT6835
    yr, rr = 0.85, 0.6
    ax.plot([x_eje, x_eje], [2.65, yr], color="black", lw=1.1, ls="-.", zorder=2)
    ax.add_patch(Circle((x_eje, yr), rr, fc="white", ec="black", lw=LW, zorder=3))
    n = 20
    for k in range(n):
        a = 2 * np.pi * k / n
        ax.add_patch(Circle((x_eje + 0.5 * np.cos(a), yr + 0.5 * np.sin(a)), 0.065,
                            fc=COLORES["azul"] if k % 2 else "white", ec="black", lw=0.4,
                            zorder=4))
    texto(ax, x_eje + rr + 0.12, yr, "rueda de\n60 imanes", ha="left", va="center")
    ax.add_patch(FancyArrowPatch((x_eje - rr - 0.05, yr + 0.2), (X_CHIP[1] + 0.05, yr + 0.2),
                                 arrowstyle="-|>", mutation_scale=7, color=COLORES["azul"],
                                 lw=LW, ls="--", zorder=2, shrinkA=0, shrinkB=0))
    texto(ax, (x_eje - rr + X_CHIP[1]) / 2, yr + 0.3, "campo", ha="center", va="bottom",
          fontsize=6.5, color=COLORES["azul"])

    guardar(fig, "circuito")


if __name__ == "__main__":
    aplicar_estilo()
    circuito()
