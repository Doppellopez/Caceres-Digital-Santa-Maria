"""Intervencion 22: los arbotantes tienen un arco abierto debajo.

Pedida por Jorge tras la comparacion con las fotos desde altura. Las vigas macizas de
la i13 se rehacen con el mismo lomo (cotas del LiDAR) y un arco rebajado por debajo,
dejando 0,30 m de piedra en la clave. El arco arranca de la azotea, que no se toca:
como la azotea de la maqueta queda cerca del lomo, el hueco (0,5 a 0,7 m) es mas bajo
que el que se ve en las fotos. Luces y grosor a ojo.

Los fustes de remate del sureste se conservan. Los arbotantes anteriores quedan
ocultos.

Copia previa: blender/copias/santa_maria_i21.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i22_arcos.py
"""
import json
import math
import shutil
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i21.blend"
SALIDA = RAIZ / "renders" / "i22_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
Z = Vector((0, 0, 1))
ANCHO_M, ALTO_M = 6.4, 3.2                 # repeticion de la silleria
MEDIO, CLAVE, PASOS = 0.4, 0.30, 24
# (u de cada arbotante, perfil del lomo (v, cota), luz del arco (v junto a la nave,
#  v junto al pilar), v donde empieza la azotea)
LADOS = (
    ((4.6, 9.6, 15.9, 21.8, 27.8),
     [(-27.9, 17.8), (-30.3, 17.55), (-32.3, 17.4), (-33.1, 17.35)], (-28.3, -32.7), -27.91),
    ((9.35, 15.6, 21.5, 27.5),
     [(-16.3, 17.55), (-14.0, 17.35), (-12.0, 17.1), (-10.5, 16.85), (-9.6, 16.6)],
     (-15.9, -10.4), -16.29),
)
FIN_SE = -33.09                            # mas al sureste: fustes de remate, se conservan


def punto(u, v, z):
    return Vector((C * u - S * v, S * u + C * v, z))


def lomo(perfil, v):
    for (va, za), (vb, zb) in zip(perfil, perfil[1:]):
        if min(va, vb) - 1e-6 <= v <= max(va, vb) + 1e-6:
            return za + (zb - za) * (v - va) / (vb - va)
    raise ValueError(v)


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 21, "el maestro no es el de la intervencion 21"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 21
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
vs, fs = [], []
for nombre in ("Concatedral_cubierta_i13_lateral_NO", "Concatedral_cubierta_i13_lateral_SE"):
    o = bpy.data.objects[nombre]
    base = len(vs)
    vs += [o.matrix_world @ p.co for p in o.data.vertices]
    fs += [[base + i for i in p.vertices] for p in o.data.polygons]
azotea = BVHTree.FromPolygons(vs, fs)


def suelo(u, v):
    toque = azotea.ray_cast(punto(u, v, 25.0), -Z)[0]
    assert toque is not None, ("sin azotea", u, v)
    return toque.z


verts, caras, huecos = [], [], []


def cara(pts, mira):
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0]) + (pts[2] - pts[0]).cross(pts[3] - pts[0])
    if n.length < 1e-6:
        return
    base = len(verts)
    verts.extend(pts if n.dot(mira) > 0 else pts[::-1])
    caras.append(list(range(base, base + 4)))


