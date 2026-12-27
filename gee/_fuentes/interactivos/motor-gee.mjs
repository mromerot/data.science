// Cómo trabaja Google Earth Engine: el computador envía una receta, los servidores calculan por teselas y vuelve solo el resultado.
import { montar, leer } from "./base.mjs";
import { CSS_ISO, lienzo, guion, suave, tramo, MARCO, tono } from "./iso.mjs";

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
