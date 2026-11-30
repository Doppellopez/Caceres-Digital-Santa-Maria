"""Intervencion 18: teja encima de los contrafuertes.

Pedida por Jorge. Las cinco albardillas de la intervencion 15 que sustituyeron a un
tejadillo vuelven a llevar teja en su cara superior. Se conserva la forma de la 15,
que ya no se mete en el contrafuerte; el canto sigue siendo de piedra.

Copia previa: blender/copias/santa_maria_i17.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i18_teja_contrafuertes.py
"""
import json
import shutil
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i17.blend"
SALIDA = RAIZ / "renders" / "i18_despues"
TEJA_UV = (3.84, 3.6)
# Centros (x, y) de los cinco salientes que tenian tejadillo (B2, torre NO y tres SE).
CENTROS = [(24.5, 14.5), (9.4, -2.4), (28.4, -20.5), (31.9, -16.6), (44.6, -3.4)]
Z = Vector((0, 0, 1))

if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 17, "el maestro no es el de la intervencion 17"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 17
rutas = {}
for img in bpy.data.images:
    relativa = img.filepath.replace("\\", "/")
    if relativa.startswith("//../"):
        rutas[img.name] = img.filepath
        img.filepath = str(RAIZ / relativa[5:])
        img.reload()

o = bpy.data.objects["Concatedral_i15_albardillas"]
me = o.data
antes = [tuple(v.co) for v in me.vertices]
teja = bpy.data.materials["Teja_arabe_cubiertas"]
me.materials.append(teja)
ranura = len(me.materials) - 1
capa = me.uv_layers["UVMap"]
hechas, tocados, elegidas = 0, set(), {}
propia = BVHTree.FromPolygons([v.co.copy() for v in me.vertices],
                              [list(p.vertices) for p in me.polygons])
for cara in me.polygons:
    n = cara.normal
    pts = [me.vertices[me.loops[i].vertex_index].co for i in cara.loop_indices]
    c = cara.center
    cual = [k for k, (x, y) in enumerate(CENTROS) if (c.x - x)**2 + (c.y - y)**2 < 1.0**2]
    # Solo la cara de arriba de la losa: inclinada, mirando al cielo y por encima de 15 m.
    if not cual or n.z < 0.5 or min(p.z for p in pts) < 14.8:
        continue
    if propia.ray_cast(c + Z * 0.02, Z, 0.5)[0] is not None:   # tapa del cuerpo, oculta
        continue
    cara.material_index = ranura
    elegidas.setdefault(cual[0], []).append(cara.index)
    hechas += 1
    tocados.add(cual[0])
# Una sola direccion por saliente: las tejas siguen de un triangulo al otro.
for indices in elegidas.values():
    n = sum((me.polygons[i].normal * me.polygons[i].area for i in indices), Vector()).normalized()
    t = Z.cross(n).normalized()
    s = n.cross(t).normalized()
    for k in indices:
        for i in me.polygons[k].loop_indices:
            p = me.vertices[me.loops[i].vertex_index].co
            capa.data[i].uv = (p.dot(t) / TEJA_UV[0], p.dot(s) / TEJA_UV[1])
assert len(tocados) == len(CENTROS) and hechas == 2 * len(CENTROS), (hechas, sorted(tocados))
assert antes == [tuple(v.co) for v in me.vertices]

informe = {"caras_con_teja": hechas, "salientes": len(tocados)}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
o["origen"] = o["origen"] + "; teja en la cara superior en la intervencion 18"
escena["intervencion"] = 18
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
