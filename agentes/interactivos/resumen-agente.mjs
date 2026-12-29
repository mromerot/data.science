// Resumen visual de «¿Qué es un agente?» (KN-REV). HTML, CSS y SVG, sin bibliotecas.
// Toda cifra debe aparecer igual en 01-que-es-un-agente.md.
const CSS = `
#rv{--fondo:#fff;--panel:#f4f6fa;--linea:#dde2ec;--tinta:#14213d;--tenue:#56627a;--acento:#0a2f5c;--azul:#0279b0;--suave:#e1f0f8;--gris:#a9b4c4;
  --doc:#1f6f43;--rep:#0279b0;--inf:#7a4a00;--pro:#6b3fa0;font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--tinta);margin:1rem 0}
#rv.oscuro{--fondo:#151b23;--panel:#1d2631;--linea:#33404f;--tinta:#e3e9f1;--tenue:#a3b0c0;--acento:#8fc4ea;--azul:#5aa9dc;--suave:#1b3446;--gris:#5d6a7b;
  --doc:#7bcf9c;--rep:#6fbbe8;--inf:#e5b566;--pro:#c3a2ec}
#rv *{box-sizing:border-box}
#rv details{border:1px solid var(--linea);border-radius:12px;background:var(--fondo);overflow:hidden}
#rv summary{cursor:pointer;padding:12px 16px;font-weight:600;background:var(--panel);list-style:none;display:flex;gap:8px;justify-content:space-between}
#rv summary::-webkit-details-marker{display:none}
#rv summary::after{content:"Abrir ▾";font-weight:500;font-size:13px;color:var(--azul);white-space:nowrap}
#rv details[open] summary::after{content:"Ocultar ▴"}
#rv .cuerpo{padding:16px}
#rv .insignia{display:inline-block;font-size:12px;font-weight:600;color:var(--acento);border:1px solid var(--acento);border-radius:20px;padding:2px 10px}
#rv .tit{font-size:20px;line-height:1.3;font-weight:700;color:var(--acento);margin:8px 0 14px}
#rv .f1{display:grid;grid-template-columns:1.7fr 1fr;gap:12px;margin-bottom:12px}
#rv .panel{background:var(--panel);border-radius:10px;padding:12px}
#rv .panel>b,#rv .caja>b{display:block;font-size:13px;margin-bottom:6px}
#rv .linea{list-style:none;margin:0;padding:0;border-left:2px solid var(--gris)}
#rv .linea li{position:relative;margin:0;padding:0 0 9px 16px;font-size:13px}
#rv .linea li::before{content:"";position:absolute;left:-6px;top:4px;width:10px;height:10px;border-radius:50%;background:var(--azul)}
#rv .linea strong{color:var(--acento)}
#rv .mapa{margin:0;padding:0;list-style:none;font-size:13px;display:grid;gap:3px}
#rv .mapa li{margin:0;padding:0}
#rv a{color:var(--azul);text-decoration:underline;text-underline-offset:2px}
#rv .cajas{display:grid;grid-template-columns:1fr 1fr;gap:12px}
#rv .caja{border:1.5px solid var(--linea);border-radius:10px;padding:12px;display:flex;flex-direction:column;transition:border-color .3s,box-shadow .3s}
#rv .caja.viva{border-color:var(--azul);box-shadow:0 0 0 3px var(--suave)}
#rv .caja p{margin:0 0 8px}
#rv .idea{font-size:18px;font-weight:700;color:var(--acento);line-height:1.25}
#rv .g{min-height:118px;display:flex;flex-direction:column;justify-content:center;gap:6px;margin-bottom:8px;font-size:13px}
#rv .pie{margin-top:auto;display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px;font-size:12.5px}
#rv .est{font-weight:600}
#rv .documentado{color:var(--doc)}#rv .reportado{color:var(--rep)}#rv .inferido{color:var(--inf)}#rv .propuesta{color:var(--pro)}
#rv svg{width:100%;height:118px;display:block}
#rv svg text{fill:var(--tinta);font-size:12px}
#rv .dos{display:grid;grid-template-columns:1fr 1fr;gap:8px}
#rv .dos div{background:var(--panel);border-radius:8px;padding:8px}
#rv .dos b{display:block;color:var(--acento)}
#rv .chk{list-style:none;margin:0;padding:0;display:grid;gap:4px}
#rv .chk li{margin:0;padding:5px 8px;background:var(--panel);border-radius:6px}
#rv .bar{display:grid;grid-template-columns:92px 1fr 46px;gap:8px;align-items:center}
#rv .bar i{display:block;height:14px;border-radius:0 4px 4px 0;background:var(--azul);transform-origin:left}
#rv .bar.ref i{background:var(--gris)}
#rv .viva .bar i{animation:rvcrece .8s ease-out}
@keyframes rvcrece{from{transform:scaleX(0)}}
#rv .esc{display:grid;grid-template-columns:repeat(5,1fr);gap:4px;align-items:end;height:118px;font-size:11.5px;text-align:center}
#rv .esc div{background:var(--suave);border-top:3px solid var(--azul);border-radius:4px 4px 0 0;padding:4px 1px;overflow-wrap:anywhere}
#rv .viva .esc div{animation:rvsube .6s ease-out backwards}
@keyframes rvsube{from{opacity:0;transform:translateY(12px)}}
#rv .viva .giro{animation:rvgira 2.6s linear}
@keyframes rvgira{to{stroke-dashoffset:-240}}
#rv .accion{margin-top:12px}
#rv .accion ol{margin:0;padding-left:20px;display:grid;gap:4px}
#rv .fin{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;margin-top:12px;font-size:12.5px;color:var(--tenue)}
#rv button{font:inherit;color:var(--tinta);background:var(--panel);border:1px solid var(--linea);border-radius:8px;padding:5px 10px;cursor:pointer}
#rv :focus-visible{outline:3px solid var(--azul);outline-offset:2px}
@media (max-width:620px){#rv .f1,#rv .cajas{grid-template-columns:1fr}#rv .tit{font-size:18px}}
@media (prefers-reduced-motion:reduce){#rv *{animation:none!important;transition:none!important}}`;

