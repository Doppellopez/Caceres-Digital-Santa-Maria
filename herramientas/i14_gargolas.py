"""Intervencion 14: gargolas de la concatedral donde aparecen en las fotos.

Pedida por Jorge. Dos formas genericas generadas por codigo (una que vuela desde el
muro y otra sentada sobre un remate); no reproducen el animal de cada una. Posiciones
vistas en: fotos propias 184811 y 184905/184911, y en referencias/fotos y
referencias/fotos_abside (Commons). No se colocan en caras sin foto.

Copia previa: blender/copias/santa_maria_i13.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i14_gargolas.py
    ... -- --sin-render
"""
import json
import math
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i13.blend"
DESPUES = RAIZ / "renders" / "i14_despues"
SIN_RENDER = "--sin-render" in sys.argv

ANGULO = math.radians(47.5)                # eje de la iglesia, como en la intervencion 13
C, S = math.cos(ANGULO), math.sin(ANGULO)
NO = Vector((-S, C, 0.0))                  # normales hacia fuera
SO = Vector((-C, -S, 0.0))
Z = Vector((0, 0, 1))


# --- formas -------------------------------------------------------------------
def elipsoide(partes, centro, radios, cabeceo=0.0):
    partes.append(("esfera", Vector(centro), Vector(radios), cabeceo))


