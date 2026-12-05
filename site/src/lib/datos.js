// Capa de datos del sitio. Lee todo de ../data y ../content, igual que scripts/check_contenido.py:
// el sitio no contiene cifras propias.
import fs from "node:fs";
import path from "node:path";
import { load as cargarYAML } from "js-yaml";
import { esNumero } from "./formato.js";

const RAIZ = path.resolve(process.cwd(), "..");
const DATA = path.join(RAIZ, "data");
const CAPITULOS = path.join(RAIZ, "content", "capitulos");

const leerJSON = (rel) => JSON.parse(fs.readFileSync(path.join(DATA, rel), "utf-8"));

export { esNumero };

/** Rótulo del autor («-1,3») con el signo menos tipográfico. */
const rotulo = (v) => v.replace("-", "−");

// ---------------------------------------------------------------- series

export const manifest = leerJSON("manifest.json");
export const fuente = manifest.fuente;
const controles = leerJSON("controles.json");

/** Divide una línea CSV respetando los campos entre comillas. */
function celdasCSV(linea) {
  const out = [];
  let actual = "";
  let comillas = false;
  for (let i = 0; i < linea.length; i++) {
    const ch = linea[i];
    if (ch === '"' && linea[i + 1] === '"' && comillas) { actual += '"'; i++; }
    else if (ch === '"') comillas = !comillas;
    else if (ch === "," && !comillas) { out.push(actual); actual = ""; }
    else actual += ch;
  }
  out.push(actual);
  return out;
}

function leerCSV(id) {
  const texto = fs.readFileSync(path.join(DATA, "series", `${id}.csv`), "utf-8").trim();
  const [cabecera, ...lineas] = texto.split(/\r?\n/);
  const columnas = celdasCSV(cabecera);
  const filas = lineas.map((l) => {
    const celdas = celdasCSV(l);
    const fila = { [columnas[0]]: celdas[0] };
    columnas.slice(1).forEach((c, i) => (fila[c] = Number(celdas[i + 1])));
    return fila;
  });
  return { clave: columnas[0], columnas: columnas.slice(1), filas };
}

const cacheSeries = new Map();
export function serie(id) {
  if (!cacheSeries.has(id)) {
    const meta = manifest.series.find((s) => s.id === id);
    if (!meta) throw new Error(`Serie desconocida: ${id}`);
    cacheSeries.set(id, { ...meta, ...leerCSV(id) });
  }
  return cacheSeries.get(id);
}

export function csvBruto(id) {
  return fs.readFileSync(path.join(DATA, "series", `${id}.csv`), "utf-8");
}

/** Valor de un enlace {{serie|fila|columna|decimales}}. */
export function enlace(id, fila, columna, dec) {
  const s = serie(id);
  const f = s.filas.find((r) => String(r[s.clave]) === String(fila));
  if (!f || !(columna in f)) throw new Error(`Enlace roto: ${id}|${fila}|${columna}`);
  return esNumero(f[columna], Number(dec));
}

/** Rótulo del autor para un punto de una serie; falla si no está en data/controles.json. */
function control(id, fila, columna) {
  const p = controles.puntos.find(
    (q) => q.serie === id && String(q.fila) === String(fila) && q.columna === columna,
  );
  if (!p) throw new Error(`Sin rótulo del autor para ${id}|${fila}|${columna}`);
  return rotulo(p.valor);
}

function tasa(id, desde) {
  const t = controles.tasas_medias.find((q) => q.serie === id && q.desde === desde);
  if (!t) throw new Error(`Sin tasa media del autor para ${id} desde ${desde}`);
  return { ...t, valor: rotulo(t.valor) };
}

// ------------------------------------------------- especificación de los gráficos
// Réplica de cada gráfico del autor: mismas series, colores, ejes y rótulos. Los textos con
// cifras se componen con control() y tasa(), es decir, con los rótulos validados del autor.