const SEC = [["introduccion", "Introducción"], ["fundamentos", "Fundamentos conceptuales"], ["estado", "Estado del conocimiento"], ["perspectivas", "Perspectivas en contraste"], ["comparativo", "Análisis comparativo"],
  ["sintesis", "Síntesis crítica"], ["implicaciones", "Implicaciones y uso"], ["recursos", "Recursos y ruta"], ["conclusiones", "Conclusiones"], ["referencias", "Referencias"]];

const barra = (t, pct, v, ref) => `<div class="bar${ref ? " ref" : ""}"><span>${t}</span><i style="width:${pct}%"></i><strong>${v}</strong></div>`;

const ciclo = `<svg viewBox="0 0 320 118" role="img" aria-label="Ciclo: el modelo decide, el orquestador ejecuta y la observación vuelve al modelo">
  <defs><marker id="rvf" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--azul)"/></marker></defs>
  <g fill="none" stroke="var(--azul)" stroke-width="2"><path class="giro" stroke-dasharray="6 4" marker-end="url(#rvf)" d="M118 42H198"/><path class="giro" stroke-dasharray="6 4" marker-end="url(#rvf)" d="M250 62C250 104 70 104 70 64"/></g>
  <rect x="22" y="20" width="96" height="42" rx="8" fill="var(--suave)" stroke="var(--azul)"/><rect x="202" y="20" width="98" height="42" rx="8" fill="var(--panel)" stroke="var(--gris)"/>
  <text x="70" y="46" text-anchor="middle" font-weight="700">Modelo</text><text x="251" y="46" text-anchor="middle" font-weight="700">Orquestador</text>
  <text x="158" y="34" text-anchor="middle">decide</text><text x="160" y="112" text-anchor="middle">observa el resultado</text></svg>`;

const CAJAS = [
  ["Qué es", "El modelo decide el siguiente paso", "El código valida, ejecuta y pone los límites.", ciclo, "fundamentos", "documentado"],
  ["Tres proveedores", "Dos criterios: control o capacidades", "Coinciden en objetivo, herramientas y autonomía.",
    `<div class="dos"><div><b>Quién controla</b>Anthropic y OpenAI. Se comprueba en el código.</div><div><b>Qué capacidades tiene</b>Google. Razonar, planear, recordar.</div></div>`, "perspectivas", "inferido"],
  ["Cómo reconocerlo", "Cuatro condiciones", "Si falta una, conviene usar otro nombre.",
    `<ul class="chk"><li>✓ Objetivo delegado</li><li>✓ Acción sobre el entorno</li><li>✓ Realimentación</li><li>✓ Control del flujo</li></ul>`, "sintesis", "propuesta"],
  ["Cuánto cuesta", "4 y 15 veces más tokens", "Consumo aproximado frente a un chat, según Anthropic.",
    barra("Chat", 100 / 15, "1", true) + barra("Agente", 400 / 15, "4") + barra("Multiagente", 100, "15"), "comparativo", "reportado"],
  ["Qué tan fiable es", "Acertar una vez no basta", "Prueba τ-bench con los mejores agentes de 2024.",
    barra("Un intento", 50, "< 50 %") + barra("Ocho seguidos", 25, "< 25 %") + `<small>El segundo dato es del dominio de comercio.</small>`, "estado", "documentado"],
  ["Cuánta autonomía", "Es una decisión de diseño", "Se gradúa según el papel que conserva la persona.",
    `<div class="esc" role="img" aria-label="Cinco niveles, de menor a mayor autonomía: operadora, colaboradora, consultada, aprobadora, observadora">${["Opera", "Colabora", "Aconseja", "Aprueba", "Observa"].map((t, i) => `<div style="height:${46 + i * 17}px;animation-delay:${i * 0.12}s"><b>${i + 1}</b><br>${t}</div>`).join("")}</div>`, "implicaciones", "documentado"],
];
const EST = { documentado: "Documentado", reportado: "Reportado", inferido: "Inferido", propuesta: "Propuesta propia" };

