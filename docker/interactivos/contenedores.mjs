// Máquinas virtuales frente a contenedores: qué piezas repite cada una. Isométrico, por pasos.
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
  { boton: "Vista general", seg: 4, frase: "<b>El mismo computador, dos formas de aislar.</b> Las dos parten del hardware y de un sistema operativo anfitrión." },
  { boton: "La base", seg: 4, frase: "<b>Qué se pone encima.</b> A la izquierda, un <b>hipervisor</b>, que simula computadores completos. A la derecha, el <b>motor de Docker</b>, que solo aísla procesos." },
  { boton: "Tres aplicaciones", seg: 6, frase: "<b>Cada máquina virtual trae su propio sistema operativo</b> (naranja). Los contenedores comparten el núcleo del anfitrión, así que solo llevan la aplicación y sus bibliotecas (azul)." },
  { boton: "Encender", seg: 6, frase: "<b>Al encender,</b> la máquina virtual arranca primero un sistema operativo y después la aplicación. El contenedor solo inicia un proceso, y por eso está listo antes." },
  { boton: "Una más", seg: 5, frase: "<b>Agregar una cuarta aplicación</b> cuesta otro sistema operativo completo en un lado, y solo una capa delgada en el otro." },
];
const AZ = tono("--rio"), NA = tono("--tierra");

function render({ model, el }) {
  const { caja, $, fin } = montar(el, CSS_ISO, `<h4>${leer(model)("titulo", "Máquinas virtuales y contenedores: qué se repite")}</h4>
    <p class="sub">Esquema, no a escala. Naranja: sistema operativo repetido. Azul: aplicación y bibliotecas.</p>` + MARCO("30 40 690 300", "Dos torres isométricas: máquinas virtuales con un sistema operativo por aplicación y contenedores que comparten el núcleo"));
  const svg = $("svg"), k = lienzo(svg, 20, 0, 0);
  function torre(cx, titulo, motor, vm) {
    const g = k.grupo(svg, { transform: `translate(${cx} 255)` });
    k.caja(-4, -2, 0, 8, 4, .6, g); k.caja(-4, -2, .6, 8, 4, .6, g);
    const m = k.grupo(g); k.caja(-4, -2, 1.2, 8, 4, .5, m, ["var(--c3)", "var(--c3)", "var(--c3)"]);
    const apps = [0, 1, 2, 3].map((i) => {
      const q = k.grupo(g), x = -3.9 + i * 2, os = vm ? k.grupo(q) : null, ap = k.grupo(q);
      if (vm) k.caja(x, -1.6, 1.7, 1.7, 3.2, 1.9, os, NA);
      k.caja(x, -1.6, vm ? 3.6 : 1.7, 1.7, 3.2, .8, ap, AZ);
      return { q, os, ap };
    });
    k.rotulo([0, 0, 9.2], titulo, "", g);
    const r = (z, t) => { const [x, y] = k.P([4, -2, z]); k.el("text", { x: x + 8, y: y + 2, class: "sub2" }, g).textContent = t; };
    r(.15, "hardware"); r(.8, "SO anfitrión"); 
    const rm = k.grupo(m); { const [x, y] = k.P([4, -2, 1.5]); k.el("text", { x: x + 8, y: y - 2, class: "sub2" }, rm).textContent = motor; }
    return { m, apps };
  }
  const A = torre(165, "Máquinas virtuales", "hipervisor", true), B = torre(495, "Contenedores", "motor de Docker", false);
  const cae = (g, a) => { g.setAttribute("transform", `translate(0 ${-(1 - suave(a)) * 60})`); g.setAttribute("opacity", a); };

  const cuadro = (p, t, s) => {
    const m = p === 0 ? 0 : p === 1 ? tramo(t, .1, .5) : 1;
    cae(A.m, m); cae(B.m, m);
    let so = 0, apA = 0, apB = 0, lA = 0, lB = 0;
    [[A, true], [B, false]].forEach(([T, vm]) => T.apps.forEach((x, i) => {
      const a = i < 3 ? (p < 2 ? 0 : p === 2 ? tramo(t, .08 + i * .2, .28 + i * .2) : 1) : (p === 4 ? tramo(t, .15, .45) : 0);
      cae(x.q, a);
      if (a > .5) { if (vm) { so++; apA++; } else apB++; }
      // encendido: el SO arranca en 0–0,7 del paso y luego la aplicación; el contenedor, casi de inmediato
      let osOk = 1, apOk = 1;
      if (p === 3) { if (vm) { osOk = tramo(t, .05, .65); apOk = tramo(t, .7, .8); } else apOk = tramo(t, .05, .15); }
      if (i < 3 && p === 3) { if (vm && apOk >= 1) lA++; if (!vm && apOk >= 1) lB++; }
      if (x.os) x.os.setAttribute("opacity", osOk < 1 ? .35 + .4 * Math.abs(Math.sin(s * 6)) : 1);
      x.ap.setAttribute("opacity", apOk < 1 ? .2 : 1);
    }));
    $(".iso-tele").innerHTML = p === 3 ? `<span>listas en máquinas virtuales: <b>${lA}/3</b></span><span>listas en contenedores: <b>${lB}/3</b></span><span>(tiempos ilustrativos)</span>`
      : `<span>sistemas operativos invitados: <b>${so}</b> con máquinas virtuales · <b>0</b> con contenedores</span><span>aplicaciones: <b>${apA}</b> y <b>${apB}</b></span>`;
  };
  const parar = guion({ $, pasos: PASOS, cuadro, caja });
  return () => { parar(); fin(); };
}
export default { render };
