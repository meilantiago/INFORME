"""Inserta (o reemplaza) un fondo SVG tenue como primer hijo de cada <section>.
Uso: python fondos.py <carpeta slides>
Idempotente: el fondo lleva class="bg" y se reemplaza si ya existe."""
import math, re, sys, pathlib

INK, PAPER = "#15171A", "#F3F3F1"
# Mismos colores que las figuras del informe: rojo = láser/interferómetro, azul = encoder.
ROJO = ("#C0392B", "#F2786A")
AZUL = ("#1F5FA8", "#8AB0EC")
DARK = {"portada", "pregunta", "simulacion", "conclusion", "detras"}

SECCION = {
    "portada": "laser", "para-que": "laser", "escala": "laser", "pregunta": "laser",
    "engranaje": "imanes", "simulacion": "imanes", "error-sensor": "imanes",
    "construccion": "imanes", "servo": "imanes",
    "encoder": "encoder", "seguimiento": "encoder",
    "michelson": "franjas", "franjas": "franjas", "saltos": "franjas",
    "juego": "franjas", "escala-variable": "franjas",
    "conclusion": "husillo", "sigue": "husillo", "detras": "husillo",
}
LABEL = {
    "laser": "Fondo decorativo: un haz láser que se enfoca",
    "imanes": "Fondo decorativo: imanes alternados y sus líneas de campo",
    "encoder": "Fondo decorativo: marcas de un encoder y una escalera de pasos",
    "franjas": "Fondo decorativo: franjas de interferencia medidas punto por punto",
    "husillo": "Fondo decorativo: la rosca de un husillo con su carro",
}

f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")


def laser(c, a, op, big=False):
    # Haz gaussiano que se enfoca en (x0, y0); despues, puntos "escritos".
    x0, y0 = (1380, 1012) if big else (1440, 1010)
    w0, zr, wmax = (6, 130, 64) if big else (5, 110, 70)
    xs = range(0 if big else 560, 1921, 20)
    up, dn = [], []
    for x in xs:
        z = x - x0
        w = min(w0 * math.sqrt(1 + (z / zr) ** 2), wmax)
        up.append(f"{f(x)},{f(y0 - w)}"); dn.append(f"{f(x)},{f(y0 + w)}")
    poly = " ".join(up + dn[::-1])
    out = [f'<g opacity="{op}">',
           f'<polygon points="{poly}" fill="{c}" fill-opacity="0.35"/>',
           f'<polyline points="{" ".join(up)}" fill="none" stroke="{c}" stroke-width="2"/>',
           f'<polyline points="{" ".join(dn)}" fill="none" stroke="{c}" stroke-width="2"/>',
           f'<line x1="{0 if big else 560}" y1="{y0}" x2="1920" y2="{y0}" stroke="{c}" stroke-width="1.5" stroke-dasharray="4 10"/>',
           '</g>',
           f'<circle cx="{x0}" cy="{y0}" r="{9 if big else 6}" fill="{a}" opacity="{op * 2.2:.2f}"/>']
    return "".join(out)


def imanes(c, a, op):
    # Fila de imanes alternados al pie, con arcos de campo entre vecinos.
    y, w, h, p = 1028, 44, 36, 64
    out = [f'<g opacity="{op * 0.75:.3f}">']
    for i, x in enumerate(range(-20, 1940, p)):
        fill = c if i % 2 == 0 else "none"
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{c}" stroke-width="2"/>')
        cx = x + w / 2
        for r in (18, 30, 42):
            out.append(f'<path d="M{f(cx)} {y} A{f(p / 2)} {r} 0 0 1 {f(cx + p)} {y}" fill="none" stroke="{c}" stroke-width="1.5"/>')
    out.append('</g>')
    return "".join(out)


