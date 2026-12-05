#!/usr/bin/env python3
"""Extrae el texto literal de las diapositivas de texto de Slides_IE.pdf.

Genera data/textos_diapositivas.json con las viñetas de las diapositivas 13 y 15–19,
tal como las escribió el autor. Así los capítulos citan sus palabras sin errores.

Uso:
    python scripts/extract_textos.py ruta/a/Slides_IE.pdf [--out data]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import pymupdf

from extract_series import PDF_SHA256

# pdfTeX codifica los acentos como un carácter suelto antes de la letra («´a», «˜n»).
ACCENTS = {"´": "́", "˜": "̃", "¨": "̈"}

# Página del PDF (base 0) -> número de diapositiva.
PAGES = {18: 13, 23: 15, 24: 16, 25: 17, 26: 18, 27: 19}


def fix_accents(text: str) -> str:
    import unicodedata

    def repl(m):
        base = "i" if m.group(2) == "ı" else m.group(2)
        return unicodedata.normalize("NFC", base + ACCENTS[m.group(1)])

    return re.sub(r"([´˜¨])\s?([A-Za-zı])", repl, text)


def bullets(page) -> tuple[str, list[dict]]:
    """Devuelve el título y las viñetas (con sus subviñetas) de una diapositiva."""
    lines, glyphs = [], []
    for b in page.get_text("dict")["blocks"]:
        for ln in b.get("lines", []):
            spans = [s for s in ln["spans"] if s["text"].strip()]
            if not spans:
                continue
            # El símbolo de viñeta marca el inicio de un elemento; su x da el nivel.
            if spans[0]["text"].strip().startswith("•"):
                glyphs.append((spans[0]["bbox"][0], ln["bbox"][1]))
            text = "".join(s["text"] for s in ln["spans"]).strip().lstrip("•").strip()
            if text:
                lines.append((ln["bbox"][0], ln["bbox"][1], text))
    lines.sort(key=lambda t: (round(t[1]), t[0]))
    title = fix_accents(lines[0][2])
    body = [t for t in lines[1:] if not re.fullmatch(r"\d+", t[2])]  # fuera el número de página
    level1_x = min(x for x, _ in glyphs)

    items: list[dict] = []
    for _, y, text in body:
        glyph = next((gx for gx, gy in glyphs if abs(gy - y) < 3), None)
        if glyph is None:  # continuación de la línea anterior
            if items[-1]["sub"]:
                items[-1]["sub"][-1] += " " + text
            else:
                items[-1]["texto"] += " " + text
        elif glyph <= level1_x + 2:
            items.append({"texto": text, "sub": []})
        else:
            items[-1]["sub"].append(text)
    for it in items:
        it["texto"] = fix_accents(re.sub(r"\s+", " ", it["texto"]))
        it["sub"] = [fix_accents(re.sub(r"\s+", " ", s)) for s in it["sub"]]
    return title, items


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    args = ap.parse_args()
    if hashlib.sha256(args.pdf.read_bytes()).hexdigest() != PDF_SHA256:
        print("La huella del PDF no coincide con la esperada.", file=sys.stderr)
        return 1
    doc = pymupdf.open(args.pdf)
    out = []
    for page_index, slide in PAGES.items():
        title, items = bullets(doc[page_index])
        out.append({"diapositiva": slide, "pagina_pdf": page_index + 1, "titulo": title, "vinetas": items})
    path = args.out / "textos_diapositivas.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for s in out:
        print(f"D{s['diapositiva']} {s['titulo']}: {len(s['vinetas'])} viñetas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
