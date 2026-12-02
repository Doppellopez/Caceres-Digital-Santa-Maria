"""Intervencion 26: borde recto bajo el muro alto de la cabecera.

Pedida por Jorge. Es el mismo defecto que corrigio la 25 en el muro sureste: el muro
alto de la i13 acaba en dientes y sin cara inferior, y donde vuela sobre el muro de
abajo se ve una banda torcida. En los panos de la cabecera (u > 31,6) se nivelan en
13,90 los vertices del borde que estaban entre 13,85 y 14,08 y se cierra el vuelo por
debajo. Los tramos mas bajos del borde noroeste no se tocan.

Es una limpieza de la malla: no se ha comprobado como es ese encuentro en la realidad.
El muro alto anterior queda oculto.

Copia previa: blender/copias/santa_maria_i25.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i26_bordes_cabecera.py
"""
import json
import math
import shutil
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i25.blend"
SALIDA = RAIZ / "renders" / "i26_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
Z = Vector((0, 0, 1))
ANCHO_M, ALTO_M = 6.4, 3.2
NIVEL = 13.90
PASO = 0.02
VUELO_MAXIMO = 1.5


def a_uv(p):
    return C * p.x + S * p.y, -S * p.x + C * p.y


def de_cabecera(p):
    u, v = a_uv(p)
    return u > 31.6 and not (v < -33.0 and u < 33.4)    # el lado SE ya lo hizo la 25


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 25, "el maestro no es el de la intervencion 25"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 25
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
viejo = bpy.data.objects["Concatedral_i13_muros_altos"]
nuevo = viejo.copy()
nuevo.data = viejo.data.copy()
for col in viejo.users_collection:
    col.objects.link(nuevo)
viejo.name = "Concatedral_i13_muros_altos_i25"
nuevo.name = "Concatedral_i13_muros_altos"
viejo.hide_render = True
viejo.hide_viewport = True
viejo["sustituida"] = "intervencion 26"
inversa = nuevo.matrix_world.inverted()
nivelados = 0
for vert in nuevo.data.vertices:
    p = nuevo.matrix_world @ vert.co
    if de_cabecera(p) and 13.85 < p.z < 14.08 and abs(p.z - NIVEL) > 0.0005:
        p.z = NIVEL
        vert.co = inversa @ p
        nivelados += 1
nuevo["origen"] = nuevo["origen"] + "; borde de cabecera nivelado en la intervencion 26"
nuevo.data.update()
bpy.context.view_layer.update()

vs, fs = [], []
for o in escena.objects:
    if (o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral")
            and o != nuevo and o != viejo and "tapa" not in o.name):
        base = len(vs)
        vs += [o.matrix_world @ p.co for p in o.data.vertices]
        fs += [[base + i for i in p.vertices] for p in o.data.polygons]
abajo = BVHTree.FromPolygons(vs, fs)

aristas = {}
giro = nuevo.matrix_world.to_3x3()
for cara in nuevo.data.polygons:
    normal = giro @ cara.normal
    normal.z = 0.0
    if normal.length < 0.5:
        continue
    ids = list(cara.vertices)
    for i, j in zip(ids, ids[1:] + ids[:1]):
        p, q = (nuevo.matrix_world @ nuevo.data.vertices[k].co for k in (i, j))
        if (all(abs(x.z - NIVEL) < 0.002 and de_cabecera(x) for x in (p, q))
                and (p - q).length > 0.005):
            aristas[(min(i, j), max(i, j))] = normal.normalized()

verts, caras, sin_muro, vuelo_max = [], [], 0, 0.0
for (i, j), fuera in sorted(aristas.items()):
    p, q = (nuevo.matrix_world @ nuevo.data.vertices[k].co for k in (i, j))
    n = max(1, int((q - p).length / PASO))
    tramos, previo = [], None
    for k in range(n + 1):
        t = min(max(k / n, 0.001), 0.999)
        borde = p.lerp(q, t)
        desde = borde + fuera * 0.3 - Z * 0.03
        toque = abajo.ray_cast(desde, -fuera, 0.3 + VUELO_MAXIMO)[0]
        if toque is None:
            sin_muro += 1
            previo = None
            continue
        hondo = (borde - toque).dot(fuera)
        if hondo < 0.004:
            previo = None
            continue
        if previo is None or abs(hondo - previo) > 0.05:
            tramos.append([])
        tramos[-1].append((p.lerp(q, k / n), hondo))
        previo = hondo
    for tramo in tramos:
        if len(tramo) < 2:
            continue
        (a, ha), (b, hb) = tramo[0], tramo[-1]
        vuelo_max = max(vuelo_max, ha, hb)
        pts = [a, b, b - fuera * (hb + 0.01), a - fuera * (ha + 0.01)]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(-Z) < 0:
            pts = pts[::-1]
        base = len(verts)
        verts += pts
        caras.append([base, base + 1, base + 2, base + 3])

me = bpy.data.meshes.new("Concatedral_i26_sofito_cabecera")
me.from_pydata(verts, [], caras)
me.update()
capa = me.uv_layers.new(name="UVMap")
for lazo in me.loops:
    u, v = a_uv(me.vertices[lazo.vertex_index].co)
    capa.data[lazo.index].uv = (u / ANCHO_M, v / ALTO_M)
me.materials.append(nuevo.data.materials[0])
sofito = bpy.data.objects.new("Concatedral_i26_sofito_cabecera", me)
for col in nuevo.users_collection:
    col.objects.link(sofito)
sofito["origen"] = "intervencion 26; cara inferior del muro alto de la cabecera"

despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i25" if nombre == "Concatedral_i13_muros_altos" else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)
informe = {"vertices_nivelados": nivelados, "aristas": len(aristas), "caras_sofito": len(caras),
           "vuelo_maximo_m": round(vuelo_max, 2), "muestras_sin_muro": sin_muro}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert nivelados and caras, informe
escena["intervencion"] = 26
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
