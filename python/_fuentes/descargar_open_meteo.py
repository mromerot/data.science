"""Descarga las series diarias del cuaderno 12 desde Open-Meteo y las guarda en python/datos/.

Se ejecuta una sola vez (o para actualizar): las solicitudes de 45 años pesan cientos de
«llamadas» en el límite gratuito de la API, así que el cuaderno lee esta copia.
Datos: Open-Meteo Historical Weather API, modelo ERA5 (Copernicus/ECMWF), licencia CC BY 4.0.
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

CIUDADES = {"Montería": (8.75, -75.88), "Riohacha": (11.54, -72.91),
            "Bogotá": (4.61, -74.08), "Mocoa": (1.15, -76.65)}
VARIABLES = "temperature_2m_max,temperature_2m_min,precipitation_sum"
DESTINO = Path(__file__).resolve().parents[1] / "datos" / "open_meteo_diario.csv.gz"


def pedir(lats, lons, modelo):
    params = {"latitude": ",".join(map(str, lats)), "longitude": ",".join(map(str, lons)),
              "start_date": "1981-01-01", "end_date": "2025-12-31", "daily": VARIABLES,
              "timezone": "America/Bogota", "models": modelo}
    url = "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=180) as r:
        d = json.load(r)
    return d if isinstance(d, list) else [d]


def tabla(respuestas, nombres, modelo):
    partes = []
    for r, n in zip(respuestas, nombres):
        d = pd.DataFrame(r["daily"]).rename(columns={"temperature_2m_max": "tasmax",
                                                      "temperature_2m_min": "tasmin",
                                                      "precipitation_sum": "pr"})
        partes.append(d.assign(ciudad=n, modelo=modelo, elevacion=r["elevation"]))
    return pd.concat(partes)


if __name__ == "__main__":
    lats, lons = zip(*CIUDADES.values())
    era5 = tabla(pedir(lats, lons, "era5"), list(CIUDADES), "era5")
    lat, lon = CIUDADES["Riohacha"]
    mejor = tabla(pedir([lat], [lon], "best_match"), ["Riohacha"], "best_match")
    df = pd.concat([era5, mejor])[["modelo", "ciudad", "elevacion", "time", "tasmax", "tasmin", "pr"]]
    DESTINO.parent.mkdir(exist_ok=True)
    df.to_csv(DESTINO, index=False, float_format="%.1f")
    print(DESTINO, len(df), "filas", f"{DESTINO.stat().st_size / 1e6:.1f} MB")
