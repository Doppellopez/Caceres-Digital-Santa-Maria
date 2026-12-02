"""Compara la maqueta con las dos fotos desde altura (noreste y sureste).

Ajusta una camara por foto con puntos marcados a ojo (pinaculos y cornisas de la
torre, mas dos remates o el roseton) y el horizonte. La altura del plato de los
pinaculos queda libre, porque en las fotos no coincide con la de la maqueta: el
valor ajustado se anota en registro.json. Luego renderiza la maqueta desde ella y monta la
foto junto al render y superpuesta a el. Todo lo que no sea un punto de ajuste es
prediccion de la maqueta. No guarda el .blend.

Fotos (ver referencias/fuentes.md; las imagenes montadas son obras derivadas y
llevan la misma licencia):
  noreste: Alonso de Mendoza, CC BY-SA 4.0
  sureste: Elemaki ("Jose Porras"), CC BY-SA 3.0

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/comparar_alturas.py
    ... -- --solo-ajuste     solo ajusta las camaras y muestra los errores
"""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "renders" / "comparacion_alturas"
SOLO_AJUSTE = "--solo-ajuste" in sys.argv

# Torre: cornisas (esquinas O, E, S, N) y plato de los pinaculos.
C3 = {"O": (4.83, -6.89, 27.8), "E": (16.8, -7.91, 27.8), "S": (10.75, -13.59, 27.8), "N": (10.48, -1.55, 27.8)}
C2 = {"O": (4.94, -7.0, 21.59), "E": (16.64, -7.91, 21.59), "S": (10.85, -13.48, 21.59), "N": (10.39, -1.68, 21.59)}
C1 = {"O": (4.94, -7.0, 17.91), "S": (10.85, -13.48, 17.91)}
PIN = {"N": (10.34, -2.8, 29.93), "O": (5.77, -7.16, 29.93), "S": (11.14, -12.15, 29.93), "E": (15.71, -7.79, 29.93)}

FOTOS = {
    "NE": {
        "ruta": "referencias/fotos_noreste/Concatedral de Santa María de Cáceres.jpg",
        "tamano": (2560, 1920), "salida": (1600, 1200), "sigma": 5.0, "horizonte": (685, 25),
        "puntos": [
            ("pinaculo E", PIN["E"], (1358, 587.5)), ("pinaculo S", PIN["S"], (1410, 608)),
            ("pinaculo N", PIN["N"], (1570, 577.5)), ("pinaculo O", PIN["O"], (1608, 599)),
            ("cornisa alta E", C3["E"], (1327.5, 679)), ("cornisa alta N", C3["N"], (1587.5, 670)),
            ("cornisa alta O", C3["O"], (1622.5, 686)),
            ("cornisa media E", C2["E"], (1337.5, 866)), ("cornisa media N", C2["N"], (1586, 864)),
            ("cornisa media O", C2["O"], (1625, 866)),
            ("remate B1", (27.96, 17.38, 16.5), (1300.5, 1048)),
            ("remate B5", (13.38, 0.41, 16.6), (1530, 1009)),
        ],
    },
    "SE": {
        "ruta": "referencias/fotos_sureste/Iglesia de Santa María de Cáceres.jpg",
        "tamano": (800, 676), "salida": (1600, 1352), "sigma": 2.0, "horizonte": (25, 15),
        "puntos": [
            ("pinaculo O", PIN["O"], (74.5, 60.5)), ("pinaculo N", PIN["N"], (142.75, 58.75)),
            ("pinaculo S", PIN["S"], (180.5, 64.5)), ("pinaculo E", PIN["E"], (245.5, 62.5)),
            ("cornisa alta O", C3["O"], (63.75, 116)), ("cornisa alta S", C3["S"], (183.75, 124.5)),
            ("cornisa alta E", C3["E"], (259.5, 117.5)),
            ("cornisa media O", C2["O"], (67.5, 230)), ("cornisa media S", C2["S"], (185, 242)),
            ("cornisa media E", C2["E"], (259.5, 228.75)),
            ("cornisa baja O", C1["O"], (69.5, 298)), ("cornisa baja S", C1["S"], (183.75, 309.5)),
            ("roseton", (14.06, -15.38, 13.02), (268, 405)),
        ],
    },
}


