"""Intervencion 30: el ventanal provisional noreste, el doble de alto.

Pedida por Jorge. Se anaden 4,82 m (la altura que tenia) alargando solo el tramo
recto (entre las cotas 7,0 y 8,2 de la version anterior), repartidos hacia arriba y
hacia abajo: pasa de 6,09-10,91 a 3,67-13,32. Los arcos, el roseton, el capitel y la
basa conservan su forma; el ancho no cambia. En las lancetas la cristalera se
prolonga repitiendo sus paneles (textura nueva), sin deformarlos. Sigue siendo una
pieza INVENTADA y provisional.

El hueco se abre de nuevo sobre el muro original sin ventana. Lo anterior queda oculto.

Copia previa: blender/copias/santa_maria_i29.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i30_ventanal_doble.py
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
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i29.blend"
SALIDA = RAIZ / "renders" / "i30_despues"
TEXTURA = RAIZ / "texturas" / "concatedral" / "cristalera_NE_color.png"
ANCHO_M, ALTO_M = 6.4, 3.2
Z = Vector((0, 0, 1))
CARAS = (206, 207)                        # el pano noreste en el muro original
PARTES = ("", "_vidrio", "_traceria")
Z1, Z2 = 7.0, 8.2                         # tramo recto que se alarga
LANCETA = (6.47, 8.80)                    # vidrio de las lancetas antes

V = json.loads((RAIZ / "referencias" / "medidas_ventanas.json").read_text(encoding="utf-8"))["W4"]
EXTRA = V["clave_z"] - V["antepecho_z"]   # la altura actual: se suma otro tanto


def estirar(z):
    if z <= Z1:
        return z - EXTRA / 2
    if z >= Z2:
        return z + EXTRA / 2
    return Z1 - EXTRA / 2 + (z - Z1) * (Z2 - Z1 + EXTRA) / (Z2 - Z1)


def contorno(n=20):
    """Hueco exterior (x desde el eje, z), ya alargado."""
    a0, radio = V["semiancho"], 2 * V["semiancho"]
    arranque = V["clave_z"] - math.sqrt(3.0) * a0
    fin = math.acos(a0 / radio)
    izq = [(a0 - radio * math.cos(fin * i / n), arranque + radio * math.sin(fin * i / n))
           for i in range(n + 1)]
    z0 = V["antepecho_z"]
    pts = [(izq[0][0], z0)] + izq + [(-x, z) for x, z in reversed(izq[:-1])] + [(-izq[0][0], z0)]
    return [(x, estirar(z)) for x, z in pts]


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 29, "el maestro no es el de la intervencion 29"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 29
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
original = bpy.data.objects["Concatedral_fachadas_i28"]
con_hueco = bpy.data.objects["Concatedral_fachadas"]
original.hide_viewport = False             # oculto, Blender no calcula su matriz
bpy.context.view_layer.update()
me = original.data
caras = [me.polygons[i] for i in CARAS]
esquinas = []
for i in sorted({i for c in caras for i in c.vertices}):
    p = original.matrix_world @ me.vertices[i].co
    if all((p - q).length > 0.01 for q in esquinas):
        esquinas.append(p)
assert len(esquinas) == 4, esquinas
normal = (original.matrix_world.to_3x3() @ caras[0].normal).normalized()
assert abs(normal.z) < 0.001 and normal.x > 0.6 and normal.y > 0.6, ("no es el pano NE", normal)
largo = Vector((normal.y, -normal.x, 0.0))
centro = sum(esquinas, Vector()) / 4
centro.z = 0.0
limite_z = (min(p.z for p in esquinas), max(p.z for p in esquinas))
perfil = contorno()
assert limite_z[0] + 0.3 < min(z for _, z in perfil) and max(z for _, z in perfil) < limite_z[1] - 0.3, \
    ("no cabe en el pano", limite_z)

# 1. Muro: el original sin ventana, con el hueco nuevo.
muro = original.copy()
muro.data = me.copy()
for col in con_hueco.users_collection:
    col.objects.link(muro)
muro.hide_render = False
muro.hide_viewport = False
del muro["sustituida"]
con_hueco.name = "Concatedral_fachadas_i29"
muro.name = "Concatedral_fachadas"
con_hueco.hide_render = True
con_hueco.hide_viewport = True
con_hueco["sustituida"] = "intervencion 30"

capa = me.uv_layers.active
filas, valores = [], []
for c in caras:
    for li in c.loop_indices:
        p = original.matrix_world @ me.vertices[me.loops[li].vertex_index].co
        filas.append(((p - centro).dot(largo), p.z, 1.0))
        valores.append(tuple(capa.data[li].uv))
mapa = np.linalg.lstsq(np.array(filas), np.array(valores), rcond=None)[0]
orden = sorted(esquinas, key=lambda p: math.atan2(p.z - 7.0, (p - centro).dot(largo)))
fuera = [Vector(((p - centro).dot(largo), p.z, 0.0)) for p in orden]
# El giro usado en la intervencion 29 solo reflejaba el eje x; el hueco es simetrico.
limpio = []
for x, z in perfil:
    p = Vector((x, z, 0.0))
    if not limpio or (p - limpio[-1]).length > 0.001:
        limpio.append(p)
if (limpio[0] - limpio[-1]).length < 0.001:
    limpio.pop()
planos = fuera + limpio
bm = bmesh.new()
bm.from_mesh(muro.data)
bm.faces.ensure_lookup_table()
material = caras[0].material_index
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in CARAS], context="FACES_ONLY")
uvs = bm.loops.layers.uv.active
inversa = muro.matrix_world.inverted()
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
    cara.material_index = material
    for lazo in cara.loops:
        p = muro.matrix_world @ lazo.vert.co
        lazo[uvs].uv = tuple(np.array(((p - centro).dot(largo), p.z, 1.0)) @ mapa)
    area_nueva += abs(area)
bm.to_mesh(muro.data)
bm.free()
original.hide_viewport = True


def area_de(lazo):
    return abs(sum(a.x * b.y - b.x * a.y for a, b in zip(lazo, lazo[1:] + lazo[:1]))) / 2


esperada = area_de(fuera) - area_de(limpio)
assert abs(area_nueva - esperada) < 0.02 * esperada, ("muro mal cerrado", area_nueva, esperada)

# 2. Textura de las lancetas prolongada repitiendo sus paneles.
vidrio_viejo = bpy.data.objects["Concatedral_i29_ventanal_NE_vidrio"]
material_viejo = vidrio_viejo.data.materials[0]
nodo = next(n for n in material_viejo.node_tree.nodes if n.type == "TEX_IMAGE")
ancho_px, alto_px = nodo.image.size
pixeles = np.empty(ancho_px * alto_px * 4, np.float32)
nodo.image.pixels.foreach_get(pixeles)
pixeles = pixeles.reshape(alto_px, ancho_px, 4)
nueva_z = (estirar(LANCETA[0]), estirar(LANCETA[1]))
por_metro = alto_px / (LANCETA[1] - LANCETA[0])
alto_nuevo = int(round((nueva_z[1] - nueva_z[0]) * por_metro))
z_destino = nueva_z[0] + (np.arange(alto_nuevo) + 0.5) / por_metro
bajo, alto = Z1 - EXTRA / 2, Z2 + EXTRA / 2
z_origen = np.where(z_destino < bajo, z_destino + EXTRA / 2,
                    np.where(z_destino > alto, z_destino - EXTRA / 2,
                             Z1 + np.mod(z_destino - bajo, Z2 - Z1)))
filas_origen = np.clip(((z_origen - LANCETA[0]) * por_metro).astype(int), 0, alto_px - 1)
imagen = bpy.data.images.new("cristalera_NE_color.png", ancho_px, alto_nuevo, alpha=True)
imagen.pixels.foreach_set(np.ascontiguousarray(pixeles[filas_origen]).ravel())
imagen.filepath_raw, imagen.file_format = str(TEXTURA), "PNG"
imagen.save()
bpy.data.images.remove(imagen)
imagen = bpy.data.images.load(str(TEXTURA))
material_lancetas = material_viejo.copy()
material_lancetas.name = "Cristalera_NE_lancetas"
next(n for n in material_lancetas.node_tree.nodes if n.type == "TEX_IMAGE").image = imagen

# 3. Ventana: se cortan las mallas por las dos cotas y se alarga el tramo recto.
for parte in PARTES:
    nombre = "Concatedral_i29_ventanal_NE" + parte
    viejo = bpy.data.objects[nombre]
    nuevo = viejo.copy()
    nuevo.data = viejo.data.copy()
    for col in viejo.users_collection:
        col.objects.link(nuevo)
    viejo.name = nombre + "_i29"
    nuevo.name = nombre.replace("_i29_", "_i30_")
    viejo.hide_render = True
    viejo.hide_viewport = True
    viejo["sustituida"] = "intervencion 30"
    assert nuevo.matrix_world.to_3x3().col[2].z > 0.999
    cero = nuevo.matrix_world.translation.z
    bm = bmesh.new()
    bm.from_mesh(nuevo.data)
    for cota in (Z1, Z2):
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces),
                               plane_co=(0, 0, cota - cero), plane_no=(0, 0, 1))
    lancetas = [c for c in bm.faces if max(v.co.z + cero for v in c.verts) < 9.0]
    for v in bm.verts:
        v.co.z = estirar(v.co.z + cero) - cero
    capa_uv = bm.loops.layers.uv.active
    if parte == "_vidrio":
        nuevo.data.materials.append(material_lancetas)
        ranura = len(nuevo.data.materials) - 1
        for c in lancetas:
            c.material_index = ranura
            for lazo in c.loops:
                lazo[capa_uv].uv.y = (lazo.vert.co.z + cero - nueva_z[0]) / (nueva_z[1] - nueva_z[0])
    else:                                  # hiladas sin estirar
        bm.normal_update()
        for c in bm.faces:
            n = c.normal
            t = Vector((-n.y, n.x, 0.0))
            for lazo in c.loops:
                p = lazo.vert.co
                u = p.dot(t.normalized()) if t.length > 0.6 else p.x
                lazo[capa_uv].uv = (u / ANCHO_M, (p.z + cero) / ALTO_M)
    bm.to_mesh(nuevo.data)
    bm.free()
    nuevo["origen"] = "intervencion 30; ventanal NE provisional al doble de alto"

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
    techo = estirar(V["clave_z"] - math.sqrt(3.0) * a0
                    + math.sqrt(max(0.0, 4 * a0**2 - (abs(x) + a0)**2)))
    for z in np.arange(estirar(V["antepecho_z"]) + 0.35, techo - 0.08, 0.09):
        toque = arbol.ray_cast(centro + largo * float(x) + normal * 3.0 + Z * float(z), -normal, 6.0)
        rayos += 1
        if toque[0] is None or "ventanal" not in nombres[toque[2]]:
            nombre = "nada" if toque[0] is None else nombres[toque[2]]
            ajenos[nombre] = ajenos.get(nombre, 0) + 1

despues = geometria()
renombrar = {"Concatedral_fachadas": "Concatedral_fachadas_i29"}
renombrar.update({f"Concatedral_i29_ventanal_NE{p}": f"Concatedral_i29_ventanal_NE{p}_i29" for p in PARTES})
for nombre, antiguos in antes.items():
    assert despues[renombrar.get(nombre, nombre)] == antiguos, ("no se deben mover vertices", nombre)
informe = {"z": [round(estirar(V["antepecho_z"]), 2), round(estirar(V["clave_z"]), 2)],
           "alto_antes_m": round(EXTRA, 2), "alto_ahora_m": round(2 * EXTRA, 2),
           "pano_z": [round(v, 2) for v in limite_z], "rayos": rayos, "ven_otra_cosa": ajenos}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
assert sum(ajenos.values()) <= 0.02 * rayos, informe
escena["intervencion"] = 30
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
imagen.filepath = "//..\\texturas\\concatedral\\cristalera_NE_color.png"
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
