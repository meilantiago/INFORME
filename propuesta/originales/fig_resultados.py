"""Figuras y números de la sección Resultados, a partir de las mediciones del 27/11/2026 en el INTI.

Datos: mediciones inti/2026-11-27/
  - encoder_sweep_*.csv : barridos de caracterización del encoder (M57 ... R1)
  - test_pasos_*.csv    : secuencias de pasos; por punto, objetivo, promedio y desvío del encoder
                          en la ventana de lectura y potencia leída por el HP 8152A.
Imprime en consola todos los números que se citan en el texto.
"""
from pathlib import Path
import glob

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.stats import spearmanr

from estilo import aplicar_estilo, coma_decimal, guardar, rotulo_panel, COLORES, ANCHO_TEXTO

DATOS = Path(__file__).resolve().parents[3] / "mediciones inti" / "2026-11-27"
P_ESPURIA_UW = 5.0       # lecturas del HP por debajo de esto son espurias (~1,6 µW), se descartan
LAMBDA_2 = 632.8 / 2 / 1.00027   # nm por franja para un Michelson simple con He-Ne


# ---------------------------------------------------------------- lectura
def cargar_pasos(nombre):
    ruta = DATOS / nombre
    lineas = [l for l in open(ruta, encoding="utf8")]
    meta = {}
    for l in lineas:
        if l.startswith("# parámetros:"):
            for par in l.split(":", 1)[1].split(","):
                k, v = par.strip().split("=")
                meta[k] = v
    datos = [l for l in lineas if not l.startswith("#")]
    cab = datos[0].strip().split(",")
    filas = [d.strip().split(",") for d in datos[1:] if d.strip()]
    D = {}
    for i, k in enumerate(cab):
        if k == "sentido":
            D[k] = np.array([f[i] for f in filas])
        else:
            D[k] = np.array([float(f[i]) if f[i] else np.nan for f in filas])
    D["meta"] = meta
    D["nombre"] = nombre
    return D


def espera_s(D):
    return float(D["meta"]["espera quieto"].split()[0]) / 1000


def paso_nm(D):
    return float(D["meta"]["paso"].split()[0])


# ---------------------------------------------------------------- encoder
def barridos_encoder():
    print("\n== Barridos de caracterización del encoder ==")
    filas = []
    for f in sorted(glob.glob(str(DATOS / "encoder_sweep_*.csv"))):
        d = np.genfromtxt(f, delimiter=",", names=True)
        ida = d["dir"] > 0
        unw = np.unwrap(np.radians(d["enc_deg"][ida]))
        ppv = abs(np.polyfit(np.radians(d["motor_deg"][ida]), unw, 1)[0])
        for m in (ida, ~ida):
            if m.sum() > 10:
                rms = np.sqrt(np.mean(d["error_deg"][m] ** 2))
                filas.append((ppv, rms, int(d["weak"].sum()), len(d)))
        print(f"{Path(f).name}: {ppv:.3f} períodos/vuelta, campo débil {int(d['weak'].sum())}/{len(d)}")
    ppv = np.array([f[0] for f in filas]); rms = np.array([f[1] for f in filas])
    print(f"períodos por vuelta: {ppv.min():.3f} a {ppv.max():.3f}")
    print(f"no linealidad RMS: {rms.min():.1f} a {rms.max():.1f}° de encoder = "
          f"{rms.min()/30:.2f} a {rms.max()/30:.2f}° de eje = {rms.min()/30/360*5000:.1f} a {rms.max()/30/360*5000:.1f} µm")


def resumen_pasos():
    print("\n== Pasos medidos con el encoder ==")
    tabla = []
    for f in sorted(glob.glob(str(DATOS / "test_pasos_*.csv"))):
        D = cargar_pasos(Path(f).name)
        if len(D["indice"]) < 20:
            continue
        e = D["error_nm"]
        tabla.append(dict(nombre=D["nombre"], paso=paso_nm(D), espera=espera_s(D), n=len(e),
                          rms=np.sqrt(np.nanmean(e ** 2)), p95=np.nanpercentile(np.abs(e), 95),
                          desvio=np.nanmedian(D["desvio_encoder_nm"]),
                          x0=float(D["meta"]["inicio"].split()[0])))
    for t in tabla:
        print(f"{t['nombre'][11:26]} x0={t['x0']:8.3f} mm paso={t['paso']:4.0f} nm espera={t['espera']:.1f} s "
              f"N={t['n']:5d} e_t RMS={t['rms']:6.2f} nm p95={t['p95']:6.1f} nm desvío={t['desvio']:.2f} nm")
    return tabla