def ejes(giro, cabeceo, alabeo):
    f = np.array([np.cos(cabeceo) * np.cos(giro), np.cos(cabeceo) * np.sin(giro), np.sin(cabeceo)])
    r0 = np.cross(f, [0, 0, 1.0])
    r0 /= np.linalg.norm(r0)
    u0 = np.cross(r0, f)
    r = np.cos(alabeo) * r0 + np.sin(alabeo) * u0
    u = -np.sin(alabeo) * r0 + np.cos(alabeo) * u0
    return r, u, f


def proyectar(p, pts):
    """p = x, y, z, giro, cabeceo, alabeo, log(focal px), centro x, centro y, ..."""
    r, u, f = ejes(*p[3:6])
    v = np.asarray(pts, float) - p[:3]
    z = v @ f
    z = np.where(z > 0.5, z, 0.5)
    fpx = np.exp(p[6])
    return np.stack([p[7] + fpx * (v @ r) / z, p[8] - fpx * (v @ u) / z], axis=1)


def ajustar(foto):
    ancho, alto = foto["tamano"]
    pts = np.array([q[1] for q in foto["puntos"]])
    obs = np.array([q[2] for q in foto["puntos"]], float)

    pinaculo = np.array([q[0].startswith("pinaculo") for q in foto["puntos"]])

    def modelo(p):
        m = pts.copy()
        m[pinaculo, 2] = p[9]                  # altura real del plato, desconocida
        return m

    def res(p):
        e = (proyectar(p, modelo(p)) - obs).ravel() / foto["sigma"]
        previos = [p[5] / np.radians(2.0),                     # horizonte casi nivelado
                   (p[6] - np.log(ancho * 1.1)) / 0.5,         # focal moderada
                   (p[7] - ancho / 2) / (0.02 * ancho),        # centro optico centrado
                   (p[8] - alto / 2) / (0.02 * ancho),
                   # altura (px) del horizonte lejano visible en la foto
                   (p[8] + np.exp(p[6]) * np.tan(p[4]) - foto["horizonte"][0]) / foto["horizonte"][1]]
        return np.concatenate([e, previos])

    mejor = None
    blanco = np.array([12.0, -4.0, 20.0])
    for azimut in range(0, 360, 30):
        for dist in (45.0, 80.0, 130.0):
            a = np.radians(azimut)
            c = np.array([12 + dist * np.cos(a), -4 + dist * np.sin(a), 30.0])
            m = blanco - c
            p = np.array([*c, np.arctan2(m[1], m[0]), np.arctan2(m[2], np.hypot(*m[:2])), 0.0,
                          np.log(ancho * 1.1), ancho / 2, alto / 2, 29.93])
            lam = 1.0
            for _ in range(250):
                r = res(p)
                J = np.stack([(res(p + e) - r) / 1e-6 for e in np.eye(10) * 1e-6], axis=1)
                paso = np.linalg.solve(J.T @ J + lam * np.eye(10), -J.T @ r)
                if np.sum(res(p + paso) ** 2) < np.sum(r ** 2):
                    p, lam = p + paso, max(lam / 3, 1e-6)
                else:
                    lam *= 5
                    if lam > 1e12:
                        break
            coste = np.sum(res(p) ** 2)
            if mejor is None or coste < mejor[0]:
                mejor = (coste, p)
    p = mejor[1]
    return p, np.linalg.norm(proyectar(p, modelo(p)) - obs, axis=1)


