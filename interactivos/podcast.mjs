// Reproductor del pódcast de la portada. El MP3 lo publica MyST por medio de un enlace {download} de la misma
// página (así la ruta sirve con o sin BASE_URL); el widget toma de ahí su dirección.
// Uso: {"archivo": "podcast-libro", "titulo": "…", "nota": "…"}
const CSS = `
.pod{--fondo:#f7f9fc;--borde:#d6dbe4;--titulo:#14325c;--tenue:#5b6577;
  font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--fondo);
  border:1px solid var(--borde);border-radius:12px;padding:12px 14px;margin:1rem 0}
.pod.oscuro{--fondo:#162033;--borde:#2b3950;--titulo:#cfe0ff;--tenue:#9aa7bd}
.pod .cab{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:4px 12px;margin-bottom:8px}
.pod b{color:var(--titulo)}
.pod span,.pod p{color:var(--tenue);font-size:13px}
.pod p{margin:8px 0 0}
.pod audio{width:100%;display:block}`;

function render({ model, el }) {
  const estilo = document.createElement("style");
  estilo.textContent = CSS;
  const caja = document.createElement("div");
  caja.className = "pod";
  caja.innerHTML = `<div class="cab"><b></b><span></span></div><audio controls preload="metadata"></audio><p></p>`;
  caja.querySelector("b").textContent = `🎧 ${model.get("titulo")}`;
  caja.querySelector("p").textContent = model.get("nota") ?? "";
  const audio = caja.querySelector("audio");
  audio.setAttribute("aria-label", model.get("titulo"));
  audio.addEventListener("loadedmetadata", () => {
    if (Number.isFinite(audio.duration)) caja.querySelector("span").textContent = `${Math.round(audio.duration / 60)} min`;
  });
  el.append(estilo, caja);

  // MyST recorta a 20 caracteres el nombre del archivo publicado y le agrega un código
  const sel = `a[href*="${model.get("archivo").slice(0, 20)}"][href$=".mp3"]`;
  const buscar = () => {
    const enlace = document.querySelector(sel);
    if (enlace) audio.src = enlace.href;
    return Boolean(enlace);
  };
  let intentos = 0;
  const reloj = buscar() ? null : setInterval(() => { if (buscar() || ++intentos > 40) clearInterval(reloj); }, 250);

  const tema = () => caja.classList.toggle("oscuro", document.documentElement.classList.contains("dark"));
  tema();
  const obs = new MutationObserver(tema);
  obs.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
  return () => { clearInterval(reloj); obs.disconnect(); audio.pause(); };
}

export default { render };
