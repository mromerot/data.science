// Limpieza paso a paso: una tabla con problemas reales de los reportes de emergencias.
// Cada paso resalta las celdas que cambia, muestra el código pandas y actualiza un indicador de calidad.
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
.lp-pasos{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}
.lp-pasos button.hecho{background:color-mix(in srgb,var(--bosque) 18%,var(--suave));border-color:var(--bosque)}
.lp-tabla{width:100%;border-collapse:collapse;font:12px ui-monospace,Menlo,monospace}
.lp-tabla th{text-align:left;padding:4px 6px;border-bottom:2px solid var(--borde);background:var(--suave);color:var(--titulo)}
.lp-tabla td{padding:3px 6px;border-bottom:1px solid var(--borde);white-space:pre;transition:background .4s}
.lp-tabla td.mal{color:var(--alerta)}
.lp-tabla td.nulo{color:var(--tenue);font-style:italic}
.lp-tabla td.cambio{background:var(--marca)}
.lp-tabla tr.dup td{text-decoration:line-through;opacity:.4}
.lp-tabla tr.alerta td:first-child{box-shadow:inset 4px 0 var(--alerta)}
.lp-medidor{display:flex;align-items:center;gap:10px;margin:10px 0 6px;font-size:13px}
.lp-medidor .barra{flex:1;height:12px;border-radius:999px;background:var(--suave);border:1px solid var(--borde);overflow:hidden}
.lp-medidor .barra div{height:100%;background:var(--bosque);transition:width .5s}
.lp-expl{font-size:13px;margin:6px 0 8px;min-height:38px}
`;

const SUCIA = [
  ["2025-03-02", " cordoba", "MONTERÍA", "INUNDACION", "1520", "$ 31,086,600"],
  ["2025-03-02", "CORDOBA", "Monteria ", "Inundación", "1520", "$ 31,086,600"],
  ["2025-01-20", "CAUCA", "PURACE", "ACTIVACION VOLCANICA", "17000", "No Registra"],
  ["2023-08-14", "HUILA", "NEIVA", "INCENDIO DE COBERTURA VEGETAL", "0", "$    - 0"],
  ["2025-07-21", "CHOCO", "ACANDI", "VENDAVAL", "-5", "$ 20,724,400"],
  ["2031-02-10", "META", "VILLAVICENCIO", "INUNDACION", "300", "No Registra"],
  ["2025-05-06", "ANTIOQUIA", "CAUCASIA", "INUNDACION", "38632", "$ 148,285,868"],
  ["2024-11-03", "NARIÑO", "PASTO", "0", "85", "No Registra"],
];
const COLS = ["fecha", "departamento", "municipio", "evento", "personas", "valor_asistencia"];

const PASOS = [
  { nombre: "1. Espacios y mayúsculas", expl: "Quitar espacios al inicio y al final y llevar todo a mayúsculas: « cordoba» y «CORDOBA» deben ser el mismo valor.",
    codigo: 'for c in ["departamento", "municipio", "evento"]:\n    df[c] = df[c].str.strip().str.upper()',
    f: (t) => t.map((r) => r.map((v, j) => ([1, 2, 3].includes(j) && typeof v === "string" ? v.trim().toUpperCase() : v))) },
  { nombre: "2. Tildes", expl: "Una fuente escribe MONTERÍA y otra MONTERIA. Se quitan las marcas de acento (la Ñ también queda como N) en ambas fuentes, para poder comparar.",
    codigo: 'def sin_tildes(s):\n    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))\n\nfor c in ["departamento", "municipio", "evento"]:\n    df[c] = df[c].map(sin_tildes)',
    f: (t) => t.map((r) => r.map((v, j) => ([1, 2, 3].includes(j) && typeof v === "string" ? v.normalize("NFKD").replace(/[\u0300-\u036f]/g, "") : v))) },
  { nombre: "3. Faltantes disfrazados", expl: "«No Registra», «$ - 0» y el evento «0» no son datos: son faltantes escritos como texto. Se reemplazan por NaN para que pandas los reconozca.",
    codigo: 'df = df.replace({"No Registra": np.nan, "0": np.nan})\ndf["valor_asistencia"] = df["valor_asistencia"].replace(r"^\\$\\s*-\\s*0$", np.nan, regex=True)',
    f: (t) => t.map((r) => r.map((v, j) => (v === "No Registra" || (j === 3 && v === "0") || (j === 5 && /^\$\s*-\s*0$/.test(v)) ? null : v))) },
  { nombre: "4. Números escritos como texto", expl: "«$ 31,086,600» es texto. Se quitan el signo y las comas de miles y se convierte a número; también las personas.",
    codigo: 'df["valor_asistencia"] = pd.to_numeric(df["valor_asistencia"].str.replace(r"[$,\\s]", "", regex=True))\ndf["personas"] = pd.to_numeric(df["personas"])',
    f: (t) => t.map((r) => r.map((v, j) => (j === 5 && v !== null ? Number(String(v).replace(/[$,\s]/g, "")) : j === 4 && v !== null ? Number(v) : v))) },
  { nombre: "5. Categorías equivalentes", expl: "El nombre de un evento cambió entre años: «INCENDIO DE COBERTURA VEGETAL» (2019–2024) es «INCENDIO FORESTAL» (2025). Se armonizan con un diccionario explícito.",
    codigo: 'equivalentes = {"INCENDIO DE COBERTURA VEGETAL": "INCENDIO FORESTAL",\n                "ACTIVACION VOLCANICA": "ACTIVIDAD VOLCANICA"}\ndf["evento"] = df["evento"].replace(equivalentes)',
    f: (t) => t.map((r) => r.map((v, j) => (j === 3 && v === "INCENDIO DE COBERTURA VEGETAL" ? "INCENDIO FORESTAL" : j === 3 && v === "ACTIVACION VOLCANICA" ? "ACTIVIDAD VOLCANICA" : v))) },
  { nombre: "6. Duplicados", expl: "Después de normalizar, las dos primeras filas resultan idénticas: el mismo reporte cargado dos veces. Se conserva una.",
    codigo: 'print(df.duplicated().sum(), "duplicados")\ndf = df.drop_duplicates()', duplicados: true },
  { nombre: "7. Validar reglas", expl: "Reglas del dominio: las personas no pueden ser negativas y la fecha no puede estar en el futuro. Las filas que fallan se marcan para revisar (no se borran a ciegas). Las 38 632 personas de Caucasia son extremas pero posibles: se verifican, no se eliminan.",
    codigo: 'problemas = df[(df["personas"] < 0) | (df["fecha"] > pd.Timestamp.today())]\nproblemas   # revisar con la fuente antes de corregir', validar: true },
];

function render({ model, el }) {
  const get = leer(model);
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Limpiar una tabla, paso a paso")}</h4>
    <p class="sub">Ocho reportes con problemas reales de los datos de emergencias. Aplique los pasos en orden y observe qué cambia.</p>
    <div class="lp-pasos"></div>
    <div class="lp-medidor"><span>Celdas utilizables</span><div class="barra"><div></div></div><b class="pct"></b></div>
    <div class="lp-expl"></div>
    <div style="overflow-x:auto"><table class="lp-tabla"></table></div>
    <div class="consola" style="margin-top:10px"></div>`);

  let tabla, hechos, dup, alertas;
  const fmt = (v) => (v === null ? "NaN" : typeof v === "number" ? v.toLocaleString("es-CO") : JSON.stringify(v));
  const valido = (v, j) => {
    if (v === null) return false;
    if (j === 4 || j === 5) return typeof v === "number" && v >= 0;
    if (typeof v !== "string") return true;
    return v === v.trim() && v === v.toUpperCase() && !/[ÁÉÍÓÚ]/.test(v) && !["INCENDIO DE COBERTURA VEGETAL", "ACTIVACION VOLCANICA"].includes(v);
  };

  function pintar(previa) {
    let ok = 0, total = 0;
    $(".lp-tabla").innerHTML = `<tr>${COLS.map((c) => `<th>${c}</th>`).join("")}</tr>` + tabla.map((r, i) => {
      const cls = [dup.has(i) ? "dup" : "", alertas.has(i) ? "alerta" : ""].join(" ");
      return `<tr class="${cls}">${r.map((v, j) => {
        if (!dup.has(i)) { total++; if (valido(v, j)) ok++; }
        const c = [v === null ? "nulo" : !valido(v, j) ? "mal" : "", previa && previa[i][j] !== v ? "cambio" : ""].join(" ");
        return `<td class="${c}">${fmt(v)}</td>`;
      }).join("")}</tr>`;
    }).join("");
    const pct = Math.round(100 * ok / total);
    $(".lp-medidor .barra div").style.width = pct + "%";
    $(".pct").textContent = pct + " %";
  }
  function aplicar(k) {
    const p = PASOS[k];
    const previa = tabla.map((r) => [...r]);
    if (p.f) tabla = p.f(tabla);
    if (p.duplicados) {
      const vistos = new Map();
      tabla.forEach((r, i) => { const s = JSON.stringify(r); if (vistos.has(s)) dup.add(i); else vistos.set(s, i); });
    }
    if (p.validar) tabla.forEach((r, i) => { if ((typeof r[4] === "number" && r[4] < 0) || r[0] > "2026-12-31") alertas.add(i); });
    hechos.add(k);
    $$(".lp-pasos button").forEach((b, i) => { b.classList.toggle("hecho", hechos.has(i)); b.disabled = i !== hechos.size && i < PASOS.length; });
    $(".lp-expl").innerHTML = `<b>${p.nombre}.</b> ${p.expl}`;
    $(".consola").textContent = p.codigo;
    pintar(previa);
  }
  function reiniciar() {
    tabla = SUCIA.map((r) => [...r]); hechos = new Set(); dup = new Set(); alertas = new Set();
    $(".lp-pasos").innerHTML = PASOS.map((p, i) => `<button ${i ? "disabled" : ""}>${p.nombre}</button>`).join("") + '<button class="re">Reiniciar</button>';
    $$(".lp-pasos button").forEach((b, i) => { b.onclick = i < PASOS.length ? () => aplicar(i) : reiniciar; });
    $(".lp-expl").innerHTML = "Las celdas en rojo no se pueden usar todavía: texto sin normalizar, faltantes disfrazados o números escritos como texto.";
    $(".consola").textContent = "# df = pd.read_csv(url, dtype=str)   ← leer todo como texto y convertir después";
    pintar(null);
  }
  reiniciar();
  return fin;
}

export default { render };
