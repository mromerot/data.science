// Codificación cíclica: los meses en una recta (1…12) frente a un círculo (seno y coseno).
// En la recta, diciembre y enero quedan a 11 unidades; en el círculo, son vecinos.
import { montar, leer } from "./base.mjs";

const CSS = `
.ci-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:700px){.ci-grid{grid-template-columns:1fr}}
.ci-panel{border:1px solid var(--borde);border-radius:10px;background:var(--suave);padding:8px 10px}
.ci-panel h5{margin:0 0 4px;font-size:13.5px;color:var(--titulo)}
.ci-panel svg{width:100%;height:auto}
.ci-panel .dist{font-size:13px}
.ci-panel .dist b{font-size:18px;color:var(--titulo)}
.ci-m{cursor:pointer}
.ci-m circle{fill:var(--fondo);stroke:var(--rio);stroke-width:2;transition:all .25s}
.ci-m.a circle{fill:var(--rio)}.ci-m.b circle{fill:var(--tierra);stroke:var(--tierra)}
.ci-m text{font:11px system-ui;fill:var(--texto);text-anchor:middle;pointer-events:none}
.ci-tabla{width:100%;border-collapse:collapse;font:12px ui-monospace,Menlo,monospace;margin-top:8px}
.ci-tabla td,.ci-tabla th{border-bottom:1px solid var(--borde);padding:2px 5px;text-align:right}
`;

const MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];

function render({ model, el }) {
  const get = leer(model);
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "¿Qué tan lejos está diciembre de enero?")}</h4>
    <p class="sub">Haga clic en dos meses (el primero en azul, el segundo en naranja). Un modelo solo ve números: compare la distancia en cada codificación.</p>
    <div class="ci-grid">
      <div class="ci-panel"><h5>Como número: mes = 1 … 12</h5><svg class="rec" viewBox="0 0 300 110"></svg><div class="dist">Distancia: <b class="d1"></b></div></div>
      <div class="ci-panel"><h5>Como círculo: (sen, cos) del ángulo</h5><svg class="cir" viewBox="0 0 300 230"></svg><div class="dist">Distancia: <b class="d2"></b></div></div>
    </div>
    <table class="ci-tabla"></table>
    <p class="pie">mes_sen = sin(2π·mes/12) · mes_cos = cos(2π·mes/12). Lo mismo sirve para la hora del día (/24), el día de la semana (/7) o la dirección del viento (/360).</p>`);

  let a = 12, b = 1, siguiente = "a";
  const ang = (m) => 2 * Math.PI * m / 12;
  const pos = (m) => [Math.sin(ang(m)), Math.cos(ang(m))];

  function dibujar() {
    const rx = (m) => 20 + (m - 1) * (260 / 11);
    $(".rec").innerHTML = `<line x1="20" x2="280" y1="50" y2="50" stroke="var(--borde)" stroke-width="2"/>
      <line x1="${rx(a)}" x2="${rx(b)}" y1="50" y2="50" stroke="var(--alerta)" stroke-width="4"/>` +
      MESES.map((n, i) => `<g class="ci-m ${i + 1 === a ? "a" : i + 1 === b ? "b" : ""}" data-m="${i + 1}"><circle cx="${rx(i + 1)}" cy="50" r="8"/><text x="${rx(i + 1)}" y="78">${n}</text><text x="${rx(i + 1)}" y="30">${i + 1}</text></g>`).join("");
    const cx = 150, cy = 112, R = 88;
    const P = (m) => { const [s, c] = pos(m); return [cx + R * s, cy - R * c]; };
    const [ax, ay] = P(a), [bx, by] = P(b);
    $(".cir").innerHTML = `<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="var(--borde)" stroke-width="2"/>
      <line x1="${cx - R - 10}" x2="${cx + R + 10}" y1="${cy}" y2="${cy}" stroke="var(--borde)"/><line x1="${cx}" x2="${cx}" y1="${cy - R - 10}" y2="${cy + R + 10}" stroke="var(--borde)"/>
      <text x="${cx + R + 17}" y="${cy + 3}" font-size="10" fill="var(--tenue)">sen</text><text x="${cx + 17}" y="${cy - R - 6}" font-size="10" fill="var(--tenue)">cos</text>
      <line x1="${ax}" y1="${ay}" x2="${bx}" y2="${by}" stroke="var(--alerta)" stroke-width="4"/>` +
      MESES.map((n, i) => { const [x, y] = P(i + 1); return `<g class="ci-m ${i + 1 === a ? "a" : i + 1 === b ? "b" : ""}" data-m="${i + 1}"><circle cx="${x}" cy="${y}" r="13"/><text x="${x}" y="${y + 4}">${n}</text></g>`; }).join("");
    const [sa, ca] = pos(a), [sb, cb] = pos(b);
    const d2 = Math.hypot(sa - sb, ca - cb);
    $(".d1").textContent = `|${a} − ${b}| = ${Math.abs(a - b)}  (máximo posible: 11)`;
    $(".d2").textContent = `${d2.toFixed(2).replace(".", ",")}  (máximo posible: 2,00)`;
    $(".ci-tabla").innerHTML = `<tr><th>mes</th><th>número</th><th>mes_sen</th><th>mes_cos</th></tr>` +
      [a, b].map((m) => `<tr><td>${MESES[m - 1]}</td><td>${m}</td><td>${pos(m)[0].toFixed(3).replace(".", ",")}</td><td>${pos(m)[1].toFixed(3).replace(".", ",")}</td></tr>`).join("");
    $$(".ci-m").forEach((g) => (g.onclick = () => {
      const m = +g.dataset.m;
      if (siguiente === "a") { a = m; siguiente = "b"; } else { b = m; siguiente = "a"; }
      dibujar();
    }));
  }
  dibujar();
  return fin;
}

export default { render };
