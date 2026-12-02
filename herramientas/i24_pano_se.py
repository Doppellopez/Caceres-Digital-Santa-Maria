"""Intervencion 24: cierra la abertura del muro sureste.

Pedida por Jorge. Al muro sureste de v0.3 le faltaba el pano entre u = 4,68 y 6,64
(z 1,85 a 14,13): por el hueco se veia el interior. Se anade ese pano de silleria en
el plano de sus bordes, con las hiladas a continuacion de las del pano vecino. Que el
muro es continuo ahi es una suposicion: no hay foto de ese tramo a pie de calle.

No se mueve ni se borra ninguna pieza.

Copia previa: blender/copias/santa_maria_i23.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i24_pano_se.py
"""
import json
import math
import shutil
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i23.blend"
SALIDA = RAIZ / "renders" / "i24_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
IZQ, DER = 4.676, 6.637                    # u de los dos bordes abiertos
VECINA = 8.8                               # u del otro extremo del pano de la derecha
RENDIJA = 4.745                            # u donde empieza el contrafuerte contiguo
TOPE_RENDIJA = 15.05

if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 23, "el maestro no es el de la intervencion 23"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 23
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


antes = geometria()
muro = bpy.data.objects["Concatedral_fachadas"]
mundo = [muro.matrix_world @ v.co for v in muro.data.vertices]
uvz = [(C * p.x + S * p.y, -S * p.x + C * p.y, p.z) for p in mundo]


def borde(u):
    """Vertices (abajo, arriba) del borde abierto en u, sobre el plano v = -34,37."""
    ids = [i for i, (a, b, _) in enumerate(uvz) if abs(a - u) < 0.01 and abs(b + 34.37) < 0.03]
    assert len(ids) >= 2, (u, ids)
    ids.sort(key=lambda i: uvz[i][2])
    return mundo[ids[0]], mundo[ids[-1]]


(a0, a1), (b0, b1) = borde(IZQ), borde(DER)

# Mapa de textura del pano vecino: uv = M * (u, z, 1).
filas, valores = [], []
capa = muro.data.uv_layers.active
for cara in muro.data.polygons:
    puntos = [uvz[muro.data.loops[i].vertex_index] for i in cara.loop_indices]
    if all((abs(u - DER) < 0.01 or abs(u - VECINA) < 0.05) and abs(v + 34.4) < 0.05
           for u, v, _ in puntos):
        for i, (u, _, z) in zip(cara.loop_indices, puntos):
            filas.append((u, z, 1.0))
            valores.append(tuple(capa.data[i].uv))
        material = muro.data.materials[cara.material_index]
assert len(filas) >= 6, len(filas)
filas, valores = np.array(filas), np.array(valores)
mapa = np.linalg.lstsq(filas, valores, rcond=None)[0]
assert np.abs(filas @ mapa - valores).max() < 0.02, "el pano vecino no tiene UV plana"

pts = [a0, b0, b1, a1]
ancho, bajo, alto = (b0 - a0).length, min(a0.z, b0.z), a1.z
fuera = Vector((S, -C, 0.0))
if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(fuera) < 0:
    pts = pts[::-1]

# Rendija de 7 cm entre el saliente del muro y el contrafuerte contiguo.
c0, c1 = (next(p for p, (u, v, z) in zip(mundo, uvz)
               if abs(u - 4.674) < 0.01 and abs(v + 35.096) < 0.02 and abs(z - cota) < 0.1)
          for cota in (1.94, 14.125))
c1 = Vector((c1.x, c1.y, TOPE_RENDIJA))      # la rendija sube hasta el contrafuerte
largo = Vector((C, S, 0.0)) * (RENDIJA - 4.674)
tira = [c0, c0 + largo, c1 + largo, c1]
if (tira[1] - tira[0]).cross(tira[2] - tira[0]).dot(fuera) < 0:
    tira = tira[::-1]
pts += tira
me = bpy.data.meshes.new("Concatedral_i24_pano_SE")
me.from_pydata(pts, [], [[0, 1, 2, 3], [4, 5, 6, 7]])
me.update()
nueva = me.uv_layers.new(name="UVMap")
for lazo in me.loops:
    p = pts[lazo.vertex_index]
    nueva.data[lazo.index].uv = tuple(np.array((C * p.x + S * p.y, p.z, 1.0)) @ mapa)
me.materials.append(material)
pano = bpy.data.objects.new("Concatedral_i24_pano_SE", me)
muro.users_collection[0].objects.link(pano)
pano["origen"] = "intervencion 24; cierra un hueco de v0.3"
pano["provisional"] = "muro continuo supuesto, sin foto de este tramo"

despues = geometria()
assert all(despues[n] == v for n, v in antes.items()), "no se deben mover vertices anteriores"

# Comprobacion: ningun rayo desde fuera atraviesa ya el muro en ese tramo.
bpy.context.view_layer.update()
vs, fs = [], []
for o in escena.objects:
    if o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral"):
        base = len(vs)
        vs += [o.matrix_world @ p.co for p in o.data.vertices]
        fs += [[base + i for i in p.vertices] for p in o.data.polygons]
arbol = BVHTree.FromPolygons(vs, fs)
rayos = fugas = 0
for desde_u, hasta_u, fondo in ((IZQ + 0.011, DER, -34.0), (4.68, RENDIJA - 0.002, -35.0)):
    for u in np.arange(desde_u, hasta_u, 0.05 if fondo > -34.5 else 0.01):
        for z in np.arange(2.1, 14.0 if fondo > -34.5 else 15.0, 0.1):
            desde = Vector((C * u + S * 45.0, S * u - C * 45.0, z))
            toque = arbol.ray_cast(desde, -fuera, 40.0)[0]
            rayos += 1
            fugas += toque is None or -S * toque.x + C * toque.y > fondo

informe = {"ancho_m": round(ancho, 2), "z": [round(bajo, 2), round(alto, 2)],
           "rayos": rayos, "fugas": int(fugas)}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert fugas == 0, informe
escena["intervencion"] = 24
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
