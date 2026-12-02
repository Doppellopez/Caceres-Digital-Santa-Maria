"""Intervencion 21: coronacion piramidal de los pilares de los arbotantes.

Pedida por Jorge tras la comparacion con las fotos desde altura. Cada pilar remata en
losa, faldon piramidal, un resalte pequeno y punta. Proporciones a ojo sobre las dos
fotos.

Sureste: los cinco cuerpos de remate de la i13 conservan planta y cota maxima del
LiDAR (18,0): el fuste baja a 17,30 y la coronacion ocupa lo de encima. Noroeste: la
coronacion (0,62 m) se apoya en las losas B1 a B5 de la intervencion 2, sin tocarlas;
las gargolas de la 14 siguen en el borde exterior.

Los arbotantes anteriores no se borran: quedan ocultos.

Copia previa: blender/copias/santa_maria_i20.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i21_coronaciones.py
"""
import json
import math
import shutil
from pathlib import Path

import bpy
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i20.blend"
SALIDA = RAIZ / "renders" / "i21_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
Z = Vector((0, 0, 1))
UV_M = 2.0
PILARES_SE = (4.6, 9.6, 15.9, 21.8, 27.8)        # u de la i13
CIMA_SE, FUSTE_SE = 18.0, 17.30
ALTO_NO = 0.62
# (escala de la planta de la losa, altura como fraccion del total)
PERFIL = [(1.00, 0.00), (0.52, 0.46), (0.44, 0.46), (0.44, 0.62), (0.52, 0.62),
          (0.52, 0.68), (0.04, 1.00)]


def anillos(v, f, esquinas, niveles):
    """Une anillos de cuatro puntos (antihorarios). niveles: (escala, cota)."""
    centro = sum(esquinas, Vector()) / 4
    base = len(v)
    for escala, z in niveles:
        v += [Vector((centro.x + (e.x - centro.x) * escala,
                      centro.y + (e.y - centro.y) * escala, z)) for e in esquinas]
    f.append([base + i for i in (3, 2, 1, 0)])
    for n in range(len(niveles) - 1):
        for i in range(4):
            j = (i + 1) % 4
            a, b = base + n * 4 + i, base + n * 4 + j
            f.append([a, b, b + 4, a + 4])
    f.append([base + (len(niveles) - 1) * 4 + i for i in range(4)])


def antihorario(pts):
    c = sum(pts, Vector()) / len(pts)
    return sorted(pts, key=lambda p: math.atan2(p.y - c.y, p.x - c.x))


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 20, "el maestro no es el de la intervencion 20"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 20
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
v, f = [], []

# Sureste: baja la tapa de los cuerpos de remate y pone la coronacion encima.
viejo = bpy.data.objects["Concatedral_i13_arbotantes"]
nuevo = viejo.copy()
nuevo.data = viejo.data.copy()
for col in viejo.users_collection:
    col.objects.link(nuevo)
viejo.name = "Concatedral_i13_arbotantes_i20"
nuevo.name = "Concatedral_i13_arbotantes"
viejo.hide_render = True
viejo.hide_viewport = True
viejo["sustituida"] = "intervencion 21"
bajados = 0
inversa = nuevo.matrix_world.inverted()
for vert in nuevo.data.vertices:
    p = nuevo.matrix_world @ vert.co
    if abs(p.z - CIMA_SE) < 0.002:
        p.z = FUSTE_SE
        vert.co = inversa @ p
        bajados += 1
assert bajados == 4 * len(PILARES_SE), bajados
nuevo["origen"] = nuevo["origen"] + "; fustes SE rebajados en la intervencion 21"
for u in PILARES_SE:
    planta = antihorario([Vector((C * (u + du) - S * pv, S * (u + du) + C * pv, 0.0))
                          for du in (-0.55, 0.55) for pv in (-34.3, -33.1)])
    losa = antihorario([sum(planta, Vector()) / 4 + (e - sum(planta, Vector()) / 4) * 1.25
                        for e in planta])
    z0 = FUSTE_SE + 0.15
    anillos(v, f, losa, [(1.0, FUSTE_SE), (1.0, z0)])
    anillos(v, f, losa, [(e * 0.96, z0 + h * (CIMA_SE - z0)) for e, h in PERFIL])

# Noroeste: sobre las losas existentes.
for n in range(1, 6):
    o = bpy.data.objects[f"Concatedral_remate_B{n}_losa"]
    pts = [o.matrix_world @ q.co for q in o.data.vertices]
    techo = max(p.z for p in pts)
    esquinas = []
    for p in pts:
        if techo - p.z < 0.001 and all((p - q).length > 0.01 for q in esquinas):
            esquinas.append(p)
    assert len(esquinas) == 4, (o.name, len(esquinas))
    anillos(v, f, antihorario(esquinas), [(e * 0.95, techo + h * ALTO_NO) for e, h in PERFIL])

me = bpy.data.meshes.new("Concatedral_i21_coronaciones")
me.from_pydata(v, [], f)
me.update()
capa = me.uv_layers.new(name="UVMap")
for cara in me.polygons:
    t = Vector((-cara.normal.y, cara.normal.x, 0.0))
    t = t.normalized() if t.length > 0.3 else Vector((1, 0, 0))
    s = Z if abs(cara.normal.z) < 0.9 else Vector((0, 1, 0))
    for li in cara.loop_indices:
        p = me.vertices[me.loops[li].vertex_index].co
        capa.data[li].uv = (p.dot(t) / UV_M, p.dot(s) / UV_M)
me.materials.append(bpy.data.materials["Granito_liso_concatedral"])
coronas = bpy.data.objects.new("Concatedral_i21_coronaciones", me)
for col in nuevo.users_collection:
    col.objects.link(coronas)
coronas["origen"] = "intervencion 21; forma vista en dos fotos desde altura"
coronas["provisional"] = "proporciones a ojo"

despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i20" if nombre == "Concatedral_i13_arbotantes" else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)

informe = {"coronaciones": 10, "vertices_rebajados": bajados, "caras": len(me.polygons),
           "cima_z_max": round(max(p.z for p in v), 2)}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
escena["intervencion"] = 21
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
