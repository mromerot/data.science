// Intervalos de confianza: 100 muestras, 100 intervalos, y cuántos contienen la media verdadera.
import { montar } from "./base.mjs";
import { FAMILIAS } from "./_familias.mjs";
import { POBLACIONES, media, desv, muestra, num } from "./_muestreo.mjs";

const CSS = `
.ic svg{width:100%;height:auto;display:block}
.ic text{font:12px system-ui,sans-serif;fill:var(--texto)}
.ic-r{display:flex;flex-wrap:wrap;gap:6px 26px;margin:10px 0 0}
.ic-r div{font-size:13px;color:var(--tenue)}
.ic-r b{display:block;font-size:24px;line-height:1.2;color:var(--texto)}
@media (max-width:560px){.ed button,.ed select{min-height:44px}.ic text{font-size:19px}}
`;
const W = 700, H = 250, B = 24, N = 100;
// Cuantil de t de Student (Cornish-Fisher sobre la normal); error < 0,01 para n >= 10
const Z = { 80: 1.281552, 95: 1.959964, 99: 2.575829 };
const tq = (z, v) => z + (z ** 3 + z) / (4 * v) + (5 * z ** 5 + 16 * z ** 3 + 3 * z) / (96 * v * v) + (3 * z ** 7 + 19 * z ** 5 + 17 * z ** 3 - 15 * z) / (384 * v ** 3);

function render({ el }) {
  const { $, fin } = montar(el, CSS, `<h4>¿Cuántos intervalos atrapan la media verdadera?</h4>
    <p class="sub">Cada línea vertical es el intervalo de una muestra distinta. La horizontal es la media de toda la población.</p>
    <div class="ctrl"><label>Población <select data-p>${["log", "familias"].map((k) => `<option value="${k}">${POBLACIONES[k].nombre}</option>`).join("")}</select></label>
    <label>Tamaño <select data-n>${[10, 30, 100, 400, 1000].map((n) => `<option${n === 30 ? " selected" : ""}>${n}</option>`).join("")}</select></label>
    <label>Confianza <select data-c>${[80, 95, 99].map((c) => `<option value="${c}"${c === 95 ? " selected" : ""}>${c} %</option>`).join("")}</select></label>
    <button class="prim" data-go>Otras 100 muestras</button></div>
    <div class="ic"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Cien intervalos de confianza"></svg></div>
    <div class="ic-r"><div><b class="r1"></b>de estos 100 la contienen</div><div><b class="r2"></b>de todos los sorteados</div><div><b class="r3"></b>es lo prometido</div></div>
    <p class="pie">Azul, línea continua: contiene la media. Naranja, con un punto: no la contiene.</p>`);
  let pob, mu, tot = 0, ok = 0, raf = 0;
  const cambia = () => { pob = POBLACIONES[$("[data-p]").value].crear(); mu = media(pob); tot = ok = 0; sortea(); };
  function sortea() {
    cancelAnimationFrame(raf);
    const n = +$("[data-n]").value, c = +$("[data-c]").value, t = tq(Z[c], n - 1), d = $("[data-p]").value === "log" ? 2 : 0;
    const L = Array.from({ length: N }, () => { const x = muestra(pob, n), m = media(x), e = t * desv(x) / Math.sqrt(n); return [m - e, m, m + e, m - e <= mu && mu <= m + e]; });
    const orden = L.map((l) => l[2]).sort((a, b) => a - b), a = Math.min(...L.map((l) => l[0]), mu), b = Math.max(orden[94], mu * 1.3), y = (v) => H - B - (Math.min(v, b) - a) / (b - a) * (H - B - 12);
    const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches; let i = quieto ? N : 0;
    const base = `<line x1="0" x2="${W}" y1="${y(mu)}" y2="${y(mu)}" stroke="var(--texto)" stroke-width="1.5"/>`;
    const una = (l, k) => { const x = 5 + k * (W - 10) / N, col = l[3] ? "var(--rio)" : "var(--tierra)"; return `<line x1="${x}" x2="${x}" y1="${y(l[0])}" y2="${y(l[2])}" stroke="${col}" stroke-width="${l[3] ? 2 : 3}"/>${l[3] ? "" : `<circle cx="${x}" cy="${y(l[1])}" r="4" fill="${col}"/>`}`; };
    const pinta = () => {
      const v = L.slice(0, i), bien = v.filter((l) => l[3]).length;
      $("svg").innerHTML = v.map(una).join("") + base + `<text x="0" y="${H - 6}">Media de la población: ${num(mu, d || 1)}</text>`;
      $(".r1").textContent = bien; 
      if (i >= N) { tot += N; ok += bien; $(".r2").textContent = `${num(ok / tot * 100, 1)} %`; $(".r3").textContent = `${c} %`; return; }
      i += 2; raf = requestAnimationFrame(pinta);
    };
    $(".r3").textContent = `${c} %`; pinta();
  }
  $("[data-go]").onclick = sortea; $("[data-p]").onchange = cambia; $("[data-n]").onchange = cambia; $("[data-c]").onchange = cambia;
  cambia();
  return () => { cancelAnimationFrame(raf); fin(); };
}
export default { render };
