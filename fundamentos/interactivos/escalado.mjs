// Escalar variables: los mismos municipios con sus valores originales, estandarizados (z), mín-máx,
// robustos (mediana y rango intercuartílico) y con logaritmo. Los puntos se mueven entre una y otra.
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
.es-grid{display:grid;grid-template-columns:1fr 250px;gap:14px;align-items:start}
@media (max-width:760px){.es-grid{grid-template-columns:1fr}}
.es-grid svg{width:100%;height:auto;background:var(--suave);border-radius:10px;border:1px solid var(--borde)}
.es-punto{transition:transform .8s cubic-bezier(.4,.1,.2,1)}
.es-punto circle{fill:var(--rio);fill-opacity:.65;stroke:var(--fondo);stroke-width:1}
.es-punto.ext circle{fill:var(--alerta)}
.es-punto text{font:10px system-ui;fill:var(--tenue);opacity:0;transition:opacity .3s}
.es-punto:hover text,.es-punto.ext text{opacity:1}
.es-tabla{width:100%;border-collapse:collapse;font-size:12.5px}
.es-tabla td,.es-tabla th{padding:3px 5px;border-bottom:1px solid var(--borde);text-align:right}
.es-tabla th:first-child,.es-tabla td:first-child{text-align:left}
.es-formula{font:12.5px ui-monospace,Menlo,monospace;background:var(--suave);border-radius:8px;padding:6px 8px;margin:8px 0}
.es-modos button.on{background:var(--rio);border-color:var(--rio);color:#fff}
`;

// Municipios con más reportes a la UNGRD en 2025: [nombre, reportes, personas afectadas] (datos.gov.co, 2343-nuqp)
const DATOS = [["Puerto Carreño",131,14905],["Yopal",104,30],["Neiva",77,275],["Arauca",73,9122],["Ibagué",71,96],["Pitalito",59,408],
  ["Palermo",55,144],["Guamo",49,5],["Tello",46,42],["Chaparral",46,188],["Cali",44,181],["Ortega",41,1666],["Pereira",39,804],["Maní",37,0],
  ["Paz de Ariporo",37,252],["La Plata",37,118],["Algeciras",37,7],["Ocaña",34,34],["Yacopí",33,145],["Aipe",32,48],["Dagua",32,144],
  ["Venadillo",32,505],["Villavicencio",31,20707],["Garzón",31,596],["Alvarado",31,0],["Gigante",30,1056],["Teruel",30,4],["Espinal",29,0],
  ["La Sierra",29,104],["Tocaima",28,1306],["Pensilvania",28,190],["Campoalegre",27,741],["Valledupar",27,594],["Lorica",26,80],
  ["Oporapa",26,31],["Cravo Norte",26,600],["Líbano",25,626],["Becerril",25,36],["Coello",24,2],["Aguazul",24,0]];

const media = (v) => v.reduce((a, b) => a + b, 0) / v.length;
const desv = (v) => { const m = media(v); return Math.sqrt(v.reduce((a, b) => a + (b - m) ** 2, 0) / (v.length - 1)); };
const cuantil = (v, q) => { const s = [...v].sort((a, b) => a - b); const i = (s.length - 1) * q, b = Math.floor(i); return s[b] + (s[Math.ceil(i)] - s[b]) * (i - b); };

const MODOS = {
  original: { nombre: "Original", formula: "x", f: (v) => v },
  z: { nombre: "Estandarizar (z)", formula: "z = (x − media) / desviación", f: (v) => { const m = media(v), s = desv(v); return v.map((x) => (x - m) / s); } },
  minmax: { nombre: "Mín-máx", formula: "x' = (x − mín) / (máx − mín)", f: (v) => { const a = Math.min(...v), b = Math.max(...v); return v.map((x) => (x - a) / (b - a)); } },
  robusto: { nombre: "Robusto", formula: "x' = (x − mediana) / (Q3 − Q1)", f: (v) => { const m = cuantil(v, .5), r = cuantil(v, .75) - cuantil(v, .25); return v.map((x) => (x - m) / r); } },
  log: { nombre: "log(1 + x)", formula: "x' = log(1 + x)", f: (v) => v.map((x) => Math.log1p(x)) },
};

function render({ model, el }) {
  const get = leer(model);
  const datos = get("datos", DATOS);
  const { $, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Escalar variables: los mismos datos, otras unidades")}</h4>
    <p class="sub">Los 40 municipios con más reportes en 2025. Eje x: número de reportes; eje y: personas afectadas. Pase el cursor por un punto para ver su nombre.</p>
    <div class="ctrl es-modos">${Object.entries(MODOS).map(([k, m]) => `<button data-m="${k}">${m.nombre}</button>`).join("")}</div>
    <div class="es-grid"><svg viewBox="0 0 460 330"></svg>
      <div><div class="es-formula"></div><table class="es-tabla"></table><p class="pie es-nota"></p></div></div>`);

  const svg = $("svg");
  const W = 460, H = 330, M = { l: 52, r: 14, t: 14, b: 36 };
  const xs = datos.map((d) => d[1]), ys = datos.map((d) => d[2]);
  let ejes = document.createElementNS("http://www.w3.org/2000/svg", "g");
  svg.appendChild(ejes);
  const puntos = datos.map((d) => {
    const g = document.createElementNS("http://www.w3.org/2000/svg", "g");
    g.setAttribute("class", "es-punto" + (d[2] > 9000 ? " ext" : ""));
    g.innerHTML = `<circle r="5"></circle><text x="7" y="-6">${d[0]}</text>`;
    svg.appendChild(g);
    return g;
  });

  const NOTAS = {
    original: "Las personas afectadas van de 0 a 20 707 y los reportes de 24 a 131: escalas muy distintas. Tres municipios dominan el eje y.",
    z: "Ambas variables quedan con media 0 y desviación 1. La forma no cambia: los valores extremos siguen aplastando al resto.",
    minmax: "Todo queda entre 0 y 1. Muy sensible a los extremos: Villavicencio fija el máximo y los demás se apiñan cerca de 0.",
    robusto: "Usa la mediana y el rango intercuartílico, que los extremos no mueven. El grueso de los municipios queda bien repartido; los extremos quedan lejos, como debe ser.",
    log: "El logaritmo cambia la forma: comprime los valores grandes y separa los pequeños. Útil para variables muy asimétricas, como personas afectadas o área quemada.",
  };

  function mostrar(k) {
    const m = MODOS[k];
    const X = m.f(xs), Y = m.f(ys);
    const [x0, x1] = [Math.min(...X), Math.max(...X)], [y0, y1] = [Math.min(...Y), Math.max(...Y)];
    const px = (v) => M.l + (v - x0) / (x1 - x0 || 1) * (W - M.l - M.r);
    const py = (v) => H - M.b - (v - y0) / (y1 - y0 || 1) * (H - M.t - M.b);
    const f = (v) => Math.abs(v) >= 1000 ? Math.round(v).toLocaleString("es-CO") : Number(v.toFixed(2)).toLocaleString("es-CO");
    ejes.innerHTML = [0, .25, .5, .75, 1].map((q) => {
      const vx = x0 + q * (x1 - x0), vy = y0 + q * (y1 - y0);
      return `<line x1="${px(vx)}" x2="${px(vx)}" y1="${M.t}" y2="${H - M.b}" stroke="var(--borde)"/><text x="${px(vx)}" y="${H - M.b + 14}" font-size="10" text-anchor="middle" fill="var(--tenue)">${f(vx)}</text>
        <line x1="${M.l}" x2="${W - M.r}" y1="${py(vy)}" y2="${py(vy)}" stroke="var(--borde)"/><text x="${M.l - 5}" y="${py(vy) + 3}" font-size="10" text-anchor="end" fill="var(--tenue)">${f(vy)}</text>`;
    }).join("") + `<text x="${(W + M.l) / 2}" y="${H - 4}" font-size="11" text-anchor="middle" fill="var(--texto)">reportes</text>
      <text transform="translate(12 ${(H - M.b) / 2}) rotate(-90)" font-size="11" text-anchor="middle" fill="var(--texto)">personas afectadas</text>`;
    puntos.forEach((g, i) => { g.style.transform = `translate(${px(X[i])}px, ${py(Y[i])}px)`; });
    const fila = (n, v) => `<tr><td>${n}</td><td>${f(media(v))}</td><td>${f(desv(v))}</td><td>${f(Math.min(...v))}</td><td>${f(Math.max(...v))}</td></tr>`;
    $(".es-tabla").innerHTML = `<tr><th></th><th>media</th><th>desv.</th><th>mín</th><th>máx</th></tr>${fila("reportes", X)}${fila("personas", Y)}`;
    $(".es-formula").textContent = m.formula;
    $(".es-nota").textContent = NOTAS[k];
    [...$(".es-modos").children].forEach((b) => b.classList.toggle("on", b.dataset.m === k));
  }
  [...$(".es-modos").children].forEach((b) => (b.onclick = () => mostrar(b.dataset.m)));
  mostrar("original");
  return fin;
}

export default { render };
