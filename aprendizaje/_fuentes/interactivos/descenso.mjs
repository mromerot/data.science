// Descenso de gradiente en una dimensión: el mismo cálculo que hace una red, con un solo peso.
import { montar } from "./base.mjs";

const CSS = `
.dg-g{display:grid;grid-template-columns:3fr 2fr;gap:12px}
.dg-g svg{width:100%;height:auto;display:block;background:var(--suave);border-radius:8px}
.dg-g text{font:12px system-ui,sans-serif;fill:var(--tenue)}
.dg-g text.t{font-weight:600;fill:var(--texto)}
.dg-num{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px;color:var(--tenue);margin-top:8px}
.dg-num b{color:var(--texto);font-variant-numeric:tabular-nums}
.dg-frase{min-height:3em;margin:8px 0 0}
@media (max-width:560px){.dg-g{grid-template-columns:1fr}.ed button,.ed select{min-height:44px}.dg-g .a text{font-size:15px}.dg-g .b text{font-size:11px}}
`;
const FORMAS = {
  un: { nombre: "Un valle", L: (w) => (w - 1) ** 2 / 2, d: (w) => w - 1, w0: -3.4, x: [-4, 6], y: 13 },
  dos: { nombre: "Dos valles", L: (w) => w ** 4 / 16 - w ** 2 / 2 + w / 4 + 1.6, d: (w) => w ** 3 / 4 - w + .25, w0: 3.4, x: [-3.7, 3.7], y: 6 },
};
const TASAS = [.02, .3, 1, 1.9, 2.1], MAX = 40;
const num = (v, d = 2) => (Math.abs(v) >= 1e4 ? "muy grande" : v.toFixed(d).replace(".", ",").replace("-", "−").replace(/^−(0,0+)$/, "$1"));

