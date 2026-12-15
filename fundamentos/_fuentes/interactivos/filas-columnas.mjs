// Almacenamiento por filas (CSV, SQLite) frente a por columnas (Parquet, DuckDB): cómo se ordena la tabla
// en el disco y qué bloques hay que leer para responder cada consulta.
import { montar, espera, leer } from "./base.mjs";

const CSS = `
.fc-tabla{border-collapse:collapse;font:12px ui-monospace,Menlo,monospace;margin:4px 0 10px}
.fc-tabla th,.fc-tabla td{padding:3px 8px;border:1px solid var(--borde)}
.fc-tabla th{background:var(--suave);color:var(--titulo)}
.fc-tira{display:flex;flex-wrap:wrap;gap:2px;margin:4px 0 2px}
.fc-c{min-width:0;padding:4px 5px;border-radius:4px;font:11px ui-monospace,Menlo,monospace;border:1px solid transparent;transition:all .25s;background:var(--suave);color:var(--texto)}
.fc-c.k0{border-bottom:3px solid #1a6fa3}.fc-c.k1{border-bottom:3px solid #2e7d32}.fc-c.k2{border-bottom:3px solid #c8811a}
.fc-c.k3{border-bottom:3px solid #7b4fa0}.fc-c.k4{border-bottom:3px solid #c2410c}
.fc-c.leido{background:var(--marca);border-color:var(--tierra)}
.fc-c.util{background:color-mix(in srgb,var(--bosque) 25%,var(--fondo));border-color:var(--bosque)}
.fc-nom{font:700 13px system-ui;color:var(--titulo);margin-top:10px;display:flex;justify-content:space-between}
.fc-nom span{font-weight:400;color:var(--tenue)}
.fc-rle{font:12px ui-monospace,Menlo,monospace;margin-top:8px;color:var(--tenue)}
`;

const COLS = ["id", "fecha", "municipio", "evento", "personas"];
const FILAS = [
  [1, "2025-01-03", "MONTERIA", "INUNDACION", 1520], [2, "2025-01-07", "RIOHACHA", "VENDAVAL", 85],
  [3, "2025-01-09", "NEIVA", "INCENDIO", 0], [4, "2025-01-12", "QUIBDO", "INUNDACION", 2310],
  [5, "2025-01-18", "LORICA", "INUNDACION", 640], [6, "2025-01-25", "GARZON", "INCENDIO", 0],
];
const CONSULTAS = {
  suma: { sql: "SELECT SUM(personas) FROM t", cols: [4], filas: null, expl: "Una agregación sobre una columna. El formato por columnas lee solo esa columna; el de filas tiene que leer todo." },
  fila: { sql: "SELECT * FROM t WHERE id = 4", cols: [0, 1, 2, 3, 4], filas: [3], expl: "Traer un registro completo. Por filas, los cinco valores están juntos; por columnas hay que ir a cinco lugares distintos." },
  grupo: { sql: "SELECT evento, COUNT(*) FROM t GROUP BY evento", cols: [3], filas: null, expl: "Contar por categoría: por columnas basta con una columna, que además se comprime muy bien porque repite valores." },
};

function render({ model, el }) {
  const get = leer(model);
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Por filas o por columnas")}</h4>
    <p class="sub">La misma tabla se puede escribir en el disco fila por fila (CSV, SQLite, PostgreSQL) o columna por columna (Parquet, DuckDB). Elija una consulta y vea qué bloques se leen.</p>
    <table class="fc-tabla"><tr>${COLS.map((c, k) => `<th style="border-bottom:3px solid ${["#1a6fa3", "#2e7d32", "#c8811a", "#7b4fa0", "#c2410c"][k]}">${c}</th>`).join("")}</tr>
      ${FILAS.map((f) => `<tr>${f.map((v) => `<td>${v}</td>`).join("")}</tr>`).join("")}</table>
    <div class="ctrl">${Object.entries(CONSULTAS).map(([k, c]) => `<button data-q="${k}"><code>${c.sql}</code></button>`).join("")}</div>
    <div class="fc-nom">Por filas <span class="lf">—</span></div><div class="fc-tira filas"></div>
    <div class="fc-nom">Por columnas <span class="lc">—</span></div><div class="fc-tira cols"></div>
    <p class="sub fc-expl" style="margin-top:8px"></p>
    <div class="fc-rle">Compresión por columnas: evento = <span class="rle"></span></div>`);

  const celda = (v, f, k) => `<div class="fc-c k${k}" data-f="${f}" data-k="${k}">${v}</div>`;
  $(".filas").innerHTML = FILAS.map((fila, f) => fila.map((v, k) => celda(v, f, k)).join("")).join("");
  $(".cols").innerHTML = COLS.map((_, k) => FILAS.map((fila, f) => celda(fila[k], f, k)).join("")).join("");
  const ordenados = [...FILAS.map((f) => f[3])].sort();
  const rle = [];
  ordenados.forEach((v) => { const u = rle[rle.length - 1]; if (u && u[0] === v) u[1]++; else rle.push([v, 1]); });
  $(".rle").textContent = rle.map(([v, n]) => `${n}×${v}`).join(", ") + `  (ordenada: ${rle.length} entradas en lugar de ${FILAS.length})`;

  let turno = 0;
  async function consultar(q) {
    const t = ++turno;
    const c = CONSULTAS[q];
    $$(".fc-c").forEach((x) => x.classList.remove("leido", "util"));
    $(".fc-expl").textContent = c.expl;
    const util = (x) => c.cols.includes(+x.dataset.k) && (!c.filas || c.filas.includes(+x.dataset.f));
    for (const [tira, sel] of [[".filas", ".lf"], [".cols", ".lc"]]) {
      const celdas = $$(`${tira} .fc-c`);
      let leidas = 0;
      // Por filas: se recorren filas completas (todas, o solo la buscada si hay índice). Por columnas: solo las columnas usadas.
      const leer = tira === ".filas" ? celdas.filter((x) => !c.filas || c.filas.includes(+x.dataset.f)) : celdas.filter((x) => c.cols.includes(+x.dataset.k) && (!c.filas || true));
      for (const x of leer) {
        if (t !== turno) return;
        x.classList.add(util(x) ? "util" : "leido");
        leidas++;
        $(sel).textContent = `${leidas} de ${celdas.length} valores leídos · ${leer.filter(util).length} útiles`;
        await espera(45);
      }
    }
  }
  $$("[data-q]").forEach((b) => (b.onclick = () => consultar(b.dataset.q)));
  consultar("suma");
  return fin;
}

export default { render };
