// Uso de herramientas con la API de Claude: el modelo pide, su programa ejecuta y devuelve. Los mensajes son un ejemplo escrito a mano.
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
  { boton: "Vista general", seg: 5, frase: "<b>Tres piezas.</b> Su programa, el modelo y sus herramientas. El modelo nunca toca los datos: solo puede <b>pedir</b> que su programa ejecute una función." },
  { boton: "Preguntar", seg: 4, msj: `{"role": "user", "content": "¿Cuántas inundaciones hubo en Mocoa en 2025?"}`, para: "stop_reason: —", frase: "<b>Su programa envía la pregunta</b> y la lista de herramientas disponibles, cada una con su descripción y el formato de sus datos." },
  { boton: "Pedir", seg: 4, msj: `{"type": "tool_use", "id": "t1", "name": "contar_reportes",\n "input": {"municipio": "MOCOA", "evento": "INUNDACION"}}`, para: "stop_reason: tool_use", frase: "<b>El modelo no contesta todavía:</b> pide una herramienta con sus datos. La respuesta termina con <code>stop_reason: \"tool_use\"</code>." },
  { boton: "Ejecutar", seg: 4, msj: "contar_reportes(municipio=\"MOCOA\", evento=\"INUNDACION\")", para: "aquí decide su código", frase: "<b>Su programa revisa y ejecuta.</b> Es el momento de validar los datos, limitar permisos o pedir la aprobación de una persona." },
  { boton: "Devolver", seg: 4, msj: `{"type": "tool_result", "tool_use_id": "t1", "content": "…"}`, para: "se reenvía la conversación", frase: "<b>El resultado vuelve al modelo</b> junto con toda la conversación anterior, porque por defecto la API no guarda memoria entre llamadas." },
  { boton: "Responder", seg: 4, msj: `{"type": "text", "text": "En 2025 se reportaron … inundaciones en Mocoa."}`, para: "stop_reason: end_turn", frase: "<b>Ahora sí contesta,</b> con el dato que salió de su función. Si le faltara algo, pediría otra herramienta y el ciclo se repetiría." },
];
const AZ = tono("--rio");
const CSS = CSS_ISO + `.ch-msj{min-height:4.6em;margin-top:8px}`;

function render({ model, el }) {
  const { caja, $, fin } = montar(el, CSS, `<h4>${leer(model)("titulo", "El ciclo de una herramienta")}</h4>
    <p class="sub">Esquema con mensajes de ejemplo abreviados. Azul: el mensaje que viaja en cada paso.</p>` + MARCO("60 45 580 185", "Esquema isométrico: su programa en el centro, el modelo a la derecha y las herramientas a la izquierda").replace('<div class="iso-tele">', '<div class="consola ch-msj"></div><div class="iso-tele">'));
  const svg = $("svg"), k = lienzo(svg, 21, 350, 110);
  const T = [-6, 6], S = [-1, 0], M = [5, -6], c = (p, z = 1) => [p[0] + 1.5, p[1] + 1.5, z];
  k.ruta([c(T), c(S)]); k.ruta([c(S), c(M)]);
  k.caja(...M, 0, 3, 3, .3); const mo = k.grupo(); k.caja(M[0] + .5, M[1] + .5, .3, 2, 2, 2, mo); const luzM = k.grupo(mo); k.caja(M[0] + .9, M[1] + .9, 2.3, 1.2, 1.2, .3, luzM, AZ);
  k.caja(...S, 0, 3, 3, .3); const pr = k.grupo(); k.caja(S[0] + .4, S[1] + .4, .3, 2.2, 2.2, .9, pr); const luzS = k.grupo(pr); k.caja(S[0] + .9, S[1] + .9, 1.2, 1.2, 1.2, .3, luzS, AZ);
  k.caja(...T, 0, 3, 3, .3); const he = k.grupo(); [0, 1, 2].forEach((i) => k.caja(T[0] + .4 + i * .8, T[1] + .5, .3, .6, 2, 1.1 + i * .35, he)); const luzT = k.grupo(he); k.caja(T[0] + 2, T[1] + .5, 2.1, .6, 2, .2, luzT, AZ);
  k.rotulo([M[0] + 3.2, M[1] + 3.2, -1], "Modelo", "en la API de Claude"); k.rotulo([S[0] + 3.2, S[1] + 3.2, -1], "Su programa", "controla el ciclo"); k.rotulo([T[0] + 3.2, T[1] + 3.2, -1], "Herramientas", "sus funciones y datos");
  const pq = k.grupo(); k.caja(-.4, -.4, 0, .8, .8, .5, pq, AZ, { stroke: "var(--fondo)" }); const o = k.P([0, 0, 0]);
  const RUTA = [null, [c(S, 1.6), c(M, 1.6)], [c(M, 1.6), c(S, 1.6)], [c(S, 1.6), c(T, 1.6)], [c(T, 1.6), c(S, 1.6), c(M, 1.6)], [c(M, 1.6), c(S, 1.6)]];
  const cuadro = (p, t) => {
    if (RUTA[p]) { const q = k.P(k.punto(RUTA[p], suave(Math.min(1, t * 1.4)))); pq.setAttribute("transform", `translate(${q[0] - o[0]} ${q[1] - o[1]})`); }
    pq.setAttribute("opacity", p ? 1 : 0);
    const lat = .35 + .65 * Math.abs(Math.sin(t * 9));
    luzM.setAttribute("opacity", [1, 4].includes(p) && t > .7 ? lat : .15); luzS.setAttribute("opacity", [2, 5].includes(p) && t > .7 ? lat : .15); luzT.setAttribute("opacity", p === 3 && t > .7 ? lat : .15);
    $(".iso-tele").innerHTML = `<span>llamadas a la API: <b>${[0, 1, 1, 1, 2, 2][p]}</b></span><span><b>${PASOS[p].para || "—"}</b></span>`;
    if ($(".ch-msj").dataset.p !== String(p)) { $(".ch-msj").dataset.p = p; $(".ch-msj").textContent = PASOS[p].msj || "Elija un paso para ver el mensaje que viaja."; }
  };
  const parar = guion({ $, pasos: PASOS, cuadro, caja });
  return () => { parar(); fin(); };
}
export default { render };
