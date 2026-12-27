// ETL frente a ELT: los mismos registros (algunos defectuosos) recorren las etapas en distinto orden.
// Incluye una carga incremental: la segunda ejecución solo mueve los registros nuevos (marca de agua).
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
