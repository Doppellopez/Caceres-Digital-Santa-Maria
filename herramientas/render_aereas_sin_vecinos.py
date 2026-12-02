"""Fotos del modelo de Santa Maria SIN edificios adyacentes: cuatro vistas desde los puntos cardinales (en alto) y una cenital.

Abre blender/santa_maria.blend (no lo guarda), oculta todos los edificios vecinos y deja la concatedral sobre el terreno
de la maqueta. Camara a 55 m del centro de la nave y 30 m de altura, mirando a la nave; el sol de la escena. Cycles en CPU.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/render_aereas_sin_vecinos.py
Salida: renders/sin_vecinos/santa_maria_{norte,este,sur,oeste,cenital}.png
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "renders" / "sin_vecinos"
SALIDA.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=str(RAIZ / "blender" / "santa_maria.blend"))
escena = bpy.context.scene
for o in escena.objects:
    if o.type == "MESH" and not o.name.startswith(("Concatedral", "Terreno")):
        o.hide_render = True
    if o.hide_render:
        o.hide_viewport = True
bpy.context.view_layer.update()

escena.render.engine = "CYCLES"
escena.cycles.device, escena.cycles.samples = "CPU", 48
escena.render.resolution_x, escena.render.resolution_y = 1600, 1000
escena.render.resolution_percentage = 100

# centro de la nave en el sistema de la maqueta (28, -2): sobre el terreno
centro = Vector((28.0, -2.0, 0.0))
terreno = bpy.data.objects["Terreno_interpolado"]
inv = terreno.matrix_world.inverted()
ok, golpe, *_ = terreno.ray_cast(inv @ Vector((centro.x, centro.y, 200.0)), (inv.to_3x3() @ Vector((0, 0, -1))).normalized())
centro.z = (terreno.matrix_world @ golpe).z if ok else 1.5
mira = centro + Vector((0, 0, 10.0))

cd = bpy.data.cameras.new("CAM_sin_vecinos")
cam = bpy.data.objects.new("CAM_sin_vecinos", cd)
escena.collection.objects.link(cam)
escena.camera = cam
cd.clip_end = 2000.0


def foto(nombre, desde, ortografica=False):
    cd.type = "ORTHO" if ortografica else "PERSP"
    if ortografica:
        cd.ortho_scale = 90.0
        cam.location = desde
        cam.rotation_euler = (0.0, 0.0, 0.0)
    else:
        cd.lens = 30.0
        cam.location = desde
        cam.rotation_euler = (mira - desde).to_track_quat("-Z", "Y").to_euler()
    escena.render.filepath = str(SALIDA / f"santa_maria_{nombre}.png")
    bpy.ops.render.render(write_still=True)


for nombre, d in (("norte", Vector((0, 1, 0))), ("este", Vector((1, 0, 0))),
                  ("sur", Vector((0, -1, 0))), ("oeste", Vector((-1, 0, 0)))):
    foto(nombre, mira + d * 55.0 + Vector((0, 0, 20.0)))
foto("cenital", centro + Vector((0, 0, 120.0)), ortografica=True)
print("OK", SALIDA)
