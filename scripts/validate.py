#!/usr/bin/env python3
"""Comprueba que las series extraídas reproducen las cifras que rotula el autor.

Criterio: el valor extraído, redondeado con los mismos decimales que la etiqueta
de la diapositiva, debe ser igual a la etiqueta. Además se comprueban las tasas
medias de los «tres actos» y las identidades contables de las barras.

Uso:
    python scripts/validate.py [--data data]

Sale con código 1 si falla alguna comprobación.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path


def parse_label(text: str) -> tuple[float, int]:
    """'34.237' -> (34237, 0); '1,46' -> (1.46, 2); '-1,3' -> (-1.3, 1)."""
    t = text.replace("−", "-")
    if "," in t:
        ent, dec = t.split(",")
        return float(f"{ent.replace('.', '')}.{dec}"), len(dec)
    return float(t.replace(".", "")), 0


def rnd(value: float, dec: int) -> Decimal:
    """Redondeo comercial (0,15 -> 0,2), como el que imprime pgfplots."""
    return Decimal(repr(value)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP)


def load(data: Path, serie: str) -> dict:
    with (data / "series" / f"{serie}.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    key = next(iter(rows[0]))
    return {r[key]: {k: float(v) for k, v in r.items() if k != key} for r in rows}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    args = ap.parse_args()

    ctrl = json.loads((args.data / "controles.json").read_text(encoding="utf-8"))
    cache: dict = {}
    fails = 0
    results = []

    def get(serie):
        if serie not in cache:
            cache[serie] = load(args.data, serie)
        return cache[serie]

    print("Cifras rotuladas por el autor")
    for p in ctrl["puntos"]:
        target, dec = parse_label(p["valor"])
        value = get(p["serie"])[str(p["fila"])][p["columna"]]
        ok = rnd(value, dec) == rnd(target, dec)
        fails += not ok
        results.append({**p, "extraido": value, "ok": ok})
        print(f"  {'OK ' if ok else 'FALLA'}  D{p['diapositiva']:<2} {p['serie']:30s} {str(p['fila']):24s} "
              f"{p['columna']:28s} rótulo {p['valor']:>7s}  extraído {value:,.3f}")

    print("\nTasas medias anuales (crecimiento compuesto)")
    for t in ctrl["tasas_medias"]:
        s = get(t["serie"])
        a, b = s[str(t["desde"])][t["columna"]], s[str(t["hasta"])][t["columna"]]
        rate = ((b / a) ** (1 / (t["hasta"] - t["desde"])) - 1) * 100
        target, dec = parse_label(t["valor"])
        ok = rnd(rate, dec) == rnd(target, dec)
        fails += not ok
        results.append({**t, "extraido": rate, "ok": ok})
        print(f"  {'OK ' if ok else 'FALLA'}  {t['etiqueta']:13s} {t['desde']}–{t['hasta']}: "
              f"rótulo {t['valor']} %  calculado {rate:.3f} %")

    print("\nIdentidades contables")
    for idn in ctrl["identidades"]:
        for fila, vals in get(idn["serie"]).items():
            total = vals[idn["total"]]
            suma = sum(vals[c] for c in idn["suma"])
            ok = abs(total - suma) <= idn["tolerancia"] + 1e-9
            fails += not ok
            print(f"  {'OK ' if ok else 'FALLA'}  {idn['serie']:30s} {fila}: {total:+.1f} vs {suma:+.1f}")

    # Cuadro de pensiones (D9): las partidas suman el total, en euros y en % del PIB.
    pen = json.loads((args.data / "tablas" / "d09_pensiones.json").read_text(encoding="utf-8"))
    total = pen["gasto"]["total"]
    for bloque in ("gasto", "financiacion"):
        partes = [p["valor"] for p in pen[bloque]["partidas"]]
        s_eur, s_pct = sum(p[0] for p in partes), sum(p[1] for p in partes)
        ok = s_eur == total[0] and abs(s_pct - total[1]) <= 0.15
        fails += not ok
        print(f"  {'OK ' if ok else 'FALLA'}  d09_pensiones {bloque:12s}: {s_eur:,} M€ y {s_pct:.1f} % "
              f"frente a {total[0]:,} M€ y {total[1]} %")

    # Contraste entre diapositivas: la media móvil de D3 debe salir de la serie de D2.
    print("\nContraste entre diapositivas (informativo)")
    d2, d3 = get("d02_pib_per_capita"), get("d03_crecimiento_pc_mm10")
    worst = 0.0
    for year in range(1960, 2026):
        g = [(d2[str(y)]["pib_per_capita"] / d2[str(y - 1)]["pib_per_capita"] - 1) * 100
             for y in range(year - 9, year + 1)]
        worst = max(worst, abs(sum(g) / 10 - d3[str(year)]["espana"]))
    print(f"  Media móvil de D3 (España) recalculada desde D2: diferencia máxima {worst:.2f} p.p.")

    (args.data / "validacion.json").write_text(
        json.dumps({"fallos": fails, "comprobaciones": results}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"\n{'TODO CORRECTO' if fails == 0 else f'{fails} COMPROBACIONES FALLAN'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
