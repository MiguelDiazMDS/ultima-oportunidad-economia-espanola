// Cada serie se publica tal cual, como CSV descargable.
import { manifest, csvBruto } from "../../lib/datos.js";

export function getStaticPaths() {
  return manifest.series.map((s) => ({ params: { id: s.id } }));
}

export function GET({ params }) {
  return new Response(csvBruto(params.id), { headers: { "Content-Type": "text/csv; charset=utf-8" } });
}
