// Clases y objetos: el molde (clase), las instancias, sus atributos y cómo Python elige qué método usar
// (herencia y polimorfismo). Cada acción muestra la instrucción Python equivalente.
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
.ob-grid{display:grid;grid-template-columns:270px 1fr;gap:14px}
@media (max-width:760px){.ob-grid{grid-template-columns:1fr}}
.ob-clase{border:2px solid var(--rio);border-radius:10px;background:var(--fondo);margin-bottom:10px;overflow:hidden;transition:box-shadow .3s}
.ob-clase.hija{border-color:var(--tierra);margin-left:22px;position:relative}
.ob-clase.hija:before{content:"hereda de ▲";position:absolute;top:-17px;left:8px;font-size:11px;color:var(--tenue)}
.ob-clase h6{margin:0;padding:5px 10px;background:color-mix(in srgb,var(--rio) 16%,var(--fondo));font:700 13px ui-monospace,Menlo,monospace;color:var(--titulo)}
.ob-clase.hija h6{background:color-mix(in srgb,var(--tierra) 18%,var(--fondo))}
.ob-clase div{padding:3px 10px;font:12px/1.6 ui-monospace,Menlo,monospace}
.ob-clase .met{border-top:1px solid var(--borde)}
.ob-clase .usa{background:var(--marca);font-weight:700}
.ob-objs{display:flex;flex-wrap:wrap;gap:10px;align-content:flex-start;min-height:150px;border:1px dashed var(--borde);border-radius:10px;padding:10px}
.ob-obj{border:1.5px solid var(--borde);border-radius:9px;padding:6px 9px;background:var(--suave);font:12px/1.55 ui-monospace,Menlo,monospace;cursor:pointer;
  transition:transform .3s,border-color .3s;min-width:170px}
.ob-obj.nuevo{transform:scale(.6);opacity:0}
.ob-obj.sel{border-color:var(--rio);box-shadow:0 0 0 2px color-mix(in srgb,var(--rio) 30%,transparent)}
.ob-obj .tit{font-weight:700;color:var(--titulo)}
.ob-obj .tipo{color:var(--tenue);font-size:11px}
.ob-obj .cambia{background:var(--marca);border-radius:3px}
.ob-obj .res{color:var(--bosque);font-weight:700}
`;

const MUESTRAS = [
  ["Inundacion", "Montería", 1520], ["Emergencia", "Riohacha", 85], ["Inundacion", "Quibdó", 2310],
  ["Emergencia", "Neiva", 0], ["Emergencia", "Pasto", 400], ["Inundacion", "Lorica", 640],
];

function render({ model, el }) {
  const get = leer(model);
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Una clase, muchos objetos")}</h4>
    <p class="sub">La clase es el molde; cada objeto tiene sus propios datos. Seleccione un objeto (clic) y llame sus métodos.</p>
    <div class="ctrl"><button class="prim" data-a="crear">Crear objeto</button><button data-a="sumar">.agregar_afectados(100)</button>
      <button data-a="sev">.severidad()</button><button data-a="todos">severidad() de todos</button><button data-a="borrar">Reiniciar</button></div>
    <div class="ob-grid">
      <div>
        <div class="ob-clase" data-c="Emergencia"><h6>class Emergencia</h6>
          <div>municipio: str<br>personas: int</div>
          <div class="met" data-m="Emergencia.agregar">agregar_afectados(n)</div>
          <div class="met" data-m="Emergencia.sev">severidad() → baja / media / alta</div></div>
        <div class="ob-clase hija" data-c="Inundacion"><h6>class Inundacion(Emergencia)</h6>
          <div>(hereda atributos y métodos)</div>
          <div class="met" data-m="Inundacion.sev">severidad() → redefinida: umbral más bajo</div></div>
      </div>
      <div class="ob-objs"></div>
    </div>
    <div class="consola" style="margin-top:10px"><span class="c"># Las instrucciones Python equivalentes aparecen aquí</span></div>`);

  const objs = [];
  let sel = null, n = 0;
  const cons = $(".consola"), cont = $(".ob-objs");
  const lineas = [];
  const log = (t) => { lineas.push(t); cons.innerHTML = lineas.slice(-6).join("\n"); };
  const sev = (o) => {
    const [m, a] = o.clase === "Inundacion" ? [200, 1000] : [500, 2000];   // Inundacion redefine los umbrales
    return o.personas >= a ? "alta" : o.personas >= m ? "media" : "baja";
  };
  const resaltar = (clave) => { $$(".met").forEach((m) => m.classList.toggle("usa", m.dataset.m === clave)); setTimeout(() => $$(".met").forEach((m) => m.classList.remove("usa")), 1400); };

  function pintar(o, cambio = "", res = "") {
    o.el.innerHTML = `<div class="tit">${o.var}</div><div class="tipo">instancia de ${o.clase}</div>
      <div>municipio = "${o.municipio}"</div><div><span class="${cambio === "personas" ? "cambia" : ""}">personas = ${o.personas}</span></div>
      ${res ? `<div class="res">→ "${res}"</div>` : ""}`;
  }
  const elegir = (o) => { sel = o; objs.forEach((x) => x.el.classList.toggle("sel", x === o)); };

  $('[data-a="crear"]').onclick = () => {
    const [clase, municipio, personas] = MUESTRAS[n % MUESTRAS.length];
    const o = { clase, municipio, personas, var: "e" + (n + 1) };
    n++;
    o.el = document.createElement("div");
    o.el.className = "ob-obj nuevo";
    o.el.onclick = () => elegir(o);
    pintar(o);
    cont.appendChild(o.el);
    requestAnimationFrame(() => requestAnimationFrame(() => o.el.classList.remove("nuevo")));
    objs.push(o);
    elegir(o);
    log(`${o.var} = ${clase}("${municipio}", ${personas})`);
  };
  $('[data-a="sumar"]').onclick = () => {
    if (!sel) return log('<span class="c"># Primero cree o seleccione un objeto</span>');
    sel.personas += 100;
    pintar(sel, "personas");
    resaltar("Emergencia.agregar");
    log(`${sel.var}.agregar_afectados(100)   <span class="c"># ${sel.clase === "Inundacion" ? "heredado de Emergencia" : "definido en Emergencia"}; solo cambia ${sel.var}</span>`);
  };
  $('[data-a="sev"]').onclick = () => {
    if (!sel) return log('<span class="c"># Primero cree o seleccione un objeto</span>');
    const r = sev(sel);
    pintar(sel, "", r);
    resaltar(`${sel.clase}.sev`);
    log(`${sel.var}.severidad()  <span class="r">→ '${r}'</span>   <span class="c"># usa ${sel.clase}.severidad</span>`);
  };
  $('[data-a="todos"]').onclick = () => {
    if (!objs.length) return;
    objs.forEach((o) => pintar(o, "", sev(o)));
    log(`[e.severidad() for e in eventos]  <span class="r">→ ${JSON.stringify(objs.map(sev)).replaceAll('"', "'")}</span>\n<span class="c"># polimorfismo: la misma llamada, cada objeto usa el método de su clase</span>`);
  };
  $('[data-a="borrar"]').onclick = () => { objs.length = 0; n = 0; sel = null; cont.innerHTML = ""; lineas.length = 0; cons.innerHTML = '<span class="c"># Objetos borrados</span>'; };
  for (let i = 0; i < 3; i++) $('[data-a="crear"]').onclick();
  return fin;
}

export default { render };
