"""Figuras de la simulación del arreglo de imanes (Introducción).

Reproduce el cálculo del cuaderno (simulaciones/SIMULACIONES_CLEAN.ipynb, rama INTI-VAMO-ARRIBA)
con los mismos parámetros, y lo grafica con el estilo común del informe:
  - fila recta de 30 imanes cilíndricos de 3 mm de diámetro por 5 mm de altura,
    3 mm entre centros, polaridad alternada, magnetización axial (z);
  - N35: 947 kA/m, N52: 1150 kA/m;
  - dθ/dx con θ = atan2(Bz, Bx) a lo largo de x ∈ [0, 17,5] mm (500 puntos),
    CV evaluado en la ventana central x ∈ [9,5, 14,5] mm;
  - grilla y ∈ [-6, 6] mm, z ∈ [-6, 8] mm, 80 × 80 puntos;
  - inválidos: dentro del imán o |B| medio < 30 mT.

Requiere magpylib (pip install magpylib). Las longitudes se pasan en mm: el campo de
imanes permanentes es invariante de escala, así que |B| sale en tesla igual.
"""
import numpy as np
import magpylib as magpy
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from estilo import aplicar_estilo, coma_decimal, coma_colorbar, guardar, rotulo_panel, COLORES, ANCHO_TEXTO

N_IMANES = 30
SEPARACION = 3.0      # mm entre centros
RADIO = 1.5           # mm
ALTURA = 5.0          # mm
MAGNETIZACION = {"N35": 947e3, "N52": 1.15e6}   # A/m
B_MIN_MT = 30.0
XLIM = (0.0, 17.5)
N_X = 500
VENTANA = (9.5, 14.5)
Y_VALS = np.linspace(-6, 6, 80)
Z_VALS = np.linspace(-6, 8, 80)


def coleccion(grado):
    imanes = []
    for i in range(N_IMANES):
        signo = 1 if i % 2 == 0 else -1
        x = (i - (N_IMANES - 1) / 2) * SEPARACION
        imanes.append(magpy.magnet.Cylinder(
            magnetization=(0, 0, signo * MAGNETIZACION[grado]),
            dimension=(2 * RADIO, ALTURA),
            position=(x, 0, 0),
        ))
    return magpy.Collection(imanes)


def campo_en_linea(col, y, z, n=N_X):
    x = np.linspace(*XLIM, n)
    pos = np.stack([x, np.full_like(x, y), np.full_like(x, z)], axis=-1)
    B = col.getB(pos)
    return x, B[:, 0], B[:, 2]


def cv_y_amplitud(col, y, z):
    x, bx, bz = campo_en_linea(col, y, z)
    dx = x[1] - x[0]
    dtheta = (bx * np.gradient(bz, dx) - bz * np.gradient(bx, dx)) / (bx**2 + bz**2)
    amp = np.mean(np.hypot(bx, bz)) * 1e3
    m = (x >= VENTANA[0]) & (x <= VENTANA[1])
    return np.std(dtheta[m]) / abs(np.mean(dtheta[m])), amp


def mapa(col):
    cv = np.full((len(Z_VALS), len(Y_VALS)), np.nan)
    amp = np.full_like(cv, np.nan)
    for i, z in enumerate(Z_VALS):
        for j, y in enumerate(Y_VALS):
            if abs(y) < RADIO and abs(z) < ALTURA / 2:
                continue
            c, a = cv_y_amplitud(col, y, z)
            amp[i, j] = a
            if a >= B_MIN_MT:
                cv[i, j] = c
    i0, j0 = np.unravel_index(np.nanargmin(cv), cv.shape)
    return cv, amp, (Y_VALS[j0], Z_VALS[i0], cv[i0, j0], amp[i0, j0])


def contorno_iman(ax):
    ax.add_patch(Rectangle((-RADIO, -ALTURA / 2), 2 * RADIO, ALTURA, fc="#e6e6e6",
                           ec="black", lw=0.8, hatch="////", zorder=3))


def marcar_optimos(ax, y0, z0):
    ys = [abs(y0), -abs(y0), abs(y0), -abs(y0)]
    zs = [abs(z0), abs(z0), -abs(z0), -abs(z0)]
    ax.scatter(ys, zs, marker="x", s=30, lw=1.4, color=COLORES["rojo"], zorder=4)