def construir(nombre, partes, mat):
    """Une elipsoides, los funde con un remallado por voxeles y los aligera."""
    import bmesh
    bm = bmesh.new()
    for _, centro, radios, cabeceo in partes:
        m = (Matrix.Translation(centro) @ Matrix.Rotation(-math.radians(cabeceo), 4, "Y")
             @ Matrix.Diagonal((*radios, 1.0)))
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=m)
    me = bpy.data.meshes.new(nombre + "_base")
    bm.to_mesh(me)
    bm.free()
    temp = bpy.data.objects.new(nombre + "_base", me)
    bpy.context.scene.collection.objects.link(temp)
    r = temp.modifiers.new("remallado", "REMESH")
    r.mode, r.voxel_size = "VOXEL", 0.022
    d = temp.modifiers.new("aligerar", "DECIMATE")
    d.ratio = 0.22
    dep = bpy.context.evaluated_depsgraph_get()
    final = bpy.data.meshes.new_from_object(temp.evaluated_get(dep))
    final.name = nombre
    bpy.data.objects.remove(temp)
    bpy.data.meshes.remove(me)
    capa = final.uv_layers.get("UVMap") or final.uv_layers.new(name="UVMap")
    capa = final.uv_layers["UVMap"]
    for cara in final.polygons:             # proyeccion por la cara dominante
        n = cara.normal
        eje = max(range(3), key=lambda i: abs(n[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][eje]
        for li in cara.loop_indices:
            p = final.vertices[final.loops[li].vertex_index].co
            capa.data[li].uv = (p[a] / 1.6, p[b] / 1.6)
    final.materials.clear()
    final.materials.append(mat)
    return final


def cabeza(p, x, z, k=1.0):
    elipsoide(p, (x, 0, z), (0.15 * k, 0.135 * k, 0.125 * k))               # craneo
    elipsoide(p, (x + 0.15 * k, 0, z + 0.005), (0.12 * k, 0.075 * k, 0.05 * k), 8)    # hocico
    elipsoide(p, (x + 0.12 * k, 0, z - 0.105 * k), (0.11 * k, 0.065 * k, 0.032 * k), -22)  # quijada
    for y in (-1, 1):
        elipsoide(p, (x - 0.06 * k, 0.10 * y * k, z + 0.13 * k), (0.035, 0.028, 0.085 * k), -25)
        elipsoide(p, (x + 0.08 * k, 0.085 * y * k, z + 0.065 * k), (0.045, 0.035, 0.032))  # ceja


def voladora():
    """+X hacia fuera; origen en el paramento, a media altura del cuerpo."""
    p = []
    elipsoide(p, (0.02, 0, -0.02), (0.30, 0.15, 0.15))                       # arranque
    elipsoide(p, (0.30, 0, 0.0), (0.30, 0.12, 0.115), 8)                     # cuerpo
    elipsoide(p, (0.52, 0, 0.04), (0.16, 0.085, 0.09), 25)                   # cuello
    cabeza(p, 0.66, 0.08)
    for y in (-1, 1):
        elipsoide(p, (0.34, 0.12 * y, -0.12), (0.17, 0.045, 0.05), -18)      # patas delanteras
        elipsoide(p, (0.48, 0.12 * y, -0.17), (0.065, 0.05, 0.035))          # garras
        elipsoide(p, (0.12, 0.15 * y, 0.05), (0.24, 0.035, 0.10), 22)        # alas plegadas
    return p


def sentada():
    """+X hacia fuera; origen en el apoyo, sobre la losa del remate."""
    p = []
    elipsoide(p, (-0.22, 0, 0.15), (0.24, 0.17, 0.16))                       # grupa
    elipsoide(p, (0.02, 0, 0.21), (0.28, 0.14, 0.15), 28)                    # lomo
    elipsoide(p, (0.19, 0, 0.31), (0.13, 0.11, 0.16), -20)                   # pecho y cuello
    cabeza(p, 0.30, 0.45)
    for y in (-1, 1):
        elipsoide(p, (0.27, 0.09 * y, 0.14), (0.05, 0.045, 0.17), 12)        # brazos
        elipsoide(p, (0.34, 0.09 * y, 0.035), (0.09, 0.055, 0.04))           # manos
        elipsoide(p, (-0.18, 0.17 * y, 0.10), (0.17, 0.065, 0.09), 20)       # muslos
        elipsoide(p, (-0.06, 0.17 * y, 0.035), (0.12, 0.05, 0.035))          # pies
    elipsoide(p, (-0.44, 0.03, 0.07), (0.13, 0.04, 0.04), -15)               # cola
    return p


# --- escena -------------------------------------------------------------------
if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 13, "el maestro no es el de la intervencion 13"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 13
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


def arbol(filtro):
    v, f = [], []
    for o in escena.objects:
        if o.type == "MESH" and not o.hide_render and filtro(o.name):
            base = len(v)
            v += [o.matrix_world @ p.co for p in o.data.vertices]
            f += [[base + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)


def caja(nombre):
    o = bpy.data.objects[nombre]
    p = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = Vector([min(q[i] for q in p) for i in range(3)])
    hi = Vector([max(q[i] for q in p) for i in range(3)])
    return lo, hi


iglesia = arbol(lambda n: n.startswith("Concatedral"))
sin_remates = arbol(lambda n: n.startswith("Concatedral") and "remate" not in n)


def paramento(punto, normal, z, lejos=4.0, en=iglesia):
    """Primer paramento que se encuentra viniendo de fuera, a la cota z."""
    desde = Vector((punto.x, punto.y, z)) + normal * lejos
    toque = en.ray_cast(desde, -normal, lejos + 3.0)[0]
    assert toque is not None, ("sin muro", tuple(punto), z)
    return toque


sitios = []   # (tipo, posicion, direccion, escala, donde)

# Fachada noroeste: una sentada en cada remate y una voladora en cada contrafuerte.
for i in range(1, 6):
    lo, hi = caja(f"Concatedral_remate_B{i}_losa")
    centro = (lo + hi) / 2
    sitios.append(("sentada", Vector((centro.x, centro.y, hi.z - 0.02)) + NO * 0.42, NO, 1.0,
                   f"remate B{i}"))
    frente = paramento(centro, NO, 13.6, en=sin_remates)
    dentro = frente - NO * 0.15
    techo = sin_remates.ray_cast(Vector((dentro.x, dentro.y, hi.z - 0.5)), -Z, 6.0)[0]
    cota = min(techo.z if techo else 14.6, 15.1) - 0.22
    frente = paramento(centro, NO, cota, en=sin_remates)
    sitios.append(("voladora", frente - NO * 0.05, NO, 1.0, f"contrafuerte B{i}"))

# Contrafuertes junto a la torre y de la portada suroeste.
for nombre, normal, donde in (
        ("Concatedral_contrafuerte_torre", NO, "contrafuerte de la torre, NO"),
        ("Concatedral_SO_contrafuerte_torre", SO, "contrafuerte de la torre, SO"),
        ("Concatedral_SO_contrafuerte_portada", SO, "contrafuerte de la portada SO")):
    lo, hi = caja(nombre)
    centro = (lo + hi) / 2
    frente = paramento(centro, normal, hi.z - 0.45)
    sitios.append(("voladora", frente - normal * 0.05, normal, 0.9, donde))

# Torre: cuatro esquinas de la cornisa alta y centro de las caras NO y SO.
picos = [sum(caja(f"Concatedral_torre_pinaculo_{i}"), Vector()) / 2 for i in range(1, 5)]
eje = sum(picos, Vector()) / 4
torre = arbol(lambda n: n.startswith("Concatedral_torre") and "pinaculo" not in n)
for pico in picos:
    d = Vector((pico.x - eje.x, pico.y - eje.y, 0)).normalized()
    p = paramento(eje, d, 27.4, lejos=10.0, en=torre)
    sitios.append(("voladora", p - d * 0.08, d, 1.15, "esquina de la torre"))
for normal, donde in ((NO, "torre, centro de la cara NO"), (SO, "torre, centro de la cara SO")):
    p = paramento(eje, normal, 27.4, lejos=10.0, en=torre)
    sitios.append(("voladora", p - normal * 0.05, normal, 0.75, donde))

mat = bpy.data.materials["Granito_liso_concatedral"]
mallas = {"voladora": construir("Gargola_voladora", voladora(), mat),
          "sentada": construir("Gargola_sentada", sentada(), mat)}
col = bpy.data.collections.new("Concatedral_gargolas")
escena.collection.children.link(col)
informe = []
for k, (tipo, pos, d, escala, donde) in enumerate(sitios, 1):
    o = bpy.data.objects.new(f"Concatedral_gargola_{k:02d}", mallas[tipo])
    col.objects.link(o)
    o.location = pos
    o.rotation_euler = (0.0, 0.0, math.atan2(d.y, d.x))
    o.scale = (escala,) * 3
    o["origen"] = "intervencion 14; posicion vista en fotos, forma generica"
    o["provisional"] = donde
    informe.append({"nombre": o.name, "tipo": tipo, "donde": donde,
                    "posicion": [round(c, 2) for c in pos]})
assert all(geometria()[n] == v for n, v in antes.items()), "no se deben mover vertices anteriores"
DESPUES.mkdir(parents=True, exist_ok=True)
datos = {"total": len(informe), "caras": {t: len(m.polygons) for t, m in mallas.items()},
         "gargolas": informe}
(DESPUES / "informe.json").write_text(json.dumps(datos, indent=2), encoding="utf-8")
print("INFORME", len(informe), datos["caras"])

escena["intervencion"] = 14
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

    def camara(nombre, ojo, mira, focal):
        c = bpy.data.cameras.new(nombre)
        c.lens, c.sensor_width, c.clip_end = focal, 36.0, 2000.0
        o = bpy.data.objects.new(nombre, c)
        escena.collection.objects.link(o)
        o.location = ojo
        o.rotation_euler = (Vector(mira) - Vector(ojo)).to_track_quat("-Z", "Y").to_euler()
        return o

    vistas = [(bpy.data.objects["CAM_foto"], 2000, 1328),
              (camara("CAM_gargolas_NE", (14, 33, 2.6), (24, 14, 12), 28.0), 1600, 1200),
              (camara("CAM_gargolas_torre", (-14, -31, 14), (12, -13, 22), 45.0), 1400, 1200),
              (camara("CAM_gargolas_detalle", (22, 24, 19), (25.5, 14.8, 15.6), 55.0), 1400, 1000)]
    for cam, ancho, alto in vistas:
        escena.camera = cam
        for o in escena.objects:            # los vecinos taparian las vistas cercanas
            if o.name.startswith("Edificio"):
                o.hide_render = cam.name.startswith("CAM_gargolas")
        escena.render.resolution_x, escena.render.resolution_y = ancho, alto
        escena.render.resolution_percentage = 100
        escena.cycles.samples = 32
        escena.render.filepath = str(DESPUES / f"{cam.name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", escena.render.filepath)
