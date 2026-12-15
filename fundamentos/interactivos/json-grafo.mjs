// Grafo JSON interactivo (al estilo de JSON Crack) para el libro «Herramientas de ciencia de datos».
// Módulo ESM para la directiva {anywidget} de MyST; en Colab se carga con interactivos.py.
// Izquierda: editor de JSON con validación en vivo. Derecha: el documento como grafo de nodos.
// Clic en una fila o nodo: muestra la ruta para leer ese valor en Python.

const EJEMPLOS = {
  "Registro de emergencia": {
    evento: "Inundación",
    fecha: "2025-04-12",
    municipio: { nombre: "Montería", divipola: "23001", departamento: "Córdoba" },
    afectados: { personas: 1520, familias: 410, viviendas_averiadas: 96 },
    apoyos: ["kits de alimentos", "agua potable", "colchonetas"],
    coordenadas: [-75.881, 8.748],
    declarada_calamidad: true,
    observaciones: null,
  },
  "Lista de registros": [
    { evento: "Inundación", municipio: "Montería", personas: 1520 },
    { evento: "Vendaval", municipio: "Riohacha", personas: 85 },
    { evento: "Incendio forestal", municipio: "Neiva", personas: 0 },
  ],
  "GeoJSON (un punto)": {
    type: "Feature",
    geometry: { type: "Point", coordinates: [-75.881, 8.748] },
    properties: { nombre: "Montería", color: "#1a6fa3" },
  },
  "Frutas (JSON Crack)": [
    { frutas: { nombre: ["Manzana", "Banano", "Naranja"], color: ["#FF0000", "#FFFF00", "#FFA500"] } },
  ],
};

const CSS = `
.jg{--fondo:#1b1d21;--panel:#232529;--borde:#3a3d44;--texto:#d6d9de;--tenue:#8a9099;--clave:#5fb3f5;
  --cad:#f0a060;--num:#7ed49a;--bool:#c99cf5;--nulo:#9aa0a8;--acento:#3d8bfd;
  font:13px/1.4 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:var(--texto);background:var(--fondo);
  border:1px solid var(--borde);border-radius:10px;overflow:hidden;margin:1rem 0}
.jg *{box-sizing:border-box}
.jg-barra{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 10px;background:var(--panel);border-bottom:1px solid var(--borde)}
.jg-barra b{font-family:system-ui,sans-serif;letter-spacing:.04em;margin-right:6px}
.jg button{font:12px system-ui,sans-serif;color:var(--texto);background:#2e3137;border:1px solid var(--borde);border-radius:6px;padding:4px 9px;cursor:pointer}
.jg button:hover{border-color:var(--acento)}
.jg button.on{background:var(--acento);border-color:var(--acento);color:#fff}
.jg-esp{flex:1}
.jg-cuerpo{display:grid;grid-template-columns:minmax(200px,30%) 1fr;height:520px}
@media (max-width:760px){.jg-cuerpo{grid-template-columns:1fr;grid-template-rows:200px 380px;height:auto}}
.jg-editor{display:flex;flex-direction:column;border-right:1px solid var(--borde);min-height:0}
.jg-estado{padding:5px 10px;font:12px system-ui,sans-serif;border-bottom:1px solid var(--borde);color:var(--num)}
.jg-estado.mal{color:#ff7b72}
.jg textarea{flex:1;width:100%;resize:none;border:0;outline:0;padding:10px;background:var(--fondo);color:var(--texto);
  font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;tab-size:2;white-space:pre}
.jg-lienzo{position:relative;min-height:0;overflow:hidden;cursor:grab;
  background-color:var(--fondo);background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:24px 24px}
.jg-lienzo.arrastre{cursor:grabbing}
.jg svg{width:100%;height:100%;display:block;user-select:none}
.jg-zoom{position:absolute;right:10px;bottom:10px;display:flex;gap:4px}
.jg-ruta{padding:7px 10px;border-top:1px solid var(--borde);background:var(--panel);min-height:34px;white-space:nowrap;overflow-x:auto}
.jg-ruta .t{color:var(--tenue);font-family:system-ui,sans-serif}
.jg-ruta code{color:var(--cad)}
.jg .nodo rect.caja{fill:#26292e;stroke:#4a4e57;stroke-width:1}
.jg .nodo.sel rect.caja{stroke:var(--acento);stroke-width:2}
.jg .fila{cursor:pointer}
.jg .fila:hover rect.fondo{fill:#ffffff0d}
.jg .fila.sel rect.fondo{fill:#3d8bfd26}
.jg .sep{stroke:#3a3d44}
.jg .arista{fill:none;stroke:#5b6170;stroke-width:1.3}
.jg .arista.sel{stroke:var(--acento);stroke-width:2}
.jg .etq{fill:var(--tenue);font-size:11.5px}
.jg .btn-pleg{cursor:pointer}
.jg .btn-pleg rect{fill:#3a3d44}
.jg .btn-pleg text{fill:var(--texto);font-size:11px}
`;

