"""Esquema del montaje: eje con encoder magnético e interferómetro de Michelson (Desarrollo experimental).

La geometría del interferómetro del INTI no quedó registrada: se dibuja un Michelson genérico
con un solo detector, que es lo que se sabe con certeza.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle, FancyArrowPatch

from estilo import aplicar_estilo, guardar, COLORES, ANCHO_TEXTO

GRIS = "#d9d9d9"
GRIS_OSC = "#8c8c8c"
HAZ = COLORES["rojo"]
FS = 7.5


def texto(ax, x, y, s, **kw):
    kw.setdefault("fontsize", FS)
    kw.setdefault("linespacing", 1.0)
    ax.text(x, y, s, **kw)


def caja(ax, x, y, w, h, s, fc="white", fs=8):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=fc, ec="black", lw=0.9, zorder=3))
    texto(ax, x + w / 2, y + h / 2, s, ha="center", va="center", fontsize=fs, zorder=4)


def flecha(ax, p0, p1, color="black", lw=0.9, estilo="-|>", ms=8, z=2):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=estilo, mutation_scale=ms, color=color,
                                 lw=lw, zorder=z, shrinkA=0, shrinkB=0))


def esquema():
    fig, ax = plt.subplots(figsize=(ANCHO_TEXTO, 3.0))
    ax.set_xlim(-0.2, 10.4)
    ax.set_ylim(-1.55, 3.45)
    ax.set_aspect("equal")
    ax.axis("off")

    # --- eje: encoder, rueda, motor, acople, husillo, guía, carro ---
    ax.add_patch(Rectangle((0.35, 0.55), 0.14, 1.9, fc=COLORES["azul"], ec="black", lw=0.8, zorder=3))
    for k in range(7):   # imanes de la rueda, vistos de costado
        ax.add_patch(Rectangle((0.35, 0.62 + k * 0.26), 0.14, 0.13,
                               fc="white" if k % 2 else "#9fb8d8", ec="none", zorder=4))
    # placa del MT6835: tangente al borde de la rueda, por encima de la llanta y corrida
    # axialmente respecto de la cara de los imanes (orientación del diseño original)
    ax.add_patch(Rectangle((0.28, 2.55), 0.5, 0.11, fc="#f0d9a8", ec="black", lw=0.8, zorder=3))
    texto(ax, 0.53, 2.72, "MT6835", ha="center", va="bottom")
    texto(ax, 0.42, 0.45, "rueda de\n60 imanes", ha="center", va="top")

    caja(ax, 0.6, 0.85, 1.15, 1.3, "motor\npaso a paso", fc=GRIS)
    ax.add_patch(Rectangle((1.75, 1.42), 0.25, 0.16, fc=GRIS_OSC, ec="black", lw=0.7, zorder=3))
    texto(ax, 1.83, 1.67, "acople", ha="left", va="bottom")

    ax.add_patch(Rectangle((2.0, 1.4), 4.0, 0.2, fc="#efefef", ec="black", lw=0.8, zorder=2))
    for k in range(40):
        x = 2.05 + k * 0.1
        ax.plot([x, x + 0.06], [1.4, 1.6], color=GRIS_OSC, lw=0.5, zorder=2)
    texto(ax, 2.35, 1.33, r"husillo ($p = 5$ mm)", ha="left", va="top")
    ax.add_patch(Rectangle((2.0, 0.55), 4.0, 0.12, fc=GRIS, ec="black", lw=0.7, zorder=2))
    texto(ax, 5.95, 0.47, "guía", ha="right", va="top")

    caja(ax, 4.2, 0.67, 1.2, 1.55, "carro", fc="white")
    ax.add_patch(Rectangle((5.4, 1.62), 0.09, 0.5, fc="#b0b0b0", ec="black", lw=0.8, zorder=4))
    texto(ax, 5.58, 2.0, "espejo móvil", ha="left", va="bottom")
    flecha(ax, (4.3, 2.42), (5.3, 2.42), lw=1.0)
    texto(ax, 4.8, 2.48, r"$x$", ha="center", va="bottom", fontsize=9)

    # --- Michelson genérico ---
    y_haz = 1.87
    bx = 7.6
    ax.plot([bx - 0.28, bx + 0.28], [y_haz - 0.28, y_haz + 0.28], color="black", lw=1.6, zorder=4)
    texto(ax, bx + 0.3, y_haz - 0.3, "divisor\nde haz", ha="left", va="top")
    caja(ax, 9.0, y_haz - 0.28, 1.25, 0.56, "láser", fc="#f6d5d1")
    ax.add_patch(Rectangle((bx - 0.3, 3.0), 0.6, 0.09, fc="#b0b0b0", ec="black", lw=0.8, zorder=4))
    texto(ax, bx + 0.38, 3.05, "espejo fijo", ha="left", va="center")
    ax.plot([9.0, 5.49], [y_haz, y_haz], color=HAZ, lw=1.1, zorder=3)
    ax.plot([bx, bx], [3.0, 0.55], color=HAZ, lw=1.1, zorder=3)
    flecha(ax, (8.8, y_haz), (8.35, y_haz), color=HAZ, lw=0, ms=7, z=4)
    flecha(ax, (bx, 1.15), (bx, 0.8), color=HAZ, lw=0, ms=7, z=4)

    ax.add_patch(Circle((bx, 0.42), 0.13, fc="#555555", ec="black", lw=0.8, zorder=4))
    texto(ax, bx + 0.22, 0.42, "detector\nHP 81520A", ha="left", va="center")
    caja(ax, 6.85, -0.75, 1.5, 0.5, "HP 8152A", fc=GRIS, fs=FS)
    flecha(ax, (bx, 0.29), (bx, -0.25), estilo="-", lw=0.8)

    # --- electrónica y PC ---
    caja(ax, 0.2, -0.75, 2.05, 0.5, "RP2040 + TB6612", fc=GRIS, fs=FS)
    flecha(ax, (1.2, 0.85), (1.2, -0.25), estilo="<|-|>", lw=0.8, ms=6)
    caja(ax, 3.55, -1.45, 2.1, 0.5, "PC (interfaz)", fc="white", fs=FS)
    flecha(ax, (2.25, -0.55), (3.55, -1.2), estilo="<|-|>", lw=0.8, ms=6)
    texto(ax, 2.55, -1.05, "USB, telemetría\na 1 kHz", ha="right", va="top", fontsize=7)
    flecha(ax, (6.85, -0.5), (5.65, -1.2), estilo="-|>", lw=0.8, ms=6)
    texto(ax, 6.5, -1.05, "GPIB", ha="left", va="top", fontsize=7)

    guardar(fig, "esquema_montaje")


if __name__ == "__main__":
    aplicar_estilo()
    esquema()