def titulo(ax, s):
    ax.set_title(s, fontsize=8.5, pad=4)


SEC_1NM = "test_pasos_20261127_151218.csv"
SEC_ORIGEN = "test_pasos_20261127_114236.csv"
SEC_IDAVUELTA = "test_pasos_20261127_145336.csv"
SECUENCIAS = [(SEC_ORIGEN, "0 mm, 10 nm, 0,3 s"),
              (SEC_IDAVUELTA, "1 mm, 20 nm, 2 s"),
              ("test_pasos_20261127_145942.csv", "1 mm, 20 nm, 2 s"),
              ("test_pasos_20261127_150447.csv", "2 mm, 20 nm, 4 s")]


def figura_encoder():
    fig, axs = plt.subplots(1, 2, figsize=(ANCHO_TEXTO, 2.7), gridspec_kw={"wspace": 0.32})

    # (a) una secuencia: pasos de 1 nm
    D = cargar_pasos(SEC_1NM)
    n = 40
    obj = (D["objetivo_mm"][:n] - D["objetivo_mm"][0]) * 1e6
    enc = (D["pos_encoder_mm"][:n] - D["objetivo_mm"][0]) * 1e6
    k = np.arange(n)
    axs[0].step(k, obj, where="mid", color=COLORES["gris"], lw=1.0, label="comandada")
    axs[0].errorbar(k, enc, yerr=D["desvio_encoder_nm"][:n], fmt="o", ms=3, lw=0.8, capsize=1.5,
                    color=COLORES["azul"], label="encoder")
    axs[0].set_xlabel("número de paso")
    axs[0].set_ylabel(r"$x - x_0$ [nm]")
    axs[0].legend(loc="upper right")
    titulo(axs[0], "pasos de 1 nm, a 3 mm del origen")
    rotulo_panel(axs[0], "a")
    d = np.diff(D["pos_encoder_mm"]) * 1e6 - np.diff(D["objetivo_mm"]) * 1e6
    print(f"\npasos de 1 nm: e_t RMS = {np.sqrt(np.nanmean(D['error_nm']**2)):.2f} nm, "
          f"paso medido - comandado RMS = {np.sqrt(np.nanmean(d**2)):.2f} nm, desvío mediano "
          f"{np.nanmedian(D['desvio_encoder_nm']):.2f} nm, N = {len(D['error_nm'])}")

    # (b) una secuencia: ida y vuelta con pasos de 20 nm (la misma de la figura del interferómetro)
    D = cargar_pasos(SEC_IDAVUELTA)
    xe = (D["pos_encoder_mm"] - D["pos_encoder_mm"][0]) * 1e6
    for s in ("ida", "vuelta"):
        m = D["sentido"] == s
        # e_t = x_c - x_e (el archivo guarda x_e - x_c)
        axs[1].errorbar(xe[m], -D["error_nm"][m], yerr=D["desvio_encoder_nm"][m], fmt="o", ms=3, lw=0.7,
                        capsize=1.3, color=COLORES[s], label=s)
        print(f"ida y vuelta 1 mm, {s}: e_t = x_c - x_e medio {-np.nanmean(D['error_nm'][m]):+.2f} nm, "
              f"desvío {np.nanstd(D['error_nm'][m]):.2f} nm")
    print(f"ida y vuelta 1 mm: e_t RMS total {np.sqrt(np.nanmean(D['error_nm']**2)):.2f} nm")
    axs[1].axhline(0, color="black", lw=0.6)
    axs[1].set_ylim(-9, 9)
    axs[1].set_xlabel(r"posición del encoder $x_e - x_0$ [nm]")
    axs[1].set_ylabel(r"$e_t$ [nm]")
    axs[1].legend(loc="lower right", ncol=2)
    titulo(axs[1], "ida y vuelta con pasos de 20 nm, a 1 mm")
    rotulo_panel(axs[1], "b")
    for ax in axs:
        coma_decimal(ax)
    guardar(fig, "res_encoder_pasos")


