"""Intervencion 15: tejadillos de la intervencion 13 que se metian en los contrafuertes.

Jorge lo aviso. La cubierta lateral seguia los salientes del contorno y cubria con
teja la cabeza de los contrafuertes. Se recorta la teja (y el pano de muro de la
intervencion 13) en esos salientes y se pone una albardilla de silleria inclinada.
Tambien se cierran las cabezas huecas de los contrafuertes de v0.3.

Copia previa: blender/copias/santa_maria_i14.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i15_contrafuertes.py
"""
import json
import shutil
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i14.blend"
SALIDA = RAIZ / "renders" / "i15_despues"
ANCHO_M, ALTO_M = 6.4, 3.2

# Salientes (x, y): el primer y el ultimo punto estan en la linea del muro.
SALIENTES = {
    "B2": [(25.44, 14.89), (24.68, 15.46), (23.99, 14.57), (24.65, 14.07)],
    "torre_NO": [(10.42, -2.37), (9.15, -1.75), (8.55, -2.44), (9.31, -3.11)],
    "SE1": [(27.67, -20.64), (28.24, -21.16), (29.03, -20.27), (28.49, -19.77)],
    "SE2": [(31.31, -16.76), (31.86, -17.27), (32.65, -16.38), (32.06, -15.88)],
    "SE3": [(44.01, -3.38), (44.59, -3.96), (45.18, -3.32), (44.59, -2.8)],
}
# La cabeza de B1 quedaba fuera de la cubierta, abierta.
ABIERTOS = {"B1": [(27.43, 17.27), (27.18, 17.96), (27.92, 18.31), (28.42, 17.45)]}
RECORTAR = ("Concatedral_cubierta_i13_lateral_NO", "Concatedral_cubierta_i13_lateral_SE",
            "Concatedral_cubierta_i13_nave", "Concatedral_cubierta_i13_cabecera",
            "Concatedral_i13_muros_altos")

if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 14, "el maestro no es el de la intervencion 14"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 14
rutas = {}
for img in bpy.data.images:
    relativa = img.filepath.replace("\\", "/")
    if relativa.startswith("//../"):
        rutas[img.name] = img.filepath
        img.filepath = str(RAIZ / relativa[5:])
        img.reload()


def dentro(p, lazo):
    si = False
    for (x1, y1), (x2, y2) in zip(lazo, lazo[1:] + lazo[:1]):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) / (y2 - y1) * (x2 - x1):
            si = not si
    return si


def ampliado(lazo, d):
    c = sum((Vector(p) for p in lazo), Vector((0, 0))) / len(lazo)
    return [tuple(Vector(p) + (Vector(p) - c).normalized() * d) for p in lazo]


# Cota de la cubierta en la linea del muro, antes de recortar.
v, f = [], []
for nombre in RECORTAR[:4]:
    o = bpy.data.objects[nombre]
    base = len(v)
    v += [o.matrix_world @ p.co for p in o.data.vertices]
    f += [[base + i for i in p.vertices] for p in o.data.polygons]
cubierta = BVHTree.FromPolygons(v, f)
cotas = {}
for nombre, lazo in SALIENTES.items():
    a, b = Vector(lazo[0]), Vector(lazo[-1])
    fuera = (Vector(lazo[1]) + Vector(lazo[2])) / 2
    medio = (a + b) / 2
    hacia_dentro = (medio - fuera).normalized()
    z = []
    for t in (0.2, 0.5, 0.8):
        q = a.lerp(b, t) + hacia_dentro * 0.08
        toque = cubierta.ray_cast(Vector((q.x, q.y, 100)), Vector((0, 0, -1)))[0]
        if toque is not None:
            z.append(toque.z)
    assert z, ("sin cubierta junto a", nombre)
    cotas[nombre] = max(z)

