// Orden lógico de una consulta SQL: se escribe SELECT…FROM…, pero se ejecuta FROM → WHERE → GROUP BY →
// HAVING → SELECT → ORDER BY → LIMIT. Cada paso transforma la tabla y resalta su cláusula.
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
.sq-grid{display:grid;grid-template-columns:300px 1fr;gap:14px}
@media (max-width:760px){.sq-grid{grid-template-columns:1fr}}
.sq-consulta{background:#0f1720;color:#cfe3f5;border-radius:10px;padding:10px 12px;font:12.5px/1.75 ui-monospace,Menlo,monospace}
.sq-consulta div{border-radius:5px;padding:0 6px;transition:background .3s;display:flex;justify-content:space-between;gap:8px}
.sq-consulta .k{color:#5fb3f5;font-weight:700}
.sq-consulta .n{color:#7d8b99;font-size:11px}
.sq-consulta div.act{background:#3d8bfd40}
.sq-consulta div.hecho .n{color:#7ed49a}
.sq-pasos{display:flex;flex-wrap:wrap;gap:4px;margin:8px 0}
.sq-pasos span{font:11px system-ui;padding:2px 7px;border-radius:999px;border:1px solid var(--borde);color:var(--tenue)}
.sq-pasos span.act{background:var(--rio);border-color:var(--rio);color:#fff}
.sq-expl{font-size:13px;min-height:42px;margin:6px 0 8px}
.sq-tabla{width:100%;border-collapse:collapse;font:12px ui-monospace,Menlo,monospace}
.sq-tabla th{text-align:left;color:var(--titulo);border-bottom:2px solid var(--borde);padding:4px 6px;background:var(--suave)}
.sq-tabla td{padding:3px 6px;border-bottom:1px solid var(--borde);transition:opacity .3s}
.sq-tabla tr.fuera td{opacity:.25;text-decoration:line-through}
.sq-tabla td.num{text-align:right}
.sq-tabla tr.g0 td:first-child{box-shadow:inset 4px 0 #1a6fa3}.sq-tabla tr.g1 td:first-child{box-shadow:inset 4px 0 #2e7d32}
.sq-tabla tr.g2 td:first-child{box-shadow:inset 4px 0 #c8811a}.sq-tabla tr.g3 td:first-child{box-shadow:inset 4px 0 #7b4fa0}
.sq-tabla tr.g4 td:first-child{box-shadow:inset 4px 0 #c2410c}.sq-tabla tr.g5 td:first-child{box-shadow:inset 4px 0 #0f766e}
.sq-cont{color:var(--tenue);font-size:12px;margin-top:4px}
`;

const FILAS = [
  ["CORDOBA", "MONTERIA", "INUNDACION", 1520], ["LA GUAJIRA", "RIOHACHA", "VENDAVAL", 85], ["HUILA", "NEIVA", "INCENDIO FORESTAL", 0],
  ["CHOCO", "QUIBDO", "INUNDACION", 2310], ["NARIÑO", "PASTO", "SISMO", 85], ["CORDOBA", "LORICA", "INUNDACION", 640],
  ["TOLIMA", "IBAGUE", "MOVIMIENTO EN MASA", 32], ["CHOCO", "ISTMINA", "INUNDACION", 410], ["HUILA", "GARZON", "INUNDACION", 150],
  ["CORDOBA", "AYAPEL", "INUNDACION", 980], ["META", "VILLAVICENCIO", "INUNDACION", 300], ["HUILA", "PITALITO", "INUNDACION", 60],
  ["ANTIOQUIA", "CAUCASIA", "INUNDACION", 2000], ["ANTIOQUIA", "NECHI", "INUNDACION", 450], ["LA GUAJIRA", "MAICAO", "INUNDACION", 90],
  ["META", "PUERTO LOPEZ", "VENDAVAL", 120],
];

function render({ model, el }) {
  const get = leer(model);
  const filas = get("filas", FILAS);
  const eventos = [...new Set(filas.map((f) => f[2]))].sort();
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "¿En qué orden se ejecuta una consulta SQL?")}</h4>
    <p class="sub">Se escribe empezando por SELECT, pero la base de datos empieza por FROM. Avance paso a paso y observe la tabla.</p>
    <div class="ctrl">Evento: <select>${eventos.map((e) => `<option${e === "INUNDACION" ? " selected" : ""}>${e}</option>`).join("")}</select>
      <button data-a="atras">◀ Atrás</button><button class="prim" data-a="sig">Siguiente paso ▶</button><button data-a="ini">Volver al inicio</button></div>
    <div class="sq-grid">
      <div><div class="sq-consulta"></div><div class="sq-pasos"></div></div>
      <div><div class="sq-expl"></div><table class="sq-tabla"></table><div class="sq-cont"></div></div>
    </div>`);

  const ORDEN = ["FROM", "WHERE", "GROUP BY", "HAVING", "SELECT", "ORDER BY", "LIMIT"];
  let paso = 0;
  const sel = $("select");

  function consulta() {
    const ev = sel.value;
    const lineas = [
      ["SELECT", `<span><span class="k">SELECT</span> departamento,<br>&nbsp;&nbsp;COUNT(*) AS eventos,<br>&nbsp;&nbsp;SUM(personas) AS personas</span>`],
      ["FROM", `<span><span class="k">FROM</span> emergencias</span>`],
      ["WHERE", `<span><span class="k">WHERE</span> evento = '${ev}'</span>`],
      ["GROUP BY", `<span><span class="k">GROUP BY</span> departamento</span>`],
      ["HAVING", `<span><span class="k">HAVING</span> COUNT(*) >= 2</span>`],
      ["ORDER BY", `<span><span class="k">ORDER BY</span> personas DESC</span>`],
      ["LIMIT", `<span><span class="k">LIMIT</span> 3;</span>`],
    ];
    $(".sq-consulta").innerHTML = lineas.map(([c, h]) => {
      const i = ORDEN.indexOf(c);
      return `<div class="${i === paso ? "act" : i < paso ? "hecho" : ""}">${h}<span class="n">${i + 1}.º</span></div>`;
    }).join("");
    $(".sq-pasos").innerHTML = ORDEN.map((c, i) => `<span class="${i === paso ? "act" : ""}">${i + 1}. ${c}</span>`).join("");
  }

  function tabla(cab, cuerpo, pie = "") {
    $(".sq-tabla").innerHTML = `<tr>${cab.map((c) => `<th>${c}</th>`).join("")}</tr>` +
      cuerpo.map(([cls, celdas]) => `<tr class="${cls}">${celdas.map((v) => `<td class="${typeof v === "number" ? "num" : ""}">${v}</td>`).join("")}</tr>`).join("");
    $(".sq-cont").textContent = pie;
  }

  function mostrar() {
    consulta();
    const ev = sel.value;
    const filtradas = filas.filter((f) => f[2] === ev);
    const grupos = {};
    filtradas.forEach((f) => (grupos[f[0]] ??= []).push(f));
    const nombres = Object.keys(grupos).sort();
    const color = (d) => "g" + (nombres.indexOf(d) % 6);
    const conservados = nombres.filter((d) => grupos[d].length >= 2);
    const resumen = conservados.map((d) => [d, grupos[d].length, grupos[d].reduce((s, f) => s + f[3], 0)]);
    const ordenado = [...resumen].sort((a, b) => b[2] - a[2]);
    const CAB = ["departamento", "municipio", "evento", "personas"];
    const expl = $(".sq-expl");
    switch (ORDEN[paso]) {
      case "FROM": expl.innerHTML = "<b>1. FROM</b>: se toma la tabla completa <code>emergencias</code>."; tabla(CAB, filas.map((f) => ["", f]), `${filas.length} filas`); break;
      case "WHERE": expl.innerHTML = `<b>2. WHERE</b>: se descartan las filas que no cumplen <code>evento = '${ev}'</code>. Actúa sobre filas sueltas, antes de agrupar.`;
        tabla(CAB, filas.map((f) => [f[2] === ev ? "" : "fuera", f]), `${filtradas.length} de ${filas.length} filas pasan el filtro`); break;
      case "GROUP BY": expl.innerHTML = "<b>3. GROUP BY</b>: las filas con el mismo departamento forman un grupo (cada color es un grupo).";
        tabla(CAB, nombres.flatMap((d) => grupos[d].map((f) => [color(d), f])), `${nombres.length} grupos`); break;
      case "HAVING": expl.innerHTML = "<b>4. HAVING</b>: es el WHERE de los grupos: se descartan los que tienen menos de 2 filas.";
        tabla(CAB, nombres.flatMap((d) => grupos[d].map((f) => [color(d) + (grupos[d].length >= 2 ? "" : " fuera"), f])), `${conservados.length} de ${nombres.length} grupos se conservan`); break;
      case "SELECT": expl.innerHTML = "<b>5. SELECT</b>: cada grupo se resume en una fila: se cuentan los eventos y se suman las personas. Recién aquí existen los alias <code>eventos</code> y <code>personas</code>.";
        tabla(["departamento", "eventos", "personas"], resumen.map((r) => [color(r[0]), r]), `${resumen.length} filas`); break;
      case "ORDER BY": expl.innerHTML = "<b>6. ORDER BY</b>: se ordena por el alias <code>personas</code>, de mayor a menor. Por eso ORDER BY puede usar alias y WHERE no.";
        tabla(["departamento", "eventos", "personas"], ordenado.map((r) => [color(r[0]), r]), ""); break;
      case "LIMIT": expl.innerHTML = "<b>7. LIMIT</b>: se entregan solo las 3 primeras filas. Este es el resultado de la consulta.";
        tabla(["departamento", "eventos", "personas"], ordenado.map((r, i) => [color(r[0]) + (i < 3 ? "" : " fuera"), r]), `resultado: ${Math.min(3, ordenado.length)} filas`); break;
    }
    $('[data-a="sig"]').disabled = paso === ORDEN.length - 1;
    $('[data-a="atras"]').disabled = paso === 0;
  }
  $('[data-a="sig"]').onclick = () => { paso = Math.min(ORDEN.length - 1, paso + 1); mostrar(); };
  $('[data-a="atras"]').onclick = () => { paso = Math.max(0, paso - 1); mostrar(); };
  $('[data-a="ini"]').onclick = () => { paso = 0; mostrar(); };
  sel.onchange = mostrar;
  mostrar();
  return fin;
}

export default { render };
