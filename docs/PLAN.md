# Plan: «¿Una última oportunidad?» — la economía española en datos

Proyecto visual y abierto que relata, con los datos del propio autor, la conferencia de
**Jesús Fernández-Villaverde** (University of Pennsylvania, NBER y CEPR) en IE University,
Madrid, el 3 de diciembre de 2026: *La economía española ante una nueva legislatura: ¿una
última oportunidad?*

- Diapositivas: <https://www.sas.upenn.edu/~jesusfv/Slides_IE.pdf> (19 diapositivas, 28 páginas con superposiciones).
- Vídeo: <https://youtu.be/D-E3K2hGevY> (1 h 27 min; charla 0:06–0:54, coloquio 0:54–1:27).

---

## 1. Principios de fidelidad

Son las reglas que hacen que el proyecto sea fiel al autor y no una interpretación libre.

1. **Solo datos del autor.** Cada cifra procede de sus diapositivas o de lo que dijo en la
   charla o el coloquio. No se añaden series, fuentes ni estimaciones externas. Si algo no
   aparece en la charla, no aparece en el sitio.
2. **Fuente en cada gráfico replicado.** El texto no etiqueta cada cifra. Cada gráfico que
   replica uno del autor lleva al pie su fuente original: autor, diapositiva y enlace al PDF
   (y al vídeo cuando procede). Internamente sí se distingue lo que dijo el autor de lo que dijo
   el presentador (la fecundidad de 1,11 y las más de 120.000 defunciones por encima de los
   nacimientos son cifras del presentador): nunca se atribuyen al autor.
3. **Las series de los gráficos se recuperan del PDF, no se redibujan a ojo.** Los gráficos del
   autor son vectoriales (LaTeX Beamer + pgfplots). `scripts/extract_series.py` extrae las
   coordenadas de cada línea y barra y las convierte a valores con las marcas de los ejes.
   Resultado en `docs/METODOLOGIA.md`.
4. **Validación automática.** `scripts/validate.py` comprueba que las series reproducen todas las
   cifras que el autor rotula, redondeadas como él las imprime. Si una comprobación falla, los
   datos no se publican. Estado actual: 84 de 84 comprobaciones correctas.
5. **Argumento, opinión y dato, separados.** Los gráficos muestran datos. Las propuestas se
   presentan como propuestas del autor («propone», «sostiene»), no como hechos.
6. **El argumento sí, el exabrupto no.** La charla tiene un tono coloquial y polémico. Se recoge
   la sustancia de cada argumento, incluidas las críticas a sindicatos, CEOE y partidos, pero
   no se reproducen descalificaciones personales.
7. **Del coloquio, solo lo que refuerza un capítulo.** Si en ese intercambio hubo una objeción
   (p. ej. inmigración y Japón, o el impacto real de la IA), se recoge junto a la respuesta.
   Quedan fuera los temas que no están en las diapositivas (sector exterior y automóvil,
   perfil del ministro, fusión de Economía y Hacienda, la parte humana de la inmigración).
8. **Nombres corregidos.** La transcripción automática tiene errores: «Paraos» es Prados de la
   Escosura, «COE» es CEOE, «Escribá» es Escrivá, «Sidesa» es Ensidesa, «IRF» es AIReF. Se corrigen
   en el texto.
9. **Tono: periodismo de datos sobrio.** Frases cortas, el dato por delante y sin adjetivos.
   Las imágenes del autor (el infarto, el martini, los sacos de patatas) solo se usan si
   resumen un argumento mejor que una cifra, y siempre entre comillas.
10. **Carácter del repositorio.** Es un repositorio sobre una charla pública y en abierto del
    autor. Así se indica en el README y en el pie del sitio. No es una publicación del autor
    ni está avalado por él.
11. **Derechos.** Se enlazan el PDF y el vídeo originales; no se redistribuyen. Las citas son breves
   y atribuidas. La transcripción completa no se publica.

---

## 2. Narrativa: once capítulos

Hilo conductor: **España creció mientras reformó, se frenó en 2007, hoy crece solo por
población, tiene el margen fiscal agotado y una ventana corta (energía + IA) para cambiar de
modelo antes de la próxima crisis.**

Las referencias entre paréntesis (D2 = diapositiva 2; «Charla 13:30» o «Coloquio 1:02» =
minuto del vídeo) son notas de trabajo para comprobar cada dato. No aparecen en el sitio.