def leer(ruta, ancho, alto):
    im = bpy.data.images.load(str(ruta))
    im.scale(ancho, alto)
    a = np.empty(ancho * alto * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(alto, ancho, 4)


def guardar(a, ruta):
    alto, ancho = a.shape[:2]
    im = bpy.data.images.new(ruta.stem, ancho, alto)
    im.pixels.foreach_set(np.ascontiguousarray(a, np.float32).ravel())
    im.filepath_raw, im.file_format = str(ruta), "JPEG"
    im.save(quality=90)
    print("GUARDADO", ruta)


SALIDA.mkdir(parents=True, exist_ok=True)
registro = {}
for nombre, foto in FOTOS.items():
    p, err = ajustar(foto)
    ancho, alto = foto["tamano"]
    foco35 = np.exp(p[6]) * 36 / ancho
    print(f"AJUSTE {nombre}: camara {np.round(p[:3], 1).tolist()} focal_eq {foco35:.1f} mm "
          f"alabeo {np.degrees(p[5]):.2f} centro {np.round(p[7:9], 0).tolist()} "
          f"plato_pinaculo_z {p[9]:.2f} (maqueta 29.93)")
    for (punto, *_), e in zip(foto["puntos"], err):
        print(f"ERR {nombre} | {punto}: {e:.1f} px")
    registro[nombre] = {"foto": foto["ruta"], "camara": np.round(p[:3], 3).tolist(),
                        "focal_35mm": round(float(foco35), 2), "parametros": p.tolist(),
                        "plato_pinaculo_z": round(float(p[9]), 2),
                        "error_px": {q[0]: round(float(e), 1) for q, e in zip(foto["puntos"], err)}}
    if SOLO_AJUSTE:
        continue

    bpy.ops.wm.open_mainfile(filepath=str(RAIZ / "blender" / "santa_maria.blend"))
    escena = bpy.context.scene
    r, u, f = (Vector(v) for v in ejes(*p[3:6]))
    datos = bpy.data.cameras.new(f"CAM_altura_{nombre}")
    datos.sensor_width, datos.sensor_fit, datos.lens = 36.0, "HORIZONTAL", float(foco35)
    datos.shift_x = float(-(p[7] - ancho / 2) / ancho)
    datos.shift_y = float((p[8] - alto / 2) / ancho)
    datos.clip_start, datos.clip_end = 8.0, 1000.0
    cam = bpy.data.objects.new(datos.name, datos)
    escena.collection.objects.link(cam)
    m = Matrix((r, u, -f)).transposed().to_4x4()
    m.translation = Vector(p[:3])
    cam.matrix_world = m
    # Sol a espaldas de la camara; no es el real.
    desde = Vector((-f.x, -f.y, 0)).normalized()
    desde = (desde + Vector((-desde.y, desde.x, 0)) * 0.7 + Vector((0, 0, 1.0))).normalized()
    escena.objects["Sol_base"].rotation_euler = desde.to_track_quat("Z", "Y").to_euler()
    escena.camera = cam
    w, h = foto["salida"]
    escena.render.resolution_x, escena.render.resolution_y = w, h
    escena.render.resolution_percentage = 100
    escena.render.image_settings.file_format = "PNG"
    escena.cycles.samples = 48
    render = SALIDA / f"maqueta_{nombre}.png"
    escena.render.filepath = str(render)
    bpy.ops.render.render(write_still=True)

    a, b = leer(RAIZ / foto["ruta"], w, h), leer(render, w, h)
    hueco = np.ones((h, 16, 4), np.float32)
    guardar(np.concatenate([a, hueco, b], axis=1), SALIDA / f"comparacion_{nombre}.jpg")
    mezcla = (a + b) / 2
    mezcla[..., 3] = 1.0
    guardar(mezcla, SALIDA / f"superpuesta_{nombre}.jpg")

(SALIDA / "registro.json").write_text(json.dumps(registro, indent=2, ensure_ascii=False), encoding="utf-8")