function render({ el }) {
  const st = document.createElement("style"), $ = document.createElement("div");
  st.textContent = CSS; $.id = "rv";
  $.innerHTML = `<details><summary>Resumen visual interactivo del artículo</summary><div class="cuerpo">
    <span class="insignia">KN-REV · Resumen visual</span>
    <p class="tit">Es un agente si el modelo, y no el código, decide cómo lograr el objetivo</p>
    <div class="f1"><div class="panel"><b>Cómo evolucionó la idea</b><ol class="linea">
      <li><strong>1995</strong> · Percibir y actuar; autonomía y proactividad (Russell y Norvig; Wooldridge y Jennings)</li>
      <li><strong>2023</strong> · ReAct intercala razonamiento y acción en un LLM</li>
      <li><strong>2024</strong> · Anthropic separa los flujos de los agentes</li>
      <li><strong>2025</strong> · OpenAI excluye lo que el LLM no controla; la academia lo trata como un espectro</li>
      <li><strong>2026</strong> · Google lo describe por sus capacidades</li></ol></div>
      <nav class="panel" aria-label="Mapa del artículo"><b>Mapa del artículo</b><ol class="mapa">${SEC.map(([a, t], i) => `<li>${i + 1}. <a href="#agente-${a}">${t}</a></li>`).join("")}</ol></nav></div>
    <div class="cajas">${CAJAS.map(([n, idea, f, g, a, e], i) => `<section class="caja"><b>${i + 1} · ${n}</b><p class="idea">${idea}</p><p>${f}</p><div class="g">${g}</div><div class="pie"><a href="#agente-${a}">Ir a la sección</a><span class="est ${e}">● ${EST[e]}</span></div></section>`).join("")}</div>
    <div class="panel accion"><b>Por dónde empezar</b><ol><li><a href="https://www.anthropic.com/engineering/building-effective-agents">Building effective agents</a>: distinguir flujo de agente</li>
      <li><a href="https://arxiv.org/abs/2210.03629">ReAct</a>: el origen del ciclo actual</li><li><a href="https://arxiv.org/abs/2407.01502">AI agents that matter</a>: la mirada crítica</li></ol></div>
    <div class="fin"><span>Estado: consolidado · Fuentes verificadas el 2026-12-28</span><button type="button">Pausar recorrido</button></div></div></details>`;
  el.append(st, $);

  const det = $.querySelector("details"), cajas = [...$.querySelectorAll(".caja")], bt = $.querySelector("button");
  const quieto = matchMedia("(prefers-reduced-motion:reduce)").matches;
  let i = -1, reloj = null, pausa = quieto, visible = false;
  const sig = () => { i = (i + 1) % cajas.length; cajas.forEach((c, k) => c.classList.toggle("viva", k === i)); };
  const ajustar = () => {
    const andar = det.open && visible && !pausa;
    if (andar && !reloj) { sig(); reloj = setInterval(sig, 3000); }
    if (!andar && reloj) { clearInterval(reloj); reloj = null; }
  };
  if (quieto) bt.remove();
  bt.addEventListener("click", () => { pausa = !pausa; bt.textContent = pausa ? "Reanudar recorrido" : "Pausar recorrido"; ajustar(); });
  det.addEventListener("toggle", () => { if (det.open) i = -1; ajustar(); });
  // Salto propio: con el enlace normal, el tema vuelve a montar el resumen y lo deja cerrado
  $.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]'), m = a && document.getElementById(a.hash.slice(1));
    if (!m || e.metaKey || e.ctrlKey) return;
    e.preventDefault(); e.stopPropagation();
    history.replaceState(history.state, "", a.hash);
    m.scrollIntoView({ behavior: quieto ? "auto" : "smooth" });
  });
  const ver = new IntersectionObserver((x) => { visible = x[x.length - 1].isIntersecting; ajustar(); });
  ver.observe($);
  const tema = () => $.classList.toggle("oscuro", document.documentElement.classList.contains("dark"));
  tema();
  const obs = new MutationObserver(tema);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
  return () => { clearInterval(reloj); ver.disconnect(); obs.disconnect(); };
}
export default { render };