for ejes_u, perfil, (s0, s1), borde in LADOS:
    inicio, fin = perfil[0][0], perfil[-1][0]
    sentido = 1.0 if fin > inicio else -1.0
    centro, semi = (s0 + s1) / 2, (s1 - s0) / 2
    arco = [centro - semi * math.cos(math.pi * i / PASOS) for i in range(PASOS + 1)]
    cortes = sorted({round(v, 4) for v in arco + [p[0] for p in perfil]},
                    key=lambda v: v * sentido)
    for u in ejes_u:
        def en_azotea(v, u=u, borde=borde, sentido=sentido):
            return suelo(u, v if (v - borde) * sentido > 0 else borde)

        def intrados(v, en_azotea=en_azotea, perfil=perfil, centro=centro, semi=semi):
            t = min(1.0, abs((v - centro) / semi))
            piso = en_azotea(v)
            libre = max(0.0, lomo(perfil, v) - CLAVE - piso)
            return piso + libre * math.sqrt(1.0 - t * t)

        mayor = 0.0
        for va, vb in zip(cortes, cortes[1:]):
            vano = abs((va + vb) / 2 - centro) < abs(semi)
            if vano:
                za, zb = intrados(va), intrados(vb)
                mayor = max(mayor, za - en_azotea(va), zb - en_azotea(vb))
            else:
                za, zb = en_azotea(va) - 0.2, en_azotea(vb) - 0.2
            ta, tb = lomo(perfil, va), lomo(perfil, vb)
            hacia = punto(1, 0, 0)
            for lado in (-1, 1):
                x = u + lado * MEDIO
                cara([punto(x, va, za), punto(x, vb, zb), punto(x, vb, tb), punto(x, va, ta)],
                     hacia * lado)
            a, b = u - MEDIO, u + MEDIO
            cara([punto(a, va, ta), punto(a, vb, tb), punto(b, vb, tb), punto(b, va, ta)], Z)
            cara([punto(a, va, za), punto(a, vb, zb), punto(b, vb, zb), punto(b, va, za)], -Z)
        a, b = u - MEDIO, u + MEDIO
        # testeros y caras de arranque del arco
        for v, abajo, arriba, mira in (
                (inicio, en_azotea(inicio) - 0.2, lomo(perfil, inicio), -sentido),
                (fin, en_azotea(fin) - 0.2, lomo(perfil, fin), sentido),
                (s0, en_azotea(s0) - 0.2, intrados(s0), sentido),
                (s1, en_azotea(s1) - 0.2, intrados(s1), -sentido)):
            cara([punto(a, v, abajo), punto(b, v, abajo), punto(b, v, arriba),
                  punto(a, v, arriba)], punto(0, 1, 0) * mira)
        huecos.append(round(mayor, 2))

viejo = bpy.data.objects["Concatedral_i13_arbotantes"]
nuevo = viejo.copy()
nuevo.data = viejo.data.copy()
for col in viejo.users_collection:
    col.objects.link(nuevo)
viejo.name = "Concatedral_i13_arbotantes_i21"
nuevo.name = "Concatedral_i13_arbotantes"
viejo.hide_render = True
viejo.hide_viewport = True
viejo["sustituida"] = "intervencion 22"
bm = bmesh.new()
bm.from_mesh(nuevo.data)
uvs = bm.loops.layers.uv["UVMap"]
quitar = []
for p in bm.faces:
    c = nuevo.matrix_world @ p.calc_center_median()
    if -S * c.x + C * c.y > FIN_SE:
        quitar.append(p)
conservadas = len(bm.faces) - len(quitar)
bmesh.ops.delete(bm, geom=quitar, context="FACES")
inversa = nuevo.matrix_world.inverted()
for ids in caras:
    p = bm.faces.new([bm.verts.new(inversa @ verts[i]) for i in ids])
    p.normal_update()
    n = p.normal
    t = Vector((-n.y, n.x, 0.0))
    t = t.normalized() if t.length > 0.3 else Vector((1, 0, 0))
    s = Z if abs(n.z) < 0.9 else Vector((0, 1, 0))
    for lazo, i in zip(p.loops, ids):
        lazo[uvs].uv = (verts[i].dot(t) / ANCHO_M, verts[i].dot(s) / ALTO_M)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
bm.to_mesh(nuevo.data)
bm.free()
nuevo["origen"] = nuevo["origen"] + "; arcos abiertos en la intervencion 22"
assert conservadas > 0 and len(huecos) == 9, (conservadas, huecos)

despues = geometria()
for nombre, antiguos in antes.items():
    real = nombre + "_i21" if nombre == "Concatedral_i13_arbotantes" else nombre
    assert despues[real] == antiguos, ("no se deben mover vertices anteriores", nombre)

informe = {"arbotantes": len(huecos), "alto_hueco_m": huecos, "caras_conservadas": conservadas,
           "caras_nuevas": len(caras)}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
escena["intervencion"] = 22
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
