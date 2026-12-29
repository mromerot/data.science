// Ejecuta una app de streamlit/apps dentro de la página con stlite (Streamlit sobre WebAssembly), solo si se pide.
// Uso: {"app": "03_controles.py", "archivos": ["datos/emergencias.csv.gz"], "alto": 640}
const STLITE = "https://cdn.jsdelivr.net/npm/@stlite/browser@1.16.0/build";      // trae Streamlit 1.69.0
const APPS = "https://raw.githubusercontent.com/mromerot/data.science/main/streamlit/apps/";
const CSS = `
.av{--fondo:#fff;--borde:#d9e1ea;--texto:#2b3440;--tenue:#5b6775;--rio:#1a6fa3;--boton:#fff;
  font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--texto);background:var(--fondo);
  border:1px solid var(--borde);border-radius:12px;padding:14px 16px;margin:1rem 0}
.av.oscuro{--fondo:#151b23;--borde:#33404f;--texto:#d7dee7;--tenue:#94a2b3;--rio:#5aa9dc;--boton:#0b1520}
.av .fila{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center}
.av button{font:600 14px system-ui,sans-serif;color:var(--boton);background:var(--rio);border:0;border-radius:7px;padding:8px 14px;cursor:pointer}
.av button:focus-visible{outline:3px solid var(--texto);outline-offset:2px}
.av small{color:var(--tenue);font-size:13px;flex:1 1 220px}
.av iframe{display:block;width:100%;border:1px solid var(--borde);border-radius:8px;margin-top:12px;background:#fff}`;

const pagina = (app, archivos) => {
  const files = Object.fromEntries([app, ...archivos].map((f) => [f, { url: APPS + f }]));
  const opciones = JSON.stringify({ entrypoint: app, files, streamlitConfig: { "client.toolbarMode": "minimal" } });
  return `<!doctype html><html lang="es"><head><meta charset="utf-8"><title>${app}</title>
<link rel="stylesheet" href="${STLITE}/stlite.css"></head><body style="margin:0"><div id="root"></div>
<script type="module">import { mount } from "${STLITE}/stlite.js"; mount(${opciones}, document.getElementById("root"));</script></body></html>`;
};

function render({ model, el }) {
  const app = model.get("app"), archivos = model.get("archivos") ?? [], alto = model.get("alto") ?? 600;
  const estilo = document.createElement("style");
  estilo.textContent = CSS;
  const caja = document.createElement("div");
  caja.className = "av";
  caja.innerHTML = `<div class="fila"><button type="button"></button>
    <small>Corre en su navegador, sin instalar nada. La primera vez descarga unos 30 MB y tarda cerca de medio minuto.</small></div>`;
  el.append(estilo, caja);
  const boton = caja.querySelector("button");
  let marco = null;
  const pintar = () => { boton.textContent = marco ? "Cerrar la app" : "Abrir la app aquí"; };
  boton.addEventListener("click", () => {
    if (marco) { marco.remove(); marco = null; } else {
      marco = document.createElement("iframe");
      marco.title = `App de Streamlit: ${app}`;
      marco.style.height = `${alto}px`;
      marco.srcdoc = pagina(app, archivos);
      caja.append(marco);
    }
    pintar();
  });
  pintar();
  const tema = () => caja.classList.toggle("oscuro", document.documentElement.classList.contains("dark"));
  tema();
  const obs = new MutationObserver(tema);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
  return () => obs.disconnect();
}

export default { render };