# ---------------------------------------------------------------- interferómetro
def _extremos_idx(p, sep_pts, frac=0.3):
    prom = frac * (np.percentile(p, 95) - np.percentile(p, 5))
    imax, _ = find_peaks(p, distance=sep_pts, prominence=prom)
    imin, _ = find_peaks(-p, distance=sep_pts, prominence=prom)
    ext = sorted([(i, +1) for i in imax] + [(i, -1) for i in imin])
    limpio = []   # alternar máximo y mínimo: de dos seguidos del mismo tipo queda el más extremo
    for i, t in ext:
        if limpio and limpio[-1][1] == t:
            j = limpio[-1][0]
            if (t > 0 and p[i] > p[j]) or (t < 0 and p[i] < p[j]):
                limpio[-1] = (i, t)
        else:
            limpio.append((i, t))
    return np.array([i for i, _ in limpio], int), np.array([t for _, t in limpio], int)


def fase_monotona(p, sep_pts):
    """Fase de franja de un tramo recorrido en un solo sentido, con un solo detector.

    Se normaliza la potencia entre las envolventes de máximos y mínimos, se toma el arcocoseno
    (0 en un máximo, pi en un mínimo) y se suma pi en cada extremo, suponiendo que la fase avanza
    siempre en el sentido comandado. Devuelve (fase creciente en rad, coseno normalizado) o None.
    """
    idx, tip = _extremos_idx(p, sep_pts)
    if len(idx) < 2:
        return None
    n = np.arange(len(p))
    def env(t):
        sel = tip == t
        return np.interp(n, idx[sel], p[idx[sel]]) if sel.sum() > 1 else np.full(len(p), p[idx[sel]].mean())
    pmax, pmin = env(+1), env(-1)
    c = np.clip((2 * p - pmax - pmin) / (pmax - pmin), -1, 1)
    a = np.arccos(c)
    f0 = 0.0 if tip[0] > 0 else np.pi
    fase = np.empty(len(p))
    bordes = np.r_[0, idx, len(p)]
    for k in range(len(bordes) - 1):
        seg = slice(bordes[k], bordes[k + 1] + 1 if k < len(bordes) - 2 else bordes[k + 1])
        if k == 0:
            fase[seg] = f0 - (a[seg] if tip[0] > 0 else np.pi - a[seg])
        else:
            fase[seg] = f0 + np.pi * (k - 1) + (a[seg] if tip[k - 1] > 0 else np.pi - a[seg])
    return fase, c


def xi_de_secuencia(nombre, sep_nm=120):
    """Lista de dicts por sentido con x_e, x_i, t, e_t, desvío, P y coseno normalizado.
    x_i = fase · (lambda/2) / 2pi; la vuelta se empalma con el final de la ida."""
    D = cargar_pasos(nombre)
    xe = (D["pos_encoder_mm"] - D["pos_encoder_mm"][0]) * 1e6
    p = D["potencia_W"] * 1e6
    ok = p > P_ESPURIA_UW
    out, fin = [], None
    for s in ("ida", "vuelta"):
        m = (D["sentido"] == s) & ok
        if m.sum() < 10:
            continue
        paso = np.median(np.abs(np.diff(xe[m])))
        r = fase_monotona(p[m], max(2, int(sep_nm / paso)))
        if r is None:
            continue
        fase, c = r
        xi = (1 if s == "ida" else -1) * fase / (2 * np.pi) * LAMBDA_2
        xi = xi - xi[0] + (xe[m][0] if fin is None else fin)
        fin = xi[-1]
        out.append(dict(s=s, xe=xe[m], xi=xi, t=D["t_s"][m], et=D["error_nm"][m],
                        sd=D["desvio_encoder_nm"][m], p=p[m], c=c, paso=paso))
    return out


