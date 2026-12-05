# Metodología: cómo se obtienen los datos

Todos los datos de este repositorio salen de las diapositivas que Jesús Fernández-Villaverde
publicó para su conferencia en IE University (Madrid, 3 de diciembre de 2026):
<https://www.sas.upenn.edu/~jesusfv/Slides_IE.pdf>. No se añade ninguna fuente externa.

## Por qué se pueden extraer con exactitud

Las diapositivas están hechas con LaTeX Beamer y los gráficos con pgfplots. En el PDF, cada
línea es un trazado vectorial con un vértice por observación, y cada barra es un rectángulo.
Las marcas de los ejes también son trazados con posición exacta. Basta emparejar cada marca
con su etiqueta («1800», «40.000», «−1»…) para convertir coordenadas del PDF en valores, sin
medir nada a ojo.

## Procedimiento

`scripts/extract_series.py`:

1. Comprueba la huella SHA-256 del PDF
   (`dcaa6636cb95bf039b9e6352d6d2e2d7de7bb1566669ba0d9cc3324eb18d5ca4`).
2. Localiza en cada gráfico las marcas de los ejes (segmentos grises cortos) y sus etiquetas,
   y ajusta una recta posición → valor (logarítmica en la diapositiva 2). El residuo máximo del
   ajuste se guarda en `data/manifest.json` y no pasa de 0,005 puntos tipográficos, unas 0,0005
   unidades del eje.
3. Identifica cada serie por su color en la leyenda y convierte sus vértices.
   - Series anuales: comprueba que cada vértice cae en un año entero.
   - Serie mensual (diapositiva 12): pgfplots sitúa cada mes en año + (mes − 0,5)/12; se
     comprueba que no hay meses duplicados ni saltos.
4. En los gráficos de barras toma el valor de la etiqueta que imprime el autor y lo contrasta
   con la altura geométrica de la barra (diferencia máxima admitida: 0,05). La barra de PTF de
   1985–2007 vale 0,0 y no está dibujada; se toma de su etiqueta.
5. Escribe un CSV por gráfico en `data/series/` y la descripción en `data/manifest.json`.

## Validación

`scripts/validate.py` compara las series con las cifras de `data/controles.json`, transcritas
a mano de las diapositivas. Una cifra se da por buena si el valor extraído, redondeado con los
mismos decimales que el rótulo (redondeo comercial, como pgfplots), es igual al rótulo.

| Comprobación | Resultado |
|---|---|
| 69 cifras rotuladas en las diapositivas 2–8 y 10–13 | 69 correctas |
| Tasas medias de los «tres actos» (0,8 %, 3,7 %, 0,5 %) recalculadas desde la serie de PIB per cápita | 0,842 %, 3,668 %, 0,467 %: correctas |
| Identidades: PIB = capital + trabajo + PTF (D6); PIB ≈ población + PIB per cápita (D7) | 12 de 12, salvo redondeo de 0,1 |
| Contraste: la media móvil a 10 años de la diapositiva 3, recalculada con la serie de la diapositiva 2 | diferencia máxima de 0,00 puntos |

El último contraste es independiente de las etiquetas: dos gráficos distintos del autor,
extraídos por separado, son coherentes entre sí.

## Series

