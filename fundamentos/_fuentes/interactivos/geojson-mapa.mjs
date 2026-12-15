// Editor de GeoJSON con mapa en vivo para el libro «Herramientas de ciencia de datos».
// Izquierda: el texto GeoJSON, validado mientras se escribe (JSON y reglas de RFC 7946).
// Derecha: las geometrías dibujadas sobre el contorno de Colombia, con retícula de longitud y latitud.
// Clic en una geometría: muestra su ruta en Python y sus propiedades.

// Contorno de Colombia continental simplificado (MGN 2020 del DANE vía geoBoundaries, CC BY 4.0)
const CONTORNO = [[-76.59,0.22],[-77.53,0.4],[-77.48,0.66],[-77.66,0.82],[-78.18,0.94],[-79.01,1.65],[-78.96,1.68],[-78.93,1.74],[-78.87,1.79],[-78.83,1.82],[-78.55,1.76],[-78.71,2.17],[-78.45,2.59],[-78.05,2.56],[-77.77,2.65],[-77.05,3.9],[-77.28,3.84],[-77.18,4.05],[-77.36,3.93],[-77.53,4.13],[-77.29,4.74],[-77.39,5.44],[-77.54,5.48],[-77.24,5.76],[-77.48,6.19],[-77.33,6.55],[-77.7,6.84],[-77.68,7.04],[-77.89,7.22],[-77.73,7.7],[-77.56,7.51],[-77.14,7.95],[-77.41,8.65],[-76.93,8.09],[-76.89,8.13],[-76.83,8.14],[-76.83,8.13],[-76.82,8.14],[-76.81,8.13],[-76.81,8.13],[-76.92,7.92],[-76.75,7.92],[-76.76,8.4],[-76.94,8.55],[-76.34,8.92],[-75.95,9.44],[-75.62,9.44],[-75.52,10.24],[-75.67,10.14],[-75.7,10.14],[-75.5,10.3],[-75.51,10.57],[-75.26,10.8],[-74.85,11.11],[-74.29,10.99],[-74.11,11.35],[-73.28,11.29],[-72.23,11.89],[-72.14,12.24],[-71.93,12.15],[-71.67,12.46],[-71.3,12.35],[-71.14,12.0],[-71.97,11.65],[-72.25,11.14],[-72.65,10.88],[-72.95,9.84],[-73.35,9.18],[-73.01,9.29],[-72.95,9.09],[-72.77,9.11],[-72.35,8.16],[-72.48,7.49],[-72.2,7.38],[-72.05,7.04],[-70.12,6.98],[-69.43,6.11],[-67.81,6.32],[-67.47,6.21],[-67.62,5.48],[-67.85,5.3],[-67.86,4.53],[-67.31,3.38],[-67.86,2.79],[-67.61,2.81],[-67.19,2.35],[-66.85,1.23],[-67.09,1.17],[-67.15,1.83],[-67.4,2.23],[-67.9,1.81],[-68.2,2.03],[-68.16,1.73],[-69.84,1.71],[-69.84,1.07],[-69.24,1.06],[-69.12,0.64],[-69.48,0.74],[-70.05,0.56],[-70.04,-0.19],[-69.61,-0.5],[-69.4,-1.13],[-69.95,-4.23],[-70.28,-3.82],[-70.71,-3.8],[-70.06,-2.76],[-70.3,-2.5],[-71.0,-2.21],[-71.39,-2.41],[-71.73,-2.14],[-72.16,-2.48],[-72.93,-2.46],[-73.17,-2.24],[-73.15,-1.81],[-73.53,-1.71],[-73.57,-1.32],[-74.27,-0.98],[-74.39,-0.54],[-74.79,-0.19],[-75.81,0.05],[-76.27,0.44],[-76.59,0.22]];

