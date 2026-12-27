// Recorrido de una pregunta en un sistema RAG. Los textos son un ejemplo abreviado sobre la Ley 1523 de 2012.
import { montar, leer } from "./base.mjs";
import { CSS_ISO, lienzo, guion, suave, MARCO, tono } from "./iso.mjs";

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
