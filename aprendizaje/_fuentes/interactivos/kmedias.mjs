// k-medias paso a paso: asignar cada punto al centro más cercano y mover cada centro al promedio de sus puntos.
import { montar } from "./base.mjs";

const CSS = `
.km svg{width:100%;height:auto;display:block;background:var(--suave);border-radius:8px}
.km .rayo{stroke-width:1;opacity:.35;transition:all .5s ease}
.km .pt,.km .ce{transition:transform .5s ease,fill .3s}
.km-num{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px;color:var(--tenue);margin-top:8px}
.km-num b{color:var(--texto);font-variant-numeric:tabular-nums}
.km-frase{min-height:3em;margin:8px 0 0}
@media (prefers-reduced-motion:reduce){.km .rayo,.km .pt,.km .ce{transition:none}}
@media (max-width:560px){.ed button,.ed select{min-height:44px}}
`;
const COLOR = ["var(--rio)", "var(--tierra)", "var(--bosque)", "var(--titulo)", "var(--alerta)"];
const FIG = ["M0,-5A5,5 0 1,1 -.01,-5Z", "M-4.5,-4.5H4.5V4.5H-4.5Z", "M0,-6L5.6,4.4H-5.6Z", "M0,-6.4L6.4,0L0,6.4L-6.4,0Z", "M-5.5,-4L0,6L5.5,-4Z"];
// Generador con semilla: todas las personas ven los mismos puntos
function azar(s) { return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const r0 = azar(5), gauss = () => Math.sqrt(-2 * Math.log(1 - r0())) * Math.cos(2 * Math.PI * r0());
const PTS = [[150, 95, 34], [355, 70, 30], [520, 215, 38], [235, 235, 30]].flatMap(([x, y, s]) => Array.from({ length: 28 }, () => [Math.max(14, Math.min(626, x + s * gauss())), Math.max(14, Math.min(296, y + s * .8 * gauss()))]));
const d2 = (a, b) => (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2;

function render({ el }) {
  const { caja, $, fin } = montar(el, CSS, `<h4>Los dos pasos de k-medias</h4>
    <p class="sub">Puntos simulados con cuatro nubes. <b>Asignar</b>: cada punto elige el centro más cercano. <b>Mover</b>: cada centro va al promedio de sus puntos.</p>
    <div class="ctrl"><label>Grupos (k) <select data-k>${[2, 3, 4, 5].map((k) => `<option${k === 4 ? " selected" : ""}>${k}</option>`).join("")}</select></label>
    <button class="prim" data-play>▶ Agrupar</button><button data-uno>Asignar</button><button data-otro>Otros centros al azar</button></div>
    <svg viewBox="0 0 640 310" role="img" aria-label="Puntos agrupados por el centro más cercano"></svg>
    <div class="km-num"></div><p class="km-frase" aria-live="polite"></p>`);
  caja.classList.add("km");
  let k = 4, semilla = 8,   // con esta semilla el primer intento queda atrapado y el segundo no
     C, G, turno, it, reloj = 0, listo, hist = [];
  const svg = $("svg"), inercia = () => G ? PTS.reduce((s, p, i) => s + d2(p, C[G[i]]), 0) / 1000 : null;
  function nuevo() {
    para(); const r = azar(semilla), idx = new Set(); while (idx.size < k) idx.add(Math.floor(r() * PTS.length));
    C = [...idx].map((i) => PTS[i].slice()); G = null; turno = "asignar"; it = 0; listo = false;
    svg.innerHTML = PTS.map(() => `<line class="rayo"/>`).join("") + PTS.map(([x, y]) => `<path class="pt" transform="translate(${x} ${y})" style="transform:translate(${x}px,${y}px)"/>`).join("") + C.map((_, j) => `<g class="ce"><circle r="13" fill="var(--fondo)" stroke="${COLOR[j]}" stroke-width="3"/><path d="${FIG[j]}" fill="${COLOR[j]}"/></g>`).join("");
    pinta("Los centros empiezan sobre puntos elegidos al azar.");
  }
  function pinta(frase) {
    svg.querySelectorAll(".pt").forEach((e, i) => { const g = G ? G[i] : -1; e.setAttribute("d", FIG[Math.max(g, 0)]); e.style.fill = g < 0 ? "var(--tenue)" : COLOR[g]; });
    svg.querySelectorAll(".rayo").forEach((e, i) => { const c = G ? C[G[i]] : PTS[i]; e.setAttribute("x1", PTS[i][0]); e.setAttribute("y1", PTS[i][1]); e.setAttribute("x2", c[0]); e.setAttribute("y2", c[1]); e.style.stroke = G ? COLOR[G[i]] : "none"; });
    svg.querySelectorAll(".ce").forEach((e, j) => { e.style.transform = `translate(${C[j][0]}px,${C[j][1]}px)`; });
    const s = inercia();
    $(".km-num").innerHTML = `<span>vuelta <b>${it}</b></span><span>inercia <b>${s === null ? "—" : Math.round(s)}</b></span><span>resultados anteriores con k = ${k}: <b>${hist.filter((h) => h[0] === k).map((h) => h[1]).join(" · ") || "—"}</b></span>`;
    $(".km-frase").innerHTML = frase; $("[data-uno]").textContent = turno === "asignar" ? "Asignar" : "Mover"; $("[data-uno]").disabled = listo;
  }
  function paso() {
    if (listo) return;
    if (turno === "asignar") {
      const g = PTS.map((p) => C.reduce((m, c, j) => (d2(p, c) < d2(p, C[m]) ? j : m), 0)), cambios = G ? g.filter((v, i) => v !== G[i]).length : PTS.length;
      G = g; it++; turno = "mover";
      if (!cambios) {
        listo = true; para(); const s = Math.round(inercia()), otros = hist.filter((h) => h[0] === k).map((h) => h[1]); hist.push([k, s]);
        const mejor = Math.min(...otros, s), dif = otros.length && Math.max(...otros, s) > mejor * 1.03;
        return pinta(`<b>Terminó:</b> ningún punto cambió de grupo. ` + (dif ? `Compare las inercias: el resultado depende de dónde empezaron los centros. Por eso se repite varias veces y se guarda la menor.` : `Pruebe con otros centros al azar. ¿Llega al mismo resultado?`));
      }
      return pinta(`<b>Asignar.</b> ${it === 1 ? "Cada punto eligió el centro más cercano" : `${cambios} ${cambios === 1 ? "punto cambió" : "puntos cambiaron"} de grupo`}.`);
    }
    C = C.map((c, j) => { const m = PTS.filter((_, i) => G[i] === j); return m.length ? [0, 1].map((a) => m.reduce((s, p) => s + p[a], 0) / m.length) : c; });
    turno = "asignar"; pinta("<b>Mover.</b> Cada centro se fue al promedio de sus puntos, y la inercia bajó.");
  }
  function para() { clearInterval(reloj); reloj = 0; $("[data-play]").textContent = "▶ Agrupar"; }
  $("[data-uno]").onclick = () => { para(); paso(); };
  $("[data-play]").onclick = () => { if (reloj) return para(); if (listo) nuevo(); $("[data-play]").textContent = "❚❚ Pausar"; reloj = setInterval(paso, 900); };
  $("[data-otro]").onclick = () => { semilla++; nuevo(); };
  $("[data-k]").onchange = (e) => { k = +e.target.value; nuevo(); };
  nuevo();
  return () => { para(); fin(); };
}
export default { render };