// ancla: «centro» del tramo, «fin» (alineado a la derecha contra su final) o «inicio».
const tramosTresActos = (id) => {
  const [atraso, convergencia, freno] = [tasa(id, 1800), tasa(id, 1959), tasa(id, 2007)].map((t) => ({
    desde: t.desde,
    hasta: t.hasta,
    texto: [t.etiqueta, `${t.valor} % anual`],
    ancla: "centro",
  }));
  // En la diapositiva, «Freno» va bajo la línea: arriba no cabe.
  return [atraso, convergencia, { ...freno, ancla: "fin", y: 12000 }];
};

const DOS_ACTOS = (desde, hasta) => [
  { desde, hasta: 2007, texto: ["Convergencia"], ancla: "fin" },
  { desde: 2007, hasta, texto: ["Freno"], ancla: "inicio" },
];

export const GRAFICOS = {
  d02_pib_per_capita: {
    tipo: "linea",
    titulo: "PIB real per cápita, 1800–2025",
    unidad: "Euros de 2025 por habitante, escala logarítmica",
    series: [{ col: "pib_per_capita", nombre: "PIB real per cápita", color: "navy" }],
    y: { tipo: "log", dominio: [1250, 40000], marcas: [1250, 2500, 5000, 10000, 20000, 40000] },
    x: { marcas: [1800, 1825, 1850, 1875, 1900, 1925, 1950, 1975, 2000, 2025] },
    reglasX: [1959, 2007],
    tramos: tramosTresActos("d02_pib_per_capita"),
    puntos: [
      { fila: 1800, col: "pib_per_capita", texto: (v) => `1800: ${v}`, lado: "encima-derecha", dy: -24 },
      { fila: 2025, col: "pib_per_capita", texto: (v) => `2025: ${v}`, lado: "derecha" },
    ],
    dec: 0,
  },
  d03_crecimiento_pc_mm10: {
    tipo: "linea",
    titulo: "Crecimiento del PIB real per cápita, 1960–2025",
    unidad: "Media móvil de diez años, % anual",
    series: [
      { col: "espana", nombre: "España", color: "navy" },
      { col: "eeuu", nombre: "EE. UU.", color: "orange" },
      { col: "media_ale_fra_ita", nombre: "Media de Alemania, Francia e Italia", color: "crimson" },
    ],
    y: { dominio: [-1, 7], marcas: [-1, 0, 1, 2, 3, 4, 5, 6, 7], cero: true },
    x: { marcas: [1960, 1970, 1980, 1990, 2000, 2010, 2020] },
    reglasX: [2007],
    tramos: DOS_ACTOS(1960, 2025),
    puntos: [{ fila: 2025, col: "espana", texto: (v) => `2025: ${v}`, lado: "derecha" }],
    dec: 2,
  },
  d04_convergencia: {
    tipo: "linea",
    titulo: "Convergencia, 1950–2025",
    unidad: "PIB real per cápita de España en paridad de poder adquisitivo",
    series: [
      { col: "pct_media_ale_fra_ita", nombre: "En % de la media de Alemania, Francia e Italia", color: "crimson" },
      { col: "pct_eeuu", nombre: "En % de EE. UU.", color: "orange" },
    ],
    y: { dominio: [20, 100], marcas: [20, 40, 60, 80, 100] },
    x: { marcas: [1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020] },
    reglasX: [1959, 2007],
    tramos: [
      { desde: 1950, hasta: 1959, texto: ["Atraso"], ancla: "fin" },
      { desde: 1959, hasta: 2007, texto: ["Convergencia"], ancla: "centro" },
      { desde: 2007, hasta: 2025, texto: ["Freno"], ancla: "inicio" },
    ],
    puntos: [
      { fila: 2025, col: "pct_media_ale_fra_ita", texto: (v) => `${v} %`, lado: "derecha" },
      { fila: 2025, col: "pct_eeuu", texto: (v) => `${v} %`, lado: "derecha" },
    ],
    dec: 1,
  },
  d05_remuneracion_asalariado: {
    tipo: "linea",
    titulo: "Salarios reales",
    unidad: "Remuneración media por asalariado, euros de 2025",
    series: [{ col: "remuneracion_media", nombre: "Remuneración media por asalariado", color: "navy" }],
    y: { dominio: [0, 50000], marcas: [0, 10000, 20000, 30000, 40000, 50000] },
    x: { marcas: [1960, 1970, 1980, 1990, 2000, 2010, 2020] },
    reglasX: [2007],
    tramos: DOS_ACTOS(1960, 2025),
    puntos: [
      { fila: 1960, col: "remuneracion_media", texto: (v) => `1960: ${v}`, lado: "derecha" },
      { fila: 1995, col: "remuneracion_media", texto: (v) => `1995: ${v}`, lado: "debajo" },
      { fila: 2025, col: "remuneracion_media", texto: (v) => `2025: ${v}`, lado: "derecha" },
    ],
    dec: 0,
  },
  d06_contabilidad_crecimiento: {
    tipo: "barras",
    titulo: "Contabilidad del crecimiento",
    unidad: "Crecimiento medio anual del PIB real y contribución de cada factor, puntos porcentuales",
    series: [
      { col: "pib", nombre: "PIB", color: "gray" },
      { col: "capital", nombre: "Capital", color: "orange" },
      { col: "trabajo", nombre: "Trabajo", color: "teal" },
      { col: "ptf", nombre: "Productividad total de los factores", color: "navy" },
    ],
    y: { dominio: [-2, 8], marcas: [-2, 0, 2, 4, 6, 8], cero: true },
    corte: { despuesDe: "1985–2007", antes: "Convergencia", despues: "Freno" },
    rotulos: true,
    dec: 1,
  },
  d07_pib_poblacion: {
    tipo: "barras",
    titulo: "Crecimiento del PIB y de la población",
    unidad: "Crecimiento medio anual, %",
    series: [
      { col: "pib", nombre: "PIB", color: "gray" },
      { col: "poblacion", nombre: "Población", color: "orange" },
      { col: "pib_per_capita", nombre: "PIB per cápita", color: "navy" },
    ],
    y: { dominio: [-2, 8], marcas: [-2, 0, 2, 4, 6, 8], cero: true },
    corte: { despuesDe: "1985–2007", antes: "Convergencia", despues: "Freno" },
    rotulos: true,
    dec: 1,
  },
  d08_poblacion: {
    tipo: "linea",
    titulo: "Población",
    unidad: "Población de España, millones",
    series: [
      { col: "observada_y_luego_sin_saldo", nombre: "Observada hasta 2026; después, sin saldo migratorio", color: "navy" },
      { col: "sin_saldo_desde_1995", nombre: "Sin saldo migratorio desde 1995", color: "crimson" },
    ],
    y: { dominio: [0, 50], marcas: [0, 10, 20, 30, 40, 50] },
    x: { marcas: [1995, 2026, 2050, 2075, 2100, 2126] },
    reglasX: [2026],
    puntos: [
      { fila: 1995, col: "observada_y_luego_sin_saldo", texto: (v) => v, lado: "debajo-derecha" },
      { fila: 2026, col: "observada_y_luego_sin_saldo", texto: (v) => v, lado: "encima" },
      { fila: 2026, col: "sin_saldo_desde_1995", texto: (v) => v, lado: "debajo" },
      { fila: 2126, col: "observada_y_luego_sin_saldo", texto: (v) => v, lado: "derecha" },
      { fila: 2126, col: "sin_saldo_desde_1995", texto: (v) => v, lado: "derecha" },
    ],
    // Las dos fases de la diapositiva 8: primero hasta hoy, después la proyección.
    etapas: [
      { id: "hoy", nombre: "Hasta 2026", hasta: 2026 },
      { id: "siglo", nombre: "Proyección a 2126", hasta: 2126 },
    ],
    etapaInicial: "siglo",
    dec: 1,
  },
  d10_gasto_pensiones: {
    tipo: "columnas",
    titulo: "Pensiones",
    unidad: "Gasto en pensiones, % del PIB",
    col: "pct_pib",
    colores: { "2000": "gray", "2025": "navy", "2050, Seguridad Social": "pink", "2050, AIReF": "crimson" },
    y: { dominio: [0, 18], marcas: [0, 3, 6, 9, 12, 15, 18] },
    rotulos: true,
    dec: 1,
  },
  d11_deficit_publico: {
    tipo: "linea",
    titulo: "Déficit público",
    unidad: "Déficit de las Administraciones públicas, % del PIB",
    series: [
      { col: "total", nombre: "Total", color: "navy" },
      { col: "estructural", nombre: "Estructural", color: "crimson" },
    ],
    y: { dominio: [-2, 12], marcas: [-2, 0, 2, 4, 6, 8, 10, 12], cero: true },
    x: { marcas: [1995, 2000, 2005, 2010, 2015, 2020, 2025] },
    reglaY: { valor: 3, texto: "Límite del 3 %", x: 2002 },
    puntos: [
      { fila: 2025, col: "estructural", texto: (v) => `Estructural, ${v}`, lado: "derecha" },
      { fila: 2025, col: "total", texto: (v) => `Total, ${v}`, lado: "derecha" },
    ],
    dec: 1,
  },
  d12_bono_10_anos: {
    tipo: "linea",
    mensual: true,
    titulo: "Tipos de interés",
    unidad: "Rentabilidad del bono a 10 años, %",
    series: [
      { col: "espana", nombre: "España", color: "navy" },
      { col: "italia", nombre: "Italia", color: "teal" },
      { col: "francia", nombre: "Francia", color: "crimson" },
      { col: "reino_unido", nombre: "Reino Unido", color: "orange" },
    ],
    y: { dominio: [-1, 8], marcas: [-1, 0, 1, 2, 3, 4, 5, 6, 7, 8], cero: true },
    x: { marcas: [2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026] },
    puntos: [
      { fila: "2012-07", col: "espana", texto: (v) => `España, julio de 2012: ${v}`, lado: "encima" },
      { fila: "2022-10", col: "reino_unido", texto: () => "Reino Unido, otoño de 2022", lado: "encima-izquierda", sinValor: true },
      { fila: "2026-11", col: "reino_unido", texto: (v) => `Reino Unido, ${v}`, lado: "fin" },
      { fila: "2026-11", col: "francia", texto: (v) => `Francia, ${v}`, lado: "fin" },
      { fila: "2026-11", col: "italia", texto: (v) => `Italia, ${v}`, lado: "fin" },
      { fila: "2026-11", col: "espana", texto: (v) => `España, ${v}`, lado: "fin" },
    ],
    dec: 2,
  },
};

