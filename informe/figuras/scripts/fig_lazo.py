"""Diagrama de bloques del lazo de control, según el firmware final (rama Firmware-para-usuarios).

Fuente: firmware/src/servo_control/servo_controller.cpp, ServoController::update(), y hw_config.h.
En naranja, las señales que dependen de la velocidad del perfil v_c.
Convención: en los sumadores, las entradas sin signo suman.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch, Rectangle

from estilo import aplicar_estilo, guardar, COLORES, ANCHO_TEXTO

FS = 6.8
BASE = "#dbe7f3"       # bloques de control
HW = "#e6e6e6"         # hardware
NAR = COLORES["naranja"]
Y, YT, YV, YF = 4.0, 1.55, 0.45, 5.8
R = 0.17               # radio de los sumadores


def caja(ax, cx, cy, w, h, s, fc=BASE, fs=FS):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec="black", lw=0.8, zorder=3))
    ax.text(cx, cy, s, ha="center", va="center", fontsize=fs, linespacing=1.0, zorder=4)


def suma(ax, cx, cy, menos=None):
    ax.add_patch(Circle((cx, cy), R, fc="white", ec="black", lw=0.8, zorder=3))
    ax.plot([cx - 0.1, cx + 0.1], [cy, cy], color="black", lw=0.6, zorder=4)
    ax.plot([cx, cx], [cy - 0.1, cy + 0.1], color="black", lw=0.6, zorder=4)
    if menos == "aba":
        ax.text(cx - 0.2, cy - 0.33, "−", ha="center", va="center", fontsize=8, zorder=4)


def linea(ax, pts, flecha=True, color="black", ls="-", lw=0.8):
    xs, ys = zip(*pts)
    if flecha:
        if len(pts) > 2:
            ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=2, solid_capstyle="butt")
        ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=7,
                                     color=color, lw=lw, ls=ls, zorder=2, shrinkA=0, shrinkB=0))
    else:
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=2)


def punto(ax, x, y, color="black"):
    ax.add_patch(Circle((x, y), 0.055, fc=color, ec="none", zorder=4))


def txt(ax, x, y, s, **kw):
    kw.setdefault("ha", "center")
    kw.setdefault("va", "bottom")
    kw.setdefault("fontsize", 7.2)
    ax.text(x, y, s, zorder=4, **kw)


def diagrama():
    fig, ax = plt.subplots(figsize=(ANCHO_TEXTO, ANCHO_TEXTO * 6.3 / 15.5))
    ax.set_xlim(-0.1, 15.4)
    ax.set_ylim(-0.15, 6.15)
    ax.set_aspect("equal")
    ax.axis("off")

    # núcleo 1
    ax.add_patch(Rectangle((1.95, -0.05), 13.35, 5.5, fc="none", ec=COLORES["gris"], lw=0.7,
                           ls=(0, (4, 3)), zorder=1))
    txt(ax, 15.2, 0.02, r"núcleo 1, $\sim$16 kHz", ha="right", fontsize=6.5, color=COLORES["gris"])

    # perfil, en el núcleo 0
    caja(ax, 0.9, Y, 1.6, 0.8, "perfil\ntrapezoidal")
    txt(ax, 0.9, Y - 0.5, "núcleo 0\n2 kHz", va="top", fontsize=6.3, color=COLORES["gris"], linespacing=1.0)
    linea(ax, [(1.7, Y), (2.55 - R, Y)])
    txt(ax, 2.0, Y + 0.05, r"$x_c$")

    # lazo de posición
    suma(ax, 2.55, Y, menos="aba")
    linea(ax, [(2.55 + R, Y), (2.95, Y)])
    caja(ax, 3.75, Y, 1.6, 0.75, "posición\nP")
    linea(ax, [(4.55, Y), (5.0 - R, Y)])

    # realimentación anticipada v_c
    suma(ax, 5.0, Y)
    linea(ax, [(0.9, Y + 0.4), (0.9, YF), (8.9, YF)], flecha=False, color=NAR, lw=0.9)
    linea(ax, [(5.0, YF), (5.0, Y + R)], color=NAR, lw=0.9)
    punto(ax, 5.0, YF, NAR)
    txt(ax, 1.05, YF + 0.05, r"$v_c$, realimentación anticipada", ha="left", color=NAR)

    # lazo de velocidad
    linea(ax, [(5.0 + R, Y), (5.65 - R, Y)])
    suma(ax, 5.65, Y, menos="aba")
    linea(ax, [(5.65 + R, Y), (6.1, Y)])
    caja(ax, 7.05, Y, 1.9, 0.75, "velocidad\nPI")
    linea(ax, [(7.05, YF), (7.05, Y + 0.375)], color=NAR, lw=0.9, ls=(0, (2, 1.5)))
    punto(ax, 7.05, YF, NAR)
    txt(ax, 6.95, 4.95, r"$K_I$ según $|v_c|$", ha="right", va="center", fontsize=6.3, color=NAR)

    # compensación de cogging
    linea(ax, [(8.0, Y), (8.9 - R, Y)])
    suma(ax, 8.9, Y)
    caja(ax, 8.9, 4.98, 1.9, 0.62, "compensación\nde cogging")
    linea(ax, [(8.9, YF), (8.9, 4.98 + 0.31)], color=NAR, lw=0.9)
    linea(ax, [(8.9, 4.98 - 0.31), (8.9, Y + R)])

    # límite, conmutación, motor
    linea(ax, [(8.9 + R, Y), (9.6, Y)])
    caja(ax, 10.15, Y, 1.1, 0.7, "límite\n$\\pm 81^\\circ$")
    linea(ax, [(10.7, Y), (11.25 - R, Y)])
    txt(ax, 10.93, Y + 0.05, r"$\delta$")
    suma(ax, 11.25, Y)
    linea(ax, [(11.25 + R, Y), (11.7, Y)])
    caja(ax, 12.55, Y, 1.7, 0.75, "conmutación\ny PWM", fc=HW)
    linea(ax, [(13.4, Y), (13.65, Y)])
    caja(ax, 14.3, Y, 1.3, 0.75, "motor", fc=HW)

    # encoder y tabla de calibración
    linea(ax, [(14.3, Y - 0.375), (14.3, YT + 0.425)])
    caja(ax, 14.3, YT, 1.9, 0.85, "MT6835 y\nrueda de imanes", fc=HW, fs=6.3)
    linea(ax, [(13.35, YT), (12.55, YT)])
    caja(ax, 11.6, YT, 1.9, 0.85, "tabla de\ncalibración")
    linea(ax, [(11.25, YT + 0.425), (11.25, 2.5)])
    caja(ax, 11.25, 2.75, 0.7, 0.5, r"$\times 50$")
    linea(ax, [(11.25, 3.0), (11.25, Y - R)])
    txt(ax, 11.7, 2.75, "ángulo eléctrico", ha="left", va="center", fontsize=6.3)
    linea(ax, [(10.65, YT), (2.55, YT), (2.55, Y - R)])
    txt(ax, 8.2, YT + 0.05, r"posición del rotor $\theta$")

    # estimación de velocidad
    linea(ax, [(14.3, YT - 0.425), (14.3, YV), (10.95, YV)])
    txt(ax, 12.6, YV + 0.05, "cuentas crudas", fontsize=6.5)
    caja(ax, 9.6, YV, 2.7, 0.7, "$\\Delta$cuentas $\\times$ pendiente\nde la tabla $/\\,\\Delta t$")
    linea(ax, [(8.25, YV), (6.45, YV)])
    caja(ax, 5.65, YV, 1.6, 0.6, "filtro\n$\\tau = 4$ ms")
    linea(ax, [(5.65, YV + 0.3), (5.65, Y - R)])
    txt(ax, 5.75, 2.6, r"$\hat{v}$", ha="left", va="center")

    guardar(fig, "diagrama_lazo")


if __name__ == "__main__":
    aplicar_estilo()
    diagrama()
