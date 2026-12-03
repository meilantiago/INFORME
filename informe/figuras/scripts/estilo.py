"""Estilo común para todas las figuras del informe.

Uso:
    from estilo import aplicar_estilo, guardar, COLORES, ANCHO_TEXTO
    aplicar_estilo()
    fig, ax = plt.subplots(figsize=(ANCHO_TEXTO, 2.6))
    ...
    guardar(fig, "nombre")   # escribe figuras/nombre.pdf

Criterios: fondo blanco, tipografía serif STIX (con acentos, viene con matplotlib),
rótulos en castellano con unidades entre corchetes, coma decimal y una paleta fija
para que una misma magnitud tenga siempre el mismo color en todo el informe.
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# Ancho del texto con márgenes de 2,5 cm en A4 (16 cm), en pulgadas.
ANCHO_TEXTO = 16 / 2.54

# Paleta fija. "ida"/"vuelta" se usan en todas las figuras con dos sentidos.
COLORES = {
    "azul": "#1f5fa8",
    "naranja": "#e07020",
    "verde": "#2e8b57",
    "rojo": "#c0392b",
    "gris": "#7f7f7f",
    "ida": "#1f5fa8",
    "vuelta": "#e07020",
    "encoder": "#1f5fa8",
    "interferometro": "#c0392b",
}

CARPETA_FIGURAS = Path(__file__).resolve().parents[1]


def aplicar_estilo():
    mpl.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.family": "serif",
        # STIX viene con matplotlib (se reproduce en cualquier máquina) y trae acentos;
        # cmr10 no tiene caracteres acentuados.
        "font.serif": ["STIXGeneral", "DejaVu Serif"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "axes.formatter.use_mathtext": True,
        "font.size": 10,
        "axes.labelsize": 10,
        "axes.titlesize": 10,
        "legend.fontsize": 8.5,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": "#d9d9d9",
        "grid.linewidth": 0.6,
        "axes.axisbelow": True,
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.top": True,
        "ytick.right": True,
        "lines.linewidth": 1.4,
        "lines.markersize": 4,
        "legend.frameon": True,
        "legend.framealpha": 0.9,
        "legend.edgecolor": "#bfbfbf",
        "axes.prop_cycle": mpl.cycler(color=[COLORES[c] for c in ("azul", "naranja", "verde", "rojo", "gris")]),
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.03,
        "pdf.fonttype": 42,
    })


def _coma(x, pos=None):
    """Número con coma decimal, en mathtext (la fuente cmr10 no trae el signo menos)."""
    s = f"{x:.6g}"
    if s in ("-0", "0"):
        s = "0"
    return "$" + s.replace(".", "{,}") + "$"


def coma_decimal(*axes):
    """Usa coma decimal en los ejes x e y de los ejes dados."""
    for ax in axes:
        ax.xaxis.set_major_formatter(FuncFormatter(_coma))
        ax.yaxis.set_major_formatter(FuncFormatter(_coma))


def coma_colorbar(cb):
    """Coma decimal en la escala de una barra de colores."""
    cb.ax.yaxis.set_major_formatter(FuncFormatter(_coma))


def rotulo_panel(ax, letra):
    """Rótulo (a), (b), ... en la esquina superior izquierda del panel."""
    ax.text(0.02, 0.97, f"({letra})", transform=ax.transAxes, va="top", ha="left",
            fontsize=10, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))


def guardar(fig, nombre):
    ruta = CARPETA_FIGURAS / f"{nombre}.pdf"
    fig.savefig(ruta)
    fig.savefig(ruta.with_suffix(".png"))
    plt.close(fig)
    print(f"guardada {ruta}")