/** Todo lo que necesita el cliente para dibujar un gráfico, ya resuelto y serializable. */
export function grafico(id) {
  const spec = GRAFICOS[id];
  if (!spec) throw new Error(`No hay especificación para el gráfico ${id}`);
  const s = serie(id);
  const puntos = (spec.puntos ?? []).map((p) => ({
    fila: p.fila,
    col: p.col,
    lado: p.lado,
    dy: p.dy,
    texto: p.sinValor ? p.texto() : p.texto(control(id, p.fila, p.col)),
  }));
  // Rótulos de las barras: los del autor, validados.
  const rotulos = spec.rotulos
    ? s.filas.flatMap((f) =>
        (spec.series ?? [{ col: spec.col }]).map((c) => ({
          fila: f[s.clave],
          col: c.col,
          texto: control(id, f[s.clave], c.col),
        })),
      )
    : [];
  const { puntos: _p, texto: _t, ...resto } = spec;
  return {
    id,
    ...resto,
    tramos: spec.tramos,
    puntos,
    rotulos,
    clave: s.clave,
    filas: s.filas,
    diapositiva: s.diapositiva,
    paginaPdf: s.pagina_pdf,
    notas: s.notas,
  };
}

// ------------------------------------------------------------- textos y citas

const citasJSON = leerJSON("citas.json");
export const video = citasJSON.video;
const citas = new Map(citasJSON.citas.map((c) => [c.id, c]));
export function cita(id) {
  const c = citas.get(id);
  if (!c) throw new Error(`Cita desconocida: ${id}`);
  return c;
}