function render({ el }) {
  const { $, fin } = montar(el, CSS, `<h4>Bajar por la curva del error</h4>
    <p class="sub">Un solo peso <i>w</i>. En cada paso se mide la pendiente y se avanza en sentido contrario: <code>w = w − tasa × pendiente</code>. Toque la curva para elegir dónde empezar.</p>
    <div class="ctrl"><label>Forma <select data-f>${Object.entries(FORMAS).map(([k, f]) => `<option value="${k}">${f.nombre}</option>`).join("")}</select></label>
    <label>Tasa de aprendizaje <select data-t>${TASAS.map((t) => `<option value="${t}"${t === .3 ? " selected" : ""}>${String(t).replace(".", ",")}</option>`).join("")}</select></label>
    <button class="prim" data-play>▶ Bajar</button><button data-uno>Un paso</button><button data-cero>Reiniciar</button></div>
    <div class="dg-g"><svg class="a" viewBox="0 0 440 270" role="img" aria-label="Curva del error según el peso, con los pasos dados"></svg><svg class="b" viewBox="0 0 300 270" role="img" aria-label="Error en cada paso"></svg></div>
    <div class="dg-num"></div><p class="dg-frase" aria-live="polite"></p>`);
  let f = FORMAS.un, tasa = .3, w = [f.w0], reloj = 0;
  const X = (v) => (v - f.x[0]) / (f.x[1] - f.x[0]) * 440, Y = (v) => 246 - Math.min(v, f.y * 1.2) / f.y * 216;
  const fuera = () => { const u = w.at(-1); return !isFinite(u) || u < f.x[0] || u > f.x[1]; };
  const quieto = () => Math.abs(f.d(w.at(-1))) < .01;
  function frase() {
    const n = w.length - 1, u = w.at(-1);
    if (!n) return "Presione <b>Bajar</b> y luego cambie la tasa.";
    if (fuera()) return `<b>Se salió de la gráfica.</b> Con una tasa tan alta, cada paso cae más lejos que el anterior: el error crece en vez de bajar.`;
    if (quieto()) return f === FORMAS.dos && u > 0 ? `<b>Llegó a un valle, pero no al más hondo.</b> Aquí la pendiente es cero y no hay cómo saber que al otro lado se baja más. Empiece desde la izquierda.` : `<b>Llegó al fondo en ${n} ${n === 1 ? "paso" : "pasos"}.</b> La pendiente es casi cero y los pasos ya no cambian nada.`;
    if (n >= MAX) return tasa < .1 ? `<b>${MAX} pasos y todavía no llega.</b> La dirección es correcta, pero la tasa es muy baja.` : `<b>${MAX} pasos y sigue saltando de un lado al otro.</b> Se acerca muy despacio porque cada paso se pasa de largo.`;
    return `Pendiente ${f.d(u) > 0 ? "positiva: el peso debe <b>bajar</b>" : "negativa: el peso debe <b>subir</b>"}.`;
  }
  function pinta() {
    const c = Array.from({ length: 161 }, (_, i) => { const v = f.x[0] + (f.x[1] - f.x[0]) * i / 160; return `${X(v).toFixed(1)},${Y(f.L(v)).toFixed(1)}`; }).join(" ");
    const v = w.filter((u) => isFinite(u)), u = v.at(-1), p = f.d(u), vis = u >= f.x[0] && u <= f.x[1];
    const h = .9, tg = vis ? `<line x1="${X(u - h)}" y1="${Y(f.L(u)) + p * h / f.y * 216}" x2="${X(u + h)}" y2="${Y(f.L(u)) - p * h / f.y * 216}" stroke="var(--tierra)" stroke-width="2.5"/>` : "";
    $(".a").innerHTML = `<polyline points="${c}" fill="none" stroke="var(--tenue)" stroke-width="2.5"/>` +
      v.slice(1).map((b, i) => `<line x1="${X(v[i])}" y1="${Y(f.L(v[i]))}" x2="${X(b)}" y2="${Y(f.L(b))}" stroke="var(--rio)" stroke-width="1.2" opacity=".55"/>`).join("") + tg +
      v.map((b, i) => `<circle cx="${X(b)}" cy="${Y(f.L(b))}" r="${i === v.length - 1 ? 7 : 3.5}" fill="var(--rio)" ${i === v.length - 1 ? 'stroke="var(--fondo)" stroke-width="2"' : 'opacity=".6"'}/>`).join("") +
      `<text class="t" x="10" y="18">Error según el peso</text><text x="430" y="263" text-anchor="end">peso w →</text>`;
    const e = v.map(f.L), top = Math.max(...e.filter(isFinite), 1), x = (i) => 14 + i / MAX * 272, y = (q) => 246 - Math.min(q / top, 1.05) * 205;
    $(".b").innerHTML = `<line x1="14" x2="286" y1="246" y2="246" stroke="var(--borde)"/><polyline points="${e.map((q, i) => `${x(i)},${y(q)}`).join(" ")}" fill="none" stroke="var(--rio)" stroke-width="2.5"/><circle cx="${x(e.length - 1)}" cy="${y(e.at(-1))}" r="4" fill="var(--rio)"/><text class="t" x="10" y="18">Error en cada paso</text><text x="14" y="263">0</text><text x="286" y="263" text-anchor="end">${MAX} pasos</text>`;
    $(".dg-num").innerHTML = `<span>paso <b>${w.length - 1}</b></span><span>w <b>${num(u)}</b></span><span>pendiente <b>${num(p)}</b></span><span>error <b>${num(f.L(u), 3)}</b></span>`;
    $(".dg-frase").innerHTML = frase();
  }
  const para = () => { clearInterval(reloj); reloj = 0; $("[data-play]").textContent = "▶ Bajar"; };
  const acabo = () => fuera() || quieto() || w.length > MAX;
  const paso = () => { if (!acabo()) w.push(w.at(-1) - tasa * f.d(w.at(-1))); pinta(); if (acabo()) para(); };
  const inicio = () => (tasa > 2 && f === FORMAS.un ? -1 : f.w0);   // cerca del fondo, para ver cómo se aleja
  const cero = (w0 = inicio()) => { para(); w = [w0]; pinta(); };
  $("[data-uno]").onclick = () => { para(); paso(); };
  $("[data-play]").onclick = () => { if (reloj) return para(); if (acabo()) cero(w[0]); $("[data-play]").textContent = "❚❚ Pausar"; reloj = setInterval(paso, 380); };
  $("[data-cero]").onclick = () => cero(w[0]);
  $("[data-f]").onchange = (e) => { f = FORMAS[e.target.value]; cero(); };
  $("[data-t]").onchange = (e) => { tasa = +e.target.value; cero(); };
  $(".a").onclick = (e) => { const r = $(".a").getBoundingClientRect(); cero(f.x[0] + (e.clientX - r.left) / r.width * (f.x[1] - f.x[0])); };
  pinta();
  return () => { para(); fin(); };
}
export default { render };