| # | Capítulo | Tesis en una frase | Datos y argumentos |
|---|----------|--------------------|----------------------|
| 0 | **Portada: ¿una última oportunidad?** | Una nueva legislatura abre la última ventana antes de que la falta de crecimiento rompa el consenso social. | 34.237 € de PIB per cápita en 2025 (D2) |
| 1 | **Los tres actos** | Solo hay que recordar dos años: 1959 y 2007. | PIB real per cápita 1800–2025, escala log; Atraso 0,8 %, Convergencia 3,7 %, Freno 0,5 % anual (D2). Media móvil a 10 años de España, EE. UU. y la media de Alemania, Francia e Italia; 2025: 1,46 % (D3). Convergencia: 85 % de la media europea y 63 % de EE. UU. en 2025; ~30 % de EE. UU. en 1950 (D4, Charla 13:30) |
| 2 | **Salarios: treinta años perdidos** | Sin crecimiento del PIB no hay crecimiento de salarios. | Remuneración media por asalariado: 9.999 € (1960), 39.757 € (1995), 42.261 € (2025), en euros de 2025 (D5). Unos 2.000 € más en 30 años pese a una plantilla mucho más formada: el efecto composición (Charla 15:00) |
| 3 | **Productividad: el pecado original** | Desde 1985 la productividad total de los factores (PTF) no crece. España crece metiendo capital y personas. | Contabilidad del crecimiento en 6 periodos (D6). PIB 1,6 % frente a PIB per cápita 0,8 % en 2019–2025 (D7). «Más del 100 %» del crecimiento reciente se debe a inmigrantes (Charla 20:30) |
| 4 | **Demografía** | La baja fecundidad es estructural: no es una ola pasajera del baby boom. | 39,6 M (1995) → 49,6 M (2026) frente a 38,5 M sin saldo migratorio; proyección a 2126: 11,4 M / 8,0 M (D8). Fecundidad de 1,11 (Presentador). Volver a 1,4–1,5 es factible; a 2,1, no (Coloquio 1:03). Francia: +10 M de personas en un siglo gracias a su política pronatalista (Coloquio 1:04). «Casarse pronto y tener una casa» (Coloquio 1:05) |
| 5 | **Inmigración: menos y mejor** | El crecimiento extensivo aplaza las reformas: aporta caja a corto plazo y un valor presente negativo a largo. | 11 millones llegados desde 1995 (D8). El ejercicio del 18 % / 82 % en 2126 (Charla 22:30). 650.000 al año, 1,2 % de la población (Coloquio 1:02). ~250.000 € de coste fiscal neto en valor presente por un inmigrante poco cualificado (Coloquio 1:17). Reino Unido −97 % de inmigración neta; Suecia y Dinamarca ≈ 0 (Coloquio 1:20). Objeción de un asistente con el caso de Japón y respuesta del autor (Coloquio 0:59) |
| 6 | **Pensiones** | El problema ya existe: hoy se paga recortando todo lo demás. | Cuadro de gasto y financiación de 2025; 61.881 M€ de pensiones contributivas no cubiertas por cotizaciones, el 3,7 % del PIB (D9). Gasto: 9,0 % (2000) → 12,9 % (2025) → 15,3 % (Seguridad Social) / 16,4 % (AIReF) en 2050 (D10). El valor presente de las pensiones supera en un 60 % al de las cotizaciones (Coloquio 1:22). La reforma Escrivá deshizo el factor de sostenibilidad (Charla 26:30) |
| 7 | **Cuentas públicas y mercados** | El déficit que importa es el estructural, y los mercados han vuelto. | Déficit total 2,4 % y estructural 3,2 % (por encima del 3 % de Maastricht) (D11); unos 25 años con déficit estructural (Charla 51:00). Bono a 10 años: España 3,9 %, Italia 4,3 %, Francia 4,7 %, Reino Unido 5,2 %; España en julio de 2012, 6,8 % (D12). +1 punto de tipo = 2.900 M€ al año por cada año de emisión y 17.500 M€ al año con toda la deuda refinanciada; Reino Unido 2022: del 2,3 % al 4,1 % (D13). La IA dispara la demanda de capital y acaba con el «exceso de ahorro» mundial (Charla 30:00) |
| 8 | **Escenarios de pasividad** | Contra dos de los tres riesgos, España no puede hacer nada salvo llegar con margen. | Cuadro de 3 escenarios × mecanismo × consecuencias (D14). La analogía del infarto (Charla 38:00). La sociedad no aguantará más allá de 2030–2032 sin crecimiento salarial (Charla 37:30). «Entrar en la crisis con déficit cero, no del tres» (Charla 36:30) |
| 9 | **La oportunidad: energía, centros de datos e IA** | España tiene ventaja comparativa en renovables y puede liderar la adopción de IA. | Las cuatro palancas de D15. La IA eleva la PTF; el retraso de la electricidad de Paul David (Coloquio 1:25). Lo que necesita la economía para encontrar sus sectores: energía barata, buenas infraestructuras y poca regulación sin barreras de entrada (Coloquio 1:09) |
| 10 | **Política y regulación: por qué no se reforma** | Las reformas solo llegan con una crisis: 1959, 1977, 2012. | Los cuatro mecanismos de economía política (D18). 17 regulaciones autonómicas y el umbral de 50 trabajadores (Charla 44:30). Hablar a los ciudadanos como adultos; prudencia; tener un plan de contingencia (Coloquio 1:10–1:14). CEOE y sindicatos defienden intereses particulares (Coloquio 1:16) |
| 11 | **La agenda y las conclusiones** | ¿Cuál es el programa de crecimiento del nuevo Gobierno? | Medidas de crecimiento (D16) y de sostenibilidad (D17); inversión pública del 2,7 % del PIB en España frente al 3,7 % de la UE en 2024 (D17). Conclusión (D19). Las tres reformas de un «ministro valiente»: **energía, vivienda y mercado de trabajo** (Coloquio 1:27). «La economía española es una economía agradecida: siempre que hemos reformado, hemos crecido» (Charla 53:00) |

