// Dibuja en el navegador los gráficos que replican los del autor, con Observable Plot.
// Los datos y los rótulos llegan ya resueltos desde el servidor (src/lib/datos.js).
import * as Plot from "@observablehq/plot";
import { esNumero, esMes } from "../lib/formato.js";

const COLORES = ["navy", "orange", "crimson", "teal", "pink", "gray"];

function paleta() {
  const cs = getComputedStyle(document.documentElement);
  const v = (n) => cs.getPropertyValue(n).trim();
  return {
    serie: Object.fromEntries(COLORES.map((c) => [c, v(`--c-${c}`)])),
    tinta: v("--ink"),
    tinta2: v("--ink-2"),
    rejilla: v("--grid"),
    eje: v("--axis"),
    fondo: v("--surface"),
  };
}

const fecha = (mes) => new Date(Date.UTC(Number(mes.slice(0, 4)), Number(mes.slice(5, 7)) - 1, 15));

/** Rótulos a la derecha en pantallas estrechas: «2025: 34.237» en dos líneas; en «Total, 2,4»
 *  queda solo la cifra, porque el nombre ya está en la leyenda. */
const partir = (t) => (t.includes(": ") ? t.replace(": ", ":\n") : t.replace(/^[^,]+, /, ""));

/** Desplazamiento de un rótulo según su lado. */
function lado(l) {
  const o = { dx: 0, dy: 0, textAnchor: "middle", lineAnchor: "middle" };
  if (l.includes("derecha")) Object.assign(o, { dx: 8, textAnchor: "start" });
  if (l.includes("izquierda")) Object.assign(o, { dx: -8, textAnchor: "end" });
  if (l === "fin") Object.assign(o, { dx: 8, textAnchor: "start" });
  if (l.includes("encima")) Object.assign(o, { dy: -10, lineAnchor: "bottom" });
  if (l.includes("debajo")) Object.assign(o, { dy: 10, lineAnchor: "top" });
  return o;
}

const base = (ancho, alto, p, margenes) => ({
  width: ancho,
  height: alto,
  marginTop: 16,
  marginBottom: 28,
  ...margenes,
  style: { fontFamily: "var(--font-ui)", fontSize: "12px", color: p.tinta2, background: "transparent", overflow: "visible" },
  color: { type: "identity" },
});

// ------------------------------------------------------------------ líneas

