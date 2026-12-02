"""Intervencion 20: pinaculos de la torre segun las dos fotos desde altura.

Pedida por Jorge tras la comparacion. Alturas medidas en las fotos noreste y sureste
con las camaras de comparar_alturas.py (medianas de hasta ocho medidas, que difieren
entre si como mucho unos 0,25 m desde la mediana): techo del pedestal 29,22, plato de
30,87 a 31,12 y cima de la figura 31,97. La planta del pedestal (0,9 m) es la de la
intervencion 6. El perfil del fuste es a ojo y la figura es un bulto generico: las
fotos no permiten ver que representa cada una.

Los pinaculos anteriores no se borran: quedan ocultos.

Copia previa: blender/copias/santa_maria_i19.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i20_pinaculos.py
"""
import json
import math
import shutil
from pathlib import Path

import bpy
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i19.blend"
SALIDA = RAIZ / "renders" / "i20_despues"
Z = Vector((0, 0, 1))
UV_M = 2.0
LADOS = 20
PEDESTAL, FIGURA = 29.22, 31.97
# (radio, cota) del torneado: basa, fuste abalaustrado y plato
PERFIL = [(0.30, PEDESTAL), (0.30, 29.30), (0.22, 29.33), (0.17, 29.40), (0.23, 29.68),
          (0.21, 29.85), (0.13, 30.20), (0.12, 30.66), (0.17, 30.72), (0.13, 30.80),
          (0.16, 30.87), (0.40, 30.98), (0.51, 31.06), (0.52, 31.12), (0.10, 31.15)]


def torno(v, f, eje, perfil, lados=LADOS, achatado=(1.0, 1.0), giro=0.0):
    base = len(v)
    for r, z in perfil:
        for k in range(lados):
            a = k * math.tau / lados
            x, y = r * achatado[0] * math.cos(a), r * achatado[1] * math.sin(a)
            v.append(Vector((eje.x + x * math.cos(giro) - y * math.sin(giro),
                             eje.y + x * math.sin(giro) + y * math.cos(giro), z)))
    for i in range(len(perfil) - 1):
        for k in range(lados):
            j = (k + 1) % lados
            a, b = base + i * lados + k, base + i * lados + j
            f.append([a, b, b + lados, a + lados])
    f.append([base + k for k in range(lados)][::-1])
    f.append([base + (len(perfil) - 1) * lados + k for k in range(lados)])


def bloque(v, f, esquinas, z0, z1):
    """Prisma sobre cuatro esquinas dadas en sentido antihorario."""
    base = len(v)
    v += [Vector((e.x, e.y, z)) for z in (z0, z1) for e in esquinas]
    f.append([base + i for i in (3, 2, 1, 0)])
    f.append([base + i for i in (4, 5, 6, 7)])
    for i in range(4):
        j = (i + 1) % 4
        f.append([base + i, base + j, base + j + 4, base + i + 4])


def ovoide(centro_z, radio, medio_alto, pasos=7):
    return [(max(0.02, radio * math.cos(a)), centro_z + medio_alto * math.sin(a))
            for a in (math.pi * (i / pasos - 0.5) for i in range(pasos + 1))]


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 19, "el maestro no es el de la intervencion 19"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 19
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
informe = {}
for n in range(1, 5):
    nombre = f"Concatedral_torre_pinaculo_{n}"
    viejo = bpy.data.objects[nombre]
    pts = [viejo.matrix_world @ v.co for v in viejo.data.vertices]
    suelo = min(p.z for p in pts)
    pie = []
    for p in pts:                              # las cuatro esquinas del pedestal
        if abs(p.z - suelo) < 0.001 and all((p - q).length > 0.01 for q in pie):
            pie.append(p)
    eje = sum(pie, Vector()) / len(pie)
    pie = sorted((p for p in pie if (p - eje).length > 0.5),
                 key=lambda p: math.atan2(p.y - eje.y, p.x - eje.x))
    assert len(pie) == 4, (nombre, len(pie))
    ancha = [eje + (p - eje) * 1.09 for p in pie]
    v, f = [], []
    bloque(v, f, pie, suelo, PEDESTAL - 0.12)
    bloque(v, f, ancha, PEDESTAL - 0.12, PEDESTAL)
    torno(v, f, eje, PERFIL)
    giro = math.atan2(pie[1].y - pie[0].y, pie[1].x - pie[0].x)
    torno(v, f, eje, ovoide(31.42, 0.17, 0.29), 10, (1.0, 0.7), giro)     # cuerpo
    torno(v, f, eje, ovoide(31.80, 0.11, 0.17), 10, (1.0, 0.8), giro)     # cabeza

    me = bpy.data.meshes.new(nombre + "_i20")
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
    me.materials.append(viejo.data.materials[0])
    colecciones = list(viejo.users_collection)
    viejo.name = nombre + "_i19"
    viejo.hide_render = True
    viejo.hide_viewport = True
    viejo["sustituida"] = "intervencion 20"
    nuevo = bpy.data.objects.new(nombre, me)
    for col in colecciones:
        col.objects.link(nuevo)
    nuevo["origen"] = "intervencion 20; alturas medidas en dos fotos desde altura"
    nuevo["provisional"] = "fuste a ojo; figura generica"
    informe[nombre] = {"eje": [round(eje.x, 2), round(eje.y, 2)], "base_z": round(suelo, 2),
                       "cima_z": round(max(p.z for p in v), 2), "caras": len(me.polygons)}

despues = geometria()
for nombre, v in antes.items():
    real = nombre + "_i19" if nombre.startswith("Concatedral_torre_pinaculo_") else nombre
    assert despues[real] == v, ("no se deben mover vertices anteriores", nombre)

SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
escena["intervencion"] = 20
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
