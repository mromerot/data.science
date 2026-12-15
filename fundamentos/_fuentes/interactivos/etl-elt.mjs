// ETL frente a ELT: los mismos registros (algunos defectuosos) recorren las etapas en distinto orden.
// Incluye una carga incremental: la segunda ejecución solo mueve los registros nuevos (marca de agua).
import { montar, espera, leer } from "./base.mjs";

const CSS = `
.ee-carril{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;align-items:stretch;margin:6px 0 4px;position:relative}
.ee-etapa{border:1.5px solid var(--borde);border-radius:10px;padding:6px 8px;background:var(--suave);min-height:118px;font-size:12px;transition:border-color .3s,box-shadow .3s}
.ee-etapa.act{border-color:var(--rio);box-shadow:0 0 0 3px color-mix(in srgb,var(--rio) 25%,transparent)}
.ee-etapa b{display:block;color:var(--titulo);font-size:12.5px;margin-bottom:2px}
.ee-etapa .d{color:var(--tenue);font-size:11px;min-height:28px}
.ee-caja{display:flex;flex-wrap:wrap;gap:3px;margin-top:4px}
.ee-reg{width:15px;height:15px;border-radius:4px;background:var(--rio);transition:transform .3s,opacity .3s;display:flex;align-items:center;justify-content:center;color:#fff;font:700 10px system-ui}
.ee-reg.malo{background:var(--alerta)}
.ee-reg.limpio{background:var(--bosque)}
.ee-reg.nuevo{outline:2px solid var(--tierra)}
.ee-reg.entra{transform:scale(0);opacity:0}
.ee-titulo{font:700 13px system-ui;color:var(--titulo);margin-top:10px}
.ee-ley{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;color:var(--tenue);margin-top:6px}
.ee-ley span:before{content:"";display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:4px;vertical-align:-1px;background:var(--c)}
`;

