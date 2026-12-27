// Una convolución de 3 × 3 sobre una imagen de 12 × 12: el filtro se desliza y en cada lugar suma productos.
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
.cv-g{display:grid;grid-template-columns:1fr 150px 1fr;gap:14px;align-items:center}
.cv-g svg{width:100%;height:auto;display:block}
.cv-g figure{margin:0}.cv-g figcaption{font-weight:600;font-size:13px;margin-bottom:4px}
.cv-k{display:grid;grid-template-columns:repeat(3,1fr);gap:3px}
.cv-k span{text-align:center;border:1.5px solid var(--tierra);border-radius:5px;padding:5px 0;font:13px ui-monospace,Menlo,monospace;background:var(--marca)}
.cv-cuenta{min-height:3.2em;margin-top:8px;font:12.5px/1.6 ui-monospace,Menlo,monospace}
.cv svg rect.tocar{cursor:pointer}
@media (max-width:560px){.cv-g{grid-template-columns:1fr 1fr}.cv-g figure.k{grid-column:1/3;order:3}.cv-k{max-width:170px}.ed button,.ed select{min-height:44px}}
`;
const N = 12, M = N - 2, L = 20;
const IMG = {
  rio: { nombre: "Un río inclinado", f: (i, j) => (Math.abs(j - 3 - i * .45) < 1.3 ? 1 : 7) },
  casa: { nombre: "Una casa", f: (i, j) => (i > 2 && i < 9 && j > 2 && j < 9 ? 9 : 2) },
  luz: { nombre: "Luz que aumenta poco a poco", f: (i, j) => Math.round(j * 9 / 11) },
};
const FIL = {
  vert: { nombre: "Bordes verticales", k: [-1, 0, 1, -2, 0, 2, -1, 0, 1], nota: "Resta la izquierda de la derecha. Donde el tono no cambia de lado a lado, da cero." },
  horiz: { nombre: "Bordes horizontales", k: [-1, -2, -1, 0, 0, 0, 1, 2, 1], nota: "Resta lo de arriba de lo de abajo. No reacciona a un borde vertical recto." },
  igual: { nombre: "No hace nada", k: [0, 0, 0, 0, 1, 0, 0, 0, 0], nota: "Copia el píxel del centro." },
  prom: { nombre: "Promedio (suaviza)", k: Array(9).fill(1), div: 9, nota: "Cada píxel se mezcla con sus vecinos: los bordes se vuelven borrosos." },
};
const s = (v) => String(Math.round(v * 10) / 10).replace("-", "−").replace(".", ",");

function render({ el }) {
  const { caja, $, fin } = montar(el, CSS, `<h4>Un filtro que recorre la imagen</h4>
    <p class="sub">Imagen de 12 × 12 con tonos de 0 (oscuro) a 9 (claro). El filtro cubre 9 píxeles, multiplica y suma. Toque cualquier casilla del resultado para ver su cuenta.</p>
    <div class="ctrl"><label>Imagen <select data-i>${Object.entries(IMG).map(([k, v]) => `<option value="${k}">${v.nombre}</option>`).join("")}</select></label>
    <label>Filtro <select data-f>${Object.entries(FIL).map(([k, v]) => `<option value="${k}">${v.nombre}</option>`).join("")}</select></label>
    <button class="prim" data-play>▶ Recorrer</button><button data-uno>Un paso</button><button data-todo>Ver completo</button></div>
    <div class="cv-g"><figure><figcaption>Imagen</figcaption><svg class="a" viewBox="0 0 ${N * L} ${N * L}" role="img" aria-label="Imagen de entrada"></svg></figure>
    <figure class="k"><figcaption>Filtro</figcaption><div class="cv-k"></div></figure>
    <figure><figcaption>Resultado</figcaption><svg class="b" viewBox="0 0 ${N * L} ${N * L}" role="img" aria-label="Resultado de la convolución"></svg></figure></div>
    <div class="consola cv-cuenta"></div><p class="pie"></p>`);
  caja.classList.add("cv");
  let im = "rio", fi = "vert", A, B, pos = -1, hasta = -1, reloj = 0;
  const gris = (t) => `rgb(${[0, 1, 2].map((c) => Math.round([28, 38, 52][c] + ([245, 243, 236][c] - [28, 38, 52][c]) * t)).join(",")})`;
  function calcula() {
    A = Array.from({ length: N }, (_, i) => Array.from({ length: N }, (_, j) => IMG[im].f(i, j)));
    const { k, div = 1 } = FIL[fi];
    B = Array.from({ length: M * M }, (_, p) => { const i = Math.floor(p / M), j = p % M; return k.reduce((t, v, q) => t + v * A[i + Math.floor(q / 3)][j + q % 3], 0) / div; });
    $(".cv-k").innerHTML = k.map((v) => `<span>${div > 1 ? "1/9" : s(v)}</span>`).join(""); $(".pie").textContent = FIL[fi].nota; hasta = -1; pos = -1; pinta();
  }
  function pinta() {
    const i = Math.floor(pos / M), j = pos % M, dif = fi === "vert" || fi === "horiz", top = dif ? 36 : 9;
    $(".a").innerHTML = A.flatMap((f, y) => f.map((v, x) => `<rect x="${x * L}" y="${y * L}" width="${L}" height="${L}" fill="${gris(v / 9)}"/><text x="${x * L + L / 2}" y="${y * L + 14}" text-anchor="middle" font-size="10" fill="${v > 4 ? "#1c2634" : "#f5f3ec"}">${v}</text>`)).join("") + (pos >= 0 ? `<rect x="${j * L}" y="${i * L}" width="${3 * L}" height="${3 * L}" fill="none" stroke="var(--tierra)" stroke-width="4"/>` : "");
    // Con filtros de borde: gris medio = cero, claro = positivo, oscuro = negativo
    const max = dif ? Math.max(...B.map(Math.abs), 1) : top;
    $(".b").innerHTML = `<rect width="${N * L}" height="${N * L}" fill="var(--suave)"/>` + B.map((v, p) => { const x = (p % M + 1) * L, y = (Math.floor(p / M) + 1) * L, ve = p <= hasta, t = dif ? .5 + v / max / 2 : v / max; return `<rect class="tocar" data-p="${p}" x="${x}" y="${y}" width="${L}" height="${L}" fill="${ve ? gris(t) : "var(--fondo)"}" stroke="${ve ? "none" : "var(--borde)"}"/>` + (ve ? `<text pointer-events="none" x="${x + L / 2}" y="${y + 13.5}" text-anchor="middle" font-size="${dif ? 8.5 : 9.5}" fill="${t > .45 ? "#1c2634" : "#f5f3ec"}">${s(v)}</text>` : ""); }).join("") + (pos >= 0 ? `<rect x="${(j + 1) * L}" y="${(i + 1) * L}" width="${L}" height="${L}" fill="none" stroke="var(--tierra)" stroke-width="3" pointer-events="none"/>` : "");
    if (pos < 0) $(".cv-cuenta").textContent = "Presione «Recorrer» o toque una casilla del resultado.";
    else { const { k, div } = FIL[fi], ter = k.map((v, q) => [v, A[i + Math.floor(q / 3)][j + q % 3]]).filter(([v]) => v); $(".cv-cuenta").textContent = `fila ${i + 1}, columna ${j + 1}:\n` + (div ? `(${ter.map(([, a]) => a).join(" + ")}) / 9` : ter.map(([v, a]) => `${v < 0 ? `(${s(v)})` : v}×${a}`).join(" + ")) + ` = ${s(B[pos])}`; }
  }
  const para = () => { clearInterval(reloj); reloj = 0; $("[data-play]").textContent = "▶ Recorrer"; };
  const paso = () => { if (hasta >= M * M - 1) return para(); hasta++; pos = hasta; pinta(); if (hasta >= M * M - 1) para(); };
  $("[data-uno]").onclick = () => { para(); if (hasta >= M * M - 1) hasta = -1; paso(); };
  $("[data-play]").onclick = () => { if (reloj) return para(); if (hasta >= M * M - 1) hasta = -1; $("[data-play]").textContent = "❚❚ Pausar"; reloj = setInterval(paso, 140); };
  $("[data-todo]").onclick = () => { para(); hasta = M * M - 1; if (pos < 0) pos = 0; pinta(); };
  $("[data-i]").onchange = (e) => { para(); const c = hasta; im = e.target.value; calcula(); if (c >= M * M - 1) $("[data-todo]").click(); };
  $("[data-f]").onchange = (e) => { para(); const c = hasta; fi = e.target.value; calcula(); if (c >= M * M - 1) $("[data-todo]").click(); };
  $(".b").onclick = (e) => { const p = e.target.dataset.p; if (p === undefined) return; para(); pos = +p; hasta = Math.max(hasta, pos); pinta(); };
  calcula();
  return () => { para(); fin(); };
}
export default { render };
