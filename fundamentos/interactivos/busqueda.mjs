// Búsqueda lineal frente a búsqueda binaria en una lista ordenada, y cómo crecen los pasos con n.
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
.bb-fila{display:grid;grid-template-columns:118px 1fr 60px;align-items:center;gap:8px;margin:6px 0}
.bb-fila .nom{font-weight:600;color:var(--titulo);font-size:13px}
.bb-fila .pasos{font:700 18px system-ui;color:var(--titulo);text-align:right}
.bb-arr{display:grid;grid-template-columns:repeat(32,1fr);gap:2px}
.bb-arr .celda{height:30px;font-size:10.5px;border-radius:4px;border-width:1px;background:var(--fondo)}
.celda.fuera{opacity:.22}
.celda.mira{border-color:var(--tierra);background:var(--marca);transform:translateY(-4px)}
.celda.hallado{border-color:var(--bosque);background:color-mix(in srgb,var(--bosque) 25%,var(--fondo));transform:translateY(-4px)}
.celda.medio{outline:2px solid var(--rio)}
.bb-punt{display:grid;grid-template-columns:repeat(32,1fr);gap:2px;height:14px;font:10px ui-monospace,Menlo,monospace;color:var(--rio);text-align:center}
.bb-graf{display:grid;grid-template-columns:1fr 220px;gap:16px;align-items:center;margin-top:14px;border-top:1px solid var(--borde);padding-top:12px}
@media (max-width:700px){.bb-graf{grid-template-columns:1fr}.bb-arr .celda{font-size:8px}}
.bb-graf svg{width:100%;height:auto}
.bb-graf .tabla div{display:flex;justify-content:space-between;padding:3px 0;border-bottom:1px solid var(--borde);font-size:13px}
.bb-graf .tabla b{color:var(--titulo)}
`;

function render({ model, el }) {
  const get = leer(model);
  // 32 códigos DIVIPOLA de departamento (2 dígitos) ordenados, más algunos ficticios para completar
  const valores = get("valores", [5, 8, 11, 13, 15, 17, 18, 19, 20, 23, 25, 27, 41, 44, 47, 50, 52, 54, 63, 66, 68, 70, 73, 76, 81, 85, 86, 88, 91, 94, 95, 97]);
  const opciones = valores.map((v) => `<option value="${v}">${String(v).padStart(2, "0")}</option>`).join("");
  const celdas = (cls) => valores.map((v) => `<div class="celda ${cls}">${String(v).padStart(2, "0")}</div>`).join("");
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Búsqueda lineal frente a búsqueda binaria")}</h4>
    <p class="sub">Una lista ordenada de 32 códigos de departamento. La búsqueda lineal mira uno por uno; la binaria mira el centro y descarta la mitad que no puede contener el valor.</p>
    <div class="ctrl">Buscar el código <select>${opciones}</select>
      <button class="prim" data-a="ir">Buscar</button><button data-a="paso">Paso a paso</button></div>
    <div class="bb-fila"><span class="nom">Lineal · O(n)</span><div class="bb-arr lin">${celdas("")}</div><span class="pasos pl">0</span></div>
    <div class="bb-fila"><span class="nom">Binaria · O(log n)</span><div><div class="bb-arr bin">${celdas("")}</div><div class="bb-punt"></div></div><span class="pasos pb">0</span></div>
    <div class="bb-graf">
      <div><svg viewBox="0 0 420 200" class="graf"></svg>
        <div class="ctrl" style="margin:4px 0 0">n = <input type="range" min="1" max="7" step="0.01" value="3"><span class="mono vn"></span></div></div>
      <div class="tabla"></div>
    </div>
    <p class="pie">En Python, <code>bisect.bisect_left(lista, x)</code> hace la búsqueda binaria; <code>x in lista</code> hace la lineal.</p>`);

  const sel = $("select");
  sel.value = get("buscar", 73);
  const lin = $$(".lin .celda"), bin = $$(".bin .celda"), punt = $(".bb-punt");
  let turno = 0, pasoAPaso = null;

  function* lineal(x) {
    for (let i = 0; i < valores.length; i++) {
      yield () => { lin.forEach((c) => c.classList.remove("mira")); lin[i].classList.add(valores[i] === x ? "hallado" : "mira"); $(".pl").textContent = i + 1; };
      if (valores[i] === x) return;
    }
  }
  function* binaria(x) {
    let lo = 0, hi = valores.length - 1, n = 0;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1, a = lo, b = hi;
      n++;
      const k = n;
      yield () => {
        bin.forEach((c, i) => { c.classList.remove("mira", "medio"); c.classList.toggle("fuera", i < a || i > b); });
        bin[mid].classList.add(valores[mid] === x ? "hallado" : "mira", "medio");
        punt.innerHTML = valores.map((_, i) => `<span>${i === a ? "lo" : i === b ? "hi" : i === mid ? "▲" : ""}</span>`).join("");
        $(".pb").textContent = k;
      };
      if (valores[mid] === x) return;
      if (valores[mid] < x) lo = mid + 1; else hi = mid - 1;
    }
  }
  const reiniciar = () => {
    turno++;
    [...lin, ...bin].forEach((c) => c.classList.remove("mira", "hallado", "fuera", "medio"));
    $(".pl").textContent = 0; $(".pb").textContent = 0; punt.innerHTML = "";
    const x = Number(sel.value);
    pasoAPaso = { l: lineal(x), b: binaria(x) };
  };
  const unPaso = () => {
    const a = pasoAPaso.l.next(), b = pasoAPaso.b.next();
    if (!a.done) a.value();
    if (!b.done) b.value();
    return !(a.done && b.done);
  };
  $('[data-a="ir"]').onclick = async () => { reiniciar(); const t = turno; while (t === turno && unPaso()) await espera(330); };
  $('[data-a="paso"]').onclick = () => { if (!pasoAPaso || !unPaso()) { reiniciar(); unPaso(); } };
  sel.onchange = () => reiniciar();
  reiniciar();

  // Gráfica de crecimiento: pasos en el peor caso frente a n (ejes logarítmicos)
  const svg = $(".graf"), tabla = $(".tabla"), rango = $("input"), vn = $(".vn");
  const X = (e) => 40 + (e - 1) / 6 * 360, Y = (e) => 180 - e / 7 * 165;   // e = log10(valor)
  const fmt = (v) => Math.round(v).toLocaleString("es-CO");
  function graf() {
    const e = Number(rango.value), n = 10 ** e;
    const pts = (f) => Array.from({ length: 61 }, (_, i) => { const ee = 1 + i / 10; return `${X(ee)},${Y(Math.log10(Math.max(1, f(10 ** ee))))}`; }).join(" ");
    let ejes = "";
    for (let k = 1; k <= 7; k++) ejes += `<text x="${X(k)}" y="196" font-size="10" text-anchor="middle" fill="var(--tenue)">10${"⁰¹²³⁴⁵⁶⁷"[k]}</text><line x1="${X(k)}" x2="${X(k)}" y1="15" y2="180" stroke="var(--borde)"/>`;
    for (let k = 0; k <= 7; k += 1) ejes += `<text x="34" y="${Y(k) + 3}" font-size="10" text-anchor="end" fill="var(--tenue)">10${"⁰¹²³⁴⁵⁶⁷"[k]}</text>`;
    const pl = n, pb = Math.ceil(Math.log2(n + 1));
    svg.innerHTML = `${ejes}<text x="220" y="10" font-size="10.5" text-anchor="middle" fill="var(--tenue)">pasos en el peor caso según el tamaño de la lista (escala logarítmica)</text>
      <polyline points="${pts((v) => v)}" fill="none" stroke="var(--tierra)" stroke-width="2.5"/>
      <polyline points="${pts((v) => Math.log2(v + 1))}" fill="none" stroke="var(--rio)" stroke-width="2.5"/>
      <line x1="${X(e)}" x2="${X(e)}" y1="15" y2="180" stroke="var(--titulo)" stroke-dasharray="3 3"/>
      <circle cx="${X(e)}" cy="${Y(Math.log10(pl))}" r="4.5" fill="var(--tierra)"/><circle cx="${X(e)}" cy="${Y(Math.log10(pb))}" r="4.5" fill="var(--rio)"/>
      <text x="398" y="${Y(7) + 14}" font-size="11" text-anchor="end" fill="var(--tierra)">lineal</text>
      <text x="398" y="${Y(Math.log10(24)) - 6}" font-size="11" text-anchor="end" fill="var(--rio)">binaria</text>`;
    vn.textContent = fmt(n);
    tabla.innerHTML = `<div><span>Elementos (n)</span><b>${fmt(n)}</b></div>
      <div><span style="color:var(--tierra)">Lineal (peor caso)</span><b>${fmt(pl)}</b></div>
      <div><span style="color:var(--rio)">Binaria (peor caso)</span><b>${fmt(pb)}</b></div>
      <div><span>La binaria es</span><b>${fmt(pl / pb)} veces menos</b></div>`;
  }
  rango.oninput = graf;
  graf();
  return fin;
}

export default { render };