const EJEMPLOS = {
  "Punto": { type: "Point", coordinates: [-75.881, 8.748] },
  "Línea": {
    type: "Feature",
    geometry: { type: "LineString", coordinates: [[-75.881, 8.748], [-75.397, 9.304], [-75.514, 10.391]] },
    properties: { nombre: "Ruta Montería – Sincelejo – Cartagena", km: 250 },
  },
  "Polígono con hueco": {
    type: "Feature",
    geometry: {
      type: "Polygon",
      coordinates: [
        [[-76.2, 8.4], [-75.5, 8.4], [-75.5, 9.1], [-76.2, 9.1], [-76.2, 8.4]],
        [[-76.0, 8.6], [-76.0, 8.9], [-75.7, 8.9], [-75.7, 8.6], [-76.0, 8.6]],
      ],
    },
    properties: { nombre: "Zona de ejemplo", nota: "el segundo anillo es un hueco" },
  },
  "Colección": {
    type: "FeatureCollection",
    features: [
      { type: "Feature", geometry: { type: "Point", coordinates: [-75.881, 8.748] }, properties: { municipio: "Montería", evento: "Inundación", personas: 1520 } },
      { type: "Feature", geometry: { type: "Point", coordinates: [-76.658, 5.694] }, properties: { municipio: "Quibdó", evento: "Inundación", personas: 2310 } },
      { type: "Feature", geometry: { type: "Point", coordinates: [-72.907, 11.544] }, properties: { municipio: "Riohacha", evento: "Vendaval", personas: 85 } },
      { type: "Feature", geometry: { type: "Point", coordinates: [-75.282, 2.927] }, properties: { municipio: "Neiva", evento: "Incendio forestal", personas: 0 } },
    ],
  },
  "Error: [lat, lon]": { type: "Feature", geometry: { type: "Point", coordinates: [8.748, -75.881] }, properties: { municipio: "Montería", nota: "orden invertido" } },
};

const CSS = `
.gm{--fondo:#1b1d21;--panel:#232529;--borde:#3a3d44;--texto:#d6d9de;--tenue:#8a9099;--clave:#5fb3f5;
  --cad:#f0a060;--num:#7ed49a;--acento:#3d8bfd;--mar:#16202b;--tierra:#26313d;--linea:#3b4a5a;
  font:13px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--texto);background:var(--fondo);
  border:1px solid var(--borde);border-radius:10px;overflow:hidden;margin:1rem 0}
.gm *{box-sizing:border-box}
.gm-barra{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 10px;background:var(--panel);border-bottom:1px solid var(--borde)}
.gm-barra b{letter-spacing:.04em;margin-right:6px}
.gm button{font:12px system-ui,sans-serif;color:var(--texto);background:#2e3137;border:1px solid var(--borde);border-radius:6px;padding:4px 9px;cursor:pointer}
.gm button:hover{border-color:var(--acento)}
.gm button.on{background:var(--acento);border-color:var(--acento);color:#fff}
.gm-cuerpo{display:grid;grid-template-columns:minmax(200px,40%) 1fr;height:480px}
@media (max-width:760px){.gm-cuerpo{grid-template-columns:1fr;grid-template-rows:220px 360px;height:auto}}
.gm-editor{display:flex;flex-direction:column;border-right:1px solid var(--borde);min-height:0}
.gm-estado{padding:5px 10px;font-size:12px;border-bottom:1px solid var(--borde);color:var(--num);max-height:72px;overflow:auto}
.gm-estado .mal{color:#ff7b72}.gm-estado .aviso{color:#e3b341}
.gm textarea{flex:1;width:100%;resize:none;border:0;outline:0;padding:10px;background:var(--fondo);color:var(--texto);
  font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;tab-size:2;white-space:pre}
.gm-mapa{position:relative;min-height:0;background:var(--mar)}
.gm svg{width:100%;height:100%;display:block}
.gm-cursor{position:absolute;left:8px;bottom:8px;font:11.5px ui-monospace,Menlo,monospace;color:var(--tenue);background:#0009;padding:2px 6px;border-radius:4px}
.gm-info{padding:7px 10px;border-top:1px solid var(--borde);background:var(--panel);min-height:34px;font:12.5px ui-monospace,Menlo,monospace;overflow-x:auto;white-space:nowrap}
.gm-info .t{color:var(--tenue);font-family:system-ui,sans-serif}
.gm-info code{color:var(--cad)}
.gm .geo{cursor:pointer}
.gm .geo:hover{filter:brightness(1.35)}
.gm .geo.sel *{stroke:#fff;stroke-width:2.5}
`;

const ns = "http://www.w3.org/2000/svg";
const PALETA = ["#3d8bfd", "#f0a060", "#7ed49a", "#c99cf5", "#ff7b72", "#5fd3d3"];