const FUENTE = "12.5px ui-monospace, SFMono-Regular, Menlo, Consolas, monospace";
const ALTO_FILA = 26, PAD = 12, SEP_X = 115, SEP_Y = 16;
const esPrim = (v) => v === null || typeof v !== "object";
const ns = "http://www.w3.org/2000/svg";

function el(tag, attrs = {}, padre) {
  const e = document.createElementNS(ns, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (padre) padre.appendChild(e);
  return e;
}

function render({ model, el: raiz }) {
  const get = (k) => { try { return model.get(k); } catch { return undefined; } };
  const titulo = get("titulo") ?? "Visor de JSON";
  const ejemplos = get("ejemplos") ?? EJEMPLOS;
  let inicial = get("json") ?? ejemplos[get("ejemplo") ?? Object.keys(ejemplos)[0]];
  const nombreVar = get("variable") ?? "datos";

  const estilo = document.createElement("style");
  estilo.textContent = CSS;
  const caja = document.createElement("div");
  caja.className = "jg";
  caja.innerHTML = `
    <div class="jg-barra"><b>${titulo}</b><span class="jg-ejemplos"></span><span class="jg-esp"></span>
      <button data-a="formato" title="Ordena la sangría del texto">Formatear</button>
      <button data-a="plegar" title="Pliega todo menos la raíz">Plegar todo</button>
      <button data-a="desplegar">Desplegar todo</button></div>
    <div class="jg-cuerpo">
      <div class="jg-editor"><div class="jg-estado">✓ JSON válido</div><textarea spellcheck="false"></textarea></div>
      <div class="jg-lienzo"><svg><g class="vista"></g></svg>
        <div class="jg-zoom"><button data-a="menos">−</button><button data-a="ajustar">Ajustar</button><button data-a="mas">+</button></div></div>
    </div>
    <div class="jg-ruta"><span class="t">Haga clic en una fila o un nodo para ver cómo leer ese valor en Python. Arrastre para mover; Ctrl/⌘ + rueda para acercar.</span></div>`;
  raiz.append(estilo, caja);

  const ta = caja.querySelector("textarea");
  const estado = caja.querySelector(".jg-estado");
  const lienzo = caja.querySelector(".jg-lienzo");
  const svg = caja.querySelector("svg");
  const vista = caja.querySelector(".vista");
  const rutaEl = caja.querySelector(".jg-ruta");
  const medidor = document.createElement("canvas").getContext("2d");
  medidor.font = FUENTE;
  const ancho = (t) => medidor.measureText(t).width;

  // Botones de ejemplos
  const cajaEj = caja.querySelector(".jg-ejemplos");
  for (const nombre of Object.keys(ejemplos)) {
    const b = document.createElement("button");
    b.textContent = nombre;
    b.onclick = () => { ta.value = JSON.stringify(ejemplos[nombre], null, 2); plegados.clear(); actualizar(true); marcarEj(); };
    cajaEj.appendChild(b);
  }
  const marcarEj = () => {
    let actual; try { actual = JSON.stringify(JSON.parse(ta.value)); } catch { actual = null; }
    cajaEj.querySelectorAll("button").forEach((b) => b.classList.toggle("on", JSON.stringify(ejemplos[b.textContent]) === actual));
  };

  // ---- Modelo del grafo -------------------------------------------------
  const plegados = new Set();
  let seleccion = null;
  let datos = null;

  const rutaPy = (pasos) => nombreVar + pasos.map((p) => (typeof p === "number" ? `[${p}]` : `[${JSON.stringify(p)}]`)).join("");
  const tipoPy = (v) => v === null ? "None" : Array.isArray(v) ? `list (${v.length} elementos)` :
    typeof v === "object" ? `dict (${Object.keys(v).length} claves)` : typeof v === "string" ? "str" :
    typeof v === "boolean" ? "bool" : Number.isInteger(v) ? "int" : "float";
  const resumen = (v) => Array.isArray(v) ? `[${v.length} elementos]` : `{${Object.keys(v).length} claves}`;
  const textoValor = (v) => typeof v === "string" ? JSON.stringify(v) : String(v);
  const colorValor = (v) => v === null ? "var(--nulo)" : typeof v === "string" ? "var(--cad)" : typeof v === "number" ? "var(--num)" : "var(--bool)";

  // Convierte el JSON en nodos. Un objeto es un nodo con una fila por clave; las claves con objetos o
  // listas apuntan a nodos hijos. Los elementos de una lista cuelgan de la fila de la lista.
  function construir(valor, pasos) {
    const nodo = { pasos, valor, filas: [], hijos: [] };
    if (esPrim(valor)) { nodo.hoja = true; return nodo; }
    if (Array.isArray(valor)) {
      nodo.filas.push({ texto: resumen(valor), pasos, valor, complejo: true });
      colgar(nodo, 0, valor, pasos, "");
    } else {
      Object.entries(valor).forEach(([k, v], i) => {
        const p = [...pasos, k];
        nodo.filas.push({ clave: k, valor: v, pasos: p, complejo: !esPrim(v) });
        if (!esPrim(v)) colgar(nodo, i, v, p, k);
      });
    }
    return nodo;
  }
  function colgar(nodo, fila, v, pasos, clave) {
    if (plegados.has(JSON.stringify(pasos))) return;
    if (Array.isArray(v)) {
      v.forEach((e, i) => nodo.hijos.push({ fila, etiqueta: `${clave}[${i}]`, nodo: construir(e, [...pasos, i]) }));
    } else {
      nodo.hijos.push({ fila, etiqueta: clave, nodo: construir(v, pasos) });
    }
  }

  function medir(n) {
    if (n.hoja) {
      const t = textoValor(n.valor);
      n.w = Math.max(60, ancho(t) + PAD * 2 + (/^#[0-9a-f]{6}$/i.test(n.valor) ? 18 : 0));
      n.h = 34;
    } else {
      n.w = Math.max(90, ...n.filas.map((f) => ancho(f.clave !== undefined ?
        `${f.clave}: ${f.complejo ? resumen(f.valor) : textoValor(f.valor)}` : f.texto) + PAD * 2 + (f.complejo ? 20 : 0)));
      n.h = n.filas.length * ALTO_FILA;
    }
    n.hijos.forEach((h) => medir(h.nodo));
    const suma = n.hijos.reduce((s, h) => s + h.nodo.sub, 0) + SEP_Y * Math.max(0, n.hijos.length - 1);
    n.sub = Math.max(n.h, suma);
  }
  function anchoNivel(n, d, maxW) {
    maxW[d] = Math.max(maxW[d] ?? 0, n.w);
    n.hijos.forEach((h) => anchoNivel(h.nodo, d + 1, maxW));
    return maxW;
  }
  function ubicar(n, d, y, xs) {
    n.x = xs[d];
    n.y = y + (n.sub - n.h) / 2;
    const suma = n.hijos.reduce((s, h) => s + h.nodo.sub, 0) + SEP_Y * Math.max(0, n.hijos.length - 1);
    let yy = y + (n.sub - suma) / 2;
    for (const h of n.hijos) { ubicar(h.nodo, d + 1, yy, xs); yy += h.nodo.sub + SEP_Y; }
  }

  // ---- Dibujo ------------------------------------------------------------
  function seleccionar(pasos, valor) {
    seleccion = JSON.stringify(pasos);
    const ruta = rutaPy(pasos);
    const muestra = esPrim(valor) ? textoValor(valor) : resumen(valor);
    rutaEl.innerHTML = `<span class="t">Python:</span> <code></code> <span class="t">→</span> <span class="v"></span> <span class="t">· tipo:</span> <span class="tp"></span>`;
    rutaEl.querySelector("code").textContent = ruta;
    rutaEl.querySelector(".v").textContent = muestra;
    rutaEl.querySelector(".v").style.color = esPrim(valor) ? colorValor(valor) : "var(--clave)";
    rutaEl.querySelector(".tp").textContent = tipoPy(valor);
    dibujar(false);
  }

  function dibujarNodo(n, g) {
    const gn = el("g", { class: "nodo", transform: `translate(${n.x},${n.y})` }, g);
    const sel = seleccion === JSON.stringify(n.pasos);
    if (n.hoja) {
      if (sel) gn.classList.add("sel");
      el("rect", { class: "caja", width: n.w, height: n.h, rx: 6 }, gn);
      const fila = el("g", { class: "fila" + (sel ? " sel" : "") }, gn);
      el("rect", { class: "fondo", width: n.w, height: n.h, rx: 6, fill: "transparent" }, fila);
      let x = PAD;
      if (/^#[0-9a-f]{6}$/i.test(n.valor)) { el("rect", { x, y: 11, width: 12, height: 12, rx: 2, fill: n.valor }, fila); x += 18; }
      const t = el("text", { x, y: 21.5, fill: colorValor(n.valor) }, fila);
      t.textContent = typeof n.valor === "string" ? n.valor : String(n.valor);
      fila.onclick = (e) => { e.stopPropagation(); seleccionar(n.pasos, n.valor); };
      return;
    }
    el("rect", { class: "caja", width: n.w, height: n.h, rx: 6 }, gn);
    n.filas.forEach((f, i) => {
      const y = i * ALTO_FILA;
      const fsel = seleccion === JSON.stringify(f.pasos);
      const fila = el("g", { class: "fila" + (fsel ? " sel" : ""), transform: `translate(0,${y})` }, gn);
      el("rect", { class: "fondo", width: n.w, height: ALTO_FILA, fill: "transparent", rx: i === 0 ? 6 : 0 }, fila);
      if (i > 0) el("line", { class: "sep", x1: 0, x2: n.w, y1: 0, y2: 0 }, fila);
      let x = PAD;
      if (f.complejo) {
        const clave = JSON.stringify(f.pasos);
        const pl = el("g", { class: "btn-pleg", transform: `translate(${x - 4},6)` }, fila);
        el("rect", { width: 14, height: 14, rx: 3 }, pl);
        const tt = el("text", { x: 3.5, y: 11 }, pl);
        tt.textContent = plegados.has(clave) ? "+" : "−";
        pl.onclick = (e) => { e.stopPropagation(); plegados.has(clave) ? plegados.delete(clave) : plegados.add(clave); actualizar(false); };
        x += 18;
      }
      const t = el("text", { x, y: 17.5 }, fila);
      if (f.clave !== undefined) {
        const k = el("tspan", { fill: "var(--clave)" }, t);
        k.textContent = f.clave + ": ";
        const v = el("tspan", { fill: f.complejo ? "var(--texto)" : colorValor(f.valor) }, t);
        v.textContent = f.complejo ? resumen(f.valor) : textoValor(f.valor);
      } else {
        t.setAttribute("fill", "var(--texto)");
        t.textContent = f.texto;
      }
      fila.onclick = (e) => { e.stopPropagation(); seleccionar(f.pasos, f.valor); };
    });
  }

  function dibujarAristas(n, g) {
    for (const h of n.hijos) {
      const x1 = n.x + n.w, y1 = n.y + h.fila * ALTO_FILA + ALTO_FILA / 2;
      const x2 = h.nodo.x, y2 = h.nodo.y + h.nodo.h / 2;
      const c = (x2 - x1) / 2;
      const sel = seleccion && seleccion.startsWith(JSON.stringify(h.nodo.pasos).slice(0, -1));
      el("path", { class: "arista" + (sel ? " sel" : ""), d: `M${x1},${y1} C${x1 + c},${y1} ${x2 - c},${y2} ${x2},${y2}` }, g);
      const t = el("text", { class: "etq", x: x1 + (x2 - x1) * 0.62, y: y2 - 6, "text-anchor": "middle" }, g);
      t.textContent = h.etiqueta;
      dibujarAristas(h.nodo, g);
    }
  }
  function cadaNodo(n, f) { f(n); n.hijos.forEach((h) => cadaNodo(h.nodo, f)); }

  let arbol = null, tam = { w: 0, h: 0 };
  let tx = 20, ty = 20, esc = 1;
  const aplicar = () => vista.setAttribute("transform", `translate(${tx},${ty}) scale(${esc})`);

  function dibujar(reajustar) {
    if (datos === undefined) return;
    arbol = construir(datos, []);
    medir(arbol);
    const maxW = anchoNivel(arbol, 0, []);
    const xs = [0];
    for (let d = 1; d < maxW.length; d++) xs[d] = xs[d - 1] + maxW[d - 1] + SEP_X;
    ubicar(arbol, 0, 0, xs);
    tam = { w: xs[xs.length - 1] + maxW[maxW.length - 1], h: arbol.sub };
    vista.replaceChildren();
    const ga = el("g", {}, vista), gn = el("g", {}, vista);
    dibujarAristas(arbol, ga);
    cadaNodo(arbol, (n) => dibujarNodo(n, gn));
    if (reajustar) ajustar();
    else aplicar();
  }
  function ajustar(completo = false) {
    const r = lienzo.getBoundingClientRect();
    if (!r.width) { aplicar(); return; }
    // Encaja el grafo, pero sin bajar de una escala legible: si no cabe, se recorre arrastrando.
    esc = Math.max(completo ? 0.05 : 0.6, Math.min(1.4, (r.width - 40) / tam.w, (r.height - 40) / tam.h));
    tx = tam.w * esc > r.width - 40 ? 20 : (r.width - tam.w * esc) / 2;
    ty = tam.h * esc > r.height - 40 ? 20 : (r.height - tam.h * esc) / 2;
    aplicar();
  }

  function actualizar(reajustar) {
    try {
      datos = JSON.parse(ta.value);
      estado.textContent = "✓ JSON válido · se actualiza mientras escribe";
      estado.classList.remove("mal");
      dibujar(reajustar);
    } catch (e) {
      estado.textContent = "✗ JSON inválido: " + e.message.replace(/^JSON\.parse: /, "");
      estado.classList.add("mal");
    }
    marcarEj();
  }

  // ---- Interacción ---------------------------------------------------------
  let espera;
  ta.addEventListener("input", () => { clearTimeout(espera); espera = setTimeout(() => actualizar(true), 250); });
  ta.addEventListener("keydown", (e) => {
    if (e.key === "Tab") {
      e.preventDefault();
      const i = ta.selectionStart;
      ta.setRangeText("  ", i, ta.selectionEnd, "end");
    }
  });
  caja.querySelectorAll("[data-a]").forEach((b) => b.addEventListener("click", () => {
    const a = b.dataset.a;
    const r = lienzo.getBoundingClientRect();
    const zoom = (f) => { const cx = r.width / 2, cy = r.height / 2; tx = cx - (cx - tx) * f; ty = cy - (cy - ty) * f; esc *= f; aplicar(); };
    if (a === "mas") zoom(1.2);
    if (a === "menos") zoom(1 / 1.2);
    if (a === "ajustar") ajustar(true);   // el botón muestra todo, aunque quede pequeño
    if (a === "formato") { try { ta.value = JSON.stringify(JSON.parse(ta.value), null, 2); } catch {} }
    if (a === "desplegar") { plegados.clear(); actualizar(true); }
    if (a === "plegar") {
      plegados.clear();
      (function rec(v, pasos) {
        if (esPrim(v)) return;
        Object.entries(v).forEach(([k, x]) => {
          const p = [...pasos, Array.isArray(v) ? Number(k) : k];
          if (!esPrim(x) && pasos.length + 1 >= 1) plegados.add(JSON.stringify(p));
          rec(x, p);
        });
      })(datos, []);
      if (Array.isArray(datos)) plegados.delete("[]");
      actualizar(true);
    }
  }));

  let arrastre = null;
  lienzo.addEventListener("pointerdown", (e) => {
    if (e.target.closest(".jg-zoom")) return;
    arrastre = { x: e.clientX, y: e.clientY, tx, ty };
    lienzo.classList.add("arrastre");
  });
  window.addEventListener("pointermove", (e) => {
    if (!arrastre) return;
    tx = arrastre.tx + e.clientX - arrastre.x;
    ty = arrastre.ty + e.clientY - arrastre.y;
    aplicar();
  });
  window.addEventListener("pointerup", () => { arrastre = null; lienzo.classList.remove("arrastre"); });
  lienzo.addEventListener("wheel", (e) => {
    if (!(e.ctrlKey || e.metaKey)) return;   // sin Ctrl/⌘ la rueda desplaza la página
    e.preventDefault();
    const r = lienzo.getBoundingClientRect();
    const f = Math.exp(-e.deltaY * 0.002), cx = e.clientX - r.left, cy = e.clientY - r.top;
    tx = cx - (cx - tx) * f; ty = cy - (cy - ty) * f; esc *= f; aplicar();
  }, { passive: false });

  ta.value = JSON.stringify(inicial, null, 2);
  actualizar(true);
  const ro = new ResizeObserver(() => ajustar());
  ro.observe(lienzo);
  return () => ro.disconnect();
}

export default { render };
