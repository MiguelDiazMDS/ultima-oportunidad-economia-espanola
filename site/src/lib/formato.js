// Formato de números en español, compartido por el servidor y el navegador.
// Igual que es_number() de scripts/check_contenido.py: 34237 -> «34.237»; 4 cifras sin punto; «−».
export function esNumero(valor, dec = 0) {
  const abs = Math.abs(valor);
  let [ent, frac] = abs.toFixed(dec).split(".");
  if (!(dec === 0 && abs < 10000)) ent = ent.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  const s = frac ? `${ent},${frac}` : ent;
  return (Number(valor.toFixed(dec)) < 0 ? "−" : "") + s;
}

const MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sept.", "oct.", "nov.", "dic."];
/** «2012-07» -> «jul. 2012». */
export const esMes = (m) => `${MESES[Number(m.slice(5, 7)) - 1]} ${m.slice(0, 4)}`;