def ajuste_escala_deriva(partes):
    """x_i = s·x_e + d·t + h·σ + c, con σ = +1/2 en la ida y -1/2 en la vuelta.
    Al invertirse x_e y no t, la escala s y la deriva d quedan separadas; h es la histéresis."""
    X = np.concatenate([q["xe"] for q in partes])
    Y = np.concatenate([q["xi"] for q in partes])
    T = np.concatenate([q["t"] for q in partes]); T = T - T[0]
    S = np.concatenate([np.full(len(q["xe"]), 0.5 if q["s"] == "ida" else -0.5) for q in partes])
    A = np.column_stack([X, T, S, np.ones_like(X)])
    sol, *_ = np.linalg.lstsq(A, Y, rcond=None)
    res = Y - A @ sol
    err = np.sqrt(np.diag(np.linalg.inv(A.T @ A) * res.var(ddof=A.shape[1])))
    return dict(s=sol[0], es=err[0], d=sol[1], ed=err[1], h=sol[2], eh=err[2], c=sol[3],
                res=res.std(ddof=A.shape[1]), T=T)


def ruido_medidor():
    """Ruido lectura a lectura del HP en reposo (primeros 10 s de la grabación continua)."""
    h = np.genfromtxt(DATOS / "hp8153a_20261127_133952.csv", delimiter=",", names=True, comments="#")
    m = h["t_s"] < 10.5
    P = h["potencia_W"][m] * 1e6
    return np.std(np.diff(P)) / np.sqrt(2), np.polyfit(h["t_s"][m], P, 1)[0], P.mean(), m.sum()


def resumen_interferometro():
    print(f"\n== Interferómetro (supuesto: {LAMBDA_2:.1f} nm por franja) ==")
    ruido, tend, pmed, n = ruido_medidor()
    amp = []
    for nombre, _ in SECUENCIAS:
        p = cargar_pasos(nombre)["potencia_W"] * 1e6
        p = p[p > P_ESPURIA_UW]
        amp.append((np.percentile(p, 98) - np.percentile(p, 2)) / 2)
    A = np.mean(amp)
    pend = A * 2 * np.pi / LAMBDA_2
    print(f"[ruido] {n} lecturas en reposo: ruido {ruido:.3f} µW; amplitud media {A:.1f} µW; "
          f"pendiente máxima {pend:.3f} µW/nm -> {ruido/pend:.2f} nm equivalentes en el flanco")
    pmin, pmax = 10.0, 31.0
    cc = (2 * pmed - pmax - pmin) / (pmax - pmin)
    dpdx = (pmax - pmin) / 2 * np.sqrt(1 - cc**2) * 2 * np.pi / LAMBDA_2
    print(f"[deriva en reposo] tendencia {tend:.3f} µW/s a {pmed:.1f} µW -> ~{tend/dpdx:.1f} nm/s "
          f"(extremos supuestos {pmin}-{pmax} µW)")

    for nombre, desc in SECUENCIAS:
        partes = xi_de_secuencia(nombre)
        txt = []
        for q in partes:
            txt.append(f"{q['s']}: pendiente {np.polyfit(q['xe'], q['xi'], 1)[0]:.2f}")
        if len(partes) == 2:
            a = ajuste_escala_deriva(partes)
            dur = a["T"][-1]
            txt.append(f"escala {a['s']:.2f}±{a['es']:.2f}, deriva {a['d']:.2f}±{a['ed']:.2f} nm/s, "
                       f"histéresis {a['h']:.0f}±{a['eh']:.0f} nm, residuo {a['res']:.0f} nm, "
                       f"duración {dur:.0f} s (deriva acumulada {a['d']*dur:.0f} nm)")
            q1, q2 = partes
            cierre = (q2["xi"][-1] - q1["xi"][0]) - (q2["xe"][-1] - q1["xe"][0])
            txt.append(f"cierre {cierre:.0f} nm")
        print(f"{nombre[11:26]} ({desc}) | " + " | ".join(txt))
    q = xi_de_secuencia(SEC_ORIGEN)[0]
    for a, b in ((500, 8000), (8000, 10001)):
        m = (q["xe"] >= a) & (q["xe"] <= b)
        print(f"origen, tramo {a}-{b} nm: pendiente {np.polyfit(q['xe'][m], q['xi'][m], 1)[0]:.2f}")
    v = np.ptp(q["xe"]) / (q["t"][-1] - q["t"][0])
    print(f"origen: avance {v:.1f} nm/s; una deriva de 1,3 nm/s cambia la pendiente en ±{1.3/v:.2f}")


