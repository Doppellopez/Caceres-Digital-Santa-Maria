"""Intervencion 19: las azoteas de las naves laterales son de piedra, no de teja.

Pedida por Jorge tras comparar con las fotos desde altura (comparar_alturas.py).
Las dos cubiertas laterales de la intervencion 13 cambian de la teja a un enlosado
de granito generado por codigo, y en el borde inclinado de la fachada suroeste se
quitan las tejas sueltas del tramo de la nave lateral sureste, que queda con su
moldura de piedra. No se mueve ningun vertice de otras piezas. El objeto de tejas
original no se borra: queda oculto.

El color gris y el despiece de las losas (1,33 x 1,0 m) son aproximados.

Copia previa: blender/copias/santa_maria_i18.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i19_azoteas.py
"""
import json
import math
import shutil
from pathlib import Path

import bmesh
import bpy
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i18.blend"
SALIDA = RAIZ / "renders" / "i19_despues"
TEXTURA = RAIZ / "texturas" / "concatedral" / "azotea_color.png"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
REPITE_M = 4.0
GRIS = np.array([0.74, 0.68, 0.58], np.float32)    # sRGB, a ojo sobre la foto sureste
V_BORDE = -27.7      # mas al sureste: borde de la nave lateral, no de la nave central


def textura():
    """Enlosado 4 x 4 m: grano de la foto de granito propia, en gris, con juntas."""
    lado = 1024
    grano = bpy.data.images.load(str(RAIZ / "texturas" / "concatedral" / "granito_foto_color.png"))
    grano.scale(lado, lado)
    a = np.empty(lado * lado * 4, np.float32)
    grano.pixels.foreach_get(a)
    bpy.data.images.remove(grano)
    lum = a.reshape(lado, lado, 4)[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
    detalle = 1.0 + (lum / lum.mean() - 1.0) * 0.6
    azar = np.random.default_rng(19)
    tono = np.ones((lado, lado), np.float32)
    fila_px, losa_px, junta = lado // 4, lado / 3, 4
    x = np.arange(lado)
    for fila in range(4):
        corrido = (x + (fila % 2) * losa_px / 2) % lado
        cual = (corrido // losa_px).astype(int) % 3
        banda = slice(fila * fila_px, (fila + 1) * fila_px)
        tono[banda, :] = azar.uniform(0.92, 1.07, 3)[cual]
        tono[banda, corrido % losa_px < junta] = 0.72
        tono[fila * fila_px:fila * fila_px + junta, :] = 0.72
    rgba = np.ones((lado, lado, 4), np.float32)
    rgba[..., :3] = np.clip(GRIS * (detalle * tono)[..., None], 0, 1)
    im = bpy.data.images.new("azotea_color.png", lado, lado)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw, im.file_format = str(TEXTURA), "PNG"
    im.save()
    bpy.data.images.remove(im)
    return bpy.data.images.load(str(TEXTURA))


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 18, "el maestro no es el de la intervencion 18"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 18
# La copia esta una carpeta mas abajo: se apuntan las texturas mientras se trabaja.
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
imagen = textura()
mat = bpy.data.materials.new("Piedra_azotea")
mat.use_nodes = True
nodos, enlaces = mat.node_tree.nodes, mat.node_tree.links
bsdf = next(n for n in nodos if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Roughness"].default_value = 0.9
uv = nodos.new("ShaderNodeUVMap")
uv.uv_map = "UVMap"
tex = nodos.new("ShaderNodeTexImage")
tex.image = imagen
enlaces.new(uv.outputs["UV"], tex.inputs["Vector"])
enlaces.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

m2 = 0.0
for nombre in ("Concatedral_cubierta_i13_lateral_NO", "Concatedral_cubierta_i13_lateral_SE"):
    o = bpy.data.objects[nombre]
    me = o.data
    me.materials.clear()
    me.materials.append(mat)
    capa = me.uv_layers["UVMap"]
    for cara in me.polygons:
        cara.material_index = 0
        m2 += cara.area
        for li in cara.loop_indices:
            p = o.matrix_world @ me.vertices[me.loops[li].vertex_index].co
            capa.data[li].uv = ((C * p.x + S * p.y) / REPITE_M, (-S * p.x + C * p.y) / REPITE_M)
    o["origen"] = o["origen"] + "; enlosado de piedra en la intervencion 19"

tejas = bpy.data.objects["Concatedral_SO_alero_tejas"]
nuevas = tejas.copy()
nuevas.data = tejas.data.copy()
for col in tejas.users_collection:
    col.objects.link(nuevas)
tejas.name = "Concatedral_SO_alero_tejas_i18"
nuevas.name = "Concatedral_SO_alero_tejas"
tejas.hide_render = True
tejas.hide_viewport = True
tejas["sustituida"] = "intervencion 19"
bm = bmesh.new()
bm.from_mesh(nuevas.data)
vistos, fuera, piezas, quitadas = set(), [], 0, 0
for inicio in bm.verts:
    if inicio in vistos:
        continue
    pieza, cola = [], [inicio]
    vistos.add(inicio)
    while cola:
        v = cola.pop()
        pieza.append(v)
        for e in v.link_edges:
            w = e.other_vert(v)
            if w not in vistos:
                vistos.add(w)
                cola.append(w)
    centro = sum((nuevas.matrix_world @ v.co for v in pieza), nuevas.location * 0) / len(pieza)
    piezas += 1
    if -S * centro.x + C * centro.y < V_BORDE:
        fuera += pieza
        quitadas += 1
bmesh.ops.delete(bm, geom=fuera, context="VERTS")
bm.to_mesh(nuevas.data)
bm.free()
nuevas["origen"] = str(nuevas.get("origen", "")) + "; sin el tramo lateral sureste (intervencion 19)"
assert 0 < quitadas < piezas, (quitadas, piezas)

despues = geometria()
for nombre, v in antes.items():
    real = "Concatedral_SO_alero_tejas_i18" if nombre == "Concatedral_SO_alero_tejas" else nombre
    assert despues[real] == v, ("no se deben mover vertices anteriores", nombre)

informe = {"azotea_m2": round(m2, 1), "tejas_quitadas": quitadas, "tejas_en_total": piezas}
SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
escena["intervencion"] = 19
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
imagen.filepath = "//..\\texturas\\concatedral\\azotea_color.png"
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
