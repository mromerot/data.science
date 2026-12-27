// Tablero de emergencias: tres filtros, tres cifras, una serie y un ranking. Todo se calcula en el navegador.
import { montar } from "./base.mjs";
import { DEPS, TIPOS, CUBO } from "./_tablero.mjs";

const CSS = `
.tb-f{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:end;margin:8px 0 12px}
.tb-f label{display:grid;gap:2px;font-size:12px;color:var(--tenue)}
.tb-k{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-bottom:12px}
.tb-k div{border:1px solid var(--borde);border-radius:10px;padding:8px 12px;font-size:12.5px;color:var(--tenue)}
.tb-k b{display:block;font-size:24px;line-height:1.25;color:var(--texto)}
.tb-g{display:grid;grid-template-columns:3fr 2fr;gap:14px}
.tb-g h5{margin:0 0 4px;font-size:13.5px;color:var(--titulo);min-height:2.7em}
.tb-g svg{width:100%;height:auto;display:block;overflow:visible}
.tb-g text{font:12px system-ui,sans-serif;fill:var(--tenue)}
.tb-b{display:grid;grid-template-columns:112px 1fr 58px;gap:6px;align-items:center;width:100%;border:0!important;background:none!important;padding:2px 0!important;text-align:left;border-radius:4px}
.tb-b i{display:block;height:13px;border-radius:0 4px 4px 0;background:var(--rio);min-width:1px}
.tb-b.no i{background:var(--borde)}
.tb-b span:last-child{font-variant-numeric:tabular-nums;font-size:12.5px}
.tb-b[aria-pressed=true] span:first-child{font-weight:700}
.tb-tip{position:absolute;pointer-events:none;background:var(--fondo);border:1px solid var(--borde);border-radius:8px;padding:6px 9px;font-size:12.5px;box-shadow:0 2px 8px #0003;display:none;white-space:nowrap}
.tb-m{position:relative}
.ed details{margin-top:10px;font-size:13px}.ed details table{border-collapse:collapse;margin-top:6px;font-variant-numeric:tabular-nums}
.ed details td,.ed details th{border-bottom:1px solid var(--borde);padding:3px 10px 3px 0;text-align:right}
.ed details th:first-child,.ed details td:first-child{text-align:left}
@media (max-width:640px){.tb-g{grid-template-columns:1fr}.tb-g h5{min-height:0}.tb-k b{font-size:18px}.tb-k div{padding:6px 8px;font-size:11.5px}.ed select{min-height:44px}.tb-b{min-height:32px}.tb-m text{font-size:16px}}
`;
const MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"];
const MED = { n: ["Reportes", "reportes", 3], p: ["Personas afectadas", "personas afectadas", 4], f: ["Muertes", "muertes", 5] };
const num = (v) => Math.round(v).toLocaleString("es-CO", { useGrouping: "always" });
const W = 460, H = 230, L = 46, R = 38, T = 12, B = 24;

