# ¿Una última oportunidad? La economía española en datos

Proyecto visual y abierto sobre la conferencia **«La economía española ante una nueva
legislatura: ¿una última oportunidad?»**, que **Jesús Fernández-Villaverde** (University of
Pennsylvania, NBER y CEPR) impartió en IE University, Madrid, el 3 de diciembre de 2026.

> **Sobre este repositorio.** Recoge y visualiza una charla que fue pública y en abierto:
> las diapositivas están publicadas por el autor y el vídeo es de acceso libre. Es un
> proyecto independiente: no es una publicación del autor ni está avalado por él. Los
> argumentos y los datos son suyos; aquí solo se ordenan y se representan.

**Leer el proyecto:** <https://migueldiazmds.github.io/ultima-oportunidad-economia-espanola/>

- Diapositivas originales: <https://www.sas.upenn.edu/~jesusfv/Slides_IE.pdf>
- Vídeo de la charla y el coloquio: <https://youtu.be/D-E3K2hGevY>

## Qué contiene

- **`data/series/`**: diez series extraídas de los gráficos vectoriales de las diapositivas.
  Incluyen el PIB per cápita desde 1800, la convergencia con Europa y EE. UU., los salarios,
  la contabilidad del crecimiento, la población hasta 2126, las pensiones, el déficit y los
  tipos de interés.
- **`content/capitulos/`**: el relato en doce capítulos (portada y once capítulos), en Markdown.
  Cómo editarlos: [`content/README.md`](content/README.md).
- **`data/`**: además de las series, los cuadros del autor, el texto literal de sus
  diapositivas, 105 citas de la charla y el coloquio con enlace al minuto del vídeo, y las
  medidas que propone.
- **`scripts/`**: extractores y verificadores, reproducibles.
- **`site/`**: el sitio web (Astro + Observable Plot). Cómo verlo en local:
  [`site/README.md`](site/README.md).
- **`docs/PLAN.md`**: la narrativa en capítulos (productividad, salarios, demografía,
  inmigración, pensiones, cuentas públicas, escenarios, energía e IA, economía política y
  medidas).
- **`docs/METODOLOGIA.md`**: cómo se obtienen y se validan los datos.

## Fidelidad

Las series no se han medido a ojo. Se han recuperado de las coordenadas exactas de los gráficos
del PDF. Reproducen las 69 cifras que rotula el autor, sus tasas medias de crecimiento y las
identidades contables de sus gráficos de barras. El detalle está en
[`docs/METODOLOGIA.md`](docs/METODOLOGIA.md).

## Estado

| Fase | Estado |
|---|---|
| F0. Extracción y validación de datos | ✅ hecha |
| F1. Textos de los capítulos | ✅ hecha |
| F2. Sitio web | ✅ hecha (`site/`) |
| F3. Verificación automática | ✅ hecha (`.github/workflows/pages.yml`) |
| F4. Publicación en GitHub Pages | ✅ hecha |

## Verificación y publicación

Cada pull request y cada cambio en `main` pasa por
[`.github/workflows/pages.yml`](.github/workflows/pages.yml):

1. `scripts/validate.py`: las series siguen reproduciendo los rótulos del autor.
2. `scripts/check_contenido.py`: cada cita, gráfico y cifra de los capítulos existe en `data/`.
3. La compilación del sitio, que falla si un capítulo usa un rótulo o un dato que no existe.

Si algo falla, el cambio no se publica. Cuando todo pasa en `main`, el sitio se publica en
GitHub Pages.

## Licencia

El código de este repositorio se publica bajo licencia MIT (ver [`LICENSE`](LICENSE)). Los
datos, argumentos y diapositivas pertenecen a su autor, Jesús Fernández-Villaverde. Se
reproducen con fines informativos y con atribución.
