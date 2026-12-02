"""Intervencion 29: ventanal PROVISIONAL en la cara noreste de la cabecera.

Pedido por Jorge como pieza provisional. Es una COPIA de la ventana W4 modelada en el
lado noroeste (intervencion 16: dos lancetas y roseton, con su cristalera). El diseno,
el pano elegido, la altura (6,09 a 10,91) y el tamano son INVENTADOS para esta cara:
no salen de ninguna fotografia de ella ni de Street View.

Se coloca en el centro del pano plano mas ancho que mira al noreste y se abre su
hueco en el muro. El muro anterior y la ventana W4 no se tocan: el muro con el hueco
es una copia y el original queda oculto.

Copia previa: blender/copias/santa_maria_i28.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i29_ventanal_ne.py
"""
import json
import math
import shutil
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i28.blend"
SALIDA = RAIZ / "renders" / "i29_despues"
ANCHO_M, ALTO_M = 6.4, 3.2
Z = Vector((0, 0, 1))
CARAS = (206, 207)                        # el pano noreste en Concatedral_fachadas
PARTES = ("", "_vidrio", "_traceria")

V = json.loads((RAIZ / "referencias" / "medidas_ventanas.json").read_text(encoding="utf-8"))["W4"]
P = [Vector((p[0], p[1], p[2] - 440.0)) for p in json.loads(
    (RAIZ / "datos" / "locales" / "santa_maria_dxf_local.json").read_text(encoding="utf-8"))
    ["/mnt/data/work/trama urbana_2012_3D.dxf"][1688][2]]
A = P[67].xy                              # ejes de la W4, como en la intervencion 16
T = (P[58].xy - A).normalized()
N = Vector((-T.y, T.x))
if N.dot(Vector((-0.69, 0.72))) < 0:
    N = -N


def contorno(n=20):
    """Hueco exterior de la W4 (x desde su eje, z)."""
    a0, radio = V["semiancho"], 2 * V["semiancho"]
    arranque = V["clave_z"] - math.sqrt(3.0) * a0
    fin = math.acos(a0 / radio)
    izq = [(a0 - radio * math.cos(fin * i / n), arranque + radio * math.sin(fin * i / n))
           for i in range(n + 1)]
    z0 = V["antepecho_z"]
    return [(izq[0][0], z0)] + izq + [(-x, z) for x, z in reversed(izq[:-1])] + [(-izq[0][0], z0)]


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 28, "el maestro no es el de la intervencion 28"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 28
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
me = muro.data
caras = [me.polygons[i] for i in CARAS]
ids = sorted({i for c in caras for i in c.vertices})
assert len(ids) in (4, 6), ids
esquinas = [muro.matrix_world @ me.vertices[i].co for i in ids]
unicas = []
for p in esquinas:
    if all((p - q).length > 0.01 for q in unicas):
        unicas.append(p)
assert len(unicas) == 4, unicas
normal = (muro.matrix_world.to_3x3() @ caras[0].normal).normalized()
assert abs(normal.z) < 0.001 and normal.x > 0.6 and normal.y > 0.6, ("no es el pano NE", normal)
largo = Vector((normal.y, -normal.x, 0.0))
centro = sum(unicas, Vector()) / 4
centro.z = 0.0
x_esq = [(p - centro).dot(largo) for p in unicas]
assert all(abs((p - centro).dot(normal)) < 0.01 for p in unicas)

# Paramento de la W4: recta d(x) por su borde exterior (como en la intervencion 16).
vano = bpy.data.objects["Concatedral_ventana_W4"]
actuales = [vano.matrix_world @ v.co for v in vano.data.vertices]
sdz = [((p.xy - A).dot(T) - V["s"], (p.xy - A).dot(N), p.z) for p in actuales]
muestras = []
for x, z in contorno():
    cerca = [d for x_, d, z_ in sdz if math.hypot(x_ - x, z_ - z) < 0.03]
    if cerca:
        muestras.append((x, max(cerca)))
assert len(muestras) > 10, len(muestras)
pend, base = np.polyfit([m[0] for m in muestras], [m[1] for m in muestras], 1)
giro = 1.0 if T.x * N.y - T.y * N.x > 0 else -1.0       # sin reflejar la ventana


def llevar(p):
    x = (p.xy - A).dot(T) - V["s"]
    d = (p.xy - A).dot(N) - (base + pend * x)
    return centro + largo * (giro * x) + normal * d + Z * p.z


ancho = max(abs(x) for x, _ in contorno())
assert min(x_esq) < -ancho - 0.3 and max(x_esq) > ancho + 0.3, ("no cabe", x_esq, ancho)

# 1. Muro con el hueco.
nuevo = muro.copy()
nuevo.data = me.copy()
for col in muro.users_collection:
    col.objects.link(nuevo)
muro.name = "Concatedral_fachadas_i28"
nuevo.name = "Concatedral_fachadas"
muro.hide_render = True
muro.hide_viewport = True
muro["sustituida"] = "intervencion 29"

capa = me.uv_layers.active
filas, valores = [], []
for c in caras:
    for li in c.loop_indices:
        p = muro.matrix_world @ me.vertices[me.loops[li].vertex_index].co
        filas.append(((p - centro).dot(largo), p.z, 1.0))
        valores.append(tuple(capa.data[li].uv))
