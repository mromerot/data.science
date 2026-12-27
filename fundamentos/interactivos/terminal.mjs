// Terminal simulada con un sistema de archivos de juguete: practicar comandos de Linux sin riesgo.
// Admite tuberías (|) y redirecciones (> y >>). El árbol de la izquierda sigue los cambios.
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
.tm-grid{display:grid;grid-template-columns:200px 1fr;gap:12px}
@media (max-width:700px){.tm-grid{grid-template-columns:1fr}}
.tm-arbol{border:1px solid var(--borde);border-radius:10px;background:var(--suave);padding:8px 10px;font:12.5px/1.6 ui-monospace,Menlo,monospace;overflow:auto;max-height:340px}
.tm-arbol .d{color:var(--rio);font-weight:600}
.tm-arbol .aqui{background:var(--marca);border-radius:4px;padding:0 3px}
.tm-term{background:#0f1720;color:#d7e3ef;border-radius:10px;padding:10px 12px;height:340px;overflow:auto;
  font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;cursor:text}
.tm-term .pr{color:#7ed49a}.tm-term .ru{color:#5fb3f5}.tm-term .err{color:#ff7b72}
.tm-term .sal{white-space:pre-wrap;color:#cfd8e3}
.tm-linea{display:flex;gap:6px}
.tm-linea input{flex:1;background:transparent;border:0;outline:0;color:#fff;font:inherit;caret-color:#7ed49a}
.tm-chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}
.tm-chips button{font:12px ui-monospace,Menlo,monospace}
`;

const CSV = `fecha,departamento,municipio,evento,personas
2025-01-03,CORDOBA,MONTERIA,INUNDACION,1520
2025-01-07,LA GUAJIRA,RIOHACHA,VENDAVAL,85
2025-01-09,HUILA,NEIVA,INCENDIO FORESTAL,0
2025-01-12,CHOCO,QUIBDO,INUNDACION,2310
2025-01-15,NARIÑO,PASTO,SISMO,85
2025-01-18,CORDOBA,LORICA,INUNDACION,640
2025-01-21,TOLIMA,IBAGUE,MOVIMIENTO EN MASA,32
2025-01-25,HUILA,GARZON,INCENDIO FORESTAL,0
2025-01-28,CHOCO,ISTMINA,INUNDACION,410
2025-02-02,META,VILLAVICENCIO,VENDAVAL,120`;

function sistemaInicial() {
  return { tipo: "d", hijos: {
    home: { tipo: "d", hijos: { usuario: { tipo: "d", hijos: {
      proyecto: { tipo: "d", hijos: {
        "README.md": { tipo: "f", texto: "# Proyecto de emergencias\nDatos de ejemplo para practicar la terminal.\n" },
        datos: { tipo: "d", hijos: { "emergencias.csv": { tipo: "f", texto: CSV + "\n" } } },
        scripts: { tipo: "d", hijos: { "contar.sh": { tipo: "f", texto: "#!/usr/bin/env bash\ncut -d, -f4 datos/emergencias.csv | tail -n +2 | sort | uniq -c | sort -nr\n" } } },
      } },
    } } } },
    tmp: { tipo: "d", hijos: {} },
  } };
}

function render({ model, el }) {
  const get = leer(model);
  const { $, fin } = montar(el, CSS, `
    <h4>${get("titulo", "Terminal de práctica")}</h4>
    <p class="sub">Un sistema de archivos de juguete: escriba comandos (o pulse los ejemplos) y observe el árbol. Nada de lo que haga aquí afecta su computador.</p>
    <div class="tm-grid"><div class="tm-arbol"></div><div class="tm-term"><div class="tm-hist"></div>
      <div class="tm-linea"><span class="pr-act"></span><input spellcheck="false" autocomplete="off" aria-label="comando"></div></div></div>
    <div class="tm-chips"></div>
    <p class="pie">Comandos: pwd, ls, cd, mkdir, touch, echo, cat, head, tail, wc, grep, cut, sort, uniq, cp, mv, rm, tree, history, clear, help. Admite <code>|</code>, <code>&gt;</code> y <code>&gt;&gt;</code>. Flechas ↑↓ para el historial.</p>`);

  let raiz = sistemaInicial();
  let cwd = ["home", "usuario", "proyecto"];
  const historial = [];
  let posHist = 0;
  const term = $(".tm-term"), hist = $(".tm-hist"), input = $("input"), arbolEl = $(".tm-arbol");

  const nodo = (ruta) => ruta.reduce((n, p) => (n && n.tipo === "d" ? n.hijos[p] : undefined), raiz);
  const resolver = (txt = "") => {
    if (txt === "~") return ["home", "usuario"];
    let partes = txt.startsWith("/") ? [] : txt.startsWith("~/") ? ["home", "usuario"] : [...cwd];
    for (const p of txt.replace(/^~\//, "").split("/").filter(Boolean)) {
      if (p === ".") continue;
      if (p === "..") partes.pop(); else partes.push(p);
    }
    return partes;
  };
  const rutaTxt = (r) => "/" + r.join("/");
  const prompt = () => `<span class="pr">usuario@colab</span>:<span class="ru">${rutaTxt(cwd).replace("/home/usuario", "~")}</span>$`;
  const error = (m) => { throw new Error(m); };
  const archivo = (arg) => { const n = nodo(resolver(arg)); if (!n) error(`${arg}: no existe el archivo o directorio`); if (n.tipo === "d") error(`${arg}: es un directorio`); return n.texto; };
  const lineas = (t) => t.replace(/\n$/, "").split("\n");
  const entrada = (args, stdin) => (args.length ? args.map(archivo).join("") : stdin ?? "");
  const opciones = (args) => { const o = [], r = []; args.forEach((a) => (a.startsWith("-") && a.length > 1 ? o : r).push(a)); return [o, r]; };
  const padre = (arg) => { const r = resolver(arg); const nom = r.pop(); const p = nodo(r); if (!p || p.tipo !== "d") error(`${arg}: el directorio no existe`); return [p, nom]; };

  const comandos = {
    pwd: () => rutaTxt(cwd) + "\n",
    ls: (args) => {
      const [o, r] = opciones(args);
      const n = nodo(resolver(r[0] ?? "."));
      if (!n) error(`ls: ${r[0]}: no existe`);
      if (n.tipo === "f") return r[0] + "\n";
      const nombres = Object.keys(n.hijos).sort();
      return nombres.map((k) => (o.some((x) => x.includes("F")) && n.hijos[k].tipo === "d" ? k + "/" : k)).join("  ") + (nombres.length ? "\n" : "");
    },
    cd: (args) => { const r = resolver(args[0] ?? "~"); const n = nodo(r); if (!n || n.tipo !== "d") error(`cd: ${args[0]}: no es un directorio`); cwd = r; return ""; },
    mkdir: (args) => {
      const [o, r] = opciones(args);
      for (const a of r) {
        if (o.includes("-p")) { let n = raiz; for (const p of resolver(a)) { n.hijos[p] ??= { tipo: "d", hijos: {} }; n = n.hijos[p]; } }
        else { const [p, nom] = padre(a); if (p.hijos[nom]) error(`mkdir: ${a}: ya existe`); p.hijos[nom] = { tipo: "d", hijos: {} }; }
      }
      return "";
    },
    touch: (args) => { for (const a of args) { const [p, nom] = padre(a); p.hijos[nom] ??= { tipo: "f", texto: "" }; } return ""; },
    echo: (args) => args.join(" ") + "\n",
    cat: (args, stdin) => entrada(args, stdin),
    head: (args, stdin) => { const [o, r] = opciones(args); const n = Number((args[args.indexOf("-n") + 1] ?? "10")) || 10; const rr = r.filter((x) => x !== String(n)); return lineas(entrada(rr, stdin)).slice(0, n).join("\n") + "\n"; },
    tail: (args, stdin) => {
      const i = args.indexOf("-n"); let v = i >= 0 ? args[i + 1] : "10"; const rr = args.filter((_, j) => j !== i && j !== i + 1);
      const ls = lineas(entrada(rr, stdin));
      return (v.startsWith("+") ? ls.slice(Number(v) - 1) : ls.slice(-Number(v))).join("\n") + "\n";
    },
    wc: (args, stdin) => { const [o, r] = opciones(args); const t = entrada(r, stdin); const l = t.split("\n").length - 1, w = t.split(/\s+/).filter(Boolean).length;
      return (o.includes("-l") ? `${l}` : `${l} ${w} ${t.length}`) + (r[0] ? " " + r[0] : "") + "\n"; },
    grep: (args, stdin) => {
      const [o, r] = opciones(args); const [patron, ...arch] = r; if (!patron) error("grep: falta el patrón");
      const i = o.includes("-i"), v = o.includes("-v"), c = o.includes("-c");
      const re = new RegExp(patron.replace(/^["']|["']$/g, ""), i ? "i" : "");
      const res = lineas(entrada(arch, stdin)).filter((x) => re.test(x) !== v);
      return c ? res.length + "\n" : res.length ? res.join("\n") + "\n" : "";
    },
    cut: (args, stdin) => {
      let d = "\t", f = "1"; const resto = [];
      for (let i = 0; i < args.length; i++) {
        const a = args[i];
        if (a.startsWith("-d")) d = (a.length > 2 ? a.slice(2) : args[++i]).replace(/^["']|["']$/g, "");
        else if (a.startsWith("-f")) f = a.length > 2 ? a.slice(2) : args[++i];
        else resto.push(a);
      }
      const campos = f.split(",").flatMap((x) => { const [a, b] = x.split("-").map(Number); return b ? Array.from({ length: b - a + 1 }, (_, k) => a + k) : [a]; });
      return lineas(entrada(resto, stdin)).map((l) => { const p = l.split(d); return campos.map((k) => p[k - 1] ?? "").join(d); }).join("\n") + "\n";
    },
    sort: (args, stdin) => { const [o, r] = opciones(args); const n = o.some((x) => x.includes("n")), rev = o.some((x) => x.includes("r"));
      const ls = lineas(entrada(r, stdin)).sort((a, b) => (n ? parseFloat(a) - parseFloat(b) : a.localeCompare(b)));
      return (rev ? ls.reverse() : ls).join("\n") + "\n"; },
    uniq: (args, stdin) => { const [o, r] = opciones(args); const res = [];
      for (const l of lineas(entrada(r, stdin))) { const u = res[res.length - 1]; if (u && u[1] === l) u[0]++; else res.push([1, l]); }
      return res.map(([k, l]) => (o.includes("-c") ? `${String(k).padStart(7)} ${l}` : l)).join("\n") + "\n"; },
    cp: (args) => { const t = archivo(args[0]); const [p, nom] = destino(args[1], args[0]); p.hijos[nom] = { tipo: "f", texto: t }; return ""; },
    mv: (args) => { const [p0, n0] = padre(args[0]); const n = p0.hijos[n0]; if (!n) error(`mv: ${args[0]}: no existe`); const [p, nom] = destino(args[1], args[0]); delete p0.hijos[n0]; p.hijos[nom] = n; return ""; },
    rm: (args) => { const [o, r] = opciones(args); for (const a of r) { const [p, nom] = padre(a); const n = p.hijos[nom]; if (!n) error(`rm: ${a}: no existe`);
      if (n.tipo === "d" && !o.some((x) => x.includes("r"))) error(`rm: ${a}: es un directorio (use rm -r)`); delete p.hijos[nom]; } return ""; },
    tree: () => dibujarArbol(nodo(cwd), "") ,
    history: () => historial.map((h, i) => `${String(i + 1).padStart(4)}  ${h}`).join("\n") + "\n",
    help: () => "pwd ls cd mkdir touch echo cat head tail wc grep cut sort uniq cp mv rm tree history clear\nEjemplo: cut -d, -f4 datos/emergencias.csv | tail -n +2 | sort | uniq -c\n",
    reiniciar: () => { raiz = sistemaInicial(); cwd = ["home", "usuario", "proyecto"]; return "Sistema de archivos restaurado.\n"; },
  };
  function destino(arg, origen) {
    const n = nodo(resolver(arg));
    if (n && n.tipo === "d") return [n, origen.split("/").pop()];
    return padre(arg);
  }
  function dibujarArbol(n, pref) {
    let s = "";
    const ks = Object.keys(n.hijos).sort();
    ks.forEach((k, i) => { const u = i === ks.length - 1; s += `${pref}${u ? "└── " : "├── "}${k}\n`; if (n.hijos[k].tipo === "d") s += dibujarArbol(n.hijos[k], pref + (u ? "    " : "│   ")); });
    return s;
  }

  const partir = (l) => (l.match(/"[^"]*"|'[^']*'|\S+/g) ?? []).map((t) => t.replace(/^(["'])(.*)\1$/, "$2"));
  function ejecutar(linea) {
    let redir = null;
    const m = linea.match(/^(.*?)\s*(>>?)\s*(\S+)\s*$/);
    if (m) { linea = m[1]; redir = [m[2], m[3]]; }
    let salida = null;
    for (const etapa of linea.split("|")) {
      const [cmd, ...args] = partir(etapa.trim());
      if (!cmd) continue;
      if (!comandos[cmd]) error(`${cmd}: orden no encontrada (escriba help)`);
      salida = comandos[cmd](args, salida);
    }
    if (redir) { const [p, nom] = padre(redir[1]); const prev = redir[0] === ">>" && p.hijos[nom]?.texto || ""; p.hijos[nom] = { tipo: "f", texto: prev + (salida ?? "") }; return ""; }
    return salida ?? "";
  }

  function escapar(t) { return t.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c]); }
  function correr(linea) {
    linea = linea.trim();
    const eco = `<div>${prompt()} ${escapar(linea)}</div>`;
    if (linea) { historial.push(linea); posHist = historial.length; }
    if (linea === "clear") { hist.innerHTML = ""; }
    else {
      let html = eco;
      try { const s = linea ? ejecutar(linea) : ""; if (s) html += `<div class="sal">${escapar(s)}</div>`; }
      catch (e) { html += `<div class="err">${escapar(e.message)}</div>`; }
      hist.insertAdjacentHTML("beforeend", html);
    }
    $(".pr-act").innerHTML = prompt();
    pintarArbol();
    term.scrollTop = term.scrollHeight;
  }
  function pintarArbol() {
    const lin = (n, nombre, ruta, prof) => {
      const aqui = ruta.join("/") === cwd.join("/");
      let s = `<div style="padding-left:${prof * 12}px"><span class="${n.tipo === "d" ? "d" : ""}${aqui ? " aqui" : ""}">${escapar(nombre)}${n.tipo === "d" ? "/" : ""}</span></div>`;
      if (n.tipo === "d") for (const k of Object.keys(n.hijos).sort()) s += lin(n.hijos[k], k, [...ruta, k], prof + 1);
      return s;
    };
    arbolEl.innerHTML = lin(raiz, "/", [], 0).replace('<span class="d">//</span>', '<span class="d">/</span>');
  }

  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter") { correr(input.value); input.value = ""; }
    if (e.key === "ArrowUp") { posHist = Math.max(0, posHist - 1); input.value = historial[posHist] ?? ""; e.preventDefault(); }
    if (e.key === "ArrowDown") { posHist = Math.min(historial.length, posHist + 1); input.value = historial[posHist] ?? ""; e.preventDefault(); }
  });
  term.addEventListener("click", () => input.focus({ preventScroll: true }));
  const ejemplos = get("ejemplos", ["ls -F", "cd datos", "head -n 3 emergencias.csv", "wc -l emergencias.csv", "grep INUNDACION emergencias.csv",
    "grep -c INUNDACION emergencias.csv", "cut -d, -f4 emergencias.csv | tail -n +2 | sort | uniq -c | sort -nr", "cd ..", "mkdir resultados",
    "grep CORDOBA datos/emergencias.csv > resultados/cordoba.csv", "tree", "reiniciar"]);
  for (const c of ejemplos) {
    const b = document.createElement("button");
    b.textContent = c;
    b.onclick = () => correr(c);
    $(".tm-chips").appendChild(b);
  }
  hist.innerHTML = `<div class="sal" style="color:#7d8b99">Bienvenido. Escriba help para ver los comandos o pulse un ejemplo.</div>`;
  $(".pr-act").innerHTML = prompt();
  pintarArbol();
  return fin;
}

export default { render };
