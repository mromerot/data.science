"""Genera los datos de la práctica de QGIS: municipios.gpkg (EPSG:9377, simplificado) y emergencias_2024.csv."""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "python" / "utiles"))
import pandas as pd
import ungrd

mun = ungrd.cargar_municipios().dropna(subset=["divipola"]).to_crs(9377)
mun["geometry"] = mun.simplify_coverage(500)
mun = mun.rename(columns={"municipio_dane": "municipio", "departamento_dane": "departamento"})
mun = mun[["divipola", "municipio", "departamento", "area_km2", "geometry"]].round({"area_km2": 1})
destino = RAIZ / "qgis" / "datos"
mun.to_file(destino / "municipios.gpkg", layer="municipios", driver="GPKG")

e = ungrd.cargar_emergencias()
e = e[(e["fecha"].dt.year == 2024) & e["divipola"].isin(mun["divipola"])]
t = pd.DataFrame({"total": e.groupby("divipola").size(),
                  "incendios": e[e["evento"] == "INCENDIO FORESTAL"].groupby("divipola").size(),
                  "inundaciones": e[e["evento"] == "INUNDACION"].groupby("divipola").size(),
                  "mov_masa": e[e["evento"] == "MOVIMIENTO EN MASA"].groupby("divipola").size()}).fillna(0).astype(int)
t.to_csv(destino / "emergencias_2024.csv")
print(len(mun), mun.is_valid.all(), len(t), t.sum().to_dict())
print(t.assign(i=t.incendios).sort_values("i", ascending=False).head(3))