function linea(g, ancho, p, etapa) {
  const estrecho = ancho < 560;
  const xDe = g.mensual ? (f) => fecha(f[g.clave]) : (f) => Number(f[g.clave]);
  const hasta = etapa?.hasta ?? Infinity;
  const filas = g.filas.filter((f) => g.mensual || Number(f[g.clave]) <= hasta);
  const primero = xDe(g.filas[0]);
  const ultimaFila = String(filas.at(-1)[g.clave]);
  const ultimo = xDe(filas[filas.length - 1]);
  const largo = g.series.flatMap((s) =>
    filas.map((f) => ({ x: xDe(f), y: f[s.col], z: s.col, color: p.serie[s.color] })),
  );
  const [y0, y1] = g.y.dominio;
  // Margen derecho: el que piden los rótulos situados a la derecha del último dato visible.
  const anchoTexto = (t) => Math.ceil(Math.max(...t.split("\n").map((l) => l.length)) * 6.9) + 14;
  const marginRight = Math.max(
    14,
    ...g.puntos
      .filter((q) => String(q.fila) === ultimaFila && (q.lado === "derecha" || (q.lado === "fin" && !estrecho)))
      .map((q) => anchoTexto(estrecho && q.lado === "derecha" ? partir(q.texto) : q.texto)),
  );
  const marginLeft = y1 >= 10000 ? 50 : 30;
  const alto = Math.round(Math.max(g.mensual ? 320 : 260, Math.min(440, ancho * 0.56)));

  const marcasX = (g.x?.marcas ?? []).filter((m) => m <= hasta);
  // En pantallas estrechas, una marca de cada dos; la última siempre, sin pisar a la anterior.
  let ticksX = marcasX;
  if (estrecho && marcasX.length > 5) {
    ticksX = marcasX.filter((_, i) => i % 2 === 0);
    if (ticksX.at(-1) !== marcasX.at(-1)) ticksX = [...ticksX.slice(0, -1), marcasX.at(-1)];
  }
  const puntos = g.puntos
    .filter((q) => g.mensual || Number(q.fila) <= hasta)
    .filter((q) => !(estrecho && q.lado === "fin"))
    .map((q) => {
      const f = g.filas.find((r) => String(r[g.clave]) === String(q.fila));
      const s = g.series.find((c) => c.col === q.col);
      const texto = estrecho && q.lado === "derecha" ? partir(q.texto) : q.texto;
      const o = lado(q.lado);
      if (q.dy !== undefined) o.dy = q.dy;
      // Un rótulo centrado sobre el último dato no cabe: se alinea a la derecha.
      if (String(q.fila) === ultimaFila && o.textAnchor === "middle") Object.assign(o, { textAnchor: "end", dx: -2 });
      return { x: xDe(f), y: f[q.col], texto, color: p.serie[s.color], ...o };
    });

  const tramos = (g.tramos ?? [])
    .filter((t) => t.desde < hasta)
    .filter((t) => !(estrecho && t.texto.length > 1))
    .map((t) => {
      const a = t.ancla ?? "centro";
      const x = a === "fin" ? t.hasta : a === "inicio" ? t.desde : (t.desde + t.hasta) / 2;
      return {
        x,
        y: t.y ?? y1,
        texto: t.texto.join("\n"),
        textAnchor: a === "fin" ? "end" : a === "inicio" ? "start" : "middle",
        dx: a === "fin" ? -6 : a === "inicio" ? 6 : 0,
      };
    });

  const titulo = (f) =>
    [g.mensual ? esMes(f[g.clave]) : String(f[g.clave]),
     ...g.series.map((s) => `${s.nombre}: ${esNumero(f[s.col], g.dec)}`)].join("\n");

  const marcas = [
    Plot.gridY(g.y.marcas, { stroke: p.rejilla, strokeOpacity: 1 }),
    g.y.cero ? Plot.ruleY([0], { stroke: p.eje }) : null,
    g.reglaY ? Plot.ruleY([g.reglaY.valor], { stroke: p.tinta2, strokeDasharray: "4 3" }) : null,
    g.reglaY
      ? Plot.text([g.reglaY], {
          x: g.reglaY.x ?? primero, y: "valor", text: "texto", textAnchor: "start", dx: 4, dy: -8,
          fill: p.tinta2, stroke: p.fondo, strokeWidth: 4, paintOrder: "stroke",
        })
      : null,
    ...(g.reglasX ?? []).filter((r) => r <= hasta).flatMap((r) => [
      Plot.ruleX([r], { stroke: p.eje }),
      Plot.text([r], {
        x: (d) => d, y: y0, text: (d) => String(d), dy: -8, fill: p.tinta2,
        ...(r >= Number(ultimaFila) ? { textAnchor: "end", dx: -4 } : { textAnchor: "start", dx: 4 }),
      }),
    ]),
    ...tramos.map((t) =>
      Plot.text([t], {
        x: "x", y: "y", text: "texto", textAnchor: t.textAnchor, dx: t.dx, lineAnchor: "top", dy: 2,
        fill: p.tinta, fontWeight: 600, lineHeight: 1.15,
      }),
    ),
    Plot.line(largo, { x: "x", y: "y", z: "z", stroke: "color", strokeWidth: 2, strokeLinejoin: "round", strokeLinecap: "round" }),
    Plot.dot(puntos, { x: "x", y: "y", r: 4, fill: "color", stroke: p.fondo, strokeWidth: 2 }),
    ...puntos.map((q) =>
      Plot.text([q], {
        x: "x", y: "y", text: "texto", dx: q.dx, dy: q.dy, textAnchor: q.textAnchor, lineAnchor: q.lineAnchor,
        fill: p.tinta, stroke: p.fondo, strokeWidth: 4, paintOrder: "stroke", fontWeight: 600,
      }),
    ),
    Plot.ruleX(filas, Plot.pointerX({ x: xDe, stroke: p.tinta2, strokeOpacity: 0.6 })),
    ...g.series.map((s) =>
      Plot.dot(filas, Plot.pointerX({ x: xDe, y: s.col, r: 4, fill: p.serie[s.color], stroke: p.fondo, strokeWidth: 2 })),
    ),
    Plot.tip(filas, Plot.pointerX({
      x: xDe, y: g.series[0].col, title: titulo, fill: p.fondo, stroke: p.eje, fontSize: 12, textPadding: 8,
    })),
  ].filter(Boolean);

  return Plot.plot({
    ...base(ancho, alto, p, { marginLeft, marginRight }),
    x: {
      type: g.mensual ? "utc" : "linear",
      domain: [primero, g.mensual ? ultimo : Math.min(hasta, ultimo)],
      ticks: g.mensual ? ticksX.map((a) => new Date(Date.UTC(a, 0, 1))) : ticksX,
      tickFormat: g.mensual ? (d) => String(d.getUTCFullYear()) : (d) => String(d),
      label: null,
      tickSize: 0,
    },
    y: {
      type: g.y.tipo === "log" ? "log" : "linear",
      domain: g.y.dominio,
      ticks: g.y.marcas,
      tickFormat: (d) => esNumero(d, 0),
      label: null,
      tickSize: 0,
    },
    marks: marcas,
  });
}