Correspondencia con los temas que pediste:

| Tema pedido | Capítulos |
|---|---|
| Productividad | 1, 2, 3, 9 |
| Política | 8, 10, 11 |
| Regulaciones | 3, 10, 11 (permisos, unidad de mercado, umbral de 50, vivienda) |
| Demografía | 4, 6 |
| Inmigración | 5 (y 3, 4) |
| IA | 7 (tipos de interés), 9 |
| Medidas | 11, más una tarjeta «qué propone» al final de cada capítulo |

### Pieza de síntesis: el mapa de retos y medidas

Una matriz interactiva que cruza los **retos** (filas: productividad estancada, salarios,
demografía, pensiones, déficit y tipos, regulación, vivienda) con las **medidas** del autor
(columnas: las 10 de D16–D17). Cada celda enlaza a la frase de la diapositiva o del coloquio que
justifica la relación. Solo se marcan las relaciones que el autor establece de forma explícita.

---

## 3. Estructura del repositorio

```
/
├── README.md                    Qué es, cómo verlo y fuentes
├── docs/
│   ├── PLAN.md                  Este documento
│   └── METODOLOGIA.md           Cómo se extrajeron y validaron los datos
├── data/
│   ├── series/*.csv             Una serie por gráfico (d02_pib_per_capita.csv…)
│   ├── tablas/*.json            D9 pensiones, D14 escenarios
│   ├── textos_diapositivas.json Viñetas literales de D13 y D15–D19
│   ├── medidas.json             Medidas de D15–D17 y retos que el autor relaciona con ellas
│   ├── citas.json               Citas: texto, interlocutor, segundo del vídeo, capítulo
│   ├── controles.json           Cifras rotuladas por el autor, transcritas a mano
│   ├── manifest.json            Por serie: diapositiva, unidades, calibración y notas
│   └── validacion.json          Resultado de la última validación
├── scripts/
│   ├── extract_series.py        PDF → CSV con PyMuPDF (reproducible)
│   ├── extract_textos.py        PDF → texto literal de las diapositivas
│   ├── validate.py              Compara las series con los rótulos del autor
│   ├── check_contenido.py       Toda cifra y cita de los capítulos debe salir de data/
│   └── requirements.txt
├── content/
│   ├── README.md                Guía de edición: directivas y enlaces a datos
│   └── capitulos/NN-*.md        Texto de cada capítulo, editable en GitHub
├── site/                        Sitio web (ver §4)
└── .github/workflows/
    └── pages.yml                Validación + compilación + publicación en GitHub Pages
```

Cada capítulo es un fichero Markdown con una cabecera fija, para poder corregirlo o ampliarlo
sin tocar código. Los gráficos, cuadros y citas se insertan con directivas
(`::grafico{#…}`, `::cita{#…}`), y los números que salen de una serie se enlazan
(`{{serie|fila|columna|decimales}}`). El detalle está en `content/README.md`.

```yaml
---
capitulo: 3
titulo: "Productividad: el pecado original"
tesis: "Desde 1985 la productividad total de los factores no crece."
graficos: [d06_contabilidad_crecimiento, d07_pib_poblacion]
citas: [pecado-original, desde-1985]
medidas: [productividad, mercado-de-trabajo]
---
```

---

## 4. El sitio

- **Formato:** una sola página con scroll narrativo (un capítulo por pantalla), índice
  lateral por temas y una URL por capítulo (`#productividad`) para compartir.
