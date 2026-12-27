// Teorema del límite central: se sacan muestras de una población y se acumulan sus promedios.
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
// --- _familias.mjs (incrustado) ---
// Familias afectadas por reporte, UNGRD 2019–2025 (11891 reportes): valor, veces, valor, veces…
const FAMILIAS = [1,3335,2,1016,3,699,4,472,5,548,6,320,7,237,8,203,9,142,10,330,11,118,12,170,13,73,14,75,15,203,16,88,17,73,18,68,19,36,20,220,21,46,22,52,23,44,24,32,25,92,26,33,27,44,28,36,29,18,30,127,31,23,32,40,33,23,34,19,35,63,36,20,37,14,38,20,39,14,40,77,41,16,42,27,43,13,44,16,45,39,46,14,47,23,48,10,49,12,50,130,51,15,52,8,53,16,54,13,55,21,56,14,57,12,58,9,59,6,60,66,61,12,62,14,63,11,64,6,65,13,66,9,67,9,68,12,69,9,70,46,71,6,72,16,73,11,74,8,75,6,76,8,77,5,78,7,79,7,80,54,81,5,82,11,83,4,84,3,85,16,86,1,87,8,88,9,89,8,90,29,91,3,92,10,93,5,94,7,95,12,96,5,97,9,98,6,99,1,100,73,101,3,102,7,103,10,104,5,105,5,106,8,107,2,108,4,109,4,110,16,111,2,112,8,113,4,114,4,115,11,116,8,117,3,118,5,119,1,120,34,122,3,123,1,124,2,125,9,126,5,127,3,128,4,129,3,130,12,131,4,132,3,133,6,134,3,135,6,136,5,137,5,138,5,139,2,140,12,141,5,142,1,143,2,144,5,145,5,146,4,147,6,148,3,149,2,150,62,151,4,152,6,153,3,154,3,155,2,156,5,158,2,159,3,160,14,161,1,162,5,163,3,165,5,167,5,168,1,169,4,170,12,171,5,172,7,173,1,174,1,175,6,176,1,177,5,178,3,180,17,181,3,182,1,183,3,184,1,185,2,186,1,187,2,188,4,189,2,190,3,191,4,192,2,193,1,194,1,196,1,197,3,198,3,199,2,200,56,201,1,202,3,203,2,204,2,205,5,206,3,209,1,210,3,211,2,212,1,213,1,214,3,215,3,216,1,217,1,218,2,220,7,221,2,222,2,223,2,224,4,225,1,227,1,229,1,230,11,231,2,232,2,233,2,234,1,235,4,236,4,237,2,239,4,240,6,241,1,243,3,244,1,245,3,246,3,247,2,248,3,249,1,250,24,251,1,253,4,256,3,257,3,259,2,260,2,261,1,262,2,263,2,264,1,265,2,267,2,268,1,269,3,270,4,271,1,272,1,273,2,274,1,275,2,276,3,277,2,278,1,279,2,280,9,281,1,282,3,283,3,284,1,285,1,286,3,287,1,289,3,290,1,291,2,292,2,293,1,294,1,295,1,296,2,297,2,298,2,299,3,300,54,302,4,303,1,306,2,308,2,310,1,312,3,313,1,314,1,315,3,317,2,318,2,320,4,321,2,324,1,326,1,327,2,328,1,329,2,330,2,332,1,333,1,335,3,336,2,337,3,338,1,340,2,341,3,342,1,343,2,345,1,346,1,347,1,350,21,352,1,353,1,356,2,357,1,359,2,360,4,362,1,364,1,366,3,367,1,369,1,370,4,371,1,372,2,373,1,375,1,376,2,377,1,378,1,379,4,380,2,385,1,387,1,392,1,393,3,396,3,397,1,399,1,400,30,401,1,402,2,403,1,404,1,405,2,406,1,409,3,411,1,412,1,414,1,417,1,420,7,422,1,424,2,427,1,429,1,430,3,431,1,432,3,433,2,434,2,435,1,437,1,438,2,441,1,442,2,443,2,445,1,450,10,452,2,454,1,457,1,458,1,460,2,461,2,465,2,467,2,468,2,470,2,472,1,473,1,475,1,476,2,480,3,485,1,487,1,491,1,493,1,495,1,496,1,497,1,500,30,501,2,502,2,504,1,506,1,507,5,509,1,512,3,513,1,517,1,520,3,521,1,524,2,525,1,528,2,529,1,530,1,531,1,534,1,536,1,538,1,540,1,543,1,546,1,550,4,559,1,560,4,561,1,565,1,570,2,571,1,572,1,574,1,575,1,580,1,583,1,585,2,587,1,591,1,594,1,595,1,600,11,602,2,608,1,610,1,612,2,614,1,619,1,623,1,624,1,625,2,629,1,633,1,634,1,636,1,638,3,640,1,644,1,648,1,649,1,650,1,652,1,655,1,656,1,657,1,660,1,670,1,671,1,675,1,678,1,679,1,680,1,682,1,685,1,691,1,692,1,696,1,700,5,703,1,704,2,705,1,706,1,707,1,708,1,710,2,713,1,715,1,718,2,719,1,720,3,724,1,725,1,735,1,737,1,740,1,742,1,745,1,750,5,755,1,756,2,757,1,764,1,765,1,770,1,777,1,780,2,781,1,782,2,786,1,788,2,796,1,798,2,800,14,805,2,812,1,815,1,818,3,819,1,820,2,822,2,826,1,832,1,836,1,840,1,845,2,846,1,847,3,850,3,852,1,853,1,855,1,858,1,859,1,870,1,873,1,875,2,884,1,885,1,888,1,890,1,898,1,900,6,901,1,902,1,910,2,912,1,916,1,920,3,921,1,924,1,928,1,931,2,943,2,946,1,954,1,958,1,960,1,961,2,964,1,968,2,971,1,980,1,984,1,985,1,988,1,997,1,1000,3,1005,1,1012,1,1013,1,1025,1,1035,2,1037,1,1046,1,1049,2,1054,1,1060,1,1070,1,1080,1,1082,1,1083,1,1086,1,1090,1,1100,1,1103,1,1107,1,1113,1,1120,1,1135,1,1140,1,1147,2,1173,1,1180,1,1191,1,1200,5,1202,1,1213,1,1214,1,1225,1,1236,1,1239,1,1243,1,1250,1,1254,1,1263,1,1270,2,1283,3,1287,1,1300,2,1302,1,1307,1,1317,2,1322,2,1323,1,1335,1,1339,1,1350,1,1356,1,1365,2,1382,1,1386,1,1400,5,1402,1,1411,2,1420,1,1423,1,1434,1,1441,1,1453,1,1454,1,1457,1,1476,1,1487,1,1488,1,1489,2,1500,8,1515,1,1543,1,1550,2,1554,1,1555,1,1565,2,1570,1,1579,1,1600,2,1602,1,1617,1,1622,1,1641,1,1643,1,1682,1,1690,1,1702,1,1708,1,1748,1,1759,1,1789,1,1790,1,1800,3,1819,1,1860,1,1865,1,1875,1,1900,2,1916,1,1928,1,1930,1,1960,1,1971,1,1978,1,2000,10,2045,1,2050,1,2061,1,2066,1,2072,1,2091,2,2100,1,2103,1,2122,2,2124,1,2139,1,2162,1,2183,1,2184,1,2190,1,2200,3,2220,1,2225,1,2230,1,2234,1,2237,1,2250,1,2254,1,2259,1,2270,2,2277,1,2285,2,2294,1,2300,2,2321,1,2365,1,2400,1,2414,1,2416,1,2460,2,2475,1,2480,1,2481,1,2500,3,2513,1,2537,1,2543,1,2550,1,2566,1,2583,1,2589,2,2590,1,2594,1,2601,1,2630,1,2641,1,2656,1,2700,1,2728,1,2843,1,2850,1,2858,1,2886,2,2890,1,2998,1,3000,5,3024,1,3046,1,3084,1,3131,1,3138,1,3180,1,3256,1,3349,1,3399,1,3452,1,3475,1,3489,1,3500,1,3506,1,3515,1,3552,1,3628,1,3675,1,3779,1,3782,1,3842,1,3843,1,3847,1,3963,1,3975,2,4045,1,4050,1,4182,1,4210,1,4250,1,4259,2,4270,2,4284,1,4486,1,4503,2,4550,1,4610,1,4645,1,4667,1,4821,1,5000,1,5124,1,5162,1,5378,1,5700,1,5862,1,6090,1,6352,1,6541,1,7000,3,7500,1,7919,1,8020,1,8124,2,11061,2,12000,1,12912,1,13046,1,13556,1,30000,1];
// --- fin de _familias.mjs ---
// --- _muestreo.mjs (incrustado) ---
// Poblaciones y muestreo que comparten las ilustraciones de este cuaderno.
const POBLACIONES = {
  familias: { nombre: "Familias afectadas por reporte", crear: () => { const p = []; for (let i = 0; i < FAMILIAS.length; i += 2) for (let k = 0; k < FAMILIAS[i + 1]; k++) p.push(FAMILIAS[i]); return p; }, dec: 0 },
  log: { nombre: "Logaritmo de las familias", crear: () => POBLACIONES.familias.crear().map(Math.log10), dec: 2 },
  dado: { nombre: "Un dado", crear: () => [1, 2, 3, 4, 5, 6], dec: 2 },
};
const media = (x) => x.reduce((a, b) => a + b, 0) / x.length;
const desv = (x, g = 1) => { const m = media(x); return Math.sqrt(x.reduce((a, b) => a + (b - m) ** 2, 0) / (x.length - g)); };
const muestra = (p, n) => Array.from({ length: n }, () => p[Math.floor(Math.random() * p.length)]);
const num = (v, d = 0) => v.toLocaleString("es-CO", { minimumFractionDigits: d, maximumFractionDigits: d });
// --- fin de _muestreo.mjs ---