def pasos_carro():
    """Avance del carro por paso (Δx_i), normalizado por el paso comandado, solo en el flanco de la franja."""
    rel_i, rel_e, info = [], [], []
    for nombre, _ in SECUENCIAS:
        D = cargar_pasos(nombre)
        paso_cmd = float(D["meta"]["paso"].split()[0])
        for q in xi_de_secuencia(nombre):
            flanco = np.abs(q["c"]) < 0.8
            ok = flanco[1:] & flanco[:-1]
            dxi = np.abs(np.diff(q["xi"]))[ok] / paso_cmd
            dxe = np.abs(np.diff(q["xe"]))[ok] / paso_cmd
            rel_i.append(dxi); rel_e.append(dxe)
            anom = np.abs(np.diff(q["xi"]) - np.diff(q["xe"]))[ok]
            rho1, p1 = spearmanr(anom, np.abs(q["et"][1:][ok]))
            rho2, p2 = spearmanr(anom, q["sd"][1:][ok])
            info.append((nombre[11:26], q["s"], ok.sum(), rho1, p1, rho2, p2))
    rel_i = np.concatenate(rel_i); rel_e = np.concatenate(rel_e)
    print(f"\n[pasos] {len(rel_i)} pasos en el flanco: carro/comandado mediana {np.median(rel_i):.2f}, "
          f"p10 {np.percentile(rel_i,10):.2f}, p90 {np.percentile(rel_i,90):.2f}, "
          f"<0,25: {np.mean(rel_i<0.25)*100:.0f} %, >2: {np.mean(rel_i>2)*100:.0f} % | "
          f"encoder/comandado mediana {np.median(rel_e):.2f}, p10 {np.percentile(rel_e,10):.2f}, p90 {np.percentile(rel_e,90):.2f}")
    for nom, s, n, r1, p1, r2, p2 in info:
        print(f"[correlación] {nom} {s:6s} N={n:3d}: rho(|Δx_i-Δx_e|, |e_t|) = {r1:+.2f} (p={p1:.2f}), "
              f"rho(·, desvío) = {r2:+.2f} (p={p2:.2f})")
    return rel_i, rel_e


