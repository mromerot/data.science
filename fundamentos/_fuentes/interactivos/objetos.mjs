// Clases y objetos: el molde (clase), las instancias, sus atributos y cómo Python elige qué método usar
// (herencia y polimorfismo). Cada acción muestra la instrucción Python equivalente.
import { montar, leer } from "./base.mjs";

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