- **Estructura de cada capítulo:** tesis → gráfico principal → 2–3 cifras clave → «Lo que dijo»
  (cita breve con enlace al minuto del vídeo) → «Qué propone». Bajo cada gráfico replicado,
  su fuente original.
- **Gráficos:** redibujados desde `data/` con Observable Plot. Las etiquetas «Convergencia» y
  «Freno», los años 1959 y 2007 y la paleta azul, naranja y verde respetan las diapositivas.
  Al pasar el cursor se ve el valor de cada año.
- **Interacciones, solo con números del autor:**
  - Los tres actos: se encadenan las líneas del PIB per cápita, la media móvil y la convergencia.
  - Población: cambio entre «observada» y «sin saldo migratorio».
  - Pensiones: barra del cuadro D9 que separa cotizaciones, transferencias y déficit.
  - Escenarios: tres tarjetas de D14.
  - Mapa de retos y medidas.
- **Calidad:** en castellano, legible en móvil, con modo claro y oscuro, accesible (texto
  alternativo y tabla de datos bajo cada gráfico) y con cada CSV descargable.
- **Stack recomendado:** Astro (los capítulos en Markdown se convierten en páginas) + Observable
  Plot, publicado en GitHub Pages. Es gratis, sin servidor, y basta editar un `.md` en GitHub
  para corregir un texto.

---

## 5. Inventario de datos (extraídos y validados en F0)

| Diapositiva | Contenido | Tipo | Rótulos de control |
|---|---|---|---|
| D2 | PIB real per cápita 1800–2025 | línea, 226 puntos, escala log | 1.472 (1800), 34.237 (2025) |
| D3 | Crecimiento per cápita, media móvil a 10 años: España, EE. UU., media europea | 3 líneas | 1,46 (2025) |
| D4 | PIB per cápita en PPA, % de la media europea y % de EE. UU., 1950–2025 | 2 líneas | 85 %, 63 % |
| D5 | Remuneración media por asalariado, 1960–2025 | línea | 9.999, 39.757, 42.261 |
| D6 | Contabilidad del crecimiento, 6 periodos × 4 componentes | barras | todas rotuladas |
| D7 | PIB, población y PIB per cápita, 6 periodos | barras | todas rotuladas |
| D8 | Población 1995–2126: observada y sin saldo migratorio | 2–3 líneas | 39,6; 49,6; 38,5; 11,4; 8,0 |
| D9 | Gasto en pensiones y su financiación, 2025 | tabla (F1) | partidas = total, en euros y en % del PIB |
| D10 | Gasto en pensiones, % del PIB | 4 barras | 9,0; 12,9; 15,3; 16,4 |
| D11 | Déficit total y estructural, 1995–2025 | 2 líneas | 2,4; 3,2; límite del 3 % |
| D12 | Bono a 10 años de España, Italia, Francia y Reino Unido, mensual, ene. 2007–nov. 2026 | 4 líneas, 239 meses | 6,8 (jul. 2012); 3,9; 4,3; 4,7; 5,2 |
| D14–D19 | Escenarios, oportunidad, agenda, economía política, conclusión | texto | — |

---

## 6. Fases

| Fase | Entregable | Criterio de terminado |
|---|---|---|
| **F0. Fuentes** ✅ | `scripts/extract_series.py`, 10 series en `data/series/*.csv`, `manifest.json` | `validate.py`: 84 de 84 comprobaciones correctas |
| **F1. Contenido** ✅ | 12 capítulos en `content/capitulos/`; `citas.json` (105 citas), `medidas.json` (13 medidas, 7 retos, 26 relaciones), cuadros D9 y D14, texto literal de D13 y D15–D19 | `check_contenido.py`: toda cita, gráfico y cifra tiene respaldo en `data/`; cada afirmación contrastada con la transcripción |
| **F2. Sitio** ✅ | `site/` con los 12 capítulos, los gráficos y el mapa de retos y medidas | Se ve bien en móvil y escritorio y en ambos modos de color; sin errores en consola |
| **F3. Verificación** ✅ | `validate.py` y `check_contenido.py` en la integración continua | Las dos comprobaciones pasan en cada cambio |
| **F4. Publicación** ✅ | GitHub Pages sobre el repositorio público | Sitio accesible en la URL pública |

---

## 7. Decisiones tomadas (5 de diciembre de 2026)

1. **Coloquio:** solo lo que refuerza los capítulos.
2. **Tono:** periodismo de datos sobrio.
3. **Publicación:** repositorio nuevo y público en GitHub.
4. **Carácter:** se indica que es un repositorio sobre una charla pública y en abierto del autor.
5. **Procedencia:** no se etiqueta cada cifra; solo se cita la fuente original bajo cada gráfico
   que replica uno del autor.