// ------------------------------------------------------------------ barras

function barras(g, ancho, p) {
  const estrecho = ancho < 640;
  const series = g.series ?? null;
  const grupos = g.filas.map((f) => f[g.clave]);
  const n = series ? series.length : 1;
  const hueco = series ? 1.2 : 0.8; // separación entre grupos, en anchos de barra
  const paso = n + hueco;
  const rects = g.filas.flatMap((f, i) =>
    (series ?? [{ col: g.col, nombre: f[g.clave], color: g.colores[f[g.clave]] }]).map((s, j) => ({
      x1: i * paso + j,
      x2: i * paso + j + 1,
      y: f[s.col],
      grupo: f[g.clave],
      nombre: s.nombre,
      color: p.serie[s.color],
      rotulo: g.rotulos.find((r) => r.fila === f[g.clave] && r.col === s.col)?.texto,
    })),
  );
  const total = grupos.length * paso - hueco;
  const centros = grupos.map((gr, i) => ({ x: i * paso + n / 2, gr }));
  const [y0, y1] = g.y.dominio;
  const alto = Math.round(Math.max(280, Math.min(440, ancho * 0.56)));
  const marginLeft = 30;
  const anchoBarra = ((ancho - marginLeft - 8) / total) * 1;
  const conRotulos = !estrecho && anchoBarra >= 22;

  const corte = g.corte ? grupos.indexOf(g.corte.despuesDe) : -1;
  const xCorte = corte >= 0 ? (corte + 1) * paso - hueco / 2 : null;

  const titulo = (d) => `${d.grupo}\n${series ? `${d.nombre}: ` : ""}${esNumero(d.y, g.dec)}`;

  return Plot.plot({
    ...base(ancho, alto, p, { marginLeft, marginRight: 8, marginBottom: (estrecho ? 44 : 30) + (g.y.dominio[0] < 0 ? 14 : 0) }),
    x: { type: "linear", domain: [-hueco / 2, total + hueco / 2], axis: null },
    y: { domain: [y0, y1], ticks: g.y.marcas, tickFormat: (d) => esNumero(d, 0), label: null, tickSize: 0 },
    marks: [
      Plot.gridY(g.y.marcas, { stroke: p.rejilla, strokeOpacity: 1 }),
      xCorte !== null ? Plot.ruleX([xCorte], { stroke: p.eje }) : null,
      xCorte !== null
        ? Plot.text([g.corte.antes], { x: xCorte, y: y1, text: (d) => d, textAnchor: "end", dx: -6, lineAnchor: "top", dy: 2, fill: p.tinta, fontWeight: 600 })
        : null,
      xCorte !== null
        ? Plot.text([g.corte.despues], { x: xCorte, y: y1, text: (d) => d, textAnchor: "start", dx: 6, lineAnchor: "top", dy: 2, fill: p.tinta, fontWeight: 600 })
        : null,
      Plot.rectY(rects, { x1: "x1", x2: "x2", y1: 0, y2: "y", fill: "color", insetLeft: 1, insetRight: 1 }),
      g.y.cero ? Plot.ruleY([0], { stroke: p.eje }) : null,
      ...(conRotulos
        ? [true, false].map((arriba) =>
            Plot.text(rects.filter((d) => (d.y >= 0) === arriba), {
              x: (d) => (d.x1 + d.x2) / 2, y: "y", text: "rotulo",
              dy: arriba ? -6 : 6, lineAnchor: arriba ? "bottom" : "top",
              fill: p.tinta, fontSize: 11,
            }),
          )
        : []),
      Plot.text(centros, {
        x: "x", y: y0, text: (d) => (estrecho ? d.gr.replace(", ", ",\n").replace("–", "–\n") : d.gr),
        lineAnchor: "top", dy: g.y.dominio[0] < 0 ? 22 : 8, fill: p.tinta2, fontSize: estrecho && series ? 10 : 12,
      }),
      // La barra más cercana en horizontal: basta con pasar por encima de cualquier parte de ella.
      Plot.tip(rects, Plot.pointerX({
        x: (d) => (d.x1 + d.x2) / 2, y: "y", title: titulo, fill: p.fondo, stroke: p.eje, fontSize: 12, textPadding: 8,
      })),
    ].filter(Boolean),
  });
}

