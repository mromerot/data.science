// Buscar una clave en una lista (recorrido, O(n)) frente a un diccionario (tabla hash, O(1)).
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
.ld-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media (max-width:760px){.ld-grid{grid-template-columns:1fr}}
.ld-panel{border:1px solid var(--borde);border-radius:10px;padding:10px 12px;background:var(--suave)}
.ld-panel h5{margin:0 0 8px;font-size:14px;color:var(--titulo)}
.ld-lista{display:flex;flex-direction:column;gap:4px}
.ld-lista .celda,.ld-cubeta .celda{justify-content:flex-start;padding:0 8px;height:26px;gap:8px;background:var(--fondo)}
.ld-lista .i,.ld-cubeta .i{color:var(--tenue);width:22px;text-align:right}
.celda.mira{border-color:var(--tierra);background:var(--marca);transform:translateX(6px)}
.celda.hallado{border-color:var(--bosque);background:color-mix(in srgb,var(--bosque) 18%,var(--fondo));transform:translateX(6px)}
.ld-cubetas{display:flex;flex-direction:column;gap:4px}
.ld-cubeta{display:flex;align-items:center;gap:6px;min-height:28px}
.ld-cubeta .n{width:62px;flex:none;white-space:nowrap;color:var(--tenue);font:12px ui-monospace,Menlo,monospace}
.ld-cubeta .celda{flex:none;white-space:nowrap}
.ld-cubeta{flex-wrap:wrap}
.ld-cubeta.activa .n{color:var(--rio);font-weight:700}
.ld-hash{border:1px dashed var(--rio);border-radius:8px;padding:6px 8px;margin-bottom:8px;min-height:44px;font:12.5px/1.5 ui-monospace,Menlo,monospace}
.ld-cont{display:flex;gap:16px;margin-top:10px;font-size:13px}
.ld-cont b{font-size:20px;color:var(--titulo)}
`;

const MUNICIPIOS = [
  ["Leticia", "91001"], ["Medellín", "05001"], ["Barranquilla", "08001"], ["Bogotá", "11001"],
  ["Cartagena", "13001"], ["Tunja", "15001"], ["Manizales", "17001"], ["Popayán", "19001"],
  ["Montería", "23001"], ["Neiva", "41001"], ["Riohacha", "44001"], ["Pasto", "52001"],
];
const CUBETAS = 8;

// Hash didáctico (no es el de Python, que cambia en cada sesión): suma de códigos de las letras.
const hashDidactico = (s) => [...s].reduce((a, c, i) => a + c.codePointAt(0) * (i + 1), 0);

function render({ model, el }) {
  const get = leer(model);
  const datos = get("municipios", MUNICIPIOS);
  const opciones = datos.map(([m]) => `<option>${m}</option>`).join("");
  const { $, $$, fin } = montar(el, CSS, `
    <h4>${get("titulo", "¿Dónde está el código DIVIPOLA de un municipio?")}</h4>
    <p class="sub">La misma información guardada de dos formas. La lista se revisa elemento por elemento; el diccionario calcula dónde está la clave.</p>
    <div class="ctrl">Buscar <select>${opciones}</select>
      <button class="prim" data-a="ambas">Buscar en las dos</button><button data-a="lista">Solo lista</button><button data-a="dic">Solo diccionario</button></div>
    <div class="ld-grid">
      <div class="ld-panel"><h5>Lista de pares <code>[("Leticia", "91001"), …]</code></h5><div class="ld-lista"></div>
        <div class="ld-cont"><span>Comparaciones: <b class="cl">0</b></span></div></div>
      <div class="ld-panel"><h5>Diccionario <code>{"Leticia": "91001", …}</code></h5>
        <div class="ld-hash"><span style="color:var(--tenue)">hash(clave) % ${CUBETAS} da la cubeta</span></div><div class="ld-cubetas"></div>
        <div class="ld-cont"><span>Comparaciones: <b class="cd">0</b></span></div></div>
    </div>
    <p class="pie">Con 12 municipios la diferencia es pequeña. Con los 1 122 municipios de Colombia, la lista necesita en promedio unas 560 comparaciones y el diccionario sigue necesitando una o dos.</p>`);

  const sel = $("select");
  sel.value = get("buscar", "Montería");
  const listaEl = $(".ld-lista"), cubEl = $(".ld-cubetas"), hashEl = $(".ld-hash");

  const celdasLista = datos.map(([m, c], i) => {
    const d = document.createElement("div");
    d.className = "celda";
    d.innerHTML = `<span class="i">${i}</span><span>("${m}", "${c}")</span>`;
    listaEl.appendChild(d);
    return d;
  });
  const filas = Array.from({ length: CUBETAS }, (_, i) => {
    const f = document.createElement("div");
    f.className = "ld-cubeta";
    f.innerHTML = `<span class="n">cubeta ${i}</span>`;
    cubEl.appendChild(f);
    return f;
  });
  const enCubeta = {};
  for (const [m, c] of datos) {
    const k = hashDidactico(m) % CUBETAS;
    const d = document.createElement("div");
    d.className = "celda";
    d.innerHTML = `<span>${m}: ${c}</span>`;
    filas[k].appendChild(d);
    (enCubeta[k] ??= []).push([m, d]);
  }

  let turno = 0;
  const limpiar = () => $$(".celda").forEach((c) => c.classList.remove("mira", "hallado"));

  async function lista(t) {
    $(".cl").textContent = 0;
    for (let i = 0; i < datos.length; i++) {
      if (t !== turno) return;
      celdasLista[i].classList.add("mira");
      $(".cl").textContent = i + 1;
      await espera(380);
      if (datos[i][0] === sel.value) { celdasLista[i].classList.replace("mira", "hallado"); return; }
      celdasLista[i].classList.remove("mira");
    }
  }
  async function dic(t) {
    $(".cd").textContent = 0;
    filas.forEach((f) => f.classList.remove("activa"));
    const m = sel.value, h = hashDidactico(m), k = h % CUBETAS;
    hashEl.innerHTML = `hash("${m}") = <b>${h}</b>`;
    await espera(700); if (t !== turno) return;
    hashEl.innerHTML += `<br>${h} % ${CUBETAS} = <b style="color:var(--rio)">${k}</b> → ir directo a la cubeta ${k}`;
    filas[k].classList.add("activa");
    await espera(600);
    let n = 0;
    for (const [nombre, d] of enCubeta[k]) {
      if (t !== turno) return;
      n++; $(".cd").textContent = n;
      d.classList.add("mira");
      await espera(450);
      if (nombre === m) { d.classList.replace("mira", "hallado"); break; }
      d.classList.remove("mira");
    }
    if (enCubeta[k].length > 1) hashEl.innerHTML += `<br><span style="color:var(--tierra)">Colisión: ${enCubeta[k].length} claves comparten la cubeta y se comparan entre sí.</span>`;
  }
  const correr = (q) => () => { turno++; limpiar(); const t = turno; if (q !== "dic") lista(t); if (q !== "lista") dic(t); };
  $('[data-a="ambas"]').onclick = correr("ambas");
  $('[data-a="lista"]').onclick = correr("lista");
  $('[data-a="dic"]').onclick = correr("dic");
  sel.onchange = correr("ambas");
  return fin;
}

export default { render };
