# Sitio web

Sitio estático con [Astro](https://astro.build) y [Observable Plot](https://observablehq.com/plot/).
No contiene cifras propias: todo lo lee de `../data` y `../content` al compilar.

```bash
cd site
npm ci
npm run dev       # http://localhost:4321/ultima-oportunidad-economia-espanola/
npm run build     # genera dist/
```

Al fusionar en `main`, GitHub Actions lo compila y lo publica en GitHub Pages
(ver [`../.github/workflows/pages.yml`](../.github/workflows/pages.yml)).

## Cómo está hecho

| Archivo | Qué hace |
|---|---|
| `src/lib/datos.js` | Lee los capítulos, las series, las citas, los cuadros y las medidas. Resuelve los enlaces `{{serie\|fila\|columna\|decimales}}` y define la réplica de cada gráfico del autor (series, colores, ejes y rótulos). |
| `src/lib/formato.js` | Números en formato español, igual que `scripts/check_contenido.py`. |
| `src/scripts/graficos.js` | Dibuja los gráficos en el navegador, con tooltip y redibujado al cambiar el ancho o el modo de color. |
| `src/components/` | Una pieza por directiva de los capítulos: `Cita`, `Grafico`, `TablaPensiones`, `TablaEscenarios`, `Diapositiva`, `Medidas`, `Mapa`. |
| `src/pages/datos/[id].csv.js` | Publica cada serie como CSV descargable. |

## Fidelidad

- Los rótulos de los gráficos que llevan cifras salen de `data/controles.json`, es decir, de los
  rótulos del autor que `scripts/validate.py` contrasta con las series. Si un rótulo no está ahí,
  la compilación falla.
- Una cita, un gráfico, un cuadro o una medida que no exista en `data/` también hace fallar la
  compilación.
- Bajo cada gráfico o cuadro replicado va su fuente original (autor, charla y diapositiva, con
  enlace a la página del PDF), la tabla con los datos y el CSV.

## Colores

Los de las diapositivas (azul marino, naranja, granate, verde azulado, rosa y gris), ajustados para
que cada combinación de series que aparece junta se distinga también con daltonismo, en modo
claro y oscuro. Los valores están en `src/styles/global.css`.
