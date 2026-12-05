#!/usr/bin/env python3
"""Comprueba que los capítulos solo usan datos y palabras del autor.

1. Cada directiva (::cita, ::grafico, ::tabla, ::diapositiva, ::medidas) apunta a algo que
   existe en data/.
2. Cada cita insertada en el texto figura en la cabecera del capítulo, y al revés.
3. Los números que salen de una serie se escriben enlazados, {{serie|fila|columna|decimales}},
   y se calculan desde data/series. El script comprueba que cada enlace existe.
4. Cualquier otro número del texto tiene que haberlo escrito o dicho el autor: en una
   diapositiva, en un cuadro, en un rótulo de sus gráficos o en una de sus citas. Los años
   (1800–2126) se aceptan siempre.

Uso:
    python scripts/check_contenido.py            # comprobar
    python scripts/check_contenido.py --enlaces  # listar además el valor de cada enlace

Sale con código 1 si hay algún problema.
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CAPS = ROOT / "content" / "capitulos"

NUM = re.compile(r"(?<![\d.,])(?:[−-]?\d{1,3}(?:\.\d{3})+(?:,\d+)?|[−-]?\d+(?:,\d+)?)(?![\d])")
DIRECTIVE = re.compile(r"^::(\w+)\{([^}]*)\}\s*$", re.M)
BIND = re.compile(r"\{\{([^|}]+)\|([^|}]+)\|([^|}]+)\|(\d)\}\}")


def es_number(value: float, dec: int) -> str:
    """34237 -> '34.237'; -0.363, 1 -> '−0,4'."""
    s = f"{abs(value):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if dec == 0 and abs(value) < 10000:
        s = s.replace(".", "") if abs(value) < 1000 else s
    return ("−" if round(value, dec) < 0 else "") + s


def load_series() -> dict[str, dict[str, dict[str, float]]]:
    out = {}
    for path in (DATA / "series").glob("*.csv"):
        with path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        key = next(iter(rows[0]))
        out[path.stem] = {r[key]: {k: float(v) for k, v in r.items() if k != key} for r in rows}
    return out


def resolve(series, sid, row, col, dec) -> str:
    return es_number(series[sid][row][col], int(dec))


def author_numbers() -> set[str]:
    """Todo número escrito o dicho por el autor (solo textos suyos, no metadatos)."""
    load = lambda n: json.loads((DATA / n).read_text(encoding="utf-8"))
    texts = [c["texto"] + " " + c.get("contexto", "") for c in load("citas.json")["citas"]]
    for s in load("textos_diapositivas.json"):
        for v in s["vinetas"]:
            texts += [v["texto"], *v["sub"]]
    texts += [p["valor"] for p in load("controles.json")["puntos"]]
    texts += [t["valor"] for t in load("controles.json")["tasas_medias"]]
    texts += [m["texto"] for m in load("medidas.json")["medidas"]]
    for p in (DATA / "tablas").glob("*.json"):
        t = json.loads(p.read_text(encoding="utf-8"))
        texts.append(json.dumps(t.get("escenarios", []), ensure_ascii=False))
    found = set()
    for t in texts:
        for tok in NUM.findall(t):
            found.add(tok.replace("-", "−"))
    # Los cuadros guardan los números sin formato (218321, 12.9): se añaden con formato.
    for p in (DATA / "tablas").glob("*.json"):
        for a, b in re.findall(r"\[(\d+), (\d+(?:\.\d+)?)\]", p.read_text(encoding="utf-8")):
            found.add(es_number(float(a), 0))
            found.add(es_number(float(b), 1))
    return found


def frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    meta: dict = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            meta[k.strip()] = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        else:
            meta[k.strip()] = v.strip('"')
    return meta, m.group(2)


def main() -> int:
    show = "--enlaces" in sys.argv
    citas = {c["id"] for c in json.loads((DATA / "citas.json").read_text(encoding="utf-8"))["citas"]}
    series = load_series()
    tablas = {p.stem for p in (DATA / "tablas").glob("*.json")}
    slides = {str(s["diapositiva"]) for s in json.loads((DATA / "textos_diapositivas.json").read_text(encoding="utf-8"))}
    med = json.loads((DATA / "medidas.json").read_text(encoding="utf-8"))
    medidas = {m["id"] for m in med["medidas"]}
    bloques = {m["bloque"] for m in med["medidas"]}
    allowed = author_numbers()

    problems, n_binds = [], 0
    for path in sorted(CAPS.glob("*.md")):
        meta, body = frontmatter(path.read_text(encoding="utf-8"))
        used = {"cita": set(), "grafico": set(), "tabla": set()}
        for kind, attrs in DIRECTIVE.findall(body):
            ident = attrs[1:] if attrs.startswith("#") else None
            if kind == "cita":
                used["cita"].add(ident)
                if ident not in citas:
                    problems.append(f"{path.name}: cita inexistente «{ident}»")
            elif kind == "grafico":
                used["grafico"].add(ident)
                if ident not in series:
                    problems.append(f"{path.name}: gráfico inexistente «{ident}»")
            elif kind == "tabla":
                used["tabla"].add(ident)
                if ident not in tablas:
                    problems.append(f"{path.name}: cuadro inexistente «{ident}»")
            elif kind == "diapositiva":
                if ident not in slides:
                    problems.append(f"{path.name}: diapositiva sin texto extraído «{ident}»")
            elif kind == "medidas":
                b = re.search(r'bloque="([^"]+)"', attrs)
                if not b or b.group(1) not in bloques:
                    problems.append(f"{path.name}: bloque de medidas desconocido «{attrs}»")
            elif kind != "mapa":
                problems.append(f"{path.name}: directiva desconocida «{kind}»")
        for key, kind in (("citas", "cita"), ("graficos", "grafico"), ("tablas", "tabla")):
            declared = set(meta.get(key, []))
            if declared - used[kind]:
                problems.append(f"{path.name}: {key} en cabecera sin usar: {sorted(declared - used[kind])}")
            if used[kind] - declared:
                problems.append(f"{path.name}: {key} usados sin declarar: {sorted(used[kind] - declared)}")
        for m in meta.get("medidas", []):
            if m not in medidas:
                problems.append(f"{path.name}: medida inexistente «{m}»")

        # Enlaces a series
        for sid, row, col, dec in BIND.findall(body):
            n_binds += 1
            try:
                v = resolve(series, sid, row, col, dec)
                if show:
                    print(f"  {path.name:28s} {{{{{sid}|{row}|{col}|{dec}}}}} = {v}")
            except KeyError:
                problems.append(f"{path.name}: enlace roto {{{{{sid}|{row}|{col}|{dec}}}}}")

        # Números escritos a mano (fuera de directivas, enlaces y tablas markdown)
        prose = DIRECTIVE.sub("", BIND.sub("", body))
        prose = re.sub(r"\*\*\d+\. ", "**", prose)  # enumeraciones «**1. …»
        for tok in NUM.findall(prose):
            t = tok.replace("-", "−")
            if re.fullmatch(r"1[89]\d\d|20\d\d|21[0-2]\d", t):
                continue  # año
            if t not in allowed:
                problems.append(f"{path.name}: número sin respaldo: {tok} (enlázalo a una serie o cita al autor)")

    cited = set()
    for path in CAPS.glob("*.md"):
        cited |= set(re.findall(r"::cita\{#([^}]+)\}", path.read_text(encoding="utf-8")))
    unused = sorted(citas - cited)

    for p in problems:
        print("FALLA ", p)
    print(f"\n{len(list(CAPS.glob('*.md')))} capítulos, {n_binds} enlaces a series, "
          f"{len(cited)} citas usadas de {len(citas)}.")
    if unused:
        print(f"Citas sin usar ({len(unused)}): {', '.join(unused)}")
    print("TODO CORRECTO" if not problems else f"{len(problems)} PROBLEMAS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
