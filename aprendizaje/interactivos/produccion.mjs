// Un modelo en producción: entrenar, empaquetar, servir, registrar, vigilar y reentrenar.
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
  { boton: "Vista general", seg: 5, frase: "<b>El modelo es una pieza pequeña.</b> Alrededor hay datos, un servicio que responde, un registro de lo que pasó y una alarma que avisa cuando algo cambia." },
  { boton: "Entrenar", seg: 5, frase: "<b>Entrenar y guardar.</b> Los datos pasan por el preprocesamiento y el modelo, que se guardan juntos en un archivo con su versión y sus métricas." },
  { boton: "Servir", seg: 5, frase: "<b>Servir.</b> La API carga el archivo una vez. Cada petición se valida, el modelo responde una probabilidad y nadie tiene que abrir un cuaderno." },
  { boton: "Registrar", seg: 5, frase: "<b>Registrar.</b> Cada petición y su respuesta quedan escritas. Sin ese registro no se puede saber después si el modelo acertó." },
  { boton: "Vigilar", seg: 6, frase: "<b>Vigilar.</b> Los datos que llegan se comparan con los del entrenamiento. Si se alejan, o si el error sube, suena la alarma." },
  { boton: "Reentrenar", seg: 5, frase: "<b>Reentrenar.</b> Con los datos nuevos se entrena otra versión, que solo reemplaza a la anterior si la supera en una prueba honesta." },
];
const AZ = tono("--rio"), NA = tono("--tierra");

function render({ model, el }) {
  const { caja, $, fin } = montar(el, CSS_ISO, `<h4>${leer(model)("titulo", "El recorrido de un modelo en producción")}</h4>
    <p class="sub">Esquema. Azul: datos y predicciones. Naranja: aviso de cambio en los datos.</p>` + MARCO("110 15 590 370", "Esquema isométrico con cinco estaciones: datos, entrenamiento, servicio, registro y vigilancia"));
  const svg = $("svg"), k = lienzo(svg, 20, 345, 125);
  const E = { datos: [-7, 3], modelo: [-2, -4], api: [6, -5], registro: [8, 3], vigia: [1.6, 8.4] };
  const c = (n, z = .9) => [E[n][0] + 1.5, E[n][1] + 1.5, z];
  const R = { e: [c("datos"), c("modelo")], s: [c("modelo"), c("api")], u: [[13.5, -6, .9], c("api")], g: [c("api"), c("registro")], v: [c("registro"), c("vigia")], r: [c("vigia"), c("datos")] };
  Object.values(R).forEach((r) => k.ruta(r));
  const est = {};
  const base = (n, t, s, dz = 0) => { const g = k.grupo(); k.caja(E[n][0], E[n][1], 0, 3, 3, .3, g); est[n] = g; k.rotulo([E[n][0] + 3.2, E[n][1] + 3.2, -1 + dz], t, s); return g; };
  let g = base("modelo", "Entrenamiento", "y prueba honesta"); k.caja(E.modelo[0] + .5, E.modelo[1] + .5, .3, 2, 2, 1.6, g);
  const nucleo = k.grupo(g); k.caja(E.modelo[0] + .8, E.modelo[1] + .8, 1.9, 1.4, 1.4, .5, nucleo, AZ);
  g = base("api", "Servicio (API)", "valida y responde"); for (let i = 0; i < 3; i++) k.caja(E.api[0] + .5, E.api[1] + .5, .3 + i * .8, 2, 2, .65, g);
  const luz = k.grupo(g); k.caja(E.api[0] + 1, E.api[1] + 1, 2.7, 1, 1, .25, luz, AZ);
  g = base("datos", "Datos", "historia de reportes"); for (let i = 0; i < 4; i++) k.caja(E.datos[0] + .5, E.datos[1] + .5, .3 + i * .4, 2, 2, .3, g);
  g = base("registro", "Registro", "petición y respuesta"); const hojas = [0, 1, 2, 3, 4, 5].map((i) => { const q = k.grupo(g); k.caja(E.registro[0] + .5, E.registro[1] + .5, .3 + i * .28, 2, 2, .2, q, AZ); return q; });
  g = base("vigia", "Vigilancia", "¿cambiaron los datos?"); const barras = [0, 1, 2, 3].map((i) => k.grupo(g));
  const pel = [0, 1, 2, 3].map(() => k.el("circle", { r: 5, fill: "var(--rio)", stroke: "var(--fondo)", "stroke-width": 2 }));
  const refs = [1.5, 1.1, .7, .3], nuevos = [.4, .8, 1.3, 1.7];

  const cuadro = (p, t) => {
    const ruta = [null, R.e, null, R.g, R.v, R.r][p];
    pel.forEach((o, i) => {
      let r = ruta, u = (t * 2 + i / 4) % 1;
      if (p === 0) { r = Object.values(R)[(i * 2) % 6]; u = t; }
      if (p === 2) { r = t < .5 ? R.u : R.u.slice().reverse(); u = tramo(t < .5 ? t * 2 : (t - .5) * 2, i * .12, .6 + i * .12); }
      const q = k.P(k.punto(r, suave(u)));
      o.setAttribute("cx", q[0]); o.setAttribute("cy", q[1]); o.setAttribute("fill", p === 5 ? "var(--tierra)" : "var(--rio)");
    });
    nucleo.setAttribute("opacity", p === 1 ? suave(tramo(t, .3, .9)) : 1);
    luz.setAttribute("opacity", p === 2 ? .4 + .6 * Math.abs(Math.sin(t * 12)) : p > 2 ? 1 : .15);
    const n = p < 3 ? 0 : p === 3 ? Math.floor(suave(t) * 6.2) : 6;
    hojas.forEach((h, i) => h.setAttribute("opacity", i < n ? 1 : 0));
    const a = p < 4 ? 0 : p === 4 ? suave(tramo(t, .2, .9)) : 1 - suave(t);
    const alarma = a > .6;
    barras.forEach((b, i) => { b.innerHTML = ""; k.caja(E.vigia[0] + .35 + i * .62, E.vigia[1] + 1, .3, .5, 1, refs[i] + (nuevos[i] - refs[i]) * a, b, alarma ? NA : AZ); });
    $(".iso-tele").innerHTML = `<span>versión en uso: <b>${p === 5 && t > .8 ? "2" : p >= 2 ? "1" : "—"}</b></span><span>peticiones registradas: <b>${n}</b></span><span>distancia a los datos de entrenamiento: <b>${alarma ? "⚠ alta" : a > .25 ? "media" : "baja"}</b></span>`;
  };
  const parar = guion({ $, pasos: PASOS, cuadro, caja });
  return () => { parar(); fin(); };
}
export default { render };
