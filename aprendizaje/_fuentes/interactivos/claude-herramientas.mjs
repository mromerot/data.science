// Uso de herramientas con la API de Claude: el modelo pide, su programa ejecuta y devuelve. Los mensajes son un ejemplo escrito a mano.
import { montar, leer } from "./base.mjs";
import { CSS_ISO, lienzo, guion, suave, MARCO, tono } from "./iso.mjs";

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
