"""Intervencion 25: borde recto bajo el escalon del muro sureste.

Pedida por Jorge. La intervencion 13 dejo el borde inferior del muro alto en dientes
(13,90 a 13,97 m) y sin cara por debajo, de modo que donde vuela sobre el muro
inferior se veia una banda torcida con rendijas oscuras. Se nivela ese borde en
13,90 y se le pone la cara inferior hasta el muro de abajo.

Es una limpieza de la malla: no se ha comprobado como es ese escalon en la realidad.
El muro alto anterior queda oculto.

Copia previa: blender/copias/santa_maria_i24.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i25_bordes_se.py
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
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i24.blend"
SALIDA = RAIZ / "renders" / "i25_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
Z = Vector((0, 0, 1))
ANCHO_M, ALTO_M = 6.4, 3.2
NIVEL = 13.90
PASO = 0.02


def a_uv(p):
    return C * p.x + S * p.y, -S * p.x + C * p.y


def punto(u, v, z):
    return Vector((C * u - S * v, S * u + C * v, z))


def del_borde(p):
    """Vertice del borde inferior del muro alto en el lado sureste."""
    u, v = a_uv(p)
    return 4.6 < u < 33.4 and -35.7 < v < -33.0 and 13.85 < p.z < 14.0


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 24, "el maestro no es el de la intervencion 24"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 24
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
viejo.name = "Concatedral_i13_muros_altos_i24"
nuevo.name = "Concatedral_i13_muros_altos"
viejo.hide_render = True
viejo.hide_viewport = True
viejo["sustituida"] = "intervencion 25"
inversa = nuevo.matrix_world.inverted()
nivelados = 0
for vert in nuevo.data.vertices:
    p = nuevo.matrix_world @ vert.co
    if del_borde(p):
        p.z = NIVEL
        vert.co = inversa @ p
        nivelados += 1
nuevo["origen"] = nuevo["origen"] + "; borde sureste nivelado en la intervencion 25"
bpy.context.view_layer.update()

# Muro de abajo: todo lo visible de la concatedral menos el propio muro alto.
vs, fs = [], []
for o in escena.objects:
    if (o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral")
            and o != nuevo and o != viejo):
        base = len(vs)
        vs += [o.matrix_world @ p.co for p in o.data.vertices]
        fs += [[base + i for i in p.vertices] for p in o.data.polygons]
abajo = BVHTree.FromPolygons(vs, fs)
hacia = punto(0, 1, 0)

aristas = set()
for cara in nuevo.data.polygons:
    ids = list(cara.vertices)
    for i, j in zip(ids, ids[1:] + ids[:1]):
        p, q = (nuevo.matrix_world @ nuevo.data.vertices[k].co for k in (i, j))
        if all(abs(x.z - NIVEL) < 0.002 and del_borde(x) for x in (p, q)):
            if abs(a_uv(p)[0] - a_uv(q)[0]) > 0.005:
                aristas.add((min(i, j), max(i, j)))

verts, caras, sin_muro, vuelo_max = [], [], 0, 0.0
for i, j in sorted(aristas):
    p, q = (nuevo.matrix_world @ nuevo.data.vertices[k].co for k in (i, j))
    (ua, va), (ub, vb) = sorted((a_uv(p), a_uv(q)))
    n = max(1, int((ub - ua) / PASO))
    tramos = []                            # [(u, v borde, v muro)] por tramo continuo
    previo = None
    for k in range(n + 1):
        t = min(max(k / n, 0.001), 0.999)
        u, v = ua + (ub - ua) * t, va + (vb - va) * t
        toque = abajo.ray_cast(punto(u, -45.0, NIVEL - 0.03), hacia, 40.0)[0]
        fondo = None if toque is None else a_uv(toque)[1]
        if fondo is None or fondo > -32.5:      # sin muro cerca por debajo
            sin_muro += 1
            fondo = None
        if fondo is None or fondo - v < 0.004:
            previo = None
            continue
        real = ua + (ub - ua) * k / n, va + (vb - va) * k / n
        if previo is None or abs(fondo - previo) > 0.05:
            tramos.append([])
        tramos[-1].append((*real, fondo))
        previo = fondo
    for tramo in tramos:
        if len(tramo) < 2:
            continue
        (u0, v0, f0), (u1, v1, f1) = tramo[0], tramo[-1]
        vuelo_max = max(vuelo_max, f0 - v0, f1 - v1)
        pts = [punto(u0, v0, NIVEL), punto(u1, v1, NIVEL),
               punto(u1, f1 + 0.01, NIVEL), punto(u0, f0 + 0.01, NIVEL)]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(-Z) < 0:
            pts = pts[::-1]
        base = len(verts)
        verts += pts
        caras.append([base, base + 1, base + 2, base + 3])

me = bpy.data.meshes.new("Concatedral_i25_sofito_SE")
me.from_pydata(verts, [], caras)
me.update()
capa = me.uv_layers.new(name="UVMap")
for lazo in me.loops:
    u, v = a_uv(me.vertices[lazo.vertex_index].co)
    capa.data[lazo.index].uv = (u / ANCHO_M, v / ALTO_M)
me.materials.append(nuevo.data.materials[0])
sofito = bpy.data.objects.new("Concatedral_i25_sofito_SE", me)
for col in nuevo.users_collection:
    col.objects.link(sofito)
sofito["origen"] = "intervencion 25; cara inferior del escalon sureste"

despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i24" if nombre == "Concatedral_i13_muros_altos" else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)
informe = {"vertices_nivelados": nivelados, "aristas": len(aristas), "caras_sofito": len(caras),
           "vuelo_maximo_m": round(vuelo_max, 2), "muestras_sin_muro": sin_muro}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert nivelados and caras, informe
escena["intervencion"] = 25
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