const textos = new Map(leerJSON("textos_diapositivas.json").map((d) => [String(d.diapositiva), d]));
export function diapositiva(n) {
  const d = textos.get(String(n));
  if (!d) throw new Error(`Sin texto para la diapositiva ${n}`);
  return d;
}

export const medidas = leerJSON("medidas.json");
export const tablas = {
  d09_pensiones: leerJSON("tablas/d09_pensiones.json"),
  d14_escenarios: leerJSON("tablas/d14_escenarios.json"),
};

export const urlPdf = (pagina) => `${fuente.diapositivas}${pagina ? `#page=${pagina}` : ""}`;

// ------------------------------------------------------------------ capítulos

const DIRECTIVA = /^::(\w+)\{([^}]*)\}\s*$/;
const ENLACE = /\{\{([^|}]+)\|([^|}]+)\|([^|}]+)\|(\d)\}\}/g;

function atributos(texto) {
  const id = texto.match(/#([\w-]+)/)?.[1];
  const pares = Object.fromEntries([...texto.matchAll(/(\w+)="([^"]*)"/g)].map((m) => [m[1], m[2]]));
  return { id, ...pares };
}

/** Divide el cuerpo en bloques: Markdown o directiva. */
function bloques(cuerpo) {
  const out = [];
  let md = [];
  const cerrar = () => {
    const t = md.join("\n").trim();
    if (t) out.push({ tipo: "md", texto: t });
    md = [];
  };
  for (const linea of cuerpo.split("\n")) {
    const m = linea.match(DIRECTIVA);
    if (m) {
      cerrar();
      out.push({ tipo: m[1], ...atributos(m[2]) });
    } else md.push(linea);
  }
  cerrar();
  return out;
}

export function capitulos() {
  return fs
    .readdirSync(CAPITULOS)
    .filter((f) => f.endsWith(".md"))
    .sort()
    .map((f) => {
      const texto = fs.readFileSync(path.join(CAPITULOS, f), "utf-8");
      const m = texto.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
      if (!m) throw new Error(`Cabecera ausente en ${f}`);
      const cabecera = cargarYAML(m[1]);
      const cuerpo = m[2].replace(ENLACE, (_, s, fila, col, dec) => enlace(s, fila, col, dec));
      return { archivo: f, ...cabecera, bloques: bloques(cuerpo) };
    });
}

/** Página del PDF (con superposiciones) donde está cada diapositiva, en su versión completa. */
const PAGINAS = new Map([
  ...manifest.series.map((s) => [s.diapositiva, s.pagina_pdf]),
  ...[...textos.values()].map((d) => [d.diapositiva, d.pagina_pdf]),
  [tablas.d09_pensiones.diapositiva, tablas.d09_pensiones.pagina_pdf],
  [tablas.d14_escenarios.diapositiva, tablas.d14_escenarios.pagina_pdf],
]);
export const paginaDe = (n) => PAGINAS.get(Number(n));

export const retoPorId = new Map(medidas.retos.map((r) => [r.id, r]));
export const medidaPorId = new Map(medidas.medidas.map((m) => [m.id, m]));
export const BLOQUES = [
  { id: "oportunidad", nombre: "Oportunidad", diapositiva: 15 },
  { id: "crecimiento", nombre: "Crecimiento", diapositiva: 16 },
  { id: "sostenibilidad", nombre: "Sostenibilidad", diapositiva: 17 },
];
