# Cómo editar los capítulos

Cada capítulo es un fichero Markdown en `content/capitulos/`. Se puede corregir directamente
en GitHub. Al guardar, `scripts/check_contenido.py` comprueba que el texto sigue siendo fiel a
los datos del autor.

## Cabecera

```yaml
---
capitulo: 3
slug: productividad            # URL del capítulo: #productividad
titulo: "Productividad: el pecado original"
tesis: "Una o dos frases con la idea central."
temas: [productividad, inmigracion]
graficos: [d06_contabilidad_crecimiento]   # deben coincidir con los ::grafico del texto
tablas: []                                 # deben coincidir con los ::tabla del texto
citas: [pecado-original, desde-1985]       # deben coincidir con los ::cita del texto
medidas: [productividad]                   # ids de data/medidas.json
---
```

## Directivas

Cada directiva va sola en su línea.

| Directiva | Qué inserta | De dónde sale |
|---|---|---|
| `::grafico{#d06_contabilidad_crecimiento}` | Un gráfico que replica uno del autor, con su fuente al pie | `data/series/` |
| `::tabla{#d09_pensiones}` | Un cuadro del autor | `data/tablas/` |
| `::cita{#pecado-original}` | Una cita con enlace al minuto del vídeo | `data/citas.json` |
| `::diapositiva{#19}` | Las viñetas literales de una diapositiva | `data/textos_diapositivas.json` |
| `::medidas{bloque="crecimiento"}` | Las medidas de un bloque (oportunidad, crecimiento, sostenibilidad) | `data/medidas.json` |
| `::mapa{}` | El mapa de retos y medidas | `data/medidas.json` |

## Números

- **Un número que sale de una serie** se escribe enlazado: `{{serie|fila|columna|decimales}}`.
  Por ejemplo, `{{d05_remuneracion_asalariado|2009|remuneracion_media|0}}` se muestra como
  «42.351». Así el texto no puede desviarse de los datos.
- **Un número que el autor escribió o dijo** (en una diapositiva, un rótulo o una cita) se
  puede escribir tal cual: «3,2 %», «61.881 millones».
- **Cualquier otro número** hace fallar la comprobación. No se añaden datos que no sean del
  autor.

## Comprobar

```bash
python scripts/check_contenido.py            # comprobación
python scripts/check_contenido.py --enlaces  # muestra el valor de cada enlace
```

La comprobación tiene un límite: si un número escrito a mano coincide por casualidad con otro
que el autor dijo en otro contexto, no se detecta. Por eso conviene enlazar siempre los números
que salen de las series.
