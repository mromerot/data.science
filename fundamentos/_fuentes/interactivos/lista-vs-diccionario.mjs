// Buscar una clave en una lista (recorrido, O(n)) frente a un diccionario (tabla hash, O(1)).
import { montar, espera, leer } from "./base.mjs";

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
