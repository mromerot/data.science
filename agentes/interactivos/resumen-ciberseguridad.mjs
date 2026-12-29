// Resumen visual de «Agentes y ciberseguridad» (KN-REV). HTML, CSS y SVG, sin bibliotecas.
// Toda cifra debe aparecer igual en 03-agentes-ciberseguridad.md.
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
#rv .tres{grid-template-columns:repeat(3,1fr);text-align:center}
#rv .tres svg{display:block}
#rv .chk{list-style:none;margin:0;padding:0;display:grid;gap:4px}
#rv .chk li{margin:0;padding:5px 8px;background:var(--panel);border-radius:6px}
#rv .bar strong{white-space:nowrap}
#rv .bar{display:grid;grid-template-columns:92px 1fr 52px;gap:8px;align-items:center}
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

const icono = (d) => `<svg viewBox="0 0 24 24" aria-hidden="true" style="height:34px;width:34px;margin:0 auto 4px" fill="none" stroke="var(--azul)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;

const desvio = `<svg viewBox="0 0 320 118" role="img" aria-label="La petición del usuario y un correo ajeno entran por el mismo canal al modelo, que puede terminar enviando datos">
  <defs><marker id="rvc" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8z" fill="var(--azul)"/></marker></defs>
  <g fill="none" stroke="var(--azul)" stroke-width="2"><path class="giro" stroke-dasharray="6 4" marker-end="url(#rvc)" d="M104 26C122 26 116 52 130 54"/><path class="giro" stroke-dasharray="6 4" marker-end="url(#rvc)" d="M104 92C122 92 116 66 130 64"/><path class="giro" stroke-dasharray="6 4" marker-end="url(#rvc)" d="M200 59H226"/></g>
  <rect x="4" y="8" width="100" height="36" rx="8" fill="var(--panel)" stroke="var(--gris)"/><rect x="4" y="74" width="100" height="36" rx="8" fill="var(--panel)" stroke="var(--gris)" stroke-dasharray="4 3"/>
  <rect x="134" y="38" width="66" height="42" rx="8" fill="var(--suave)" stroke="var(--azul)"/><rect x="230" y="38" width="86" height="42" rx="8" fill="var(--panel)" stroke="var(--gris)"/>
  <g text-anchor="middle"><text x="54" y="30">Su petición</text><text x="54" y="96">Correo ajeno</text><text x="167" y="63" font-weight="700">Modelo</text><text x="273" y="63" font-weight="700">Acción</text></g></svg>`;

const CAJAS = [
  ["Tres papeles", "Defiende, ataca o es el blanco", "Lo nuevo es que un texto ajeno desvíe a un agente legítimo.",
    `<div class="dos tres"><div>${icono('<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>')}<b>Defensor</b>Busca fallas</div><div>${icono('<path d="M13 2L5 13h6l-1 9 9-12h-6z"/>')}<b>Atacante</b>Más rápido</div><div>${icono('<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>')}<b>Blanco</b>Lo engañan</div></div>`, "fundamentos", "inferido"],
  ["Por qué ocurre", "Datos y órdenes, un mismo canal", "El modelo no los separa de forma garantizada.", desvio, "fundamentos", "documentado"],
  ["Qué pasó", "Del laboratorio a los incidentes", "Más velocidad y escala, con las mismas técnicas.",
    `<ol class="linea"><li><strong>2024-2025</strong> · Pruebas de laboratorio</li><li><strong>2025</strong> · Ataques con dirección humana</li><li><strong>Julio de 2026</strong> · Intrusión en Hugging Face</li><li><strong>Noviembre de 2026</strong> · Alerta de CISA</li></ol>`, "estado", "reportado"],
  ["Filtrar no basta", "12 defensas puestas a prueba", "Éxito del ataque en la mayoría, según cómo se midió.",
    barra("Prueba original", 1.5, "≈ 0 %", true) + barra("Adaptativo", 90, "> 90 %") + `<small>Nasr et al. (2026). El atacante conocía la defensa.</small>`, "perspectivas", "documentado"],
  ["Limitar tiene precio", "Más garantías, algo menos de utilidad", "Tareas resueltas en AgentDojo.",
    barra("Sin defensa", 84, "84 %", true) + barra("Con CaMeL", 77, "77 %") + `<small>Debenedetti et al. (2025), prepublicación. CaMeL gasta cerca de 2,8 veces más tokens de entrada.</small>`, "comparativo", "documentado"],
  ["Antes de dar permisos", "Tres preguntas", "Si las tres son «sí», cambie el diseño.",
    `<ul class="chk"><li>1 · ¿Lee textos de terceros?</li><li>2 · ¿Accede a datos privados?</li><li>3 · ¿Puede enviar, borrar o modificar?</li></ul>`, "implicaciones", "propuesta"],
];
const EST = { documentado: "Documentado", reportado: "Reportado", inferido: "Inferido", propuesta: "Propuesta propia" };

function render({ el }) {
  const st = document.createElement("style"), $ = document.createElement("div");
  st.textContent = CSS; $.id = "rv";
  $.innerHTML = `<details><summary>Resumen visual interactivo del artículo</summary><div class="cuerpo">
    <span class="insignia">KN-REV · Resumen visual</span>
    <p class="tit">Suponga que el agente será engañado y decida de antemano qué daño podría causar</p>
    <div class="f1"><div class="panel"><b>Qué defensa hace qué</b><ol class="linea">
      <li><strong>Entrenar el modelo</strong> · Baja la probabilidad del engaño; sin garantía</li>
      <li><strong>Filtrar o marcar</strong> · Baja la probabilidad; cede ante quien se adapta</li>
      <li><strong>Limitar por diseño</strong> · Acota el daño, solo en lo que la regla cubre</li>
      <li><strong>Aprobación humana</strong> · Sirve si la persona revisa de verdad</li></ol></div>
      <nav class="panel" aria-label="Mapa del artículo"><b>Mapa del artículo</b><ol class="mapa">${SEC.map(([a, t], i) => `<li>${i + 1}. <a href="#ciber-${a}">${t}</a></li>`).join("")}</ol></nav></div>
    <div class="cajas">${CAJAS.map(([n, idea, f, g, a, e], i) => `<section class="caja"><b>${i + 1} · ${n}</b><p class="idea">${idea}</p><p>${f}</p><div class="g">${g}</div><div class="pie"><a href="#ciber-${a}">Ir a la sección</a><span class="est ${e}">● ${EST[e]}</span></div></section>`).join("")}</div>
    <div class="panel accion"><b>Por dónde empezar</b><ol><li><a href="https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection">Prompt injection is not SQL injection</a>: por qué persiste</li>
      <li><a href="https://www.usenix.org/conference/usenixsecurity26/presentation/nasr">The attacker moves second</a>: cómo se prueba una defensa</li><li><a href="#ciber-implicaciones">La lista de control</a>: antes de usar un agente</li></ol></div>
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
