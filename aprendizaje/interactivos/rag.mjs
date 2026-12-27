// Recorrido de una pregunta en un sistema RAG. Los textos son un ejemplo abreviado sobre la Ley 1523 de 2012.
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
// --- iso.mjs (incrustado) ---
// Dibujo isométrico en SVG (x abajo-derecha, y abajo-izquierda, z arriba; luz arriba a la izquierda) y guion por pasos.
// Regla de color: estructura en neutros; color solo para lo que se mueve o no se ve (datos, instrucciones, errores).
const CSS_ISO = `
.ed{--c1:#f1eee7;--c2:#d6d1c6;--c3:#b0aa9e;--linea:#59606b}
.ed.oscuro{--c1:#4a5665;--c2:#36414e;--c3:#262f3a;--linea:#94a2b3}
.iso-marco{position:relative;background:var(--suave);border:1px solid var(--borde);border-radius:10px}
.iso-marco svg{display:block;width:100%;height:auto}
.iso-marco text{font:600 12px system-ui,sans-serif;fill:var(--texto)}
.iso-marco text.sub2{font-weight:400;font-size:11px;fill:var(--tenue)}
.iso-tele{display:flex;flex-wrap:wrap;gap:4px 16px;margin:8px 0 0;font:12px ui-monospace,Menlo,monospace;color:var(--tenue)}
.iso-tele b{color:var(--texto);font-weight:600}
.iso-frase{margin:8px 0 0;min-height:4.4em;line-height:1.45}
.iso-frase b{color:var(--titulo)}
.iso-pasos button{min-height:32px}
.ed .iso-pasos button.on,.ed .iso-pasos button.on:hover,.ed .iso-pasos button.prim:hover{background:var(--rio);border-color:var(--rio);color:#fff}
.ed.oscuro .iso-pasos button.on,.ed.oscuro .iso-pasos button.on:hover,.ed.oscuro .iso-pasos button.prim,.ed.oscuro .iso-pasos button.prim:hover{color:#0b1520}
@media (max-width:560px){.iso-marco text{font-size:22px}.iso-marco text.sub2{display:none}.iso-pasos button{min-height:44px}}
`;

const NS_ISO = "http://www.w3.org/2000/svg";
function lienzo(svg, U = 22, ox = 0, oy = 0) {
  const C = Math.cos(Math.PI / 6), P = ([x, y, z]) => [ox + (x - y) * C * U, oy + (x + y) * 0.5 * U - z * U];
  const el = (t, a = {}, padre = svg) => { const e = document.createElementNS(NS_ISO, t); for (const k in a) e.setAttribute(k, a[k]); padre.appendChild(e); return e; };
  const pts = (l) => l.map((p) => P(p).map((v) => v.toFixed(1)).join(",")).join(" ");
  const grupo = (padre = svg, a = {}) => el("g", a, padre);
  const caras = ["var(--c1)", "var(--c2)", "var(--c3)"];
  const cara = (l, fill, g, a = {}) => el("polygon", { points: pts(l), fill, stroke: "var(--linea)", "stroke-width": .8, "stroke-linejoin": "round", ...a }, g);
  function caja(x, y, z, w, d, h, g = svg, cols = caras, a = {}) {
    const q = grupo(g);
    cara([[x, y + d, z], [x + w, y + d, z], [x + w, y + d, z + h], [x, y + d, z + h]], cols[1], q, a);
    cara([[x + w, y, z], [x + w, y + d, z], [x + w, y + d, z + h], [x + w, y, z + h]], cols[2], q, a);
    cara([[x, y, z + h], [x + w, y, z + h], [x + w, y + d, z + h], [x, y + d, z + h]], cols[0], q, a);
    return q;
  }
  const ruta = (l, g = svg, a = {}) => el("polyline", { points: pts(l), fill: "none", stroke: "var(--borde)", "stroke-width": 2, "stroke-dasharray": "4 4", ...a }, g);
  function rotulo(p, texto, sub, g = svg, ancla = "middle") {
    const [x, y] = P(p), q = grupo(g);
    el("text", { x, y, "text-anchor": ancla }, q).textContent = texto;
    if (sub) el("text", { x, y: y + 14, "text-anchor": ancla, class: "sub2" }, q).textContent = sub;
    return q;
  }
  // Punto a lo largo de una ruta 3D, t en [0, 1], a velocidad constante
  function punto(l, t) {
    const L = l.slice(1).map((p, i) => Math.hypot(...p.map((v, k) => v - l[i][k]))), T = L.reduce((a, b) => a + b, 0);
    let r = Math.max(0, Math.min(1, t)) * T, i = 0;
    while (i < L.length - 1 && r > L[i]) r -= L[i++];
    const u = L[i] ? r / L[i] : 0;
    return l[i].map((v, k) => v + (l[i + 1][k] - v) * u);
  }
  return { P, el, grupo, caja, cara, ruta, rotulo, punto };
}