const CSS = `
.tc-g{display:grid;grid-template-columns:1fr;gap:10px}
.tc-g svg{width:100%;height:auto;display:block}
.tc-g text{font:12px system-ui,sans-serif;fill:var(--tenue)}
.tc-g text.t{font-weight:600;fill:var(--texto)}
.tc-tab{border-collapse:collapse;font-size:13px;margin-top:8px}
.tc-tab td,.tc-tab th{border-bottom:1px solid var(--borde);padding:4px 10px 4px 0;text-align:left;font-weight:400}
.tc-tab td{font-variant-numeric:tabular-nums;font-weight:600}
@media (max-width:560px){.ed button,.ed select{min-height:44px}.tc-g text{font-size:19px}}
`;
const W = 700, H = 190, B = 26;
let NB = 50;

function render({ el }) {
  const { caja, $, fin } = montar(el, CSS, `<h4>De una población torcida a promedios en forma de campana</h4>
    <p class="sub">Cada muestra toma <b class="tc-n">30</b> valores al azar y aporta un solo punto al gráfico de abajo: su promedio.</p>
    <div class="ctrl"><label>Población <select data-p>${Object.entries(POBLACIONES).map(([k, v]) => `<option value="${k}">${v.nombre}</option>`).join("")}</select></label>
    <label>Tamaño de la muestra <select data-n>${[1, 2, 5, 30, 100, 400, 1000].map((n) => `<option${n === 30 ? " selected" : ""}>${n}</option>`).join("")}</select></label>
    <button class="prim" data-uno>Una muestra</button><button data-play>▶ Muchas</button><button data-cero>Reiniciar</button></div>
    <div class="tc-g"><svg class="g1" viewBox="0 0 ${W} ${H}" role="img" aria-label="Histograma de la población"></svg><svg class="g2" viewBox="0 0 ${W} ${H}" role="img" aria-label="Histograma de los promedios de las muestras"></svg></div>
    <table class="tc-tab"><tbody></tbody></table>
    <p class="pie">Línea punteada: curva normal que predice el teorema, con centro μ y ancho σ/√n. Las barras salen de un sorteo real en su navegador.</p>`);
  let pob, mu, sg, n = 30, medias = [], ult = null, dom, raf = 0, vivo = true;
  const bins = (x, [a, b]) => { const h = Array(NB).fill(0); let f = 0; for (const v of x) { const i = Math.floor((v - a) / (b - a) * NB); if (i >= 0 && i < NB) h[i]++; else if (v === b) h[NB - 1]++; else f++; } return [h, f]; };
  const esc = ([a, b]) => (v) => (v - a) / (b - a) * W;
  function eje([a, b], d) { return Array.from({ length: 6 }, (_, i) => { const v = a + (b - a) * i / 5; return `<text x="${W * i / 5}" y="${H - 8}" text-anchor="${i === 0 ? "start" : i === 5 ? "end" : "middle"}">${num(v, d)}</text>`; }).join("") + `<line x1="0" x2="${W}" y1="${H - B}" y2="${H - B}" stroke="var(--borde)"/>`; }
  function barras([h], color, top) { const m = top || Math.max(...h, 1), w = W / NB; return h.map((v, i) => v ? `<rect x="${i * w + 1}" y="${H - B - v / m * (H - B - 30)}" width="${w - 2}" height="${v / m * (H - B - 30)}" rx="1.5" fill="${color}"/>` : "").join(""); }
  const clave = () => $("[data-p]").value;
  function poblacion() {
    NB = 50;
    pob = POBLACIONES[clave()].crear(); mu = media(pob); sg = desv(pob, 0);
    const k = clave(), d = k === "familias" ? [0, 600] : k === "log" ? [0, 4.5] : [.5, 6.5], hb = k === "dado" ? [Array(NB).fill(0).map((_, i) => (i % 8 === 4 ? 1 : 0)).map((v, i) => i < 49 ? v : 0)] : bins(pob, d);
    const x = esc(d), fuera = pob.filter((v) => v > d[1]).length;
    let b;
    if (k === "dado") b = [1, 2, 3, 4, 5, 6].map((v) => `<rect x="${x(v) - 20}" y="50" width="40" height="${H - B - 50}" rx="3" fill="var(--tenue)"/>`).join(""); else b = barras(hb, "var(--tenue)");
    $(".g1").innerHTML = b + eje(d, k === "log" ? 1 : k === "dado" ? 1 : 0) + `<line x1="${x(mu)}" x2="${x(mu)}" y1="24" y2="${H - B}" stroke="var(--texto)" stroke-width="2"/><text class="t" x="${x(mu) + 8}" y="40">μ = ${num(mu, POBLACIONES[k].dec || (k === "familias" ? 1 : 0))}</text><text class="t" x="0" y="14">Población${fuera ? ` (${num(fuera)} valores quedan fuera, a la derecha)` : ""}</text><g class="pts"></g>`;
    limpiar();
  }
  function limpiar() { medias = []; ult = null; const e = sg / Math.sqrt(n), k = clave(); dom = [mu - 4 * e, mu + 5 * e]; if (k === "familias" && dom[0] < 0) dom[0] = 0; NB = 50;
    if (k === "dado") {   // los promedios de un dado solo caen en múltiplos de 1/n: las barras se centran en ellos
      const a = Math.max(1, mu - 4 * e), b = Math.min(6, mu + 4 * e), u = Math.max(1, Math.round((b - a) / 50 * n)) / n;
      dom = [Math.round(a / u) * u - u / 2, Math.round(b / u) * u + u / 2]; NB = Math.round((dom[1] - dom[0]) / u);
    } pinta(); }
  function pinta() {
    const e = sg / Math.sqrt(n), [h, f] = bins(medias, dom), x = esc(dom), paso = (dom[1] - dom[0]) / NB, k = clave();
    const den = (v) => Math.exp(-((v - mu) ** 2) / (2 * e * e)) / (e * Math.sqrt(2 * Math.PI)), top = Math.max(...h, medias.length * paso * den(mu), 1);
    const linea = medias.length ? Array.from({ length: 141 }, (_, i) => { const v = dom[0] + (dom[1] - dom[0]) * i / 140; return `${x(v).toFixed(1)},${(H - B - medias.length * paso * den(v) / top * (H - B - 30)).toFixed(1)}`; }).join(" ") : "";
    $(".g2").innerHTML = barras([h], "var(--rio)", top) + `<polyline points="${linea}" fill="none" stroke="var(--texto)" stroke-width="2" stroke-dasharray="5 4"/>` + eje(dom, k === "familias" ? 0 : 2) + `<text class="t" x="0" y="14">Promedios de ${num(medias.length)} muestras de tamaño ${n}${f ? ` (${num(f)} fuera)` : ""}</text>`;
    const d = k === "familias" ? 1 : 2, m = medias.length > 1;
    $("tbody").innerHTML = `<tr><th>Último promedio</th><td>${ult === null ? "—" : num(ult, d)}</td></tr><tr><th>Centro de los promedios (teoría: ${num(mu, d)})</th><td>${m ? num(media(medias), d) : "—"}</td></tr><tr><th>Error estándar (teoría: ${num(e, d)})</th><td>${m ? num(desv(medias), d) : "—"}</td></tr>`;
    $(".tc-n").textContent = n;
  }
  const saca = () => { ult = media(muestra(pob, n)); medias.push(ult); };
  const para = () => { cancelAnimationFrame(raf); raf = 0; $("[data-play]").textContent = "▶ Muchas"; };
  function ciclo() { if (!vivo) return; const k = medias.length < 40 ? 1 : n > 200 ? 15 : 40; for (let i = 0; i < k; i++) saca(); pinta(); if (medias.length >= 5000) return para(); raf = requestAnimationFrame(ciclo); }
  $("[data-uno]").onclick = () => { para(); saca(); pinta(); };
  $("[data-play]").onclick = () => { if (raf) return para(); if (medias.length >= 5000) limpiar(); $("[data-play]").textContent = "❚❚ Pausar"; raf = requestAnimationFrame(ciclo); };
  $("[data-cero]").onclick = () => { para(); limpiar(); };
  $("[data-p]").onchange = () => { para(); poblacion(); };
  $("[data-n]").onchange = (ev) => { para(); n = +ev.target.value; limpiar(); };
  poblacion();
  return () => { vivo = false; para(); fin(); };
}
export default { render };