function render({ model, el }) {
  const get = leer(model);
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "ETL y ELT: el mismo trabajo en distinto orden")}</h4>
    <p class="sub">Doce reportes llegan de la API; tres vienen con defectos. Ejecute cada flujo y compare dónde se limpian y qué queda guardado.</p>
    <div class="ctrl"><button class="prim" data-a="ambos">Ejecutar los dos</button><button data-a="inc">Carga incremental (llegan 4 nuevos)</button><button data-a="re">Reiniciar</button></div>
    <div class="ee-titulo">ETL: extraer → transformar → cargar</div>
    <div class="ee-carril etl">
      <div class="ee-etapa"><b>Fuente</b><div class="d">API de datos.gov.co</div><div class="ee-caja"></div></div>
      <div class="ee-etapa"><b>Extraer</b><div class="d">descarga a la memoria</div><div class="ee-caja"></div></div>
      <div class="ee-etapa"><b>Transformar</b><div class="d">limpiar y validar en Python, antes de guardar</div><div class="ee-caja"></div></div>
      <div class="ee-etapa"><b>Cargar → almacén</b><div class="d">solo entra lo limpio</div><div class="ee-caja"></div></div>
    </div>
    <div class="ee-titulo">ELT: extraer → cargar → transformar</div>
    <div class="ee-carril elt">
      <div class="ee-etapa"><b>Fuente</b><div class="d">API de datos.gov.co</div><div class="ee-caja"></div></div>
      <div class="ee-etapa"><b>Extraer y cargar</b><div class="d">copia cruda, sin tocar</div><div class="ee-caja"></div></div>
      <div class="ee-etapa"><b>Almacén: capa cruda</b><div class="d">se conserva todo, también lo defectuoso</div><div class="ee-caja"></div></div>
      <div class="ee-etapa"><b>Transformar (SQL)</b><div class="d">vista limpia dentro del almacén</div><div class="ee-caja"></div></div>
    </div>
    <div class="ee-ley"><span style="--c:var(--rio)">registro crudo</span><span style="--c:var(--alerta)">con defecto</span><span style="--c:var(--bosque)">limpio</span><span style="--c:var(--fondo);outline:2px solid var(--tierra)">nuevo en la carga incremental</span></div>
    <div class="consola" style="margin-top:10px"></div>`);

  const etapas = (c) => $$(`.${c} .ee-etapa`);
  const cajas = (c) => $$(`.${c} .ee-caja`);
  let turno = 0, lote = 0, marca = null;
  const log = (t) => { $(".consola").innerHTML += (($(".consola").innerHTML) ? "\n" : "") + t; $(".consola").scrollTop = 1e6; };

  function registros(n, inicio, nuevo) {
    return Array.from({ length: n }, (_, i) => ({ id: inicio + i, malo: [2, 7, 10, 13].includes(inicio + i), nuevo }));
  }
  const bloque = (r, estado) => {
    const d = document.createElement("div");
    d.className = `ee-reg entra ${estado === "limpio" ? "limpio" : r.malo ? "malo" : ""} ${r.nuevo ? "nuevo" : ""}`;
    d.textContent = estado === "limpio" ? "✓" : r.malo ? "!" : "";
    d.title = `registro ${r.id}`;
    requestAnimationFrame(() => requestAnimationFrame(() => d.classList.remove("entra")));
    return d;
  };
  async function etapa(c, k, regs, estado, t) {
    etapas(c).forEach((e, i) => e.classList.toggle("act", i === k));
    for (const r of regs) { if (t !== turno) return false; cajas(c)[k].appendChild(bloque(r, estado)); await espera(45); }
    await espera(350);
    return t === turno;
  }
  async function correr(regs, incremental) {
    const t = ++turno;
    const limpios = regs.filter((r) => !r.malo);
    if (incremental) log(`# Carga incremental: WHERE fecha > '${marca}'  → solo ${regs.length} registros nuevos`);
    const etl = (async () => {
      if (!(await etapa("etl", 0, regs, "", t))) return;
      if (!(await etapa("etl", 1, regs, "", t))) return;
      if (!(await etapa("etl", 2, limpios, "limpio", t))) return;
      log(`ETL: ${regs.length - limpios.length} registros defectuosos descartados en Python; quedan ${limpios.length}`);
      if (!(await etapa("etl", 3, limpios, "limpio", t))) return;
      etapas("etl").forEach((e) => e.classList.remove("act"));
    })();
    const elt = (async () => {
      await espera(150);
      if (!(await etapa("elt", 0, regs, "", t))) return;
      if (!(await etapa("elt", 1, regs, "", t))) return;
      if (!(await etapa("elt", 2, regs, "", t))) return;
      log(`ELT: ${regs.length} registros guardados crudos (con defectos) → CREATE VIEW limpia AS SELECT … WHERE …`);
      if (!(await etapa("elt", 3, limpios, "limpio", t))) return;
      etapas("elt").forEach((e) => e.classList.remove("act"));
    })();
    await Promise.all([etl, elt]);
    if (t === turno) { marca = incremental ? "2025-12-31" : "2025-06-30"; log(`Marca de agua guardada: última fecha cargada = ${marca}`); }
  }
  $('[data-a="ambos"]').onclick = () => { reiniciar(); lote = 1; correr(registros(12, 1, false), false); };
  $('[data-a="inc"]').onclick = () => {
    if (!lote) { log("# Primero ejecute la carga completa"); return; }
    lote++;
    cajas("etl").forEach((c, i) => { if (i < 3) c.innerHTML = ""; });
    cajas("elt").forEach((c, i) => { if (i < 2) c.innerHTML = ""; });
    correr(registros(4, 13 + 4 * (lote - 2), true), true);
  };
  function reiniciar() {
    turno++; lote = 0; marca = null;
    [...cajas("etl"), ...cajas("elt")].forEach((c) => (c.innerHTML = ""));
    $$(".ee-etapa").forEach((e) => e.classList.remove("act"));
    $(".consola").innerHTML = "";
  }
  $('[data-a="re"]').onclick = () => { reiniciar(); log('<span class="c"># Pulse «Ejecutar los dos»</span>'); };
  $('[data-a="re"]').onclick();
  return fin;
}

export default { render };