// Guion: pasos = [{boton, frase, seg}]. cuadro(paso, t, reloj) dibuja; t va de 0 a 1 dentro del paso.
// Un solo estado (paso, t) mueve la animación, la telemetría y los textos.
function guion({ $, pasos, cuadro, caja }) {
  const dock = $(".iso-pasos"), frase = $(".iso-frase");
  dock.innerHTML = `<button class="prim" data-play>▶ Reproducir</button>` + pasos.map((p, i) => `<button data-i="${i}">${i ? i + ". " : ""}${p.boton}</button>`).join("");
  frase.setAttribute("aria-live", "polite");
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let i = 0, ini = null, auto = false, raf = 0, visible = true, vivo = true;
  const pinta = () => {
    dock.querySelectorAll("[data-i]").forEach((b) => { b.classList.toggle("on", +b.dataset.i === i); b.setAttribute("aria-pressed", +b.dataset.i === i); });
    dock.querySelector("[data-play]").textContent = auto ? "❚❚ Pausar" : "▶ Reproducir";
    frase.innerHTML = pasos[i].frase;
  };
  const ir = (n) => { i = n; ini = null; pinta(); if (quieto) cuadro(i, 1, 0); };
  function ciclo(ahora) {
    if (!vivo) return;
    raf = requestAnimationFrame(ciclo);
    if (!visible) { ini = null; return; }
    if (ini === null) ini = ahora;
    const t = (ahora - ini) / 1000 / (pasos[i].seg || 4);
    if (t >= 1 && auto) { if (i < pasos.length - 1) ir(i + 1); else { auto = false; pinta(); } return; }
    if (t >= 1.15 && !auto) { ini = ahora; return; }             // en pausa, el paso se repite en bucle
    cuadro(i, Math.min(1, t), ahora / 1000);
  }
  dock.onclick = (ev) => {
    const b = ev.target.closest("button"); if (!b) return;
    if ("play" in b.dataset) { auto = !auto; if (auto) ir(i >= pasos.length - 1 ? 0 : i); else pinta(); if (quieto && auto) { auto = false; ir((i + 1) % pasos.length); } }
    else { auto = false; ir(+b.dataset.i); }
  };
  const obs = new IntersectionObserver((l) => { visible = l[0].isIntersecting; });
  obs.observe(caja);
  ir(0);
  if (!quieto) raf = requestAnimationFrame(ciclo);
  return () => { vivo = false; cancelAnimationFrame(raf); obs.disconnect(); };
}
// Tres caras de un color: arriba el tono pleno, los lados más oscuros
const tono = (c) => [`var(${c})`, `color-mix(in srgb, var(${c}) 82%, #000)`, `color-mix(in srgb, var(${c}) 66%, #000)`];
const suave = (t) => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
const tramo = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
const MARCO = (vb, desc) => `<div class="iso-marco"><svg viewBox="${vb}" role="img" aria-label="${desc}"></svg></div><div class="iso-tele"></div><p class="iso-frase"></p><div class="ctrl iso-pasos"></div>`;
// --- fin de iso.mjs ---

const PASOS = [
  { boton: "Vista general", seg: 5, frase: "<b>Buscar primero, escribir después.</b> El modelo no contesta de memoria: recibe los fragmentos de la ley que encontró un buscador." },
  { boton: "Segmentar", seg: 4, txt: "Ley 1523 → un fragmento por artículo:\n[art. 1] …  [art. 2] …  [art. 3] …  [art. 4, parte 1] …", dato: "se hace una sola vez", frase: "<b>La ley se parte en fragmentos</b> que se puedan buscar y citar. Aquí, un artículo cada uno." },
  { boton: "Preguntar", seg: 4, txt: "¿Quién responde por la gestión del riesgo en un municipio?", dato: "llega la pregunta", frase: "<b>La pregunta va al buscador,</b> no al modelo. Puede buscar por palabras, por significado o de las dos formas." },
  { boton: "Recuperar", seg: 4, txt: "Los más parecidos:\n1. [art. 14]   2. [art. 12]   3. [art. 13]", dato: "3 fragmentos elegidos", frase: "<b>El buscador devuelve pocos fragmentos.</b> Si el artículo correcto no está entre ellos, lo que sigue no puede salir bien: por eso se mide aparte." },
  { boton: "Redactar", seg: 4, txt: "Instrucciones + pregunta + 3 fragmentos  →  modelo", dato: "contexto pequeño", frase: "<b>El modelo recibe la pregunta junto con los fragmentos</b> y la orden de usar solo eso, citar el artículo y admitir si no alcanza." },
  { boton: "Verificar", seg: 4, txt: "«El alcalde … [art. 14]»\n¿existe el artículo 14 entre los fragmentos?  sí", dato: "respuesta con cita", frase: "<b>La respuesta trae su cita</b> y un programa comprueba que ese artículo exista. Que la ley diga eso lo confirma una persona." },
];
const AZ = tono("--rio"), NA = tono("--tierra");
const CSS = CSS_ISO + `.rg-txt{min-height:4.2em;margin-top:8px}`;

