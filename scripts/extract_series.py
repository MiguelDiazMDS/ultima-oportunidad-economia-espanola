#!/usr/bin/env python3
"""Extrae las series de datos de los gráficos vectoriales de Slides_IE.pdf.

Las diapositivas de Jesús Fernández-Villaverde están hechas con LaTeX Beamer y
pgfplots: cada línea y cada barra es un trazado vectorial con coordenadas exactas.
Este script recupera esas coordenadas y las convierte a valores usando las marcas
de los ejes, emparejadas con sus etiquetas. No se mide nada a ojo.

Uso:
    python scripts/extract_series.py ruta/a/Slides_IE.pdf [--out data]

El PDF original está en https://www.sas.upenn.edu/~jesusfv/Slides_IE.pdf.
Hay que descargarlo a mano: el servidor rechaza las descargas automáticas.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import pymupdf

# Huella del PDF con el que se generaron los datos publicados.
PDF_SHA256 = "dcaa6636cb95bf039b9e6352d6d2e2d7de7bb1566669ba0d9cc3324eb18d5ca4"

# Colores de pgfplots usados por el autor (RGB redondeado a 2 decimales).
NAVY = (0.07, 0.23, 0.4)
ORANGE = (0.84, 0.49, 0.0)
CRIMSON = (0.6, 0.11, 0.19)
TEAL = (0.0, 0.5, 0.5)
GRAY = (0.37, 0.39, 0.41)
PINK = (0.74, 0.42, 0.47)
GRID = (0.82, 0.84, 0.85)


def rgb(c) -> tuple | None:
    return tuple(round(v, 2) for v in c) if c else None


def num(text: str) -> float | None:
    """Convierte una etiqueta en número: '−1,3' -> -1.3, '40.000' -> 40000."""
    t = text.replace("−", "-").replace("%", "").rstrip(",").strip()
    if t.count(".") and "," not in t and len(t.split(".")[-1]) == 3:
        t = t.replace(".", "")  # separador de miles
    t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


@dataclass
class Axis:
    """Correspondencia lineal entre coordenada del PDF y valor (opcionalmente log)."""

    a: float
    b: float
    log: bool
    max_resid_pt: float  # residuo máximo del ajuste en puntos tipográficos

    def __call__(self, pos: float) -> float:
        v = self.a + self.b * pos
        return math.exp(v) if self.log else v

    def inverse(self, value: float) -> float:
        v = math.log(value) if self.log else value
        return (v - self.a) / self.b


def fit_axis(positions: list[float], values: list[float], log: bool = False) -> Axis:
    if len(positions) != len(values) or len(positions) < 2:
        raise ValueError(f"marcas ({len(positions)}) y etiquetas ({len(values)}) no casan")
    ys = [math.log(v) for v in values] if log else list(values)
    n = len(positions)
    mx, my = sum(positions) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in positions)
    b = sum((x - mx) * (y - my) for x, y in zip(positions, ys)) / sxx
    a = my - b * mx
    resid = max(abs((y - a) / b - x) for x, y in zip(positions, ys))
    return Axis(a, b, log, resid)


class Chart:
    def __init__(self, doc: pymupdf.Document, page: int):
        self.page_index = page
        self.page = doc[page]
        self.drawings = self.page.get_drawings()
        self.words = self.page.get_text("words")

    # --- ejes -----------------------------------------------------------------
    def _tick_segments(self):
        """Marcas de eje: segmentos cortos grises de grosor 0,2."""
        xt, yt = [], []
        for d in self.drawings:
            if rgb(d.get("color")) != GRID:
                continue
            for it in d["items"]:
                if it[0] != "l":
                    continue
                p, q = it[1], it[2]
                if abs(p.x - q.x) < 0.01 and 2 < abs(p.y - q.y) < 6:
                    xt.append((p.x, max(p.y, q.y)))
                elif abs(p.y - q.y) < 0.01 and 2 < abs(p.x - q.x) < 6:
                    yt.append((min(p.x, q.x), p.y))
        return xt, yt

    def axes(self, xlog=False, ylog=False, xlabels=None):
        xt, yt = self._tick_segments()
        x_axis_y = max(y for _, y in xt)
        y_axis_x = min(x for x, _ in yt)
        xticks = sorted({round(x, 2) for x, _ in xt})
        yticks = sorted({round(y, 2) for _, y in yt}, reverse=True)  # de abajo arriba

        # Etiquetas del eje Y: números a la izquierda del eje.
        ylab = sorted(
            ((w[1] + w[3]) / 2, num(w[4]))
            for w in self.words
            if w[2] <= y_axis_x + 0.5 and num(w[4]) is not None
        )
        yvals = [v for _, v in sorted(ylab, reverse=True)]
        y = fit_axis(yticks, yvals, ylog)

        if xlabels is None:
            # Etiquetas del eje X: números bajo el eje.
            xlab = sorted(
                ((w[0] + w[2]) / 2, num(w[4]))
                for w in self.words
                if w[1] >= x_axis_y and w[1] < x_axis_y + 15 and num(w[4]) is not None
            )
            xlabels = [v for _, v in xlab]
        x = fit_axis(xticks, xlabels, xlog) if xlabels else None
        return x, y

    # --- trazados -------------------------------------------------------------
    def polyline(self, color, min_points=20) -> list[tuple[float, float]]:
        cands = [
            d
            for d in self.drawings
            if rgb(d.get("color")) == color
            and sum(1 for it in d["items"] if it[0] == "l") >= min_points
        ]
        if len(cands) != 1:
            raise RuntimeError(f"pág. {self.page_index}: {len(cands)} trazados de color {color}")
        items = [it for it in cands[0]["items"] if it[0] == "l"]
        pts = [(items[0][1].x, items[0][1].y)] + [(it[2].x, it[2].y) for it in items]
        return pts

    def bars(self, color) -> list[pymupdf.Rect]:
        rects = []
        for d in self.drawings:
            if rgb(d.get("fill")) != color:
                continue
            for it in d["items"]:
                if it[0] == "re" and it[1].width < 60 and it[1].height > 0.5:
                    rects.append(it[1])
        # Se descartan los cuadraditos de la leyenda (alto y ancho < 8 pt, fuera del eje)
        return sorted(rects, key=lambda r: r.x0)

    def label_for(self, rect: pymupdf.Rect, used: set) -> tuple[float, str]:
        """Etiqueta numérica centrada sobre (o bajo) una barra."""
        cx = (rect.x0 + rect.x1) / 2
        best = None
        for i, w in enumerate(self.words):
            v = num(w[4])
            if v is None or i in used or "," not in w[4]:
                continue
            dx = abs((w[0] + w[2]) / 2 - cx)
            dy = min(abs(w[3] - rect.y0), abs(w[1] - rect.y1))
            if dx < 4 and dy < 14:
                score = dx + dy / 10
                if best is None or score < best[0]:
                    best = (score, i, v, w[4])
        if best is None:
            raise RuntimeError(f"pág. {self.page_index}: barra sin etiqueta en x={cx:.1f}")
        used.add(best[1])
        return best[2], best[3]


def bar_value(rect, yaxis: Axis) -> float:
    zero = yaxis.inverse(0) if not yaxis.log else None
    top, bottom = yaxis(rect.y0), yaxis(rect.y1)
    # La barra arranca en cero: el extremo lejano del cero es el valor.
    return top if abs(rect.y1 - zero) < abs(rect.y0 - zero) else bottom


# ----------------------------------------------------------------------------
# Definición de cada gráfico
# ----------------------------------------------------------------------------


def annual(chart, x, y, colors: dict, first: int, last: int):
    cols = {}
    for name, color in colors.items():
        pts = chart.polyline(color)
        years = [x(px) for px, _ in pts]
        if len(pts) != last - first + 1:
            raise RuntimeError(f"{name}: {len(pts)} puntos, se esperaban {last - first + 1}")
        drift = max(abs(yr - (first + i)) for i, yr in enumerate(years))
        if drift > 0.05:
            raise RuntimeError(f"{name}: los puntos no caen en años enteros (desvío {drift:.3f})")
        cols[name] = [y(py) for _, py in pts]
    rows = [[first + i] + [cols[n][i] for n in colors] for i in range(last - first + 1)]
    return rows, {"max_desvio_x": round(drift, 4)}


def monthly(chart, x, y, colors: dict):
    cols, keys = {}, None
    for name, color in colors.items():
        pts = chart.polyline(color)
        stamps = []
        for px, _ in pts:
            t = x(px)
            m = round((t - math.floor(t)) * 12 + 0.5)  # pgfplots: año + (mes − 0,5)/12
            yr = math.floor(t)
            if m == 13:
                yr, m = yr + 1, 1
            stamps.append(f"{yr}-{m:02d}")
        if keys is None:
            keys = stamps
        elif stamps != keys:
            raise RuntimeError(f"{name}: fechas distintas al resto de series")
        cols[name] = [y(py) for _, py in pts]
    if len(set(keys)) != len(keys):
        raise RuntimeError("meses duplicados en la serie mensual")
    rows = [[k] + [cols[n][i] for n in colors] for i, k in enumerate(keys)]
    return rows, {}


def grouped_bars(chart, y, groups: list[str], colors: dict):
    """Barras agrupadas por periodo. Cada barra se asigna al periodo cuya marca del eje X
    tiene más cerca. Una barra de valor 0 no se dibuja: se toma su etiqueta ('0,0')."""
    xt, _ = chart._tick_segments()
    centers = sorted({round(x, 2) for x, _ in xt})
    if len(centers) != len(groups):
        raise RuntimeError(f"{len(centers)} marcas en X para {len(groups)} periodos")
    zero_y = y.inverse(0)
    used: set = set()
    cols, labels = {}, {}
    for name, color in colors.items():
        rects = [r for r in chart.bars(color) if r.width > 9]  # fuera la leyenda (7 pt)
        slot = {}
        for r in rects:
            cx = (r.x0 + r.x1) / 2
            g = min(range(len(centers)), key=lambda i: abs(centers[i] - cx))
            if g in slot:
                raise RuntimeError(f"{name}: dos barras en el periodo {groups[g]}")
            slot[g] = r
        offsets = [((r.x0 + r.x1) / 2) - centers[g] for g, r in slot.items()]
        offset, width = sum(offsets) / len(offsets), rects[0].width
        cols[name], labels[name] = [], []
        for g in range(len(groups)):
            r = slot.get(g)
            if r is None:  # barra de altura cero
                cx = centers[g] + offset
                r0 = pymupdf.Rect(cx - width / 2, zero_y, cx + width / 2, zero_y)
                v_lab, txt = chart.label_for(r0, used)
                if v_lab != 0:
                    raise RuntimeError(f"{name}: falta la barra de {groups[g]} y su etiqueta es {txt}")
                cols[name].append(0.0)
                labels[name].append(0.0)
                continue
            v_lab, txt = chart.label_for(r, used)
            v_geo = bar_value(r, y)
            if abs(v_geo - v_lab) > 0.051:
                raise RuntimeError(f"{name}: barra {v_geo:.3f} ≠ etiqueta {txt}")
            cols[name].append(v_lab)
            labels[name].append(round(v_geo, 3))
    rows = [[g] + [cols[n][i] for n in colors] for i, g in enumerate(groups)]
    return rows, {"altura_geometrica": labels}


def extract(doc) -> list[dict]:
    out = []

    def add(id_, slide, page, title, unit, columns, rows, decimals, calib, notes=""):
        out.append(
            dict(
                id=id_,
                diapositiva=slide,
                pagina_pdf=page + 1,
                titulo=title,
                unidad=unit,
                columnas=columns,
                filas=[
                    [r[0]] + [round(v, decimals) if isinstance(v, float) else v for v in r[1:]]
                    for r in rows
                ],
                calibracion=calib,
                notas=notes,
            )
        )

    # D2 · PIB real per cápita 1800–2025 (escala logarítmica)
    c = Chart(doc, 3)
    x, y = c.axes(ylog=True)
    rows, extra = annual(c, x, y, {"pib_per_capita": NAVY}, 1800, 2025)
    add("d02_pib_per_capita", 2, 3, "PIB real per cápita, 1800–2025",
        "euros de 2025 por habitante", ["año", "pib_per_capita"], rows, 0,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra},
        "Prados de la Escosura enlazado con la serie reciente del INE (según el autor en la charla).")

    # D3 · Crecimiento del PIB real per cápita, media móvil de 10 años
    c = Chart(doc, 6)
    x, y = c.axes()
    rows, extra = annual(c, x, y, {"espana": NAVY, "eeuu": ORANGE, "media_ale_fra_ita": CRIMSON}, 1960, 2025)
    add("d03_crecimiento_pc_mm10", 3, 6, "Crecimiento del PIB real per cápita, 1960–2025",
        "media móvil de diez años, % anual", ["año", "espana", "eeuu", "media_ale_fra_ita"], rows, 3,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra})

    # D4 · Convergencia, 1950–2025
    c = Chart(doc, 7)
    x, y = c.axes()
    rows, extra = annual(c, x, y, {"pct_media_ale_fra_ita": CRIMSON, "pct_eeuu": ORANGE}, 1950, 2025)
    add("d04_convergencia", 4, 7, "Convergencia, 1950–2025",
        "PIB real per cápita de España en PPA, % del de la referencia",
        ["año", "pct_media_ale_fra_ita", "pct_eeuu"], rows, 3,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra})

    # D5 · Salarios reales
    c = Chart(doc, 8)
    x, y = c.axes()
    rows, extra = annual(c, x, y, {"remuneracion_media": NAVY}, 1960, 2025)
    add("d05_remuneracion_asalariado", 5, 8, "Salarios reales",
        "remuneración media por asalariado, euros de 2025", ["año", "remuneracion_media"], rows, 0,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra},
        "Incluye cotizaciones sociales (según el autor en la charla).")

    # D6 · Contabilidad del crecimiento
    c = Chart(doc, 10)
    _, y = c.axes(xlabels=[])
    periods = ["1959–1975", "1975–1985", "1985–2007", "2007–2013", "2013–2019", "2019–2024"]
    rows, extra = grouped_bars(c, y, periods,
                               {"pib": GRAY, "capital": ORANGE, "trabajo": TEAL, "ptf": NAVY})
    add("d06_contabilidad_crecimiento", 6, 10, "Contabilidad del crecimiento",
        "crecimiento medio anual del PIB real y contribución de cada factor, puntos porcentuales",
        ["periodo", "pib", "capital", "trabajo", "ptf"], rows, 1,
        {"resid_y_pt": y.max_resid_pt, **extra}, "ptf = productividad total de los factores.")

    # D7 · Crecimiento del PIB y de la población
    c = Chart(doc, 11)
    _, y = c.axes(xlabels=[])
    periods7 = ["1959–1975", "1975–1985", "1985–2007", "2007–2013", "2013–2019", "2019–2025"]
    rows, extra = grouped_bars(c, y, periods7, {"pib": GRAY, "poblacion": ORANGE, "pib_per_capita": NAVY})
    add("d07_pib_poblacion", 7, 11, "Crecimiento del PIB y de la población",
        "crecimiento medio anual, %", ["periodo", "pib", "poblacion", "pib_per_capita"], rows, 1,
        {"resid_y_pt": y.max_resid_pt, **extra},
        "El último periodo es 2019–2025 aquí y 2019–2024 en la diapositiva 6, como en el original.")

    # D8 · Población 1995–2126
    c = Chart(doc, 13)
    x, y = c.axes()
    rows, extra = annual(c, x, y, {"observada_y_luego_sin_saldo": NAVY, "sin_saldo_desde_1995": CRIMSON}, 1995, 2126)
    add("d08_poblacion", 8, 13, "Población",
        "población de España, millones",
        ["año", "observada_y_luego_sin_saldo", "sin_saldo_desde_1995"], rows, 3,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra},
        "Primera serie: observada hasta 2026; después, sin saldo migratorio. "
        "Segunda: escenario sin saldo migratorio desde 1995.")

    # D10 · Gasto en pensiones, % del PIB
    c = Chart(doc, 15)
    _, y = c.axes(xlabels=[])
    used: set = set()
    rows, geo = [], {}
    for name, color in [("2000", GRAY), ("2025", NAVY), ("2050, Seguridad Social", PINK), ("2050, AIReF", CRIMSON)]:
        (r,) = [r for r in c.bars(color) if r.width > 9]
        v_lab, txt = c.label_for(r, used)
        v_geo = bar_value(r, y)
        if abs(v_geo - v_lab) > 0.051:
            raise RuntimeError(f"D10 {name}: barra {v_geo:.3f} ≠ etiqueta {txt}")
        rows.append([name, v_lab])
        geo[name] = round(v_geo, 3)
    add("d10_gasto_pensiones", 10, 15, "Pensiones", "gasto en pensiones, % del PIB",
        ["referencia", "pct_pib"], rows, 1, {"resid_y_pt": y.max_resid_pt, "altura_geometrica": geo})

    # D11 · Déficit público
    c = Chart(doc, 16)
    x, y = c.axes()
    rows, extra = annual(c, x, y, {"total": NAVY, "estructural": CRIMSON}, 1995, 2025)
    add("d11_deficit_publico", 11, 16, "Déficit público",
        "déficit de las Administraciones públicas, % del PIB", ["año", "total", "estructural"], rows, 3,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra},
        "Valores positivos = déficit. Línea de referencia: límite del 3 %.")

    # D12 · Rentabilidad del bono a 10 años
    c = Chart(doc, 17)
    x, y = c.axes()
    rows, extra = monthly(c, x, y, {"espana": NAVY, "italia": TEAL, "francia": CRIMSON, "reino_unido": ORANGE})
    add("d12_bono_10_anos", 12, 17, "Tipos de interés", "rentabilidad del bono a 10 años, %",
        ["mes", "espana", "italia", "francia", "reino_unido"], rows, 3,
        {"resid_x_pt": x.max_resid_pt, "resid_y_pt": y.max_resid_pt, **extra},
        "Serie mensual.")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    ap.add_argument("--force", action="store_true", help="aceptar un PDF con otra huella")
    args = ap.parse_args()

    digest = hashlib.sha256(args.pdf.read_bytes()).hexdigest()
    if digest != PDF_SHA256 and not args.force:
        print(f"La huella del PDF ({digest}) no coincide con la esperada.\n"
              "Puede ser otra versión de las diapositivas. Usa --force para continuar.", file=sys.stderr)
        return 1

    series = extract(pymupdf.open(args.pdf))
    sdir = args.out / "series"
    sdir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "fuente": {
            "autor": "Jesús Fernández-Villaverde",
            "titulo": "La economía española ante una nueva legislatura: ¿una última oportunidad?",
            "evento": "IE University, Madrid, 3 de diciembre de 2026",
            "diapositivas": "https://www.sas.upenn.edu/~jesusfv/Slides_IE.pdf",
            "video": "https://youtu.be/D-E3K2hGevY",
            "pdf_sha256": digest,
        },
        "metodo": "Coordenadas vectoriales de pgfplots convertidas con las marcas de los ejes "
                  "(scripts/extract_series.py). Barras: valor de la etiqueta del autor, "
                  "contrastado con la altura de la barra.",
        "series": [],
    }
    for s in series:
        path = sdir / f"{s['id']}.csv"
        with path.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(s["columnas"])
            w.writerows(s["filas"])
        meta = {k: v for k, v in s.items() if k != "filas"}
        meta["archivo"] = f"series/{s['id']}.csv"
        meta["n_filas"] = len(s["filas"])
        manifest["series"].append(meta)
        print(f"{s['id']:32s} {len(s['filas']):4d} filas  ->  {path.relative_to(args.out.parent)}")
    (args.out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
