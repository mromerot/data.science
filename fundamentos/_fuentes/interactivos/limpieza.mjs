// Limpieza paso a paso: una tabla con problemas reales de los reportes de emergencias.
// Cada paso resalta las celdas que cambia, muestra el código pandas y actualiza un indicador de calidad.
import { montar, leer } from "./base.mjs";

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
