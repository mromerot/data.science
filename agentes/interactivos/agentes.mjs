// Gráficas de la sección Agentes, hechas solo con HTML y CSS (sin bibliotecas).
// El campo "tipo" elige cuál se dibuja: flujo | comparar | errores | trifecta | barras
const CSS = `
.ag{--fondo:#fff;--suave:#f4f7fa;--borde:#d9e1ea;--texto:#2b3440;--tenue:#5b6775;--titulo:#0b2545;--rio:#1a6fa3;
  --riosuave:#e3f0f8;--bosque:#2e7d32;--alerta:#b83a0c;--g1:#7b8794;--g2:#b4bec9;--sobre:#fff;
  font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--texto);background:var(--fondo);
  border:1px solid var(--borde);border-radius:12px;padding:16px 18px;margin:1rem 0}
.ag.oscuro{--fondo:#151b23;--suave:#1d2631;--borde:#33404f;--texto:#d7dee7;--tenue:#9aa8b8;--titulo:#e8eef5;--rio:#5aa9dc;
  --riosuave:#1b3446;--bosque:#6cc070;--alerta:#f08a5d;--g1:#8b98a8;--g2:#566372;--sobre:#0b1520}
.ag *{box-sizing:border-box}
.ag h4{margin:0 0 2px;font-size:16px;color:var(--titulo)}
.ag p{margin:0 0 10px}.ag .sub{color:var(--tenue);font-size:13px}.ag .nota{color:var(--tenue);font-size:12.5px;margin:10px 0 0}
.ag button{font:inherit;color:var(--texto);background:var(--suave);border:1px solid var(--borde);border-radius:8px;padding:7px 12px;cursor:pointer}
.ag button:hover{border-color:var(--rio)}
.ag button:focus-visible,.ag input:focus-visible,.ag [tabindex]:focus-visible{outline:3px solid var(--rio);outline-offset:2px}
.ag button[aria-pressed=true],.ag button[aria-selected=true]{background:var(--rio);border-color:var(--rio);color:var(--sobre)}
.ag .fila{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.ag .flujo{display:flex;flex-wrap:wrap;gap:8px 26px;list-style:none;margin:12px 0;padding:0 20px 0 0}
.ag .flujo li{flex:1 1 130px;position:relative;margin:0;padding:0}
.ag .flujo li:not(:last-child)::after{content:"→";position:absolute;right:-20px;top:50%;transform:translateY(-50%);color:var(--tenue)}
.ag .flujo button{width:100%;height:100%;min-height:62px;text-align:left}
.ag .flujo small{display:block;opacity:.85;font-size:12px}
.ag .panel{background:var(--suave);border-radius:8px;padding:10px 12px;min-height:5.2em}
.ag .vuelve{border:1.5px dashed var(--rio);border-radius:8px;padding:6px 10px;font-size:13px}
.ag ol.pasos{list-style:none;margin:0;padding:0;display:grid;gap:6px}
.ag ol.pasos li{display:grid;grid-template-columns:104px 1fr;gap:10px;margin:0;padding:7px 10px;background:var(--suave);border-left:4px solid var(--g2);border-radius:0 8px 8px 0}
.ag ol.pasos li.modelo{border-color:var(--rio);background:var(--riosuave)}
.ag ol.pasos b{font-size:12.5px}
.ag .puntos{display:grid;grid-template-columns:repeat(20,1fr);gap:4px;margin:12px 0}
.ag .puntos i{aspect-ratio:1;border-radius:50%;border:2px solid var(--alerta)}
.ag .puntos i.ok{background:var(--rio);border-color:var(--rio)}
.ag label.rango{display:grid;grid-template-columns:minmax(150px,1fr) 2fr 62px;gap:10px;align-items:center;margin:6px 0}
.ag input[type=range]{width:100%;accent-color:var(--rio)}
.ag .grande{font-size:26px;font-weight:700;color:var(--titulo)}
.ag .tres{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:10px;margin:12px 0}
.ag .tres label,.ag .marca{display:flex;gap:9px;align-items:flex-start;border:1px solid var(--borde);border-radius:8px;padding:10px;cursor:pointer}
.ag .tres label:has(input:checked){border-color:var(--rio);background:var(--riosuave)}
.ag input[type=checkbox]{width:17px;height:17px;margin-top:2px;accent-color:var(--rio);flex:none}
.ag .tres small{display:block;color:var(--tenue)}
.ag .fallo{border-left:5px solid var(--g2);background:var(--suave);padding:10px 12px;border-radius:0 8px 8px 0;margin-top:10px;min-height:5.6em}
.ag .fallo.mal{border-color:var(--alerta)}.ag .fallo.medio{border-color:var(--g1)}.ag .fallo.bien{border-color:var(--bosque)}
.ag .leyenda{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:13px;margin:8px 0 12px}
.ag .leyenda i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.ag .grupo{margin:0 0 14px}.ag .grupo>b{display:block;margin-bottom:4px;font-size:13px}
.ag .barra{display:grid;grid-template-columns:132px 1fr 50px;gap:8px;align-items:center;font-size:12.5px;margin:2px 0}
.ag .pista{position:relative;height:14px;border-left:1px solid var(--g1)}
.ag .pista span{position:absolute;inset:0 auto 0 0;border-radius:0 4px 4px 0}
.ag .pista em{position:absolute;top:6px;height:2px;background:var(--texto)}
.ag .barra strong{font-variant-numeric:tabular-nums}
@media (max-width:560px){.ag .flujo{gap:8px;padding:0}.ag .flujo li{flex-basis:100%}.ag .flujo li:not(:last-child)::after{display:none}
  .ag label.rango{grid-template-columns:1fr 56px}.ag label.rango span:first-child{grid-column:1/-1}
  .ag ol.pasos li{grid-template-columns:1fr;gap:0}.ag .barra{grid-template-columns:96px 1fr 46px}}`;

