"""Intervencion 23: dos ventanas apuntadas en el muro sureste.

Pedida por Jorge. En la foto sureste desde altura se ven dos ventanas apuntadas en
dos panos seguidos del muro, bajo la azotea. La foto solo tiene 800 px, asi que son
PROVISIONALES: la posicion es la del centro del pano libre entre contrafuertes
(u = 13,3 y 19,3), la cota (11,3 a 13,5) queda bajo el escalon del muro y el tamano
(1,0 x 2,2 m) y las molduras son aproximados. El vidrio es oscuro y liso, sin diseno.
Hay una tercera ventana mas baja, medio tapada en la foto, que no se modela.

Van sobre el muro, en relieve: no se corta ni se mueve ninguna pieza anterior.

Copia previa: blender/copias/santa_maria_i22.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i23_ventanas_se.py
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
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i22.blend"
SALIDA = RAIZ / "renders" / "i23_despues"
C, S = math.cos(math.radians(47.5)), math.sin(math.radians(47.5))   # ejes de la i13
Z = Vector((0, 0, 1))
FUERA = Vector((S, -C, 0.0))               # normal exterior del muro sureste (-v)
LARGO = Vector((C, S, 0.0))                # a lo largo del muro (+u)
UV_M = 2.0
VENTANAS = (("SE1", 13.3), ("SE2", 19.3))
BASE, CIMA, MEDIO = 11.3, 13.5, 0.5
ARRANQUE = CIMA - MEDIO * math.sqrt(3.0)   # arco equilatero
# (retranqueo desde el borde, retranqueo siguiente, saliente sobre el muro)
ANILLOS = ((0.0, 0.14, 0.18), (0.14, 0.27, 0.10))
VIDRIO_D, VIDRIO_SALE = 0.27, 0.025
PASOS = 10


def contorno(d):
    """Puntos (s, z) de la ventana retranqueada d: jamba, dos arcos y jamba."""
    radio = 2 * MEDIO - d
    fin = math.acos(-MEDIO / radio)        # angulo en el que el arco llega al eje
    izq = [(MEDIO + radio * math.cos(a), ARRANQUE + radio * math.sin(a))
           for a in (math.pi + (fin - math.pi) * i / PASOS for i in range(PASOS + 1))]
    der = [(-s, z) for s, z in izq[-2::-1]]
    return [(-MEDIO + d, BASE)] + izq + der + [(MEDIO - d, BASE)]


class Malla:
    def __init__(self):
        self.v, self.f = [], []

    def cara(self, pts, mira):
        n = sum(((pts[i] - pts[0]).cross(pts[i + 1] - pts[0]) for i in range(1, len(pts) - 1)),
                Vector())
        if n.length < 1e-7:
            return
        base = len(self.v)
        self.v += pts if n.dot(mira) > 0 else pts[::-1]
        self.f.append(list(range(base, base + len(pts))))


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 22, "el maestro no es el de la intervencion 22"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 22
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
arbol = BVHTree.FromPolygons([muro.matrix_world @ p.co for p in muro.data.vertices],
                             [list(p.vertices) for p in muro.data.polygons])
piedra = bpy.data.materials["Granito_liso_concatedral"]
vidrio = bpy.data.materials.new("Vidrio_oscuro_SE")
vidrio.use_nodes = True
bsdf = next(n for n in vidrio.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.012, 0.016, 0.022, 1.0)
bsdf.inputs["Roughness"].default_value = 0.35
col = muro.users_collection[0]
informe = {}


def volcar(nombre, malla, material):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(malla.v, [], malla.f)
    me.update()
    capa = me.uv_layers.new(name="UVMap")
    for cara in me.polygons:
        t = Vector((-cara.normal.y, cara.normal.x, 0.0))
        t = t.normalized() if t.length > 0.3 else Vector((1, 0, 0))
        s = Z if abs(cara.normal.z) < 0.9 else Vector((0, 1, 0))
        for li in cara.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            capa.data[li].uv = (p.dot(t) / UV_M, p.dot(s) / UV_M)
    me.materials.append(material)
    o = bpy.data.objects.new(nombre, me)
    col.objects.link(o)
    o["origen"] = "intervencion 23; vista en la foto sureste desde altura"
    o["provisional"] = "posicion, tamano y molduras aproximados"
    return o


for clave, u in VENTANAS:
    # Plano del muro: el punto mas saliente bajo la ventana, comprobando que es liso.
    vs = []
    for ds in (-MEDIO - 0.1, 0.0, MEDIO + 0.1):
        for z in (BASE - 0.1, (BASE + CIMA) / 2, CIMA):
            desde = Vector((C * (u + ds) + S * 45.0, S * (u + ds) - C * 45.0, z))
            toque = arbol.ray_cast(desde, -FUERA, 40.0)[0]
            assert toque is not None, (clave, ds, z)
            vs.append(-S * toque.x + C * toque.y)
    assert max(vs) - min(vs) < 0.08, (clave, "pano no liso", vs)
    v0 = min(vs)
    origen = Vector((C * u - S * v0, S * u + C * v0, 0.0))

    def p(s, z, sale, origen=origen):
        return origen + LARGO * s + FUERA * sale + Z * z

    marco = Malla()
    for d0, d1, sale in ANILLOS:
        a, b = contorno(d0), contorno(d1)
        for i in range(len(a) - 1):
            marco.cara([p(*a[i], sale), p(*a[i + 1], sale), p(*b[i + 1], sale), p(*b[i], sale)], FUERA)
            for lazo, hacia in ((a, 1.0), (b, -1.0)):
                (s0, z0), (s1, z1) = lazo[i], lazo[i + 1]
                radial = LARGO * ((s0 + s1) / 2) + Z * ((z0 + z1) / 2 - ARRANQUE)
                marco.cara([p(s0, z0, 0.0), p(s1, z1, 0.0), p(s1, z1, sale), p(s0, z0, sale)],
                           radial * hacia)
    # alfeizar
    s0, s1, z0, z1, f = -MEDIO - 0.1, MEDIO + 0.1, BASE - 0.15, BASE, 0.22
    for z, mira in ((z0, -Z), (z1, Z)):
        marco.cara([p(s0, z, 0), p(s1, z, 0), p(s1, z, f), p(s0, z, f)], mira)
    marco.cara([p(s0, z0, f), p(s1, z0, f), p(s1, z1, f), p(s0, z1, f)], FUERA)
    for s, mira in ((s0, -LARGO), (s1, LARGO)):
        marco.cara([p(s, z0, 0), p(s, z0, f), p(s, z1, f), p(s, z1, 0)], mira)
    luz = Malla()
    pts = [p(s, z, VIDRIO_SALE) for s, z in contorno(VIDRIO_D)]
    for t in tessellate_polygon([pts]):
        luz.cara([pts[i] for i in t], FUERA)
    volcar(f"Concatedral_i23_ventana_{clave}", marco, piedra)
    volcar(f"Concatedral_i23_ventana_{clave}_vidrio", luz, vidrio)
    informe[clave] = {"u": u, "v_muro": round(v0, 2), "z": [BASE, CIMA], "ancho_m": 2 * MEDIO}

despues = geometria()
assert all(despues[n] == v for n, v in antes.items()), "no se deben mover vertices anteriores"

SALIDA.mkdir(parents=True, exist_ok=True)
(SALIDA / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))
escena["intervencion"] = 23
for nombre, ruta in rutas.items():
    bpy.data.images[nombre].filepath = ruta
escena.camera = bpy.data.objects["CAM_general"]
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(BLEND))
for img in bpy.data.images:
    if img.filepath.startswith("//"):
        assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