function render({ model, el }) {
  const { caja, $, fin } = montar(el, CSS, `<h4>${leer(model)("titulo", "El recorrido de una pregunta con RAG")}</h4>
    <p class="sub">Esquema con un ejemplo abreviado. Azul: lo que viaja. Naranja: los fragmentos elegidos.</p>` + MARCO("20 20 660 325", "Esquema isométrico: documentos, índice de fragmentos, modelo y respuesta").replace('<div class="iso-tele">', '<div class="consola rg-txt"></div><div class="iso-tele">'));
  const k = lienzo($("svg"), 21, 350, 130);
  const D = [-8, 3], I = [-2.5, -1.5], Mo = [3.5, -7], R = [8, 1], c = (p, z = 1.4, a = 1.5) => [p[0] + a, p[1] + a, z];
  k.ruta([c(D, 0), c(I, 0, 2)]); k.ruta([c(I, 0, 2), c(Mo, 0)]); k.ruta([c(Mo, 0), c(R, 0)]);
  k.caja(...D, 0, 3, 3, .3); [0, 1, 2, 3].forEach((i) => k.caja(D[0] + .5, D[1] + .5, .3 + i * .4, 2, 2, .3));
  k.caja(...Mo, 0, 3, 3, .3); k.caja(Mo[0] + .5, Mo[1] + .5, .3, 2, 2, 1.8); const luz = k.grupo(); k.caja(Mo[0] + .9, Mo[1] + .9, 2.1, 1.2, 1.2, .3, luz, AZ);
  k.caja(...I, 0, 4, 4, .3); const fr = [], sel = [6, 9, 11];
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const g = k.grupo(), n = i * 4 + j; k.caja(I[0] + .25 + i * .92, I[1] + .25 + j * .92, .3, .7, .7, .5, g); let o = null; if (sel.includes(n)) { o = k.grupo(g); k.caja(I[0] + .25 + i * .92, I[1] + .25 + j * .92, .3, .7, .7, .9, o, NA); } fr.push([g, o]); }
  k.caja(...R, 0, 3, 3, .3); const re = k.grupo(); k.caja(R[0] + .5, R[1] + .5, .3, 2, 2, .3, re, AZ);
  k.rotulo([D[0] + 3.2, D[1] + 3.2, -1], "Documentos", "el texto de la ley"); k.rotulo([I[0] + 4.2, I[1] + 4.2, -1], "Índice", "fragmentos con su número"); k.rotulo([Mo[0] + 3.2, Mo[1] + 3.2, -1], "Modelo", "redacta con lo que recibe"); k.rotulo([R[0] + 3.2, R[1] + 3.2, -1], "Respuesta", "con cita comprobable");
  const pq = k.grupo(); k.caja(-.4, -.4, 0, .8, .8, .5, pq, AZ, { stroke: "var(--fondo)" });
  const tr = k.grupo(); [-.9, 0, .9].forEach((d) => k.caja(d - .35, -.35, 0, .7, .7, .5, tr, NA, { stroke: "var(--fondo)" }));
  const o = k.P([0, 0, 0]), pon = (g, ruta, t) => { const q = k.P(k.punto(ruta, suave(t))); g.setAttribute("transform", `translate(${q[0] - o[0]} ${q[1] - o[1]})`); };
  const cuadro = (p, t) => {
    const a = Math.min(1, t * 1.4);
    pq.setAttribute("opacity", [1, 2, 5].includes(p) ? 1 : 0); tr.setAttribute("opacity", p === 4 && a < 1 ? 1 : 0);
    if (p === 1) pon(pq, [c(D, 2.2), c(I, 1.6, 2)], a);
    if (p === 2) pon(pq, [[I[0] + 2, I[1] + 8, 1.6], c(I, 1.6, 2)], a);
    if (p === 4) pon(tr, [c(I, 1.8, 2), c(Mo, 2.2)], a);
    if (p === 5) pon(pq, [c(Mo, 2.4), c(R, 1)], a);
    fr.forEach(([g, s], i) => { g.setAttribute("opacity", p !== 1 || i / 16 < a ? 1 : .12); if (s) s.setAttribute("opacity", (p === 3 && a > .3) || p === 4 || p === 5 ? 1 : 0); });
    luz.setAttribute("opacity", p === 4 && a >= 1 ? .35 + .65 * Math.abs(Math.sin(t * 9)) : .15); re.setAttribute("opacity", p === 5 && a >= 1 ? 1 : 0);
    $(".iso-tele").innerHTML = `<span>paso: <b>${p || "—"}</b></span><span><b>${PASOS[p].dato || "—"}</b></span>`;
    if ($(".rg-txt").dataset.p !== String(p)) { $(".rg-txt").dataset.p = p; $(".rg-txt").textContent = PASOS[p].txt || "Elija un paso para ver qué viaja."; }
  };
  const parar = guion({ $, pasos: PASOS, cuadro, caja });
  return () => { parar(); fin(); };
}
export default { render };