def figura_mapa(cv, amp):
    fig, axs = plt.subplots(1, 2, figsize=(ANCHO_TEXTO, 2.75), sharey=True,
                            gridspec_kw={"wspace": 0.32})
    ext = dict(shading="nearest", rasterized=True)

    cmap_cv = plt.get_cmap("viridis").copy()
    cmap_cv.set_bad("#cfcfcf")
    pc0 = axs[0].pcolormesh(Y_VALS, Z_VALS, np.ma.masked_invalid(np.log10(cv)), cmap=cmap_cv, **ext)
    cb0 = fig.colorbar(pc0, ax=axs[0], pad=0.02)
    cb0.set_label(r"$\log_{10}(\mathrm{CV})$")
    coma_colorbar(cb0)

    cmap_b = plt.get_cmap("magma_r").copy()
    cmap_b.set_bad("white")
    amp_plot = np.clip(amp, None, 300)
    pc1 = axs[1].pcolormesh(Y_VALS, Z_VALS, np.ma.masked_invalid(amp_plot), cmap=cmap_b, **ext)
    axs[1].contour(Y_VALS, Z_VALS, amp, levels=[B_MIN_MT], colors=[COLORES["azul"]], linewidths=1.3)
    cb1 = fig.colorbar(pc1, ax=axs[1], pad=0.02, extend="max")
    cb1.set_label(r"$|B|$ [mT]")
    coma_colorbar(cb1)

    for ax, letra in zip(axs, "ab"):
        ax.grid(False)
        contorno_iman(ax)
        marcar_optimos(ax, *OPT[:2])
        ax.set_xlabel(r"$y$ [mm]")
        ax.set_xlim(Y_VALS[0], Y_VALS[-1])
        ax.set_ylim(Z_VALS[0], Z_VALS[-1])
        ax.set_aspect("equal")
        rotulo_panel(ax, letra)
        coma_decimal(ax)
    axs[0].set_ylabel(r"$z$ [mm]")
    guardar(fig, "sim_mapa_cv")


def figura_angulo(cols):
    y0, z0 = abs(OPT[0]), abs(OPT[1])
    fig, ax = plt.subplots(figsize=(ANCHO_TEXTO, 2.3))
    ax.axvspan(*VENTANA, color="#eeeeee", zorder=0, lw=0)
    estilos = {"N35": dict(color=COLORES["azul"], ls="-"), "N52": dict(color=COLORES["naranja"], ls=(0, (4, 3)))}
    for grado in ("N35", "N52"):
        x, bx, bz = campo_en_linea(cols[grado], y0, z0, n=2000)
        th = np.degrees(np.arctan2(bz, bx))
        m = (x >= VENTANA[0]) & (x <= VENTANA[1])
        # R² de un ajuste lineal sobre la ventana, con el ángulo desenrollado
        thu = np.degrees(np.unwrap(np.radians(th[m])))
        p = np.polyfit(x[m], thu, 1)
        r2 = 1 - np.sum((thu - np.polyval(p, x[m]))**2) / np.sum((thu - thu.mean())**2)
        amp = np.mean(np.hypot(bx, bz)) * 1e3
        print(f"{grado}: |B| medio = {amp:.1f} mT, R2 = {r2:.6f}, pendiente = {p[0]:.2f} °/mm")
        th_plot = th.copy()
        th_plot[1:][np.abs(np.diff(th)) > 180] = np.nan   # corta la línea en los saltos de ±180°
        ax.plot(x, th_plot, label=rf"{grado}, $|B| = {amp:.0f}$ mT".replace(".", ","), **estilos[grado])
    ax.set_xlim(*XLIM)
    ax.set_ylim(-190, 190)
    ax.set_yticks([-180, -90, 0, 90, 180])
    ax.set_xlabel(r"$x$ [mm]")
    ax.set_ylabel(r"$\theta$ [$^\circ$]")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    coma_decimal(ax)
    guardar(fig, "sim_angulo_campo")


if __name__ == "__main__":
    aplicar_estilo()
    cols = {g: coleccion(g) for g in MAGNETIZACION}
    for g in ("N52", "N35"):
        cv, amp, opt = mapa(cols[g])
        print(f"{g}: óptimo y = {opt[0]:.2f} mm, z = {opt[1]:.2f} mm, CV = {opt[2]:.2e}, |B| = {opt[3]:.1f} mT")
    OPT = opt   # N35, el que se usa en el informe
    figura_mapa(cv, amp)
    figura_angulo(cols)
