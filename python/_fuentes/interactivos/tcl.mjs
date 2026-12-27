// Teorema del límite central: se sacan muestras de una población y se acumulan sus promedios.
import { montar } from "./base.mjs";
import { FAMILIAS } from "./_familias.mjs";
import { POBLACIONES, media, desv, muestra, num } from "./_muestreo.mjs";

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
