import { defineConfig } from "astro/config";

// GitHub Pages sirve el sitio en /<repositorio>/.
export default defineConfig({
  site: "https://migueldiazmds.github.io",
  base: "/ultima-oportunidad-economia-espanola",
  trailingSlash: "ignore",
  build: { inlineStylesheets: "auto" },
});
