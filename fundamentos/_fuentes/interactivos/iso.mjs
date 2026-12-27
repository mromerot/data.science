// Dibujo isométrico en SVG (x abajo-derecha, y abajo-izquierda, z arriba; luz arriba a la izquierda) y guion por pasos.
// Regla de color: estructura en neutros; color solo para lo que se mueve o no se ve (datos, instrucciones, errores).
export const CSS_ISO = `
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
export function lienzo(svg, U = 22, ox = 0, oy = 0) {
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
export function guion({ $, pasos, cuadro, caja }) {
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
export const tono = (c) => [`var(${c})`, `color-mix(in srgb, var(${c}) 82%, #000)`, `color-mix(in srgb, var(${c}) 66%, #000)`];
export const suave = (t) => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
export const tramo = (t, a, b) => Math.max(0, Math.min(1, (t - a) / (b - a)));
export const MARCO = (vb, desc) => `<div class="iso-marco"><svg viewBox="${vb}" role="img" aria-label="${desc}"></svg></div><div class="iso-tele"></div><p class="iso-frase"></p><div class="ctrl iso-pasos"></div>`;