def figura_interferometro():
    fig, axs = plt.subplots(2, 2, figsize=(ANCHO_TEXTO, 4.6),
                            gridspec_kw={"hspace": 0.45, "wspace": 0.3, "height_ratios": [1, 1.3]})

    # izquierda: 1000 pasos de 10 nm desde el origen
    q, = xi_de_secuencia(SEC_ORIGEN)
    axs[0, 0].plot(q["xe"] / 1e3, q["p"], "-o", ms=1.2, lw=0.5, color=COLORES["ida"])
    axs[0, 0].set_ylabel(r"$P$ [$\mu$W]")
    axs[0, 0].set_xlabel(r"$x_e - x_0$ [$\mu$m]")
    axs[0, 0].set_ylim(5, 37)
    titulo(axs[0, 0], "pasos de 10 nm desde el origen")
    axs[1, 0].plot(q["xe"] / 1e3, q["xi"] / 1e3, "-", lw=1.2, color=COLORES["ida"], label="ida")
    axs[1, 0].plot([0, 10], [0, 10], "--", color=COLORES["gris"], lw=0.9, label="pendiente 1")
    axs[1, 0].set_xlim(0, 10); axs[1, 0].set_ylim(0, 10)
    axs[1, 0].set_xlabel(r"$x_e - x_0$ [$\mu$m]")
    axs[1, 0].set_ylabel(r"$x_i - x_0$ [$\mu$m]")
    axs[1, 0].legend(loc="lower right")

    # derecha: ida y vuelta con pasos de 20 nm, con la deriva descontada
    partes = xi_de_secuencia(SEC_IDAVUELTA)
    a = ajuste_escala_deriva(partes)
    t0 = partes[0]["t"][0]
    for q in partes:
        axs[0, 1].plot(q["xe"], q["p"], "-o", ms=2.2, lw=0.7, color=COLORES[q["s"]], label=q["s"])
        xi_c = q["xi"] - a["d"] * (q["t"] - t0)
        axs[1, 1].plot(q["xe"], xi_c, "o", ms=2.4, color=COLORES[q["s"]], label=q["s"])
        sig = 0.5 if q["s"] == "ida" else -0.5
        xx = np.array([q["xe"].min(), q["xe"].max()])
        axs[1, 1].plot(xx, a["s"] * xx + a["h"] * sig + a["c"], "-", color=COLORES[q["s"]], lw=1.0)
    axs[0, 1].set_ylabel(r"$P$ [$\mu$W]")
    axs[0, 1].set_xlabel(r"$x_e - x_0$ [nm]")
    axs[0, 1].set_ylim(5, 37)
    axs[0, 1].legend(loc="lower right", ncol=2)
    titulo(axs[0, 1], "pasos de 20 nm, ida y vuelta, a 1 mm")
    lim = [-30, 1030]
    axs[1, 1].plot(lim, lim, "--", color=COLORES["gris"], lw=0.9, label="pendiente 1")
    axs[1, 1].set_xlim(lim); axs[1, 1].set_ylim(-100, 1130)
    axs[1, 1].set_xlabel(r"$x_e - x_0$ [nm]")
    axs[1, 1].set_ylabel(r"$x_i - d\,t$ [nm]")
    axs[1, 1].legend(loc="lower right")

    for ax, l in zip(axs.flat, "abcd"):
        rotulo_panel(ax, l)
        coma_decimal(ax)
    guardar(fig, "res_interferometro")


def figura_pasos_carro(rel_i, rel_e):
    fig, axs = plt.subplots(1, 2, figsize=(ANCHO_TEXTO, 2.6), gridspec_kw={"wspace": 0.32})

    # (a) pasos de 1 nm vistos por el interferómetro
    D = cargar_pasos(SEC_1NM)
    xe = (D["pos_encoder_mm"] - D["pos_encoder_mm"][0]) * 1e6
    p = D["potencia_W"] * 1e6
    ok = p > P_ESPURIA_UW
    a, b = np.polyfit(xe[ok], p[ok], 1)
    res = p[ok] - (a * xe[ok] + b)
    ruido = ruido_medidor()[0]
    print(f"\n[1 nm] {ok.sum()} puntos, {np.ptp(xe):.0f} nm de encoder: pendiente {a:.3f} µW/nm, "
          f"r = {np.corrcoef(xe[ok], p[ok])[0,1]:.2f}, residuo {res.std():.2f} µW (= {res.std()/abs(a):.0f} nm), "
          f"ruido del medidor {ruido:.2f} µW (= {ruido/abs(a):.1f} nm con esta pendiente)")
    axs[0].plot(xe[ok], p[ok], "o", ms=2.5, color=COLORES["azul"], label="medido")
    xx = np.array([xe.min(), xe.max()])
    axs[0].plot(xx, a * xx + b, "-", color=COLORES["rojo"], lw=1.0, label="ajuste lineal")
    axs[0].set_xlabel(r"posición del encoder $x_e - x_0$ [nm]")
    axs[0].set_ylabel(r"$P$ [$\mu$W]")
    axs[0].legend(loc="lower right", fontsize=7.5)
    titulo(axs[0], "pasos de 1 nm, a 3 mm del origen")
    rotulo_panel(axs[0], "a")

    # (b) histograma del avance por paso, relativo al paso comandado
    bins = np.linspace(0, 3.5, 36)
    axs[1].hist(np.clip(rel_e, 0, 3.49), bins=bins, histtype="stepfilled", color=COLORES["azul"], alpha=0.35,
                label="motor (encoder)")
    axs[1].hist(np.clip(rel_i, 0, 3.49), bins=bins, histtype="step", color=COLORES["rojo"], lw=1.4,
                label="carro (interferómetro)")
    axs[1].axvline(1, color="black", lw=0.8, ls="--")
    axs[1].set_yscale("log")
    axs[1].set_xlabel("avance por paso / paso comandado")
    axs[1].set_ylabel("número de pasos")
    axs[1].legend(loc="upper right", fontsize=7.5)
    titulo(axs[1], "pasos de 10 y 20 nm, cuatro secuencias")
    rotulo_panel(axs[1], "b")
    coma_decimal(axs[0])
    axs[1].xaxis.set_major_formatter(axs[0].xaxis.get_major_formatter())
    guardar(fig, "res_pasos_carro")