// ------------------------------------------------------------------ montaje

function dibujar(fig) {
  const g = JSON.parse(fig.querySelector("script[type='application/json']").textContent);
  const lienzo = fig.querySelector(".grafico__lienzo");
  const ancho = Math.floor(lienzo.clientWidth);
  if (!ancho) return;
  const p = paleta();
  const etapa = g.etapas?.find((e) => e.id === (fig.dataset.etapa ?? g.etapaInicial));
  const svg = g.tipo === "linea" ? linea(g, ancho, p, etapa) : barras(g, ancho, p);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `${g.titulo}. ${g.unidad}. Los datos están en la tabla bajo el gráfico.`);
  lienzo.replaceChildren(svg);
  fig.dataset.ancho = String(ancho);
}

function iniciar() {
  const figuras = [...document.querySelectorAll("figure[data-grafico]")];
  const ro = new ResizeObserver((entradas) => {
    for (const e of entradas) {
      const fig = e.target.closest("figure");
      if (Math.floor(e.contentRect.width) !== Number(fig.dataset.ancho)) dibujar(fig);
    }
  });
  for (const fig of figuras) {
    dibujar(fig);
    ro.observe(fig.querySelector(".grafico__lienzo"));
    for (const b of fig.querySelectorAll("[data-etapa]")) {
      b.addEventListener("click", () => {
        fig.dataset.etapa = b.dataset.etapa;
        for (const o of fig.querySelectorAll("[data-etapa]")) o.setAttribute("aria-pressed", String(o === b));
        dibujar(fig);
      });
    }
  }
  // Al cambiar de modo de color, se vuelven a dibujar con la paleta nueva.
  document.addEventListener("cambio-tema", () => figuras.forEach(dibujar));
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => figuras.forEach(dibujar));
}

iniciar();
