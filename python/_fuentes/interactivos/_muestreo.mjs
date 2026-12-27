// Poblaciones y muestreo que comparten las ilustraciones de este cuaderno.
export const POBLACIONES = {
  familias: { nombre: "Familias afectadas por reporte", crear: () => { const p = []; for (let i = 0; i < FAMILIAS.length; i += 2) for (let k = 0; k < FAMILIAS[i + 1]; k++) p.push(FAMILIAS[i]); return p; }, dec: 0 },
  log: { nombre: "Logaritmo de las familias", crear: () => POBLACIONES.familias.crear().map(Math.log10), dec: 2 },
  dado: { nombre: "Un dado", crear: () => [1, 2, 3, 4, 5, 6], dec: 2 },
};
export const media = (x) => x.reduce((a, b) => a + b, 0) / x.length;
export const desv = (x, g = 1) => { const m = media(x); return Math.sqrt(x.reduce((a, b) => a + (b - m) ** 2, 0) / (x.length - g)); };
export const muestra = (p, n) => Array.from({ length: n }, () => p[Math.floor(Math.random() * p.length)]);
export const num = (v, d = 0) => v.toLocaleString("es-CO", { minimumFractionDigits: d, maximumFractionDigits: d });