SEC_LARGA = "test_pasos_20261127_121631.csv"   # secuencia F: 50 µm ida y vuelta a 127,5 mm, una hora


def secuencia_larga(ventana_nm=1000):
    """Secuencia F: escala local por tramos, repetibilidad entre ida y vuelta y ajuste del modelo.
    Con tramos de 1 µm la correlación ida/vuelta es ~0,7; con tramos de 2,5 µm varía entre 0,65 y 0,9
    según dónde empiecen, por eso se usa 1 µm."""
    print("\n== Secuencia F (50 µm ida y vuelta a 127,5 mm) ==")
    D = cargar_pasos(SEC_LARGA)
    ida, vuelta = xi_de_secuencia(SEC_LARGA)
    print(f"{len(D['indice'])} puntos, {D['t_s'][-1]/60:.0f} min; ida {np.ptp(ida['xe'])/1e3:.1f} µm, "
          f"vuelta {np.ptp(vuelta['xe'])/1e3:.1f} µm; e_t RMS {np.sqrt(np.nanmean(D['error_nm']**2)):.2f} nm")
    bordes = np.arange(0, 50001, ventana_nm)
    esc = {}
    for q in (ida, vuelta):
        esc[q["s"]] = {}
        for a, b in zip(bordes[:-1], bordes[1:]):
            m = (q["xe"] >= a) & (q["xe"] < b)
            if q["xe"][m].size and q["xe"][m].min() < a + 0.1 * ventana_nm and q["xe"][m].max() > b - 0.1 * ventana_nm:
                esc[q["s"]][a] = np.polyfit(q["xe"][m], q["xi"][m], 1)[0]
    todas = np.r_[list(esc["ida"].values()), list(esc["vuelta"].values())]
    comunes = sorted(set(esc["ida"]) & set(esc["vuelta"]))
    e1 = np.array([esc["ida"][a] for a in comunes]); e2 = np.array([esc["vuelta"][a] for a in comunes])
    print(f"escala local en tramos de {ventana_nm/1e3:.1f} µm: {todas.min():.2f} a {todas.max():.2f}; "
          f"correlación ida/vuelta en {len(comunes)} tramos comunes {np.corrcoef(e1, e2)[0, 1]:.2f}")
    t_ida = np.interp(vuelta["xe"], ida["xe"], ida["t"])
    dt = vuelta["t"] - t_ida
    print(f"la vuelta pasa por cada punto entre {dt.min()/60:.0f} y {dt.max()/60:.0f} min después que la ida")
    a = ajuste_escala_deriva([ida, vuelta])
    print(f"modelo de escala única: s = {a['s']:.2f}, residuo {a['res']:.0f} nm")
    print(f"desplazamiento entre B y C: {(cargar_pasos(SEC_IDAVUELTA)['objetivo_mm'][0]-cargar_pasos('test_pasos_20261127_145942.csv')['objetivo_mm'][0])*1e6:+.0f} nm")


if __name__ == "__main__":
    aplicar_estilo()
    secuencia_larga()
    barridos_encoder()
    resumen_pasos()
    figura_encoder()
    resumen_interferometro()
    figura_interferometro()
    rel_i, rel_e = pasos_carro()
    figura_pasos_carro(rel_i, rel_e)
