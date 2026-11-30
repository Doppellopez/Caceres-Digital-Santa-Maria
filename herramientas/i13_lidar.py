"""Intervencion 13: compara la cubierta de la concatedral con el LiDAR PNOA 2018.

Lee (sin modificar) ../../Research/Source/CNIG y las rejillas alturas_*.npz que deja
i13_cubierta.py. Escribe lidar.png y lidar.json en la misma carpeta. No descarga nada.

Uso (con el Python de QGIS, desde la raiz del proyecto):
    "C:\\Program Files\\QGIS 3.44.15\\bin\\python-qgis-ltr.bat" herramientas\\i13_lidar.py [i13_despues]
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
CARPETA = RAIZ / "renders" / (sys.argv[1] if len(sys.argv) > 1 else "i13_despues")
LAZ = RAIZ.parents[1] / "Research" / "Source" / "CNIG" / "PNOA_2018_EXT_N_726-4374_ORT-CLA-IRC.laz"
PDAL = r"C:\Program Files\QGIS 3.44.15\bin\pdal.exe"
E0, N0, COTA_REF = 726189.9868201963, 4372743.045037453, 440.0

with tempfile.TemporaryDirectory() as tmp:
    csv = Path(tmp, "puntos.csv")
    tuberia = [{"type": "readers.las", "filename": str(LAZ), "override_srs": "EPSG:25829"},
               {"type": "filters.crop", "bounds": "([726180,726260],[4372700,4372780])"},
               {"type": "writers.text", "filename": str(csv), "keep_unspecified": False,
                "order": "X,Y,Z,ReturnNumber", "precision": 2}]
    ruta = Path(tmp, "tuberia.json")
    ruta.write_text(json.dumps(tuberia), encoding="utf-8")
    subprocess.run([PDAL, "pipeline", str(ruta)], check=True)
    datos = np.loadtxt(csv, delimiter=",", skiprows=1)

primero = datos[:, 3] == 1
x, y, z = datos[primero, 0] - E0, datos[primero, 1] - N0, datos[primero, 2] - COTA_REF
resultado = {}
rejillas = {}
for nombre in ("antes", "despues"):
    m = np.load(CARPETA / f"alturas_{nombre}.npz")
    a = np.radians(float(m["angulo"]))
    u = np.cos(a) * x + np.sin(a) * y
    v = -np.sin(a) * x + np.cos(a) * y
    i = np.round((u - m["u"][0]) / 0.25).astype(int)
    j = np.round((v - m["v"][0]) / 0.25).astype(int)
    ok = (i >= 0) & (i < len(m["u"])) & (j >= 0) & (j < len(m["v"]))
    ok[ok] = np.isfinite(m["z"][j[ok], i[ok]])
    # Solo puntos altos (cubierta) y fuera de la torre.
    ok &= (z > 13.0) & (z < 22.5) & ~((u < 6.5) & (v > -18.0))
    dif = m["z"][j[ok], i[ok]] - z[ok]
    resultado[nombre] = {"puntos": int(ok.sum()),
                         "mediana_abs_m": round(float(np.median(np.abs(dif))), 2),
                         "p90_abs_m": round(float(np.percentile(np.abs(dif), 90)), 2),
                         "sesgo_m": round(float(np.median(dif)), 2),
                         "a_menos_de_0_5_m": round(float((np.abs(dif) < 0.5).mean()), 3)}
    rejillas[nombre] = (u[ok], v[ok], dif)

fig, ejes = plt.subplots(1, 2, figsize=(18, 7.5))
for eje, nombre in zip(ejes, rejillas):
    u, v, dif = rejillas[nombre]
    im = eje.scatter(u, v, c=dif, s=3, cmap="coolwarm", vmin=-2, vmax=2)
    r = resultado[nombre]
    eje.set_title(f"{nombre}: modelo menos LiDAR (mediana abs. {r['mediana_abs_m']} m)")
    eje.set_aspect("equal")
    eje.set_xlabel("u (m, hacia la cabecera)")
    eje.set_ylabel("v (m, hacia el noroeste)")
fig.colorbar(im, ax=ejes, label="m", shrink=0.8)
fig.savefig(CARPETA / "lidar.png", dpi=100, bbox_inches="tight")
(CARPETA / "lidar.json").write_text(json.dumps(resultado, indent=2), encoding="utf-8")
print(json.dumps(resultado, indent=2))