function render({ model, el: raiz }) {
  const get = (k, d) => { try { const v = model.get(k); return v === undefined ? d : v; } catch { return d; } };
  const ejemplos = get("ejemplos", EJEMPLOS);
  const nombreVar = get("variable", "geo");
  const estilo = document.createElement("style");
  estilo.textContent = CSS;
  const caja = document.createElement("div");
  caja.className = "gm";
  caja.innerHTML = `
    <div class="gm-barra"><b>${get("titulo", "Editor de GeoJSON")}</b><span class="ej"></span></div>
    <div class="gm-cuerpo">
      <div class="gm-editor"><div class="gm-estado"></div><textarea spellcheck="false"></textarea></div>
      <div class="gm-mapa"><svg></svg><div class="gm-cursor">lon —, lat —</div></div>
    </div>
    <div class="gm-info"><span class="t">Haga clic en una geometría del mapa para ver su ruta en Python y sus propiedades.</span></div>`;
  raiz.append(estilo, caja);
  const $ = (s) => caja.querySelector(s);
  const ta = $("textarea"), estado = $(".gm-estado"), svg = $("svg"), mapa = $(".gm-mapa"), info = $(".gm-info"), cursor = $(".gm-cursor");

  const cajaEj = $(".ej");
  for (const nombre of Object.keys(ejemplos)) {
    const b = document.createElement("button");
    b.textContent = nombre;
    b.onclick = () => { ta.value = JSON.stringify(ejemplos[nombre], null, 2); seleccion = null; actualizar(); };
    cajaEj.appendChild(b);
  }
  const marcarEj = () => {
    let actual; try { actual = JSON.stringify(JSON.parse(ta.value)); } catch { actual = null; }
    cajaEj.querySelectorAll("button").forEach((b) => b.classList.toggle("on", JSON.stringify(ejemplos[b.textContent]) === actual));
  };

  // ---- Lectura y validación ----------------------------------------------------------
  // Convierte cualquier objeto GeoJSON en una lista de {geom, props, pasos}.
  function aplanar(o, pasos, props, avisos) {
    if (!o || typeof o !== "object" || Array.isArray(o)) { avisos.push(["mal", `${ruta(pasos)} debe ser un objeto con "type".`]); return []; }
    switch (o.type) {
      case "FeatureCollection":
        if (!Array.isArray(o.features)) { avisos.push(["mal", `FeatureCollection sin lista "features".`]); return []; }
        return o.features.flatMap((f, i) => aplanar(f, [...pasos, "features", i], null, avisos));
      case "Feature":
        if (!("geometry" in o)) avisos.push(["mal", `${ruta(pasos)}: un Feature necesita "geometry".`]);
        if (!("properties" in o)) avisos.push(["aviso", `${ruta(pasos)}: un Feature debe tener "properties" (puede ser null).`]);
        return o.geometry ? aplanar(o.geometry, [...pasos, "geometry"], o.properties ?? {}, avisos).map((g) => ({ ...g, feature: pasos })) : [];
      case "GeometryCollection":
        return (o.geometries ?? []).flatMap((g, i) => aplanar(g, [...pasos, "geometries", i], props, avisos));
      case "Point": case "MultiPoint": case "LineString": case "MultiLineString": case "Polygon": case "MultiPolygon":
        revisar(o, pasos, avisos);
        return [{ geom: o, props: props ?? {}, pasos }];
      default:
        avisos.push(["mal", `${ruta(pasos)}: "type": ${JSON.stringify(o.type)} no es un tipo GeoJSON.`]);
        return [];
    }
  }
  function revisar(g, pasos, avisos) {
    const posiciones = [];
    const pos = (p) => {
      if (!Array.isArray(p) || p.length < 2 || p.some((x) => typeof x !== "number")) { avisos.push(["mal", `${ruta(pasos)}: cada posición es [longitud, latitud] con números.`]); return; }
      posiciones.push(p);
    };
    const c = g.coordinates;
    try {
      if (g.type === "Point") pos(c);
      if (g.type === "MultiPoint" || g.type === "LineString") c.forEach(pos);
      if (g.type === "MultiLineString") c.forEach((l) => l.forEach(pos));
      const anillos = g.type === "Polygon" ? c : g.type === "MultiPolygon" ? c.flat() : [];
      anillos.forEach((a, i) => {
        a.forEach(pos);
        const [p, q] = [a[0], a[a.length - 1]];
        if (a.length < 4) avisos.push(["mal", `${ruta(pasos)}: un anillo necesita al menos 4 posiciones.`]);
        else if (p[0] !== q[0] || p[1] !== q[1]) avisos.push(["mal", `${ruta(pasos)}: el anillo ${i} no se cierra (la primera y la última posición deben ser iguales).`]);
      });
      if (g.type === "Polygon" && c.length) {
        if (area(c[0]) < 0) avisos.push(["aviso", "El anillo exterior va en sentido horario; RFC 7946 recomienda antihorario (y los huecos en sentido horario)."]);
      }
    } catch { avisos.push(["mal", `${ruta(pasos)}: "coordinates" no tiene la forma que exige ${g.type}.`]); }
    for (const [lon, lat] of posiciones) {
      if (Math.abs(lon) > 180 || Math.abs(lat) > 90) { avisos.push(["mal", `[${lon}, ${lat}] está fuera de rango: la longitud va de −180 a 180 y la latitud de −90 a 90.`]); break; }
      if (lat < -60 && lon > -20 && lon < 20) { avisos.push(["aviso", `[${lon}, ${lat}] cae en la Antártida. ¿Invirtió el orden? GeoJSON usa [longitud, latitud].`]); break; }
    }
  }
  const area = (a) => a.reduce((s, p, i) => { const q = a[(i + 1) % a.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
  const ruta = (pasos) => nombreVar + pasos.map((p) => (typeof p === "number" ? `[${p}]` : `["${p}"]`)).join("");

  // ---- Dibujo ---------------------------------------------------------------------
  let elementos = [], seleccion = null, proy = null;

  function todasPos(g) {
    const c = g.coordinates;
    switch (g.type) {
      case "Point": return [c];
      case "MultiPoint": case "LineString": return c;
      case "MultiLineString": case "Polygon": return c.flat();
      case "MultiPolygon": return c.flat(2);
    }
    return [];
  }

  function dibujar() {
    const r = mapa.getBoundingClientRect();
    const W = r.width || 600, H = r.height || 400;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    // Encuadre: los datos con un margen mínimo de 4°; si caen fuera de Colombia, se incluye el país para comparar.
    const datosPts = elementos.flatMap((e) => { try { return todasPos(e.geom).filter((p) => Math.abs(p[0]) <= 180 && Math.abs(p[1]) <= 90); } catch { return []; } });
    const caja = (ps) => ps.reduce(([a, b, c, d], [x, y]) => [Math.min(a, x), Math.min(b, y), Math.max(c, x), Math.max(d, y)], [Infinity, Infinity, -Infinity, -Infinity]);
    const col = caja(CONTORNO);
    let [x0, y0, x1, y1] = datosPts.length ? caja(datosPts) : col;
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
    if (cx < col[0] || cx > col[2] || cy < col[1] || cy > col[3]) [x0, y0, x1, y1] = caja([[x0, y0], [x1, y1], [col[0], col[1]], [col[2], col[3]]]);
    const MIN = 4;
    if (x1 - x0 < MIN) { const m = (x0 + x1) / 2; x0 = m - MIN / 2; x1 = m + MIN / 2; }
    if (y1 - y0 < MIN) { const m = (y0 + y1) / 2; y0 = m - MIN / 2; y1 = m + MIN / 2; }
    const k = Math.cos(((y0 + y1) / 2) * Math.PI / 180) || 1;   // equirrectangular con corrección de latitud media
    const pad = 28;
    const esc = Math.min((W - 2 * pad) / ((x1 - x0) * k || 1), (H - 2 * pad) / ((y1 - y0) || 1));
    const ox = (W - (x1 - x0) * k * esc) / 2, oy = (H - (y1 - y0) * esc) / 2;
    const X = (lon) => ox + (lon - x0) * k * esc, Y = (lat) => H - oy - (lat - y0) * esc;
    proy = { inv: (px, py) => [x0 + (px - ox) / (k * esc), y0 + (H - oy - py) / esc] };
    const d = (anillo) => anillo.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join("") + "Z";

    let html = "";
    // Retícula
    const span = Math.max(x1 - x0, y1 - y0);
    const paso = [0.5, 1, 2, 5, 10, 20, 30, 45].find((s) => span / s <= 8) ?? 60;
    for (let lon = Math.ceil(x0 / paso) * paso; lon <= x1; lon += paso)
      html += `<line x1="${X(lon)}" x2="${X(lon)}" y1="0" y2="${H}" stroke="#ffffff12"/><text x="${X(lon) + 3}" y="${H - 6}" font-size="10" fill="#8a9099">${lon}°</text>`;
    for (let lat = Math.ceil(y0 / paso) * paso; lat <= y1; lat += paso)
      html += `<line x1="0" x2="${W}" y1="${Y(lat)}" y2="${Y(lat)}" stroke="#ffffff12"/><text x="4" y="${Y(lat) - 3}" font-size="10" fill="#8a9099">${lat}°</text>`;
    html += `<path d="${d(CONTORNO)}" fill="var(--tierra)" stroke="var(--linea)" stroke-width="1"/>`;
    svg.innerHTML = html;

    elementos.forEach((e, i) => {
      const color = PALETA[i % PALETA.length];
      const sel = seleccion === i ? " sel" : "";
      const g = e.geom, c = g.coordinates;
      let s = "";
      try {
        const punto = (p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="6" fill="${color}" stroke="#0b0f14" stroke-width="1.5"/>`;
        const linea = (l) => `<path d="${l.map((p, j) => `${j ? "L" : "M"}${X(p[0])},${Y(p[1])}`).join("")}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`;
        const poli = (anillos) => `<path d="${anillos.map(d).join("")}" fill="${color}55" stroke="${color}" stroke-width="2" fill-rule="evenodd"/>`;
        if (g.type === "Point") s = punto(c);
        if (g.type === "MultiPoint") s = c.map(punto).join("");
        if (g.type === "LineString") s = linea(c) + c.map((p) => `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="3" fill="${color}"/>`).join("");
        if (g.type === "MultiLineString") s = c.map(linea).join("");
        if (g.type === "Polygon") s = poli(c);
        if (g.type === "MultiPolygon") s = c.map(poli).join("");
      } catch { s = ""; }
      const grupo = document.createElementNS(ns, "g");
      grupo.setAttribute("class", "geo" + sel);
      grupo.innerHTML = s;
      grupo.addEventListener("click", (ev) => { ev.stopPropagation(); seleccionar(i); });
      svg.appendChild(grupo);
    });
  }

  function seleccionar(i) {
    seleccion = i;
    const e = elementos[i];
    const p = e.feature ? [...e.feature, "properties"] : null;
    info.innerHTML = `<span class="t">${e.geom.type} ·</span> <code></code> ${p ? `<span class="t">· propiedades:</span> <span class="pr"></span>` : ""}`;
    info.querySelector("code").textContent = ruta(e.pasos) + '["coordinates"]';
    if (p) info.querySelector(".pr").textContent = JSON.stringify(e.props);
    dibujar();
  }

  function actualizar() {
    let datos;
    try { datos = JSON.parse(ta.value); }
    catch (err) { estado.innerHTML = `<span class="mal">✗ JSON inválido: ${err.message}</span>`; marcarEj(); return; }
    const avisos = [];
    elementos = aplanar(datos, [], null, avisos);
    const n = elementos.length;
    estado.innerHTML = avisos.length
      ? avisos.map(([t, m]) => `<div class="${t}">${t === "mal" ? "✗" : "⚠"} ${m}</div>`).join("")
      : `✓ GeoJSON válido · ${n} geometría${n === 1 ? "" : "s"} · ${datos.type}`;
    if (seleccion !== null && seleccion >= n) seleccion = null;
    dibujar();
    marcarEj();
  }

  let espera;
  ta.addEventListener("input", () => { clearTimeout(espera); espera = setTimeout(actualizar, 250); });
  ta.addEventListener("keydown", (e) => { if (e.key === "Tab") { e.preventDefault(); ta.setRangeText("  ", ta.selectionStart, ta.selectionEnd, "end"); } });
  svg.addEventListener("pointermove", (e) => {
    if (!proy) return;
    const r = svg.getBoundingClientRect();
    const [lon, lat] = proy.inv(e.clientX - r.left, e.clientY - r.top);
    cursor.textContent = `[${lon.toFixed(3)}, ${lat.toFixed(3)}]  ← [longitud, latitud]`;
  });

  ta.value = JSON.stringify(get("geojson", ejemplos[get("ejemplo", "Colección")]), null, 2);
  actualizar();
  const ro = new ResizeObserver(() => dibujar());
  ro.observe(mapa);
  return () => ro.disconnect();
}

export default { render };
