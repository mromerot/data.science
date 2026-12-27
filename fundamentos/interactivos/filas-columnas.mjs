// Almacenamiento por filas (CSV, SQLite) frente a por columnas (Parquet, DuckDB): cómo se ordena la tabla
// en el disco y qué bloques hay que leer para responder cada consulta.
// --- base.mjs (incrustado) ---
// Piezas comunes de las ilustraciones paso a paso (paleta EVA del libro, modo oscuro y controles).
const CSS_BASE = `
.ed{--fondo:#ffffff;--suave:#f4f7fa;--borde:#d9e1ea;--texto:#2b3440;--tenue:#6b7785;--titulo:#0b2545;
  --rio:#1a6fa3;--bosque:#2e7d32;--tierra:#c8811a;--alerta:#c2410c;--marca:#fff3d6;
  font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--texto);background:var(--fondo);
  border:1px solid var(--borde);border-radius:12px;padding:16px 18px;margin:1rem 0}
.ed.oscuro{--fondo:#151b23;--suave:#1d2631;--borde:#33404f;--texto:#d7dee7;--tenue:#94a2b3;--titulo:#e8eef5;
  --rio:#5aa9dc;--bosque:#6cc070;--tierra:#e3a64a;--alerta:#f08a5d;--marca:#3a3220}
.ed *{box-sizing:border-box}
.ed h4{margin:0 0 2px;color:var(--titulo);font-size:16px}
.ed .sub{color:var(--tenue);margin:0 0 12px;font-size:13px}
.ed button{font:13px system-ui,sans-serif;color:var(--texto);background:var(--suave);border:1px solid var(--borde);
  border-radius:7px;padding:5px 11px;cursor:pointer}
.ed button:hover:not(:disabled){border-color:var(--rio);color:var(--rio)}
.ed button.prim{background:var(--rio);border-color:var(--rio);color:#fff}
.ed button.prim:hover:not(:disabled){color:#fff;filter:brightness(1.1)}
.ed.oscuro button.prim,.ed.oscuro button.prim:hover:not(:disabled){color:#0b1520}
.ed button:disabled{opacity:.45;cursor:default}
.ed select,.ed input[type=range]{font:13px system-ui,sans-serif;accent-color:var(--rio)}
.ed select{color:var(--texto);background:var(--suave);border:1px solid var(--borde);border-radius:7px;padding:4px 6px}
.ed .ctrl{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:10px 0}
.ed code,.ed .mono{font:12.5px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.ed .consola{background:#0f1720;color:#cfe3f5;border-radius:8px;padding:8px 10px;min-height:54px;
  font:12.5px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre-wrap}
.ed .consola .c{color:#7d8b99}
.ed .consola .r{color:#f0a060}
.ed .pie{color:var(--tenue);font-size:12.5px;margin-top:8px}
.ed .celda{display:flex;align-items:center;justify-content:center;border:1.5px solid var(--borde);border-radius:7px;
  background:var(--suave);transition:all .35s ease;font:12.5px ui-monospace,Menlo,monospace}
`;

// Crea el contenedor con su <style> y sigue el modo oscuro del tema (clase «dark» en <html>).
function montar(el, css, html) {
  const estilo = document.createElement("style");
  estilo.textContent = CSS_BASE + css;
  const caja = document.createElement("div");
  caja.className = "ed";
  caja.innerHTML = html;
  el.append(estilo, caja);
  const tema = () => caja.classList.toggle("oscuro", document.documentElement.classList.contains("dark"));
  tema();
  const obs = new MutationObserver(tema);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
  return { caja, $: (s) => caja.querySelector(s), $$: (s) => [...caja.querySelectorAll(s)], fin: () => obs.disconnect() };
}

const espera = (ms) => new Promise((r) => setTimeout(r, ms));
const leer = (model) => (k, def) => { try { const v = model.get(k); return v === undefined ? def : v; } catch { return def; } };
// --- fin de base.mjs ---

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