const num = (x, d = 0) => x.toLocaleString("es-CO", { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: false });

// Pasos que se pueden abrir. {pasos: [{t, quien, d}], vuelve: "texto del ciclo"}
function flujo($, m) {
  $.innerHTML += `<ol class="flujo">${m("pasos").map((p, i) => `<li><button type="button" aria-pressed="false" data-i="${i}"><b>${i + 1}. ${p.t}</b><small>${p.quien ?? ""}</small></button></li>`).join("")}</ol>
    ${m("vuelve") ? `<p class="vuelve">↺ ${m("vuelve")}</p>` : ""}<div class="panel" aria-live="polite"></div>`;
  const ver = (i) => {
    $.querySelectorAll("[data-i]").forEach((b) => b.setAttribute("aria-pressed", +b.dataset.i === i));
    $.querySelector(".panel").innerHTML = m("pasos")[i].d;
  };
  $.querySelectorAll("[data-i]").forEach((b) => b.addEventListener("click", () => ver(+b.dataset.i)));
  ver(0);
}

// La misma tarea resuelta de tres maneras; en azul, lo que decide el modelo.
const FORMAS = {
  "Chat": [["persona", "Copia la tabla de reportes y la pega en el chat."], ["modelo", "Escribe el resumen con lo que le pegaron."], ["persona", "Nota que falta un mes, lo busca y vuelve a pegar."], ["modelo", "Corrige el resumen."], ["persona", "Copia el texto, arma el archivo y lo envía."]],
  "Flujo fijo": [["programa", "Descarga los reportes del mes. Siempre igual."], ["programa", "Calcula totales por departamento."], ["modelo", "Redacta el resumen con esas cifras."], ["programa", "Guarda el archivo con el nombre acordado."], ["persona", "Lo revisa y lo envía."]],
  "Agente": [["persona", "Pide: «Prepare el resumen del mes y dígame qué cambió»."], ["modelo", "Decide consultar los reportes del mes."], ["programa", "Ejecuta la consulta: faltan datos de un departamento."], ["modelo", "Lo nota y decide buscar en la fuente alterna."], ["programa", "Ejecuta la segunda consulta."], ["modelo", "Compara con el mes anterior, redacta y propone guardar."], ["persona", "Autoriza guardar y envía."]],
};
const PIE = {
  "Chat": "La persona lleva los datos y decide cada paso. Sirve para una consulta suelta.",
  "Flujo fijo": "El camino está escrito de antemano. Es barato, predecible y fácil de probar, pero no sabe qué hacer si algo cambia.",
  "Agente": "El modelo decide los pasos según lo que encuentra. Resuelve imprevistos, pero cuesta más, tarda más y hay que vigilarlo.",
};
function comparar($) {
  $.innerHTML += `<div class="fila" role="tablist">${Object.keys(FORMAS).map((k) => `<button type="button" role="tab" data-k="${k}">${k}</button>`).join("")}</div><div role="tabpanel"><ol class="pasos"></ol><p class="nota"></p></div>`;
  const ver = (k) => {
    $.querySelectorAll("[data-k]").forEach((b) => b.setAttribute("aria-selected", b.dataset.k === k));
    $.querySelector(".pasos").innerHTML = FORMAS[k].map(([q, t]) => `<li class="${q}"><b>${{ persona: "Persona", programa: "Programa", modelo: "Modelo" }[q]}</b><span>${t}</span></li>`).join("");
    $.querySelector(".nota").textContent = PIE[k];
  };
  $.querySelectorAll("[data-k]").forEach((b) => b.addEventListener("click", () => ver(b.dataset.k)));
  ver("Agente");
}

