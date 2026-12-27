// Un modelo en producción: entrenar, empaquetar, servir, registrar, vigilar y reentrenar.
import { montar, leer } from "./base.mjs";
import { CSS_ISO, lienzo, guion, suave, tramo, MARCO, tono } from "./iso.mjs";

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
