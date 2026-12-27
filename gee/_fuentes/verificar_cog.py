"""Repite, sin Earth Engine, los cálculos de gee/02-cicatriz-incendio.ipynb con las mismas escenas de Sentinel-2.

Lee solo el recuadro de estudio de las copias abiertas en AWS (Earth Search, COG) y genera
gee/images/cicatriz-nemocon.png y las cifras que cita el capítulo. No necesita cuenta.
Uso: python gee/_fuentes/verificar_cog.py     (requiere rasterio, geopandas, matplotlib)
"""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
import requests
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Circle
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds

os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
RAIZ = Path(__file__).resolve().parents[2]
RECUADRO = [-73.95, 5.00, -73.80, 5.12]
CENTRO, RADIO = (-73.8931, 5.0537), 1500
ANTES = ("2024-01-01", "2024-01-22")
DESPUES = ("2024-01-27", "2024-02-28")
NUBES = 60


def escenas(rango):
    r = requests.post("https://earth-search.aws.element84.com/v1/search", timeout=30, json={
        "collections": ["sentinel-2-l2a"], "bbox": RECUADRO, "limit": 60,
        "datetime": f"{rango[0]}T00:00:00Z/{rango[1]}T00:00:00Z",
        "query": {"eo:cloud_cover": {"lt": NUBES}}})
    r.raise_for_status()
    return [f for f in r.json()["features"] if "18NXL" in f["id"]]


def leer(url):
    with rasterio.open(url) as s:
        w = from_bounds(*transform_bounds(4326, s.crs, *RECUADRO), s.transform).round_offsets().round_lengths()
        return s.read(1, window=w).astype(float), s.window_transform(w)


BANDAS = {"B8A": "nir08", "B12": "swir22", "SCL": "scl"}
grupos = [escenas(ANTES), escenas(DESPUES)]
claves = [(f["id"], b, f["assets"][a]["href"]) for g in grupos for f in g for b, a in BANDAS.items()]
with ThreadPoolExecutor(8) as t:
    datos = {(i, b): v for (i, b, _), v in zip(claves, t.map(leer, [u for *_, u in claves]))}
tr = next(iter(datos.values()))[1]


def compuesto(grupo):
    capas = []
    for f in grupo:
        n, s, c = (datos[f["id"], b][0] for b in BANDAS)
        ok = np.isin(c, [2, 4, 5, 6, 7]) & (n + s > 0)
        capas.append(np.where(ok, (n - s) / np.where(n + s > 0, n + s, 1), np.nan))
    with np.errstate(all="ignore"):
        return np.nanmedian(capas, 0)


import warnings
warnings.filterwarnings("ignore", "All-NaN")
antes, despues = map(compuesto, grupos)
dnbr = antes - despues
agua = np.mean([datos[f["id"], "SCL"][0] == 6 for g in grupos for f in g], 0) >= 0.3
filas, cols = np.mgrid[:dnbr.shape[0], :dnbr.shape[1]]
X, Y = tr.c + 20 * cols + 10, tr.f - 20 * filas - 10
cx, cy = gpd.GeoSeries.from_xy([CENTRO[0]], [CENTRO[1]], crs=4326).to_crs(32618)[0].coords[0]
r = np.hypot(X - cx, Y - cy)
zona, anillo = r < RADIO, (r > 2000) & (r < 4500) & ~agua
ha = lambda m: round(float(m.sum()) * 0.04)
print("escenas:", [[f["id"][:19] for f in g] for g in grupos])
print("zona:", {u: ha(zona & ~agua & (dnbr > u)) for u in (0.1, 0.27, 0.44, 0.66)}, "ha · sin dato:", ha(zona & np.isnan(dnbr)))
print("con dato y > 0,27 en el anillo de control: %.1f %%" % (100 * np.mean(dnbr[anillo & ~np.isnan(dnbr)] > 0.27)))
emb = (cols > 700) & (cols < 800) & (filas > 430) & (filas < 610) & (dnbr > 0.27)
print("Tominé:", ha(emb), "ha > 0,27; el filtro de agua quita", ha(emb & agua))
for g in grupos:
    print("  mediana B8A, B12 en Tominé:", [[int(np.median(datos[f["id"], b][0][emb])) for b in ("B8A", "B12")] for f in g])

plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 10})
clases = ListedColormap(["#f3f1ec", "#f6d9a8", "#e8a33d", "#b8641b", "#5e2a0c"])
norma = BoundaryNorm([-2, 0.1, 0.27, 0.44, 0.66, 2], 5)
ext = [tr.c, tr.c + 20 * dnbr.shape[1], tr.f - 20 * dnbr.shape[0], tr.f]
mun = gpd.read_file(RAIZ / "qgis" / "datos" / "municipios.gpkg").to_crs(32618)
fig, ejes = plt.subplots(1, 2, figsize=(11, 5.6), constrained_layout=True)
for eje, capa, titulo in ((ejes[0], dnbr, "Todo lo que cambió"), (ejes[1], np.where(agua, np.nan, dnbr), "Lo mismo, sin el agua")):
    eje.set_facecolor("#c9d3d8")
    im = eje.imshow(capa, cmap=clases, norm=norma, extent=ext, interpolation="nearest")
    mun.boundary.plot(ax=eje, color="#555555", lw=0.7)
    eje.add_patch(Circle((cx, cy), RADIO, fill=False, ec="#14507a", lw=2))
    eje.text(cx, cy + RADIO + 180, "Nemocón", ha="center", color="#14507a", weight="bold")
    eje.set(xlim=ext[:2], ylim=ext[2:], xticks=[], yticks=[], xlabel="", ylabel="")
    eje.set_title(titulo, loc="left", fontsize=12)
ejes[0].annotate("embalse de Tominé:\nno es un incendio", (tr.c + 20 * 735, tr.f - 20 * 500), (tr.c + 20 * 560, tr.f - 20 * 380),
                 ha="center", arrowprops={"arrowstyle": "-", "color": "#333"},
                 bbox={"fc": "white", "ec": "none", "alpha": 0.85})
ejes[1].plot([ext[0] + 600, ext[0] + 2600], [ext[2] + 500] * 2, color="#222", lw=3)
ejes[1].text(ext[0] + 1600, ext[2] + 700, "2 km", ha="center", bbox={"fc": "white", "ec": "none", "alpha": 0.8, "pad": 1})
b = fig.colorbar(im, ax=ejes, orientation="horizontal", shrink=0.6, aspect=40, ticks=[-0.95, 0.185, 0.355, 0.55, 1.33], spacing="uniform")
b.ax.set_xticklabels(["sin cambio\n< 0,10", "baja\n0,10–0,27", "moderada-baja\n0,27–0,44", "moderada-alta\n0,44–0,66", "alta\n> 0,66"])
b.outline.set_visible(False); b.ax.tick_params(length=0)
b.set_label("dNBR · en gris, sin dato (nube, sombra o agua)")
fig.savefig(RAIZ / "gee" / "images" / "cicatriz-nemocon.png", dpi=160)