function render({ el }) {
  const { caja, $, $$, fin } = montar(el, CSS, `<h4>Emergencias reportadas en Colombia, 2019–2025</h4>
    <p class="sub">Los filtros cambian todo el tablero. Toque un departamento para verlo solo.</p>
    <div class="tb-f"><label>Medida<select data-k="med">${Object.entries(MED).map(([k, v]) => `<option value="${k}">${v[0]}</option>`).join("")}</select></label>
    <label>Tipo<select data-k="tipo"><option value="-1">Todos</option>${TIPOS.map((t, i) => `<option value="${i}">${t}</option>`).join("")}</select></label>
    <label>Año<select data-k="ano">${[2019, 2020, 2021, 2022, 2023, 2024, 2025].map((a) => `<option${a === 2025 ? " selected" : ""}>${a}</option>`).join("")}</select></label>
    <button data-cero>Quitar filtros</button></div>
    <div class="tb-k"><div><b class="k1"></b><span class="k1t"></span></div><div><b class="k2"></b><span class="k2t"></span></div><div><b class="k3"></b><span>mes más alto</span></div></div>
    <div class="tb-g"><div class="tb-m"><h5 class="t1"></h5><svg viewBox="0 0 ${W} ${H}" role="img"></svg><div class="tb-tip"></div></div><div><h5 class="t2"></h5><div class="tb-l"></div></div></div>
    <details><summary>Ver los datos en una tabla</summary><div class="tb-t"></div></details>
    <p class="pie">Fuente: UNGRD, datos.gov.co. Cuenta reportes, no toda emergencia ocurrida: un territorio que reporta menos no es necesariamente más seguro.</p>`);
  const st = { med: "n", tipo: -1, ano: 2025, dep: -1 };
  let Y = [], hoverMes = null;
  function calcula() {
    const c = MED[st.med][2]; Y = Array.from({ length: 7 }, () => Array(12).fill(0)); const D = Array(DEPS.length).fill(0);
    for (let i = 0; i < CUBO.length; i += 6) {
      if (st.tipo >= 0 && CUBO[i + 1] !== st.tipo) continue;
      const a = Math.floor(CUBO[i + 2] / 12), v = CUBO[i + c];
      if (a === st.ano - 2019) D[CUBO[i]] += v;
      if (st.dep < 0 || CUBO[i] === st.dep) Y[a][CUBO[i + 2] % 12] += v;
    }
    return D;
  }
  const X = (m) => L + m * (W - L - R) / 11;
  function pinta() {
    const D = calcula(), a = st.ano - 2019, y = Y[a], tot = y.reduce((p, q) => p + q, 0), prev = a ? Y[a - 1].reduce((p, q) => p + q, 0) : null;
    const nom = MED[st.med][1], lugar = st.dep < 0 ? "Colombia" : DEPS[st.dep], tipo = st.tipo < 0 ? "" : `, ${TIPOS[st.tipo].toLowerCase()}`;
    $(".k1").textContent = num(tot); $(".k1t").textContent = `${nom} en ${st.ano}`;
    $(".k2").textContent = prev ? `${tot >= prev ? "▲" : "▼"} ${num(Math.abs(tot / prev - 1) * 100)} %` : "—"; $(".k2t").textContent = prev === null ? "sin año anterior" : `frente a ${st.ano - 1}`;
    const mx = y.indexOf(Math.max(...y)); $(".k3").textContent = tot ? MES[mx] : "—";
    $(".t1").textContent = `${MED[st.med][0]} por mes en ${lugar}${tipo}: ${st.ano} en azul y los demás años en gris`;
    const top = Math.max(1, ...Y.flat()), esc = 10 ** Math.floor(Math.log10(top)), paso = [1, 2, 5, 10].map((k) => k * esc / 2).find((p) => top / p <= 5) || esc, tope = Math.ceil(top / paso) * paso, y_ = (v) => H - B - v / tope * (H - B - T);
    let s = ""; for (let v = 0; v <= tope + 1e-9; v += paso) if (Number.isInteger(v)) s += `<line x1="${L}" x2="${W - R}" y1="${y_(v)}" y2="${y_(v)}" stroke="var(--borde)"/><text x="${L - 6}" y="${y_(v) + 4}" text-anchor="end">${v >= 1e6 ? (v / 1e6).toLocaleString("es-CO") + " M" : v >= 1e4 ? v / 1e3 + " mil" : num(v)}</text>`;
    s += MES.map((m, i) => i % 2 ? "" : `<text x="${X(i)}" y="${H - 6}" text-anchor="middle">${m}</text>`).join("");
    const lin = (v) => v.map((q, i) => `${X(i).toFixed(1)},${y_(q).toFixed(1)}`).join(" ");
    Y.forEach((v, i) => { if (i !== a) s += `<polyline points="${lin(v)}" fill="none" stroke="var(--tenue)" stroke-opacity=".45" stroke-width="1.5"/>`; });
    s += `<polyline points="${lin(y)}" fill="none" stroke="var(--rio)" stroke-width="2.5" stroke-linejoin="round"/><circle cx="${X(mx)}" cy="${y_(y[mx])}" r="4.5" fill="var(--rio)" stroke="var(--fondo)" stroke-width="2"/><text x="${X(11) + 5}" y="${y_(y[11]) + 4}" style="fill:var(--texto);font-weight:600">${st.ano}</text><line class="guia" y1="${T}" y2="${H - B}" stroke="var(--tenue)" stroke-dasharray="3 3" style="display:none"/>`;
    const svg = $(".tb-m svg"); svg.innerHTML = s; svg.setAttribute("aria-label", `${nom} por mes en ${lugar}, ${st.ano}. Total ${num(tot)}; mes más alto, ${MES[mx]}.`);
    const O = D.map((v, i) => [v, i]).sort((p, q) => q[0] - p[0]), S = D.reduce((p, q) => p + q, 0); let lista = O.slice(0, 10); if (st.dep >= 0 && !lista.some((o) => o[1] === st.dep)) lista = [...lista.slice(0, 9), O.find((o) => o[1] === st.dep)];
    $(".t2").textContent = S ? `Los diez departamentos con más ${nom} suman el ${num(O.slice(0, 10).reduce((p, q) => p + q[0], 0) / S * 100)} %` : "Sin registros con estos filtros";
    $(".tb-l").innerHTML = lista.map(([v, i]) => `<button class="tb-b${st.dep >= 0 && st.dep !== i ? " no" : ""}" data-d="${i}" aria-pressed="${st.dep === i}"><span>${DEPS[i]}</span><i style="width:${O[0][0] ? v / O[0][0] * 100 : 0}%"></i><span>${num(v)}</span></button>`).join("");
    $(".tb-t").innerHTML = `<table><tr><th>Mes</th>${Y.map((_, i) => `<th>${2019 + i}</th>`).join("")}</tr>${MES.map((m, k) => `<tr><td>${m}</td>${Y.map((v) => `<td>${num(v[k])}</td>`).join("")}</tr>`).join("")}</table>`;
  }
  $$("select").forEach((s) => { s.onchange = () => { st[s.dataset.k] = s.dataset.k === "med" ? s.value : +s.value; pinta(); }; });
  $(".tb-l").onclick = (ev) => { const b = ev.target.closest("[data-d]"); if (b) { st.dep = st.dep === +b.dataset.d ? -1 : +b.dataset.d; pinta(); } };
  $("[data-cero]").onclick = () => { Object.assign(st, { med: "n", tipo: -1, ano: 2025, dep: -1 }); $$("select").forEach((s) => { s.value = st[s.dataset.k]; }); pinta(); };
  const m = $(".tb-m"), tip = $(".tb-tip");
  m.addEventListener("pointermove", (ev) => {
    const r = $(".tb-m svg").getBoundingClientRect(), k = Math.max(0, Math.min(11, Math.round(((ev.clientX - r.left) / r.width * W - L) / (W - L - R) * 11))), g = $(".guia"), q = m.getBoundingClientRect();
    if (ev.clientY < r.top) { tip.style.display = g.style.display = "none"; return; }
    g.style.display = ""; g.setAttribute("x1", X(k)); g.setAttribute("x2", X(k));
    const otros = Y.filter((_, i) => i !== st.ano - 2019).map((v) => v[k]).sort((a, b) => a - b);
    tip.innerHTML = `<b>${MES[k]} ${st.ano}: ${num(Y[st.ano - 2019][k])}</b><br>otros años: ${num(otros[0])} a ${num(otros[5])}`; tip.style.display = "block";
    tip.style.left = `${Math.min(ev.clientX - q.left + 12, q.width - tip.offsetWidth)}px`; tip.style.top = `${ev.clientY - q.top - 50}px`;
  });
  m.addEventListener("pointerleave", () => { tip.style.display = "none"; const g = $(".guia"); if (g) g.style.display = "none"; });
  pinta();
  return fin;
}
export default { render };
