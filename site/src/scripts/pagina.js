// Comportamiento de la página: modo de color, índice en móvil y capítulo activo.
const raiz = document.documentElement;

// Modo de color. El botón alterna entre claro y oscuro partiendo del que se ve ahora.
const botonTema = document.querySelector(".tema");
const oscuroAhora = () =>
  raiz.dataset.theme ? raiz.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
const rotularTema = () =>
  botonTema.setAttribute("aria-label", oscuroAhora() ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
rotularTema();
botonTema.addEventListener("click", () => {
  const oscuro = !oscuroAhora();
  raiz.dataset.theme = oscuro ? "dark" : "light";
  try {
    localStorage.setItem("tema", oscuro ? "oscuro" : "claro");
  } catch {}
  rotularTema();
  document.dispatchEvent(new Event("cambio-tema"));
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", rotularTema);

// Índice en pantallas estrechas: menú a pantalla completa.
const botonIndice = document.querySelector(".barra__indice");
const indice = document.getElementById("indice");
const cerrarIndice = () => {
  botonIndice.setAttribute("aria-expanded", "false");
  indice.classList.remove("abierto");
};
botonIndice.addEventListener("click", () => {
  const abrir = botonIndice.getAttribute("aria-expanded") !== "true";
  botonIndice.setAttribute("aria-expanded", String(abrir));
  indice.classList.toggle("abierto", abrir);
  if (abrir) indice.querySelector("a")?.focus();
});
indice.addEventListener("click", (e) => e.target.closest("a") && cerrarIndice());
document.addEventListener("keydown", (e) => e.key === "Escape" && cerrarIndice());

// Capítulo activo en el índice.
const enlaces = new Map([...indice.querySelectorAll("a[data-cap]")].map((a) => [a.dataset.cap, a]));
const obs = new IntersectionObserver(
  (entradas) => {
    for (const e of entradas) {
      if (!e.isIntersecting) continue;
      for (const [id, a] of enlaces) {
        if (id === e.target.id) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      }
    }
  },
  { rootMargin: "-40% 0px -55% 0px" },
);
document.querySelectorAll(".capitulo").forEach((s) => obs.observe(s));
