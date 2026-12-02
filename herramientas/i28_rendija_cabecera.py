"""Intervencion 28: cierra la rendija de la azotea junto a la cabecera (lado noroeste).

Pedida por Jorge. Por el entrante en V que hace ahi el muro alto se veia el interior.
Habia una abertura pequena desde antes y la intervencion 27 la agrando al llevar hacia
dentro el borde de ese pano, que no formaba parte de la cuna visible. Aqui se
devuelven esos vertices a su sitio y se pone un suelo de silleria en el entrante y una tira vertical en la punta, donde los dos
panos no llegaban a tocarse.

Como cierra la realidad ese rincon no se ha comprobado. Lo anterior queda oculto.

Copia previa: blender/copias/santa_maria_i27.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i28_rendija_cabecera.py
"""
import json
import math
import shutil
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i27.blend"
ANTERIOR = RAIZ / "blender" / "copias" / "santa_maria_i26.blend"
SALIDA = RAIZ / "renders" / "i28_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
ANCHO_M, ALTO_M = 6.4, 3.2
NIVEL = 13.90
MUROS = "Concatedral_i13_muros_altos"


def a_uv(p):
    return C * p.x + S * p.y, -S * p.x + C * p.y


def en_el_entrante(p):
    u, v = a_uv(p)
    return 33.9 < u < 37.7 and -14.8 < v < -13.5


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 27, "el maestro no es el de la intervencion 27"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(ANTERIOR))
previas = [tuple(v.co) for v in bpy.data.objects[MUROS].data.vertices]
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 27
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


def ven_el_interior():
    """Pixeles de una camara aerea sobre la cabecera que alcanzan el fondo opuesto."""
    bpy.context.view_layer.update()
    vs, fs = [], []
    for o in escena.objects:
        if o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral"):
            base = len(vs)
            vs += [o.matrix_world @ p.co for p in o.data.vertices]
            fs += [[base + i for i in p.vertices] for p in o.data.polygons]
    arbol = BVHTree.FromPolygons(vs, fs)
    ojo = Vector((68, 36, 30))
    giro = (Vector((40, 8, 14)) - ojo).to_track_quat("-Z", "Y")
    focal, total = 55 / 36 * 1400, 0
    for px in range(1180, 1260, 2):
        for py in range(400, 520, 2):
            d = giro @ Vector(((px - 700) / focal, -(py - 475) / focal, -1.0))
            toque = arbol.ray_cast(ojo, d.normalized(), 200.0)[0]
            total += toque is not None and a_uv(toque)[0] < 30
    return total


antes = geometria()
al_empezar = ven_el_interior()
viejo = bpy.data.objects[MUROS]
nuevo = viejo.copy()
nuevo.data = viejo.data.copy()
for col in viejo.users_collection:
    col.objects.link(nuevo)
viejo.name = MUROS + "_i27"
nuevo.name = MUROS
viejo.hide_render = True
viejo.hide_viewport = True
viejo["sustituida"] = "intervencion 28"
assert len(previas) == len(nuevo.data.vertices)
devueltos = 0
for vert, antiguo in zip(nuevo.data.vertices, previas):
    p = nuevo.matrix_world @ vert.co
    q = nuevo.matrix_world @ Vector(antiguo)
    if en_el_entrante(q) and (p - q).length > 0.001:
        vert.co = Vector(antiguo)
        devueltos += 1
nuevo.data.update()
nuevo["origen"] = nuevo["origen"] + "; entrante noroeste devuelto a su sitio en la i28"

# Contorno del entrante: vertices del borde inferior, encadenados por sus aristas.
mundo = [nuevo.matrix_world @ v.co for v in nuevo.data.vertices]
vecinos = {}
for cara in nuevo.data.polygons:
    ids = list(cara.vertices)
    for i, j in zip(ids, ids[1:] + ids[:1]):
        if all(abs(mundo[k].z - NIVEL) < 0.06 and en_el_entrante(mundo[k]) for k in (i, j)):
            if (mundo[i] - mundo[j]).length > 0.003:
                vecinos.setdefault(i, set()).add(j)
                vecinos.setdefault(j, set()).add(i)
# La V tiene dos ramas: una baja hacia la punta (u decreciente) y la otra vuelve.
unicos = []
for i in sorted(vecinos):
    if all((mundo[i] - mundo[j]).length > 0.005 for j in unicos):
        unicos.append(i)
ida = sorted((i for i in unicos if a_uv(mundo[i])[1] < -14.12), key=lambda i: -a_uv(mundo[i])[0])
vuelta = sorted((i for i in unicos if a_uv(mundo[i])[1] >= -14.12), key=lambda i: a_uv(mundo[i])[0])
assert len(ida) >= 3 and len(vuelta) >= 3, (len(ida), len(vuelta))
borde = [Vector((mundo[i].x, mundo[i].y, NIVEL)) for i in ida + vuelta]
pts, caras = list(borde), []
for t in tessellate_polygon([borde]):
    a, b, c = (borde[i] for i in t)
    if (b - a).cross(c - a).length < 1e-5:
        continue
    caras.append(list(t) if (b - a).cross(c - a).z > 0 else list(t)[::-1])
triangulos = len(caras)
# En la punta las dos ramas no se tocan (unos 4 cm): una tira vertical cierra la rendija.
punta = (ida[-1], vuelta[0])
bajos = [Vector((mundo[i].x, mundo[i].y, NIVEL)) for i in punta]
altos = [Vector((b.x, b.y, max(p.z for p in mundo if (p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 1e-6)))
         for b in bajos]
separacion = (bajos[0] - bajos[1]).length
assert separacion < 0.1 and min(a.z for a in altos) > NIVEL + 0.5, (separacion, altos)
tira = [bajos[0], bajos[1], altos[1], altos[0]]
if (tira[1] - tira[0]).cross(tira[2] - tira[0]).dot(Vector((C, S, 0.0))) < 0:
    tira = tira[::-1]
caras.append(list(range(len(pts), len(pts) + 4)))
pts += tira
me = bpy.data.meshes.new("Concatedral_i28_cierre_entrante")
me.from_pydata(pts, [], caras)
me.update()
capa = me.uv_layers.new(name="UVMap")
for lazo in me.loops:
    u, v = a_uv(me.vertices[lazo.vertex_index].co)
    capa.data[lazo.index].uv = (u / ANCHO_M, v / ALTO_M)
me.materials.append(nuevo.data.materials[0])
suelo = bpy.data.objects.new("Concatedral_i28_cierre_entrante", me)
for col in nuevo.users_collection:
    col.objects.link(suelo)
suelo["origen"] = "intervencion 28; cierra el entrante junto a la cabecera"
suelo["provisional"] = "cierre sin comprobar con fotos"

al_acabar = ven_el_interior()
despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i27" if nombre == MUROS else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)
informe = {"vertices_devueltos": devueltos, "puntos_del_contorno": len(borde),
           "triangulos": triangulos, "separacion_punta_m": round(separacion, 3), "pixeles_al_interior_antes": int(al_empezar),
           "pixeles_al_interior_despues": int(al_acabar)}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert al_acabar == 0, informe
escena["intervencion"] = 28
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
