"""Una vista de cada fachada a 20 m y 1,80 m de altura, sin los demas edificios.

La camara se pone frente al centro de cada fachada, a 20 m del punto de la iglesia que
mas sobresale por ese lado a pie de calle (los primeros 5 m), a 1,80 m sobre el terreno
de ese sitio y horizontal. El objetivo y el desplazamiento se calculan para que quepa
todo (verticales paralelas). Se ocultan los edificios vecinos; queda el terreno. El
sol se recoloca en cada vista; no es el real. No guarda el .blend.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/render_20m.py
    ... -- --prueba
    ... -- --solo NE
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
PRUEBA = "--prueba" in sys.argv
SOLO = sys.argv[sys.argv.index("--solo") + 1].split(",") if "--solo" in sys.argv else None
SALIDA = RAIZ / "renders" / "fachadas_20m" / ("prueba" if PRUEBA else "")
ALTURA, DISTANCIA, PIE = 1.80, 20.0, 5.0
SENSOR, MARGEN = 36.0, 1.05
ANCHO, ALTO = (600, 450) if PRUEBA else (2400, 1800)
NORMALES = {"NO": (-0.716, 0.698), "SO": (-0.698, -0.716), "SE": (0.716, -0.698), "NE": (0.698, 0.716)}

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
escena = bpy.context.scene
for o in escena.objects:
    if o.type == "MESH" and not o.name.startswith(("Concatedral", "Terreno")):
        o.hide_render = True
    if o.hide_render:
        o.hide_viewport = True              # que los rayos vean lo mismo que el render
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
iglesia = [o for o in escena.objects
           if o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral")]
vertices = []
for o in iglesia:
    usados = {i for p in o.data.polygons for i in p.vertices}
    vertices += [o.matrix_world @ o.data.vertices[i].co for i in usados]
base = min(p.z for p in vertices if p.z > -1.0)
sol = escena.objects["Sol_base"]
SALIDA.mkdir(parents=True, exist_ok=True)


def terreno(x, y):
    origen = Vector((x, y, 200.0))
    for _ in range(40):
        ok, punto, _, _, objeto, _ = escena.ray_cast(dg, origen, Vector((0, 0, -1)))
        if not ok:
            return None
        if objeto.name.startswith("Terreno"):
            return punto.z
        origen = punto - Vector((0, 0, 0.01))
    return None


registro = {}
for nombre, (nx, ny) in NORMALES.items():
    if SOLO and nombre not in SOLO:
        continue
    n = Vector((nx, ny, 0)).normalized()
    derecha = Vector((-n.y, n.x, 0))
    laterales = [p.dot(derecha) for p in vertices]
    medio = (min(laterales) + max(laterales)) / 2
    # Pie de la fachada: la parte baja que mas sobresale hacia ese lado.
    bajos = [p for p in vertices if p.z < base + PIE]
    frente = max(p.dot(n) for p in bajos)
    plano = derecha * medio + n * (frente + DISTANCIA)
    suelo = terreno(plano.x, plano.y)
    assert suelo is not None, ("sin terreno", nombre)
    ojo = Vector((plano.x, plano.y, suelo + ALTURA))
    mira = -n
    der_cam = Vector((mira.y, -mira.x, 0))
    xs, ys = [], []
    for p in vertices:
        d = p - ojo
        z = d.dot(mira)
        if z > 1.0:
            xs.append(d.dot(der_cam) / z)
            ys.append(d.z / z)
    semi_x = max(abs(min(xs)), abs(max(xs))) * MARGEN
    abajo, arriba = min(min(ys), -ALTURA / DISTANCIA * 1.6), max(ys)
    alto = (arriba - abajo) * MARGEN
    focal = min(SENSOR / (2 * semi_x), SENSOR * ALTO / ANCHO / alto)
    datos = bpy.data.cameras.new(f"CAM_20m_{nombre}")
    datos.lens, datos.sensor_width, datos.sensor_fit = focal, SENSOR, "HORIZONTAL"
    datos.shift_y = (arriba + abajo) / 2 * focal / SENSOR
    datos.clip_end = 1000.0
    cam = bpy.data.objects.new(datos.name, datos)
    escena.collection.objects.link(cam)
    cam.location = ojo
    cam.rotation_euler = mira.to_track_quat("-Z", "Y").to_euler()
    sol.rotation_euler = (n + derecha * 0.7 + Vector((0, 0, 1.0))).normalized() \
        .to_track_quat("Z", "Y").to_euler()
    escena.camera = cam
    escena.render.resolution_x, escena.render.resolution_y = ANCHO, ALTO
    escena.render.resolution_percentage = 100
    escena.cycles.samples = 12 if PRUEBA else 64
    escena.render.filepath = str(SALIDA / f"fachada_{nombre}.png")
    registro[nombre] = {"posicion": [round(v, 2) for v in ojo], "suelo_z": round(suelo, 2),
                        "distancia_m": DISTANCIA, "altura_m": ALTURA,
                        "focal_mm": round(focal, 1), "desplazamiento_y": round(datos.shift_y, 4)}
    print("VISTA", nombre, registro[nombre])
    bpy.ops.render.render(write_still=True)
    print("RENDER", escena.render.filepath)

anteriores = SALIDA / "registro.json"
if anteriores.exists():
    registro = {**json.loads(anteriores.read_text(encoding="utf-8"))["vistas"], **registro}
(SALIDA / "registro.json").write_text(json.dumps(
    {"blender": bpy.app.version_string, "intervencion": escena.get("intervencion"),
     "resolucion": [ANCHO, ALTO], "vistas": registro}, indent=2), encoding="utf-8")