| Archivo | Diapositiva | Contenido | Periodo |
|---|---|---|---|
| `d02_pib_per_capita.csv` | 2 | PIB real per cápita, euros de 2025 | 1800–2025 |
| `d03_crecimiento_pc_mm10.csv` | 3 | Crecimiento del PIB per cápita, media móvil de 10 años: España, EE. UU., media de Alemania, Francia e Italia | 1960–2025 |
| `d04_convergencia.csv` | 4 | PIB per cápita de España en PPA, % de la media de Alemania, Francia e Italia y % de EE. UU. | 1950–2025 |
| `d05_remuneracion_asalariado.csv` | 5 | Remuneración media por asalariado, euros de 2025 | 1960–2025 |
| `d06_contabilidad_crecimiento.csv` | 6 | Contabilidad del crecimiento: PIB, capital, trabajo, PTF | 6 periodos |
| `d07_pib_poblacion.csv` | 7 | Crecimiento del PIB, de la población y del PIB per cápita | 6 periodos |
| `d08_poblacion.csv` | 8 | Población observada (luego sin saldo migratorio) y sin saldo migratorio desde 1995 | 1995–2126 |
| `d10_gasto_pensiones.csv` | 10 | Gasto en pensiones, % del PIB | 2000, 2025, 2050 (Seguridad Social y AIReF) |
| `d11_deficit_publico.csv` | 11 | Déficit total y estructural, % del PIB | 1995–2025 |
| `d12_bono_10_anos.csv` | 12 | Rentabilidad del bono a 10 años: España, Italia, Francia, Reino Unido | ene. 2007–nov. 2026, mensual |

Los valores se guardan con tres decimales (euros, sin decimales). Esa precisión es la que
permite el PDF; los rótulos del autor usan uno o ninguno.

## Textos, citas y medidas

- **Texto de las diapositivas.** `scripts/extract_textos.py` extrae del PDF las viñetas literales
  de las diapositivas 13 y 15–19 y deshace la codificación de acentos de pdfTeX
  (`data/textos_diapositivas.json`).
- **Cuadros.** Los de las diapositivas 9 (pensiones) y 14 (escenarios) están transcritos en
  `data/tablas/`. `validate.py` comprueba que las partidas del cuadro de pensiones suman el
  total, en euros y en % del PIB.
- **Citas.** Las 105 citas de `data/citas.json` salen de los subtítulos automáticos del vídeo.
  El segundo de cada cita se localizó con los tiempos palabra a palabra de los subtítulos. El
  texto está depurado de muletillas y de errores de reconocimiento (Escrivá, CEOE, AIReF). Las
  supresiones se marcan con «[…]» y las palabras añadidas, entre corchetes. Cada cita se
  contrastó con la transcripción literal. La transcripción completa no se publica.
- **Medidas.** `data/medidas.json` recoge el texto literal de las medidas (diapositivas 15–17).
  Solo enlaza cada medida con los retos que el propio autor relaciona con ella; cada enlace
  indica su fuente.

## Fidelidad de los capítulos

`scripts/check_contenido.py` revisa los capítulos de `content/capitulos/`:

1. Cada cita, gráfico, cuadro, diapositiva y medida a la que remite el texto existe en `data/`.
2. Los números que salen de una serie se escriben enlazados (`{{serie|fila|columna|decimales}}`)
   y se calculan desde los datos.
3. Cualquier otro número tiene que aparecer en algo que el autor escribió o dijo: diapositivas,
   rótulos, cuadros o citas.

Para comprobar que el verificador funciona se introdujeron cuatro errores a propósito. Detectó
tres: un enlace roto y dos cifras alteradas (39.575 en lugar de 39.757 y 3,4 en lugar de 3,2).
El cuarto (1,5 % en lugar de 1,2 %) pasó porque el autor dice «1,5» en otro contexto. Por eso
los números de las series se enlazan siempre.

## Reproducir

```bash
python -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
# Descarga a mano el PDF desde la web del autor (el servidor rechaza descargas automáticas)
.venv/bin/python scripts/extract_series.py ruta/a/Slides_IE.pdf
.venv/bin/python scripts/extract_textos.py ruta/a/Slides_IE.pdf
.venv/bin/python scripts/validate.py
python3 scripts/check_contenido.py
```

## Límites

- Los datos son los del autor tal como aparecen en sus gráficos. Este repositorio no
  comprueba sus fuentes primarias (INE, Prados de la Escosura, AIReF, etc.).
- El último periodo de la diapositiva 6 es 2019–2024 y el de la 7 es 2019–2025, como en el
  original.
