// Pila (LIFO) y cola (FIFO) lado a lado: los mismos reportes entran igual y salen en distinto orden.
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

const CSS = `
.pc-grid{display:grid;grid-template-columns:1fr 1.6fr;gap:16px}
@media (max-width:700px){.pc-grid{grid-template-columns:1fr}}
.pc-panel{border:1px solid var(--borde);border-radius:10px;padding:10px 12px;background:var(--suave)}
.pc-panel h5{margin:0 0 6px;font-size:14px;color:var(--titulo)}
.pc-panel .reg{color:var(--tenue);font-size:12.5px;margin-bottom:8px}
.pc-pila{display:flex;flex-direction:column-reverse;align-items:center;gap:5px;min-height:230px;justify-content:flex-start;
  border:2px solid var(--borde);border-top:0;border-radius:0 0 10px 10px;padding:6px;width:150px;margin:0 auto}
.pc-cola{display:flex;align-items:center;gap:6px;min-height:70px;border:2px solid var(--borde);border-left:0;border-right:0;padding:8px 4px;overflow:hidden}
.pc-item{width:122px;height:34px;border-radius:7px;color:#fff;display:flex;align-items:center;justify-content:center;
  font:600 12.5px system-ui,sans-serif;transition:transform .35s ease,opacity .35s ease;flex:none}
.pc-cola .pc-item{width:96px}
.pc-item.entra{transform:translateY(-30px);opacity:0}
.pc-cola .pc-item.entra{transform:translateX(40px)}
.pc-item.sale{transform:translateY(-40px);opacity:0}
.pc-cola .pc-item.sale{transform:translateX(-60px);opacity:0}
.pc-flecha{display:flex;justify-content:space-between;color:var(--tenue);font-size:12px;margin-top:4px}
.pc-tope{text-align:center;color:var(--tenue);font-size:12px;height:16px}
`;

const COLORES = ["#1a6fa3", "#2e7d32", "#c8811a", "#7b4fa0", "#c2410c", "#0f766e", "#9f1239", "#4d7c0f"];

function render({ model, el }) {
  const get = leer(model);
  const eventos = get("eventos", ["Inundación", "Vendaval", "Sismo", "Incendio", "Sequía", "Deslizamiento", "Avenida", "Granizada"]);
  const { $, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Pila y cola con los mismos reportes")}</h4>
    <p class="sub">Los reportes llegan en el mismo orden a las dos estructuras. Observe cuál sale primero en cada una.</p>
    <div class="ctrl"><button class="prim" data-a="entra">Llega un reporte</button><button data-a="sale">Atender uno</button>
      <button data-a="reiniciar">Reiniciar</button></div>
    <div class="pc-grid">
      <div class="pc-panel"><h5>Pila (LIFO): último en entrar, primero en salir</h5>
        <div class="reg">Como «deshacer» en un editor: se atiende lo más reciente.</div>
        <div class="pc-tope">▼ entra y sale por arriba</div><div class="pc-pila"></div></div>
      <div class="pc-panel"><h5>Cola (FIFO): primero en entrar, primero en salir</h5>
        <div class="reg">Como una fila de atención: se atiende en orden de llegada.</div>
        <div class="pc-flecha"><span>◀ sale (popleft)</span><span>entra (append) ◀</span></div>
        <div class="pc-cola"></div></div>
    </div>
    <div style="margin-top:12px" class="consola"><span class="c"># Las instrucciones de Python equivalentes aparecen aquí</span></div>`);

  const pilaEl = $(".pc-pila"), colaEl = $(".pc-cola"), cons = $(".consola");
  let n = 0;
  const pila = [], cola = [];
  const lineas = [];
  const log = (html) => { lineas.push(html); cons.innerHTML = lineas.slice(-5).join("\n"); };

  const bloque = (r) => {
    const d = document.createElement("div");
    d.className = "pc-item entra";
    d.style.background = r.color;
    d.textContent = r.nombre;
    requestAnimationFrame(() => requestAnimationFrame(() => d.classList.remove("entra")));
    return d;
  };
  const quitar = (d) => { d.classList.add("sale"); setTimeout(() => d.remove(), 350); };
  const botones = () => {
    $('[data-a="entra"]').disabled = pila.length >= 6;
    $('[data-a="sale"]').disabled = pila.length === 0;
  };

  $('[data-a="entra"]').onclick = () => {
    const r = { nombre: `R${n + 1} ${eventos[n % eventos.length]}`, color: COLORES[n % COLORES.length] };
    n++;
    pila.push(r); cola.push(r);
    pilaEl.appendChild(r.dP = bloque(r));
    colaEl.appendChild(r.dC = bloque(r));
    log(`pila.append("${r.nombre}")   ;   cola.append("${r.nombre}")`);
    botones();
  };
  $('[data-a="sale"]').onclick = () => {
    const a = pila.pop(), b = cola.shift();
    quitar(a.dP); quitar(b.dC);
    log(`pila.pop()     <span class="r">→ "${a.nombre}"</span>   ;   cola.popleft() <span class="r">→ "${b.nombre}"</span>`);
    botones();
  };
  $('[data-a="reiniciar"]').onclick = () => {
    pila.length = 0; cola.length = 0; n = 0; lineas.length = 0;
    pilaEl.replaceChildren(); colaEl.replaceChildren();
    cons.innerHTML = '<span class="c"># from collections import deque\n# pila = []          cola = deque()</span>';
    botones();
  };
  $('[data-a="reiniciar"]').onclick();
  for (let i = 0; i < 3; i++) $('[data-a="entra"]').onclick();
  return fin;
}

export default { render };