// Probabilidad de terminar bien una tarea de n pasos, con o sin comprobaciones que detectan errores.
function errores($) {
  $.innerHTML += `<label class="rango"><span>Acierto en cada paso</span><input type="range" name="p" min="80" max="100" value="95"><output></output></label>
    <label class="rango"><span>Pasos de la tarea</span><input type="range" name="n" min="1" max="40" value="20"><output></output></label>
    <label class="marca"><input type="checkbox" name="c"><span>Comprobar cada paso y repetirlo una vez si falla<br><small>Supone que la comprobación detecta 9 de cada 10 errores.</small></span></label>
    <div class="puntos" role="img"></div><p aria-live="polite"><span class="grande"></span> <span class="exp"></span></p>`;
  const [p, n, c] = ["p", "n", "c"].map((k) => $.querySelector(`[name=${k}]`)), sal = $.querySelectorAll("output");
  const ver = () => {
    const a = p.value / 100, paso = c.checked ? a + (1 - a) * 0.9 * a : a, t = paso ** n.value * 100, r = Math.round(t);
    sal[0].textContent = `${p.value} %`; sal[1].textContent = n.value;
    $.querySelector(".puntos").innerHTML = Array.from({ length: 100 }, (_, i) => `<i class="${i < r ? "ok" : ""}"></i>`).join("");
    $.querySelector(".puntos").setAttribute("aria-label", `${r} de 100 tareas terminan bien`);
    $.querySelector(".grande").textContent = `${r} de 100`;
    $.querySelector(".exp").textContent = "tareas terminan sin ningún error (círculos llenos).";
  };
  [p, n, c].forEach((x) => x.addEventListener("input", ver));
  ver();
}

// Las tres capacidades que, juntas, permiten robar datos (Willison, 2025).
function trifecta($) {
  const L = [["datos", "Lee datos privados", "Correo, archivos, bases de datos"], ["texto", "Lee textos de terceros", "Páginas web, mensajes, adjuntos"], ["salida", "Puede enviar hacia afuera", "Correo, formularios, abrir enlaces"]];
  $.innerHTML += `<div class="tres">${L.map(([k, t, d]) => `<label><input type="checkbox" name="${k}" checked><span><b>${t}</b><small>${d}</small></span></label>`).join("")}</div>
    <label class="marca"><input type="checkbox" name="ok"><span><b>Una persona autoriza cada envío</b>, y ve el destinatario y el contenido</span></label><div class="fallo" aria-live="polite"></div>`;
  const v = (k) => $.querySelector(`[name=${k}]`).checked, f = $.querySelector(".fallo");
  const ver = () => {
    const [d, t, s, ok] = ["datos", "texto", "salida", "ok"].map(v);
    const [clase, titulo, texto] = d && t && s && !ok ? ["mal", "✕ Robo de datos posible", "Un correo con órdenes escondidas puede hacer que el agente busque un documento privado y lo envíe. No hace falta vulnerar ningún sistema: basta con escribirle."]
      : d && t && s ? ["medio", "! Riesgo reducido, no eliminado", "El envío se detiene hasta que alguien lo apruebe. Funciona mientras esa persona lea de verdad lo que aprueba."]
      : t && s ? ["medio", "! Sin datos privados que robar", "Las órdenes escondidas aún pueden lograr envíos no deseados, por ejemplo mensajes a nombre suyo."]
      : d && t ? ["medio", "! Los datos no salen", "Las órdenes escondidas todavía pueden torcer la respuesta o dañar archivos, si el agente puede escribir."]
      : d && s ? ["medio", "! Nadie externo le da órdenes", "Queda el error propio: que el agente envíe algo a quien no debe."]
      : ["bien", "✓ Combinación de bajo riesgo", "Con una sola capacidad, o ninguna, no hay camino para sacar datos privados. Revise de nuevo cada vez que conecte una herramienta."];
    f.className = `fallo ${clase}`; f.innerHTML = `<b>${titulo}</b><br>${texto}`;
  };
  $.querySelectorAll("input").forEach((x) => x.addEventListener("input", ver));
  ver();
}

// Barras agrupadas con error estándar. {series: [nombre], grupos: [{t, v: [[media, ee]]}]}; la primera serie va destacada.
function barras($, m) {
  const col = ["var(--rio)", "var(--g1)", "var(--g2)"], S = m("series");
  $.innerHTML += `<div class="leyenda">${S.map((s, i) => `<span><i style="background:${col[i]}"></i>${s}</span>`).join("")}</div>` + m("grupos").map((g) => `<div class="grupo"><b>${g.t}</b>${g.v.map(([x, e], i) => `<div class="barra" tabindex="0" title="${S[i]}: ${num(x, 1)} % ± ${num(e, 1)}"><span>${S[i]}</span><div class="pista"><span style="width:${x}%;background:${col[i]}"></span><em style="left:${x - e}%;width:${Math.min(100, x + e) - x + e}%"></em></div><strong>${num(x, 1)}</strong></div>`).join("")}</div>`).join("");
}

function render({ model, el }) {
  const m = (k) => model.get(k), estilo = document.createElement("style"), $ = document.createElement("div");
  estilo.textContent = CSS;
  $.className = "ag";
  $.innerHTML = `<h4>${m("titulo")}</h4>${m("sub") ? `<p class="sub">${m("sub")}</p>` : ""}`;
  el.append(estilo, $);
  ({ flujo, comparar, errores, trifecta, barras })[m("tipo")]($, m);
  if (m("nota")) $.insertAdjacentHTML("beforeend", `<p class="nota">${m("nota")}</p>`);
  const tema = () => $.classList.toggle("oscuro", document.documentElement.classList.contains("dark"));
  tema();
  const obs = new MutationObserver(tema);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
  return () => obs.disconnect();
}
export default { render };