def encoder(c, a, op):
    # Regla de encoder al pie y una escalera de pasos a la derecha.
    out = [f'<g opacity="{op}" stroke="{c}">',
           f'<line x1="0" y1="1062" x2="1920" y2="1062" stroke-width="2"/>']
    for i, x in enumerate(range(0, 1921, 12)):
        L = 34 if i % 10 == 0 else (22 if i % 5 == 0 else 12)
        out.append(f'<line x1="{x}" y1="1062" x2="{x}" y2="{1062 - L}" stroke-width="{2 if L == 34 else 1.2}"/>')
    out.append('</g>')
    pts, x, y = [], 1340, 1010
    for _ in range(12):
        pts += [f"{x},{y}", f"{x + 48},{y}"]; x += 48; y -= 14
        pts.append(f"{x},{y}")
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{a}" stroke-width="3" opacity="{op * 1.8:.2f}"/>')
    return "".join(out)


def franjas(c, a, op):
    # Intensidad cos^2 a lo largo del pie, con muestras como puntos.
    y0, A, per = 1050, 46, 316
    xs = [i * 6 for i in range(0, 321)]
    curva = " ".join(f"{x},{f(y0 - A * math.cos(math.pi * x / per) ** 2)}" for x in xs)
    out = [f'<g opacity="{op}">',
           f'<polyline points="{curva}" fill="none" stroke="{c}" stroke-width="2"/>']
    for x in range(0, 1921, 22):
        out.append(f'<circle cx="{x}" cy="{f(y0 - A * math.cos(math.pi * x / per) ** 2)}" r="4" fill="{c}"/>')
    out.append('</g>')
    xa = 1430
    out.append(f'<circle cx="{xa}" cy="{f(y0 - A * math.cos(math.pi * xa / per) ** 2)}" r="7" fill="{a}" opacity="{op * 2:.2f}"/>')
    return "".join(out)


def husillo(c, a, op):
    # Husillo roscado al pie, con la tuerca/carro en acento.
    y1, y2 = 1018, 1058
    out = [f'<g opacity="{op}" stroke="{c}" fill="none">',
           f'<line x1="0" y1="{y1}" x2="1920" y2="{y1}" stroke-width="2"/>',
           f'<line x1="0" y1="{y2}" x2="1920" y2="{y2}" stroke-width="2"/>']
    for x in range(-20, 1940, 20):
        out.append(f'<line x1="{x}" y1="{y2}" x2="{x + 14}" y2="{y1}" stroke-width="1.5"/>')
    out.append(f'<rect x="1360" y="{y1 - 20}" width="200" height="{y2 - y1 + 40}" rx="8" fill="{c}" fill-opacity="0.4" stroke="{c}" stroke-width="2"/>')
    out.append('</g>')
    return "".join(out)


DIBUJO = {"laser": laser, "imanes": imanes, "encoder": encoder, "franjas": franjas, "husillo": husillo}


def fondo(sid):
    dark = sid in DARK
    c = PAPER if dark else INK
    a = (AZUL if SECCION[sid] == "encoder" else ROJO)[1 if dark else 0]
    op = 0.09 if dark else 0.06
    tema = SECCION[sid]
    body = laser(c, a, op, big=True) if sid == "portada" else DIBUJO[tema](c, a, op)
    return (f'<svg class="bg" width="1920" height="1080" viewBox="0 0 1920 1080" '
            f'aria-label="{LABEL[tema]}" style="position:absolute; left:0; top:0;">{body}</svg>')


def main(carpeta):
    for p in sorted(pathlib.Path(carpeta).glob("*.html")):
        sid = p.stem
        s = p.read_text(encoding="utf-8").replace("\r\n", "\n")
        s = re.sub(r'<svg class="bg"[^>]*>.*?</svg>\n?', "", s, flags=re.S)
        m = re.match(r"(<section[^>]*>\n?)", s)
        assert m, sid
        nuevo = fondo(sid)
        assert len(nuevo.encode()) < 52_000, (sid, len(nuevo))
        s = m.group(1) + nuevo + "\n" + s[m.end():]
        p.write_bytes(s.encode("utf-8"))
        print(sid, SECCION[sid], len(nuevo), "bytes")


if __name__ == "__main__":
    main(sys.argv[1])
