"""Intervencion 17: hiladas de silleria en horizontal.

Pedida por Jorge: en los contrafuertes y muros la textura estaba girada 90 grados.
Solo cambia las UV de las caras verticales de silleria cuya U sigue la vertical:
U pasa a medir en horizontal sobre el pano y V la cota, a la misma escala que el
resto (6,4 x 3,2 m por repeticion). No mueve vertices.

Copia previa: blender/copias/santa_maria_i16.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i17_hiladas.py
    ... -- --sin-render
"""
import json
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i16.blend"
DESPUES = RAIZ / "renders" / "i17_despues"
SIN_RENDER = "--sin-render" in sys.argv
ANCHO_M, ALTO_M = 6.4, 3.2

if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 16, "el maestro no es el de la intervencion 16"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 16
rutas = {}
for img in bpy.data.images:
    relativa = img.filepath.replace("\\", "/")
    if relativa.startswith("//../"):
        rutas[img.name] = img.filepath
        img.filepath = str(RAIZ / relativa[5:])
        img.reload()


def geometria():
    return {o.name: [tuple(v.co) for v in o.data.vertices]
            for o in escena.objects if o.type == "MESH"}


def revisar(corregir):
    """Cuenta (y opcionalmente corrige) las caras de silleria con la textura girada."""
    resultado = {}
    for o in escena.objects:
        if o.type != "MESH" or o.hide_render or not o.name.startswith("Concatedral"):
            continue
        me = o.data
        capa = me.uv_layers.active
        normal_m = o.matrix_world.to_3x3().inverted_safe().transposed()
        for cara in me.polygons:
            mat = me.materials[cara.material_index] if me.materials else None
            if not mat or not mat.name.startswith("Granito_silleria"):
                continue
            n = (normal_m @ cara.normal).normalized()
            if abs(n.z) > 0.7:
                continue
            p = [o.matrix_world @ me.vertices[me.loops[i].vertex_index].co for i in cara.loop_indices]
            uv = [capa.data[i].uv for i in cara.loop_indices]
            a = np.array([tuple(q - p[0]) for q in p[1:]])
            gu = np.linalg.lstsq(a, np.array([w.x - uv[0].x for w in uv[1:]]), rcond=1e-3)[0]
            largo = np.linalg.norm(gu)
            if largo < 1e-6 or abs(gu[2]) / largo <= 0.9:
                continue
            datos = resultado.setdefault(o.name, [0, 0.0])
            datos[0] += 1
            datos[1] += cara.area
            if corregir:
                t = Vector((-n.y, n.x, 0.0)).normalized()
                for i, q in zip(cara.loop_indices, p):
                    capa.data[i].uv = (q.dot(t) / ANCHO_M, q.z / ALTO_M)
    return {k: {"caras": c, "m2": round(m, 1)} for k, (c, m) in resultado.items()}


antes = geometria()
corregidas = revisar(True)
quedan = revisar(False)
assert antes == geometria(), "la intervencion no debe mover vertices"
# Quedan esquirlas casi sin anchura, en las que la direccion no se puede medir.
assert sum(d["m2"] for d in quedan.values()) < 2.0, quedan
informe = {"corregidas": corregidas, "esquirlas_sin_medir": quedan,
           "total_m2": round(sum(d["m2"] for d in corregidas.values()), 1)}
DESPUES.mkdir(parents=True, exist_ok=True)
(DESPUES / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))

escena["intervencion"] = 17
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath

if not SIN_RENDER:                          # no se guarda el .blend despues
    escena = bpy.context.scene
    for o in escena.objects:                # los vecinos taparian las vistas
        if o.name.startswith("Edificio"):
            o.hide_render = True

    def camara(nombre, ojo, mira, focal):
        c = bpy.data.cameras.new(nombre)
        c.lens, c.sensor_width, c.clip_end = focal, 36.0, 2000.0
        cam = bpy.data.objects.new(nombre, c)
        escena.collection.objects.link(cam)
        cam.location = ojo
        cam.rotation_euler = (Vector(mira) - Vector(ojo)).to_track_quat("-Z", "Y").to_euler()
        return cam

    vistas = [(bpy.data.objects["CAM_foto"], 2000, 1328),
              (camara("CAM_NE", (16, 31, 2.6), (27, 15, 11), 30.0), 1400, 1600),
              (camara("CAM_cabecera", (66, 20, 22), (36, 2, 12), 40.0), 1600, 1100),
              (camara("CAM_W4_cerca", (20.95, 21.4, 5.2), (26.45, 15.95, 8.4), 55.0), 1100, 1550)]
    for cam, ancho, alto in vistas:
        escena.camera = cam
        escena.render.resolution_x, escena.render.resolution_y = ancho, alto
        escena.render.resolution_percentage = 100
        escena.cycles.samples = 32
        escena.render.filepath = str(DESPUES / f"{cam.name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", escena.render.filepath)
