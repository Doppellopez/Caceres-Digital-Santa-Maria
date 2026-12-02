"""Intervencion 27: quita el voladizo en cuna de la cabecera.

Pedida por Jorge. En los panos de la cabecera donde el muro alto de la i13 vuela
sobre el de abajo, se lleva SOLO su borde inferior (13,90) hasta el plano del muro
bajo; el borde superior y las cubiertas no se mueven. El pano queda a paño abajo y
ligeramente inclinado hacia fuera segun sube. Esto se aparta del contorno de las
cubiertas anteriores y no esta comprobado con fotos.

La cara inferior de la 26 se sustituye por otra solo con el vuelo que quede. Lo
anterior queda oculto.

Copia previa: blender/copias/santa_maria_i26.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i27_cuna_cabecera.py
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
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i26.blend"
SALIDA = RAIZ / "renders" / "i27_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
Z = Vector((0, 0, 1))
ANCHO_M, ALTO_M = 6.4, 3.2
NIVEL = 13.90
VUELO_MAXIMO = 1.0


def a_uv(p):
    return C * p.x + S * p.y, -S * p.x + C * p.y


def de_cabecera(p):
    u, v = a_uv(p)
    return u > 31.6 and not (v < -33.0 and u < 33.4)


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 26, "el maestro no es el de la intervencion 26"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 26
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
viejo.name = "Concatedral_i13_muros_altos_i26"
nuevo.name = "Concatedral_i13_muros_altos"
viejo.hide_render = True
viejo.hide_viewport = True
viejo["sustituida"] = "intervencion 27"
sofito_viejo = bpy.data.objects["Concatedral_i26_sofito_cabecera"]
sofito_viejo.hide_render = True
sofito_viejo.hide_viewport = True
sofito_viejo["sustituida"] = "intervencion 27"
bpy.context.view_layer.update()

vs, fs = [], []
for o in escena.objects:
    if (o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral")
            and o != nuevo and o != viejo and "tapa" not in o.name):
        base = len(vs)
        vs += [o.matrix_world @ p.co for p in o.data.vertices]
        fs += [[base + i for i in p.vertices] for p in o.data.polygons]
abajo = BVHTree.FromPolygons(vs, fs)


def vuelo(borde, fuera):
    """Cuanto queda el muro de abajo por detras del borde (None si no hay muro)."""
    toque = abajo.ray_cast(borde + fuera * 0.3 - Z * 0.03, -fuera, 0.3 + VUELO_MAXIMO)[0]
    return None if toque is None else (borde - toque).dot(fuera)


mundo = [nuevo.matrix_world @ v.co for v in nuevo.data.vertices]
giro = nuevo.matrix_world.to_3x3()


def aristas_del_borde():
    salida = {}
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
                salida[(min(i, j), max(i, j))] = normal.normalized()
    return salida


aristas = aristas_del_borde()
# Panos: aristas encadenadas con la misma orientacion.
panos = []
for arista, normal in sorted(aristas.items()):
    juntos = [g for g in panos if g["n"].dot(normal) > 0.995 and g["ids"] & set(arista)]
    grupo = {"n": normal, "ids": set(arista)}
    for g in juntos:
        grupo["ids"] |= g["ids"]
        panos.remove(g)
    panos.append(grupo)

rectas, detalle = [], []
for g in panos:
    n = g["n"]
    t = Vector((-n.y, n.x, 0.0))
    pts = sorted((mundo[i] for i in g["ids"]), key=lambda p: p.dot(t))
    a, b = pts[0], pts[-1]
    largo = (b - a).dot(t)
    d0 = d1 = 0.0
    if largo > 0.5:
        muestras = []
        for k in range(1, 60):
            s = k / 60
            d = vuelo(a.lerp(b, s), n)
            if d is not None and d > 0.004:
                muestras.append((s, d))
        if len(muestras) >= 15 and max(d for _, d in muestras) > 0.05:
            m = np.array(muestras)
            for _ in range(3):                 # ajuste lineal descartando saltos
                coef = np.polyfit(m[:, 0], m[:, 1], 1)
                resto = np.abs(np.polyval(coef, m[:, 0]) - m[:, 1])
                if (resto < 0.05).sum() >= 10:
                    m = m[resto < 0.05]
            coef = np.polyfit(m[:, 0], m[:, 1], 1)
            if np.abs(np.polyval(coef, m[:, 0]) - m[:, 1]).max() < 0.05:
                d0, d1 = (float(np.clip(np.polyval(coef, s), 0.0, VUELO_MAXIMO)) for s in (0, 1))
    mover = max(d0, d1) > 0.03
    p0 = a - n * max(d0 - 0.003, 0.0) if mover else a
    p1 = b - n * max(d1 - 0.003, 0.0) if mover else b
    rectas.append((g["ids"], p0, (p1 - p0), mover))
    detalle.append({"largo_m": round(largo, 2), "vuelo_m": [round(d0, 2), round(d1, 2)],
                    "movido": mover})


def cruce(p, r, q, s):
    den = r.x * s.y - r.y * s.x
    if abs(den) < 0.05 * r.length * s.length:
        return None
    k = ((q.x - p.x) * s.y - (q.y - p.y) * s.x) / den
    return Vector((p.x + r.x * k, p.y + r.y * k, NIVEL))


inversa = nuevo.matrix_world.inverted()
movidos, mayor = 0, 0.0
for i in sorted({i for ids, *_ in rectas for i in ids}):
    suyas = [x for x in rectas if i in x[0]]
    if not any(x[3] for x in suyas):
        continue
    original = mundo[i]
    proyecciones = [p + r * ((original - p).dot(r) / r.length_squared) for _, p, r, _ in suyas]
    destino = None
    if len(suyas) == 2:
        destino = cruce(suyas[0][1], suyas[0][2], suyas[1][1], suyas[1][2])
    if destino is None or (destino - original).length > VUELO_MAXIMO:
        elegidas = [q for q, x in zip(proyecciones, suyas) if x[3]]
        destino = sum(elegidas, Vector()) / len(elegidas)
    destino.z = NIVEL
    paso = (destino - original).length
    if paso < 0.002:
        continue
    assert paso <= VUELO_MAXIMO + 0.01, (i, paso)
    nuevo.data.vertices[i].co = inversa @ destino
    movidos += 1
    mayor = max(mayor, paso)
nuevo.data.update()
bpy.context.view_layer.update()
nuevo["origen"] = nuevo["origen"] + "; borde de cabecera alineado con el muro bajo (i27)"

# Cara inferior para el vuelo que quede.
verts, caras, resto_max = [], [], 0.0
for (i, j), n in sorted(aristas_del_borde().items()):
    p, q = (nuevo.matrix_world @ nuevo.data.vertices[k].co for k in (i, j))
    pasos = max(1, int((q - p).length / 0.02))
    tramos, previo = [], None
    for k in range(pasos + 1):
        d = vuelo(p.lerp(q, min(max(k / pasos, 0.001), 0.999)), n)
        if d is None or d < 0.004:
            previo = None
            continue
        if previo is None or abs(d - previo) > 0.05:
            tramos.append([])
        tramos[-1].append((p.lerp(q, k / pasos), d))
        previo = d
    for tramo in tramos:
        if len(tramo) < 2:
            continue
        (a, ha), (b, hb) = tramo[0], tramo[-1]
        resto_max = max(resto_max, ha, hb)
        pts = [a, b, b - n * (hb + 0.01), a - n * (ha + 0.01)]
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(-Z) < 0:
            pts = pts[::-1]
        base = len(verts)
        verts += pts
        caras.append([base, base + 1, base + 2, base + 3])
me = bpy.data.meshes.new("Concatedral_i27_sofito_cabecera")
me.from_pydata(verts, [], caras)
me.update()
capa = me.uv_layers.new(name="UVMap")
for lazo in me.loops:
    u, v = a_uv(me.vertices[lazo.vertex_index].co)
    capa.data[lazo.index].uv = (u / ANCHO_M, v / ALTO_M)
me.materials.append(nuevo.data.materials[0])
sofito = bpy.data.objects.new("Concatedral_i27_sofito_cabecera", me)
for col in nuevo.users_collection:
    col.objects.link(sofito)
sofito["origen"] = "intervencion 27; cara inferior del vuelo que queda en la cabecera"

# Solo han cambiado vertices del borde inferior del muro alto nuevo.
despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i26" if nombre == "Concatedral_i13_muros_altos" else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)
cambiados = [a for a, b in zip(antes["Concatedral_i13_muros_altos"],
                               despues["Concatedral_i13_muros_altos"]) if a != b]
assert all(abs((nuevo.matrix_world @ Vector(a)).z - NIVEL) < 0.002 for a in cambiados)

informe = {"panos": detalle, "vertices_movidos": movidos, "desplazamiento_maximo_m": round(mayor, 2),
           "vuelo_que_queda_m": round(resto_max, 2), "caras_sofito": len(caras)}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert movidos, informe
escena["intervencion"] = 27
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
