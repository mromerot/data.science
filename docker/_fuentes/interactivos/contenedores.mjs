// Máquinas virtuales frente a contenedores: qué piezas repite cada una. Isométrico, por pasos.
import { montar, leer } from "./base.mjs";
import { CSS_ISO, lienzo, guion, suave, tramo, MARCO, tono } from "./iso.mjs";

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
