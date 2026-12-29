// Resumen visual de «Para qué sirven los agentes» (KN-REV). HTML, CSS y SVG, sin bibliotecas.
// Toda cifra debe aparecer igual en 02-usos-agentes.md.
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
#rv .bar{display:grid;grid-template-columns:104px 1fr 52px;gap:8px;align-items:center}
#rv .bar i{display:block;height:14px;border-radius:0 4px 4px 0;background:var(--azul);transform-origin:left}
#rv .bar.ref i{background:var(--gris)}
#rv .via{background:var(--panel);border-radius:0 4px 4px 0}
#rv .viva .bar i{animation:rvcrece .8s ease-out}
@keyframes rvcrece{from{transform:scaleX(0)}}
#rv .accion{margin-top:12px}
#rv .accion ol{margin:0;padding-left:20px;display:grid;gap:4px}
#rv .fin{display:flex;flex-wrap:wrap;gap:8px;justify-content:space-between;align-items:center;margin-top:12px;font-size:12.5px;color:var(--tenue)}
#rv button{font:inherit;color:var(--tinta);background:var(--panel);border:1px solid var(--linea);border-radius:8px;padding:5px 10px;cursor:pointer}
#rv :focus-visible{outline:3px solid var(--azul);outline-offset:2px}
@media (max-width:620px){#rv .f1,#rv .cajas{grid-template-columns:1fr}#rv .tit{font-size:18px}}
@media (prefers-reduced-motion:reduce){#rv *{animation:none!important;transition:none!important}}`;

const SEC = [["introduccion", "Introducción"], ["fundamentos", "Fundamentos conceptuales"], ["estado", "Estado del conocimiento"], ["perspectivas", "Perspectivas en contraste"], ["comparativo", "Análisis comparativo"],
  ["sintesis", "Síntesis crítica"], ["implicaciones", "Implicaciones y uso"], ["recursos", "Recursos y ruta"], ["conclusiones", "Conclusiones"], ["referencias", "Referencias"]];


const pista = (t, pct, v, ref) => `<div class="bar${ref ? " ref" : ""}"><span>${t}</span><span class="via"><i style="width:${pct}%"></i></span><strong>${v}</strong></div>`;

// Cambio en el tiempo: a la izquierda del cero, más rápido; a la derecha, más lento
const opuestas = `<svg viewBox="0 0 320 118" role="img" aria-label="Los programadores creían haber tardado 20 % menos y tardaron 19 % más">
  <line x1="160" y1="20" x2="160" y2="114" stroke="var(--gris)" stroke-width="1.5"/>
  <rect x="60" y="30" width="100" height="26" rx="4" fill="var(--gris)"/><rect x="160" y="74" width="95" height="26" rx="4" fill="var(--azul)"/>
  <text x="154" y="13" text-anchor="end">← menos tiempo</text><text x="166" y="13">más tiempo →</text>
  <text x="168" y="48">Creían: <tspan font-weight="700">20 % menos</tspan></text><text x="152" y="92" text-anchor="end">Medido: <tspan font-weight="700">19 % más</tspan></text></svg>`;

// Escala de 0 a 75 minutos; la línea marca los 60 que toma hacer la tarea sin ayuda
const minutos = `<svg viewBox="0 0 320 118" role="img" aria-label="Con 15 minutos de revisión, delegar cuesta 44 minutos; con 40, cuesta 69; hacerlo uno mismo toma 60">
  <text x="0" y="40">Revisar 15 min</text><text x="0" y="84">Revisar 40 min</text>
  <rect x="96" y="24" width="${44 * 2.4}" height="24" rx="4" fill="var(--azul)"/><rect x="96" y="68" width="${69 * 2.4}" height="24" rx="4" fill="var(--gris)"/>
  <line x1="${96 + 60 * 2.4}" y1="18" x2="${96 + 60 * 2.4}" y2="98" stroke="var(--tinta)" stroke-width="2" stroke-dasharray="4 3"/>
  <text x="${96 + 60 * 2.4}" y="12" text-anchor="middle">Hacerlo usted: 60</text>
  <text x="${100 + 44 * 2.4}" y="41" font-weight="700">44</text><text x="${100 + 69 * 2.4}" y="85" font-weight="700">69</text>
  <text x="96" y="114">Minutos en total, con 0,6 de acierto</text></svg>`;

const CAJAS = [
  ["Sentir no es medir", "Creían ir más rápido", "Creían tardar 20 % menos; tardaron 19 % más.",
    opuestas + `<small>Becker et al. (2025), prepublicación. 16 programadores expertos.</small>`, "fundamentos", "documentado"],
  ["Quién gana más", "Los menos expertos, con un asistente", "La mejora promedio existe, pero no es igual para todos.",
    pista("Casos por hora", 15, "+15 %") + pista("Tareas de programación", 26, "+26 %") + `<small>Brynjolfsson et al. (2025) y Cui et al. (2026). Son medidas distintas.</small>`, "estado", "documentado"],
  ["El agente solo", "Pocos encargos, pero avanza rápido", "Encargos con calidad aceptable, sin ayuda humana.",
    pista("Octubre de 2025", 2.5, "2,5 %", true) + pista("Julio de 2026", 15.8, "15,8 %") + `<small>Remote Labor Index (CAIS, 2026). También mejoraron las condiciones de la prueba.</small>`, "estado", "reportado"],
  ["Interpretar es lo débil", "Acierta menos cuando sintetiza", "Afirmaciones correctas de Kosmos, según su origen.",
    pista("Análisis de datos", 85.5, "85,5 %", true) + pista("Literatura", 82.1, "82,1 %", true) + pista("Síntesis", 57.9, "57,9 %") + `<small>Mitchener et al. (2025), prepublicación de sus creadores.</small>`, "estado", "reportado"],
  ["El costo oculto", "Revisar decide si se ahorra tiempo", "Mismo agente, misma tarea, distinta revisión.", minutos, "fundamentos", "propuesta"],
  ["Antes de delegar", "Diga cómo sabrá que está bien", "Según la respuesta, elija una de tres.",
    `<ul class="chk"><li><b>Delegar</b> · Se comprueba rápido y se deshace</li><li><b>Compartir</b> · Exige juicio, y usted puede evaluarlo</li><li><b>Conservar</b> · Error grave o imposible de verificar</li></ul>`, "implicaciones", "propuesta"],
];
const EST = { documentado: "Documentado", reportado: "Reportado", inferido: "Inferido", propuesta: "Propuesta propia" };

function render({ el }) {
  const st = document.createElement("style"), $ = document.createElement("div");
  st.textContent = CSS; $.id = "rv";
  $.innerHTML = `<details><summary>Resumen visual interactivo del artículo</summary><div class="cuerpo">
    <span class="insignia">KN-REV · Resumen visual</span>
    <p class="tit">Un agente ayuda cuando el resultado se comprueba a bajo costo y el error se puede deshacer</p>
    <div class="f1"><div class="panel"><b>Qué dice la evidencia, por ámbito</b><ol class="linea">
      <li><strong>Oficina</strong> · Mejoras medidas, casi todas con asistentes</li>
      <li><strong>Programación</strong> · Depende del contexto y de la experiencia</li>
      <li><strong>Ciencia</strong> · Casos valiosos, con una prueba externa</li>
      <li><strong>Aprendizaje</strong> · Ayuda como tutor; perjudica si hace el trabajo</li></ol></div>
      <nav class="panel" aria-label="Mapa del artículo"><b>Mapa del artículo</b><ol class="mapa">${SEC.map(([a, t], i) => `<li>${i + 1}. <a href="#usos-${a}">${t}</a></li>`).join("")}</ol></nav></div>
    <div class="cajas">${CAJAS.map(([n, idea, f, g, a, e], i) => `<section class="caja"><b>${i + 1} · ${n}</b><p class="idea">${idea}</p><p>${f}</p><div class="g">${g}</div><div class="pie"><a href="#usos-${a}">Ir a la sección</a><span class="est ${e}">● ${EST[e]}</span></div></section>`).join("")}</div>
    <div class="panel accion"><b>Por dónde empezar</b><ol><li><a href="https://safe.ai/blog/significant-increase-in-digital-labor-automation">Remote Labor Index</a>: qué logran los agentes solos</li>
      <li><a href="https://www.nature.com/articles/s41562-024-02024-1">When combinations of humans and AI are useful</a>: cuándo combinar</li><li><a href="#usos-implicaciones">La guía «delegar, compartir o conservar»</a>: para decidir</li></ol></div>
    <div class="fin"><span>Estado: consolidado · Fuentes verificadas el 2026-12-29</span><button type="button">Pausar recorrido</button></div></div></details>`;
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