mapa = np.linalg.lstsq(np.array(filas), np.array(valores), rcond=None)[0]
assert np.abs(np.array(filas) @ mapa - np.array(valores)).max() < 0.02, "UV no plana"

orden = sorted(unicas, key=lambda p: math.atan2(p.z - 7.0, (p - centro).dot(largo)))
fuera = [Vector(((p - centro).dot(largo), p.z, 0.0)) for p in orden]
hueco = [Vector((giro * x, z, 0.0)) for x, z in contorno()]
limpio = []
for p in hueco:
    if not limpio or (p - limpio[-1]).length > 0.001:
        limpio.append(p)
if (limpio[0] - limpio[-1]).length < 0.001:
    limpio.pop()
planos = fuera + limpio
bm = bmesh.new()
bm.from_mesh(nuevo.data)
bm.faces.ensure_lookup_table()
indice_material = caras[0].material_index
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in CARAS], context="FACES_ONLY")
uvs = bm.loops.layers.uv.active
inversa = nuevo.matrix_world.inverted()
vertices = [bm.verts.new(inversa @ (centro + largo * p.x + Z * p.y)) for p in planos]
area_nueva = 0.0
for t in tessellate_polygon([fuera, limpio]):
    a, b, c = (planos[i] for i in t)
    area = ((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)) / 2
    if abs(area) < 1e-6:
        continue
    cara = bm.faces.new([vertices[i] for i in t])
    cara.normal_update()
    if cara.normal.dot(normal) < 0:
        cara.normal_flip()
    cara.material_index = indice_material
    for lazo in cara.loops:
        p = nuevo.matrix_world @ lazo.vert.co
        lazo[uvs].uv = tuple(np.array(((p - centro).dot(largo), p.z, 1.0)) @ mapa)
    area_nueva += abs(area)
bm.to_mesh(nuevo.data)
bm.free()
nuevo["origen"] = str(nuevo.get("origen", "")) + "; hueco del ventanal NE (intervencion 29)"


def area_de(lazo):
    return abs(sum(a.x * b.y - b.x * a.y for a, b in zip(lazo, lazo[1:] + lazo[:1]))) / 2


esperada = area_de(fuera) - area_de(limpio)
assert abs(area_nueva - esperada) < 0.02 * esperada, ("muro mal cerrado", area_nueva, esperada)

# 2. Copias de la ventana.
nuevos = []
for parte in PARTES:
    origen = bpy.data.objects["Concatedral_ventana_W4" + parte]
    malla = origen.data.copy()
    inv = origen.matrix_world.copy()
    for v in malla.vertices:
        v.co = llevar(inv @ v.co)
    malla.update()
    if parte != "_vidrio":                # hiladas a la escala del muro nuevo
        uv = malla.uv_layers.active
        for c in malla.polygons:
            n = c.normal
            t = Vector((-n.y, n.x, 0.0))
            for li in c.loop_indices:
                p = malla.vertices[malla.loops[li].vertex_index].co
                u = p.dot(t.normalized()) if t.length > 0.6 else p.x
                uv.data[li].uv = (u / ANCHO_M, p.z / ALTO_M)
    o = bpy.data.objects.new("Concatedral_i29_ventanal_NE" + parte, malla)
    for col in nuevo.users_collection:
        col.objects.link(o)
    o["origen"] = "intervencion 29; copia de la ventana W4"
    o["provisional"] = "INVENTADO: diseno, posicion y tamano sin fuente de esta cara"
    nuevos.append(o)

# Comprobacion: de frente, en el hueco solo se ve la ventana.
bpy.context.view_layer.update()
vs, fs, nombres = [], [], []
for o in escena.objects:
    if o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral"):
        n0 = len(vs)
        vs += [o.matrix_world @ p.co for p in o.data.vertices]
        for p in o.data.polygons:
            fs.append([n0 + i for i in p.vertices])
            nombres.append(o.name)
arbol = BVHTree.FromPolygons(vs, fs)
rayos, ajenos = 0, {}
a0 = V["semiancho"]
for x in np.arange(-a0 + 0.06, a0 - 0.05, 0.07):
    techo = V["clave_z"] - math.sqrt(3.0) * a0 + math.sqrt(max(0.0, 4 * a0**2 - (abs(x) + a0)**2))
    for z in np.arange(V["antepecho_z"] + 0.35, techo - 0.08, 0.09):
        desde = centro + largo * float(x) + normal * 3.0 + Z * float(z)
        toque = arbol.ray_cast(desde, -normal, 6.0)
        rayos += 1
        if toque[0] is None or "i29_ventanal" not in nombres[toque[2]]:
            nombre = "nada" if toque[0] is None else nombres[toque[2]]
            ajenos[nombre] = ajenos.get(nombre, 0) + 1

despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i28" if nombre == "Concatedral_fachadas" else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)
informe = {"centro_xy": [round(centro.x, 2), round(centro.y, 2)],
           "normal": [round(normal.x, 3), round(normal.y, 3)],
           "ancho_pano_m": round(max(x_esq) - min(x_esq), 2), "ancho_hueco_m": round(2 * ancho, 2),
           "z": [V["antepecho_z"], V["clave_z"]], "rayos": rayos, "ven_otra_cosa": ajenos}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert sum(ajenos.values()) <= 0.02 * rayos, informe
escena["intervencion"] = 29
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
