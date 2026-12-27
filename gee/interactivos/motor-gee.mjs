// Cómo trabaja Google Earth Engine: el computador envía una receta, los servidores calculan por teselas y vuelve solo el resultado.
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
  { boton: "Vista general", seg: 5, frase: "<b>Dos lugares.</b> A la izquierda, su computador. A la derecha, los servidores de Google con el catálogo de imágenes. Las imágenes nunca se descargan completas." },
  { boton: "Escribir", seg: 5, frase: "<b>Escribir la receta.</b> Cada línea (<code>filterDate</code>, <code>map</code>, <code>median</code>) agrega un paso a una lista de instrucciones. Todavía no se calcula nada." },
  { boton: "Enviar", seg: 4, frase: "<b>Pedir un resultado.</b> Al llamar <code>getInfo()</code>, mostrar un mapa o exportar, la receta viaja al servidor. Son unos pocos kilobytes de texto." },
  { boton: "Calcular", seg: 6, frase: "<b>Calcular por teselas.</b> El servidor lee solo las imágenes y las teselas necesarias, y las reparte entre muchas máquinas a la vez." },
  { boton: "Recibir", seg: 4, frase: "<b>Recibir solo el resultado.</b> Vuelve un número, una tabla o un mapa ya calculado. Lo pesado se quedó en la nube." },
];
const TELE = [["—", "—"], ["instrucciones", "en su computador"], ["instrucciones", "en camino →"], ["imágenes", "en el servidor"], ["resultado", "← de vuelta"]];

function render({ model, el }) {
  const { caja, $, fin } = montar(el, CSS_ISO, `<h4>${leer(model)("titulo", "Cómo trabaja Google Earth Engine")}</h4>
    <p class="sub">Esquema. Azul: instrucciones y resultados. Naranja: teselas en cálculo.</p>` + MARCO("0 18 720 312", "Esquema isométrico: un computador envía instrucciones a los servidores de Earth Engine y recibe un resultado pequeño"));
  const svg = $("svg"), k = lienzo(svg, 22, 300, 120);
  // suelo y ruta
  const ida = [[-1.5, 6.6, .3], [6.4, -1.2, .3]], vuelta = [[6.9, -.4, .3], [-1, 7.4, .3]];
  k.ruta(ida); k.ruta(vuelta);
  // computador
  const pc = k.grupo();
  k.caja(-5.5, 6, 0, 4, 3, .3, pc);
  k.cara([[-5.5, 6, .3], [-1.5, 6, .3], [-1.5, 6, 3.1], [-5.5, 6, 3.1]], "var(--c2)", pc);
  k.cara([[-5.2, 6, .6], [-1.8, 6, .6], [-1.8, 6, 2.8], [-5.2, 6, 2.8]], "var(--fondo)", pc);
  const lineas = [0, 1, 2, 3].map((i) => k.ruta([[-4.9, 6, 2.45 - i * .5], [-4.9 + [2.2, 2.7, 1.8, 2.4][i], 6, 2.45 - i * .5]], pc, { stroke: "var(--rio)", "stroke-width": 4, "stroke-dasharray": "none", "stroke-linecap": "round" }));
  const mapaPc = k.cara([[-5, 6, .75], [-2, 6, .75], [-2, 6, 2.65], [-5, 6, 2.65]], "var(--rio)", pc);
  k.rotulo([-1.6, 9.6, -1.6], "Su computador", "Python o editor de código");
  // servidores: pila de imágenes (catálogo) y teselas
  const sv = k.grupo();
  for (let i = 0; i < 6; i++) k.caja(9, -8.5, i * .5, 4, 4, .22, sv);
  k.rotulo([11, -6.5, 5.6], "Catálogo", "imágenes de satélite");
  k.caja(6.4, -3.4, 0, 5, 5, .3, sv);
  const teselas = [];
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) teselas.push([x, y, k.grupo(sv)]);
  k.rotulo([11.2, 1.4, -1.1], "Servidores", "cálculo en paralelo");
  const flujo = [0, 1, 2, 3, 4].map(() => k.el("circle", { r: 4, fill: "var(--tierra)", opacity: 0 }));
  // paquete viajero
  const paquete = k.grupo(); k.caja(0, 0, 0, .9, .9, .5, paquete, tono("--rio"), { stroke: "var(--fondo)" });
  const o = k.P([0, 0, 0]);
  const mover = (p) => { const [x, y] = k.P(p); paquete.setAttribute("transform", `translate(${x - o[0]} ${y - o[1]})`); };
  const dibujaTesela = (g, x, y, h, on) => { g.innerHTML = ""; k.caja(6.6 + x * 1.18, -3.2 + y * 1.18, .3, 1.02, 1.02, h, g, on ? tono("--tierra") : undefined); };
  const alCat = [[11, -5, 1.5], [9, -1, 1]];

  const cuadro = (p, t) => {
    lineas.forEach((l, i) => l.setAttribute("opacity", p === 4 && t > .75 ? 0 : p === 0 ? .25 : p === 1 ? (t * 4.6 > i + .3 ? 1 : .08) : 1));
    mapaPc.setAttribute("opacity", p === 4 ? suave(tramo(t, .75, 1)) : 0);
    paquete.setAttribute("opacity", (p === 2) || (p === 4 && t < .8) ? 1 : 0);
    if (p === 2) mover(k.punto(ida, suave(t)));
    if (p === 4) mover(k.punto(vuelta, suave(t / .8)));
    let hechas = 0;
    teselas.forEach(([x, y, g], i) => {
      const orden = ((i * 7) % 16) / 16, a = p === 3 ? tramo(t, .12 + orden * .6, .28 + orden * .6) : p === 4 ? 1 : 0;
      if (a >= 1) hechas++;
      dibujaTesela(g, x, y, .12 + (a > 0 && a < 1 ? .5 * Math.sin(Math.PI * a) : 0), a > 0);
    });
    flujo.forEach((c, i) => { const u = (t * 4 + i / 5) % 1, q = k.P(k.punto(alCat, u)); c.setAttribute("cx", q[0]); c.setAttribute("cy", q[1]); c.setAttribute("opacity", p === 3 && t < .85 ? 1 : 0); });
    const [que, donde] = TELE[p];
    $(".iso-tele").innerHTML = `<span>viaja: <b>${que}</b></span><span>dónde: <b>${donde}</b></span><span>teselas listas: <b>${hechas}/16</b></span>`;
  };
  const parar = guion({ $, pasos: PASOS, cuadro, caja });
  return () => { parar(); fin(); };
}
export default { render };