quitadas = {}
for objeto in RECORTAR:
    o = bpy.data.objects[objeto]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    total = 0
    for lazo in SALIENTES.values():
        zona = ampliado(lazo, 0.06)
        xs, ys = [p[0] for p in zona], [p[1] for p in zona]

        def cerca(cara):
            cx, cy = [x.co.x for x in cara.verts], [x.co.y for x in cara.verts]
            return not (max(cx) < min(xs) or min(cx) > max(xs)
                        or max(cy) < min(ys) or min(cy) > max(ys))

        for a, b in zip(lazo, lazo[1:] + lazo[:1]):
            caras = [c for c in bm.faces if cerca(c)]
            if not caras:
                break
            geom = list({x for c in caras for x in (*c.verts, *c.edges)}) + caras
            n = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized()
            bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(a[0], a[1], 0), plane_no=n)
        sobran = []
        for c in bm.faces:
            m = c.calc_center_median()
            if dentro((m.x, m.y), zona) and m.z > 13.0:
                sobran.append(c)
        total += len(sobran)
        bmesh.ops.delete(bm, geom=sobran, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    quitadas[objeto] = total

granito = bpy.data.materials["Granito_silleria_concatedral"]
col = bpy.data.objects["Concatedral_i13_arbotantes"].users_collection[0]


def solido(verts, caras, lazo, abajo, arriba):
    """Prisma sobre lazo; abajo y arriba dan la cota de cada punto."""
    n, base = len(lazo), len(verts)
    verts += [Vector((p[0], p[1], abajo[i])) for i, p in enumerate(lazo)]
    verts += [Vector((p[0], p[1], arriba[i])) for i, p in enumerate(lazo)]
    centro = sum(verts[base:], Vector()) / (2 * n)
    nuevas = [[base + i, base + (i + 1) % n, base + n + (i + 1) % n, base + n + i]
              for i in range(n)]
    for desfase in (0, n):
        pts = [verts[base + desfase + i] for i in range(n)]
        nuevas += [[base + desfase + i for i in t] for t in tessellate_polygon([pts])]
    for cara in nuevas:
        q = [verts[i] for i in cara]
        normal = (q[1] - q[0]).cross(q[2] - q[0])
        if normal.dot(sum(q, Vector()) / len(q) - centro) < 0:
            cara.reverse()
        caras.append(cara)


verts, caras = [], []
for nombre, lazo in SALIENTES.items():
    z = cotas[nombre]
    alto = [z + 0.08, z - 0.18, z - 0.18, z + 0.08]       # vierte hacia fuera
    cuerpo = ampliado(lazo, -0.012)
    solido(verts, caras, cuerpo, [13.9] * 4, [a - 0.14 for a in alto])
    losa = ampliado(lazo, 0.07)
    solido(verts, caras, losa, [a - 0.14 for a in alto], alto)
for nombre, lazo in ABIERTOS.items():
    solido(verts, caras, ampliado(lazo, 0.05), [14.85] * 4, [15.28, 15.1, 15.1, 15.1])

me = bpy.data.meshes.new("Concatedral_i15_albardillas")
me.from_pydata(verts, [], caras)
me.update()
capa = me.uv_layers.new(name="UVMap")
for cara in me.polygons:
    n = cara.normal
    t = Vector((-n.y, n.x, 0.0))
    for li in cara.loop_indices:
        p = me.vertices[me.loops[li].vertex_index].co
        uv = (p.dot(t.normalized()), p.z) if t.length > 0.6 else (p.x, p.y)
        capa.data[li].uv = (uv[0] / ANCHO_M, uv[1] / ALTO_M)
me.materials.append(granito)
o = bpy.data.objects.new(me.name, me)
col.objects.link(o)
o["origen"] = "intervencion 15; salientes del contorno de v0.3"
o["provisional"] = "forma y pendiente de la albardilla supuestas"

# Cabezas huecas de los contrafuertes de v0.3: se tapan sus bordes superiores.
tapados = {}
for k in range(5, 10):
    o = bpy.data.objects.get(f"Concatedral_contrafuerte_{k}")
    if o is None or o.hide_render:
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    tope = max((o.matrix_world @ x.co).z for x in bm.verts)
    borde = [e for e in bm.edges if e.is_boundary
             and all((o.matrix_world @ x.co).z > tope - 0.05 for x in e.verts)]
    nuevas = bmesh.ops.holes_fill(bm, edges=borde, sides=0)["faces"] if borde else []
    capa = bm.loops.layers.uv.active
    for c in nuevas:
        c.material_index = 0
        if capa:
            for lazo_uv in c.loops:
                p = o.matrix_world @ lazo_uv.vert.co
                lazo_uv[capa].uv = (p.x / ANCHO_M, p.y / ALTO_M)
    bm.to_mesh(o.data)
    bm.free()
    tapados[o.name] = len(nuevas)

informe = {"caras_recortadas": quitadas, "cotas_de_albardilla": {k: round(z, 2) for k, z in cotas.items()},
           "contrafuertes_v03_tapados": tapados}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))

escena["intervencion"] = 15
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
