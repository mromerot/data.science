// Descargar todos los registros de una API por páginas ($limit y $offset), con límite de tasa (429)
// y reintentos con espera exponencial. Los tiempos están acelerados para verlos.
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
.ap-escena{display:grid;grid-template-columns:120px 1fr 120px;align-items:center;gap:8px;margin:10px 0}
.ap-nodo{border:2px solid var(--borde);border-radius:12px;padding:10px 6px;text-align:center;background:var(--suave);font-size:12.5px}
.ap-nodo b{display:block;color:var(--titulo);font-size:13.5px}
.ap-cable{position:relative;height:64px}
.ap-cable:before{content:"";position:absolute;left:0;right:0;top:50%;border-top:2px dashed var(--borde)}
.ap-paq{position:absolute;top:50%;transform:translate(-50%,-50%);padding:3px 8px;border-radius:999px;font:600 11.5px ui-monospace,Menlo,monospace;
  color:#fff;white-space:nowrap;transition:left .55s linear}
.ap-barra{height:16px;border-radius:999px;background:var(--suave);border:1px solid var(--borde);overflow:hidden}
.ap-barra div{height:100%;background:var(--bosque);width:0;transition:width .4s}
.ap-estad{display:flex;gap:18px;flex-wrap:wrap;font-size:13px;margin:8px 0}
.ap-estad b{color:var(--titulo);font-size:17px}
.ap-log{max-height:170px;overflow:auto}
.ap-log .ok{color:#7ed49a}.ap-log .lim{color:#ff7b72}.ap-log .esp{color:#e3b341}
`;

function render({ model, el }) {
  const get = leer(model);
  const TOTAL = get("total", 6506);
  const { $, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Descargar una API por páginas")}</h4>
    <p class="sub">La API de datos.gov.co entrega como máximo <code>$limit</code> filas por petición. Para traer las ${TOTAL.toLocaleString("es-CO")} filas del conjunto se piden páginas sucesivas moviendo <code>$offset</code>.</p>
    <div class="ctrl">Filas por página <select class="lim"><option>500</option><option selected>1000</option><option>2000</option></select>
      <label><input type="checkbox" class="tasa" checked> simular límite de tasa (HTTP 429)</label>
      <button class="prim" data-a="ir">Descargar</button><button data-a="parar">Detener</button></div>
    <div class="ap-escena"><div class="ap-nodo"><b>Su programa</b>requests</div><div class="ap-cable"></div><div class="ap-nodo srv"><b>Servidor</b>datos.gov.co</div></div>
    <div class="ap-barra"><div></div></div>
    <div class="ap-estad"><span>Peticiones <b class="np">0</b></span><span>Filas recibidas <b class="nf">0</b></span><span>Rechazos 429 <b class="nr">0</b></span><span>Tiempo simulado <b class="nt">0,0 s</b></span></div>
    <div class="consola ap-log"><span class="c"># Pulse «Descargar»</span></div>`);

  const cable = $(".ap-cable"), log = $(".ap-log");
  let turno = 0;
  const escribir = (h) => { log.insertAdjacentHTML("beforeend", "\n" + h); log.scrollTop = log.scrollHeight; };

  async function viajar(texto, color, ida, t) {
    const p = document.createElement("div");
    p.className = "ap-paq";
    p.style.background = color;
    p.textContent = texto;
    p.style.left = ida ? "8%" : "92%";
    cable.appendChild(p);
    await espera(30);
    p.style.left = ida ? "92%" : "8%";
    await espera(600);
    p.remove();
    return t === turno;
  }

  $('[data-a="ir"]').onclick = async () => {
    const t = ++turno;
    const lim = Number($(".lim").value), tasa = $(".tasa").checked;
    let offset = 0, pet = 0, filas = 0, rech = 0, reloj = 0, seguidas = 0;
    log.innerHTML = '<span class="c"># import requests, time</span>';
    const act = () => {
      $(".np").textContent = pet; $(".nf").textContent = filas.toLocaleString("es-CO"); $(".nr").textContent = rech;
      $(".nt").textContent = reloj.toFixed(1).replace(".", ",") + " s"; $(".ap-barra div").style.width = (100 * filas / TOTAL) + "%";
    };
    act();
    while (t === turno) {
      pet++; reloj += 0.3; seguidas++;
      escribir(`GET /resource/2343-nuqp.json?$limit=${lim}&$offset=${offset}`);
      if (!(await viajar(`$offset=${offset}`, "#1a6fa3", true, t))) return;
      if (tasa && seguidas >= 3 && rech < 6) {          // el servidor rechaza cada tercera petición seguida
        rech++;
        const intento = rech;
        const esperaS = 2 ** Math.min(intento - 1, 3);
        if (!(await viajar("429 Too Many Requests", "#c2410c", false, t))) return;
        escribir(`<span class="lim">  ← 429: demasiadas peticiones</span>`);
        escribir(`<span class="esp">  esperar ${esperaS} s (espera exponencial) y reintentar</span>`);
        reloj += esperaS; act();
        await espera(350 * esperaS);
        seguidas = 0;   // el reintento repite la misma página (y cuenta como otra petición)
        continue;
      }
      const n = Math.max(0, Math.min(lim, TOTAL - offset));
      if (!(await viajar(`200 · ${n} filas`, n ? "#2e7d32" : "#6b7785", false, t))) return;
      filas += n; reloj += 0.4 + n / 4000; act();
      escribir(`<span class="ok">  ← 200 OK: ${n} filas</span>`);
      if (n < lim) { escribir(`<span class="c"># La página trajo menos de ${lim} filas: no hay más. Total: ${filas}</span>`); break; }
      offset += lim;
    }
  };
  $('[data-a="parar"]').onclick = () => { turno++; escribir('<span class="c"># Detenido</span>'); };
  return fin;
}

export default { render };
