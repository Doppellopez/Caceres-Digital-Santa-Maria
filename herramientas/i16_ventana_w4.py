"""Intervencion 16: ventana W4 con dos lancetas y roseton de cinco lobulos.

Pedida por Jorge. Forma leida a la vista en las dos fotos de referencias/fotos_abside
(Jesusccastillo y Zarateman, CC BY-SA 3.0 ES), proporciones aproximadas; no se usa
ningun pixel de ellas. El hueco del muro (intervencion 4) no cambia: se rehacen el
abocinado, la traceria y el vidrio. El vidrio conserva la cristalera de la
intervencion 12.

Copia previa: blender/copias/santa_maria_i15.blend, y siempre trabaja desde ella.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i16_ventana_w4.py
    ... -- --sin-render
"""
import json
import math
import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i15.blend"
DESPUES = RAIZ / "renders" / "i16_despues"
SIN_RENDER = "--sin-render" in sys.argv
ANCHO_M, ALTO_M = 6.4, 3.2

PROF, ORDENES = 0.45, 3           # como en la intervencion 4
MARCO = 0.59                      # semiancho del hueco que ocupa la traceria
SEPARACION = 0.55                 # entre ejes de las lancetas
LANCETA, APICE = 0.14, 8.80       # semiancho y clave del vidrio de cada lanceta
ROSA_Z, LOBULO, RADIO_LOBULO, NUCLEO = 9.41, 0.235, 0.13, 0.14
ARO = (0.40, 0.46)                # moldura circular del roseton
GRUESO = 0.12                     # de la losa de traceria

V = json.loads((RAIZ / "referencias" / "medidas_ventanas.json").read_text(encoding="utf-8"))["W4"]
P = [Vector((p[0], p[1], p[2] - 440.0)) for p in json.loads(
    (RAIZ / "datos" / "locales" / "santa_maria_dxf_local.json").read_text(encoding="utf-8"))
    ["/mnt/data/work/trama urbana_2012_3D.dxf"][1688][2]]
A = P[67].xy
T = (P[58].xy - A).normalized()
N = Vector((-T.y, T.x))
if N.dot(Vector((-0.69, 0.72))) < 0:
    N = -N
EJE_D = Vector((N.x, N.y, 0))
S0, SILL, SILL_V = V["s"], V["antepecho_z"], V["antepecho_vidrio_z"]


def en_mundo(s, d, z):
    p = A + T * s + N * d
    return Vector((p.x, p.y, z))


def contorno(k, n=20):
    """Lazo (s, z) del orden k, apuntado y concentrico como en la intervencion 4."""
    f = k / ORDENES
    a0 = V["semiancho"]
    z0 = SILL + (SILL_V - SILL) * f
    semi = a0 + (MARCO - a0) * f
    radio = semi + a0
    arranque = V["clave_z"] - math.sqrt(3.0) * a0
    fin = math.acos(a0 / radio)
    izq = [(a0 - radio * math.cos(fin * i / n), arranque + radio * math.sin(fin * i / n))
           for i in range(n + 1)]
    pts = [(izq[0][0], z0)] + izq + [(-x, z) for x, z in reversed(izq[:-1])] + [(-izq[0][0], z0)]
    return [(S0 + x, z) for x, z in pts]


def lanceta(eje, n=10):
    """Vano estrecho rematado en arco apuntado."""
    alto = math.sqrt(3.0) * LANCETA
    arr = APICE - alto
    izq = [(eje + LANCETA - 2 * LANCETA * math.cos(math.pi / 3 * i / n),
            arr + 2 * LANCETA * math.sin(math.pi / 3 * i / n)) for i in range(n + 1)]
    der = [(2 * eje - s, z) for s, z in reversed(izq[:-1])]
    return [(eje - LANCETA, SILL_V + 0.03)] + izq + der + [(eje + LANCETA, SILL_V + 0.03)]


def cinquefolio(n=120):
    lazo = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = NUCLEO
        for k in range(5):
            d = t - (math.pi / 2 + 2 * math.pi * k / 5)
            disc = RADIO_LOBULO**2 - (LOBULO * math.sin(d))**2
            if disc > 0 and math.cos(d) > 0:
                r = max(r, LOBULO * math.cos(d) + math.sqrt(disc))
        lazo.append((S0 + r * math.cos(t), ROSA_Z + r * math.sin(t)))
    return lazo


class Malla:
    def __init__(self):
        self.v, self.f = [], []

    def tri(self, a, b, c, mira):
        n = (b - a).cross(c - a)
        if n.length < 1e-7:
            return
        if n.dot(mira) < 0:
            b, c = c, b
        k = len(self.v)
        self.v += [a, b, c]
        self.f.append([k, k + 1, k + 2])

    def cuad(self, q, mira):
        self.tri(q[0], q[1], q[2], mira)
        self.tri(q[0], q[2], q[3], mira)

    def plano(self, lazos, d, mira=EJE_D):
        pts = [p for lazo in lazos for p in lazo]
        for t in tessellate_polygon([[Vector((s, z, 0)) for s, z in lazo] for lazo in lazos]):
            self.tri(*(en_mundo(pts[i][0], d(pts[i][0]), pts[i][1]) for i in t), mira)

    def canto(self, lazo, d0, d1, centro):
        """Intrados de un lazo entre dos fondos; mira hacia el centro del vano."""
        for (sa, za), (sb, zb) in zip(lazo, lazo[1:] + lazo[:1]):
            nx, nz = -(zb - za), sb - sa
            if nx * (centro[0] - (sa + sb) / 2) + nz * (centro[1] - (za + zb) / 2) < 0:
                nx, nz = -nx, -nz
            mira = Vector((T.x * nx, T.y * nx, nz))
            self.cuad([en_mundo(sa, d0(sa), za), en_mundo(sb, d0(sb), zb),
                       en_mundo(sb, d1(sb), zb), en_mundo(sa, d1(sa), za)], mira)


def volcar(o, malla, mat, uv):
    me = bpy.data.meshes.new(o.data.name + "_i16")
    inv = o.matrix_world.inverted()
    me.from_pydata([inv @ v for v in malla.v], [], malla.f)
    me.update()
    capa = me.uv_layers.new(name="UVMap")
    for cara in me.polygons:
        n = Vector(malla.v[cara.vertices[1]] - malla.v[cara.vertices[0]]).cross(
            malla.v[cara.vertices[2]] - malla.v[cara.vertices[0]]).normalized()
        for li in cara.loop_indices:
            p = malla.v[me.loops[li].vertex_index]
            capa.data[li].uv = uv(p, n)
    me.materials.append(mat)
    viejo, o.data = o.data, me
    bpy.data.meshes.remove(viejo)


def uv_metros(p, n):
    t = Vector((-n.y, n.x, 0.0))
    if t.length > 0.6:
        return (p.dot(t.normalized()) / ANCHO_M, p.z / ALTO_M)
    return (p.x / ANCHO_M, p.y / ALTO_M)


if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 15, "el maestro no es el de la intervencion 15"
    shutil.copy2(BLEND, COPIA)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 15
rutas = {}
for img in bpy.data.images:
    relativa = img.filepath.replace("\\", "/")
    if relativa.startswith("//../"):
        rutas[img.name] = img.filepath
        img.filepath = str(RAIZ / relativa[5:])
        img.reload()


def geometria():
    return {o.name: [tuple(v.co) for v in o.data.vertices]
            for o in escena.objects if o.type == "MESH" and "ventana_W4" not in o.name}


antes = geometria()
vano = bpy.data.objects["Concatedral_ventana_W4"]
vidrio = bpy.data.objects["Concatedral_ventana_W4_vidrio"]
piedra = vano.data.materials[0]
cristal = vidrio.data.materials[0]
lisa = bpy.data.materials["Granito_liso_concatedral"]

# Paramento del muro en la ventana: fondo exterior del abocinado actual, en recta d(s).
actuales = [vano.matrix_world @ v.co for v in vano.data.vertices]
sd = [((p.xy - A).dot(T), (p.xy - A).dot(N), p.z) for p in actuales]
muestras = []
for s, z in contorno(0):
    cerca = [d for s_, d, z_ in sd if math.hypot(s_ - s, z_ - z) < 0.03]
    if cerca:
        muestras.append((s, max(cerca)))
assert len(muestras) > 10, ("no se reconoce el hueco actual", len(muestras))
n = len(muestras)
ms = sum(s for s, _ in muestras) / n
md = sum(d for _, d in muestras) / n
pend = sum((s - ms) * (d - md) for s, d in muestras) / sum((s - ms)**2 for s, _ in muestras)
d_muro = lambda s: md + pend * (s - ms)
d0 = d_muro(S0)

# 1. Abocinado por ordenes.
orden = Malla()
paso = PROF / ORDENES
centro = (S0, (SILL + V["clave_z"]) / 2)
for k in range(ORDENES):
    fuera, dentro = d0 - paso * k, d0 - paso * (k + 1)
    p, q = contorno(k), contorno(k + 1)
    frente = d_muro if k == 0 else (lambda s, d=fuera: d)
    orden.canto(p, frente, lambda s, d=dentro: d, centro)
    for i in range(len(p)):
        j = (i + 1) % len(p)
        orden.cuad([en_mundo(p[i][0], dentro, p[i][1]), en_mundo(p[j][0], dentro, p[j][1]),
                    en_mundo(q[j][0], dentro, q[j][1]), en_mundo(q[i][0], dentro, q[i][1])], EJE_D)
volcar(vano, orden, piedra, uv_metros)

# 2. Traceria: losa con tres vanos, aro del roseton y columnilla central.
fondo = d0 - PROF
cara = lambda s: fondo + GRUESO
vanos = [lanceta(S0 - SEPARACION / 2), lanceta(S0 + SEPARACION / 2), cinquefolio()]
losa = Malla()
losa.plano([contorno(ORDENES)] + vanos, cara)
for lazo in vanos:
    c = (sum(s for s, _ in lazo) / len(lazo), sum(z for _, z in lazo) / len(lazo))
    losa.canto(lazo, cara, lambda s: fondo, c)
borde = contorno(ORDENES)               # canto exterior de la losa, mirando hacia fuera
for (sa, za), (sb, zb) in zip(borde, borde[1:] + borde[:1]):
    nx, nz = -(zb - za), sb - sa
    if nx * ((sa + sb) / 2 - centro[0]) + nz * ((za + zb) / 2 - centro[1]) < 0:
        nx, nz = -nx, -nz
    losa.cuad([en_mundo(sa, cara(sa), za), en_mundo(sb, cara(sb), zb),
               en_mundo(sb, fondo, zb), en_mundo(sa, fondo, za)],
              Vector((T.x * nx, T.y * nx, nz)))
aro = [[(S0 + r * math.cos(2 * math.pi * i / 64), ROSA_Z + r * math.sin(2 * math.pi * i / 64))
        for i in range(64)] for r in ARO]
saliente = lambda s: fondo + GRUESO + 0.045
losa.plano([aro[1], aro[0]], saliente)
for lazo, hacia in ((aro[0], 1), (aro[1], -1)):
    for (sa, za), (sb, zb) in zip(lazo, lazo[1:] + lazo[:1]):
        radial = (S0 - (sa + sb) / 2, ROSA_Z - (za + zb) / 2)
        mira = Vector((T.x * radial[0], T.y * radial[0], radial[1])) * hacia
        losa.cuad([en_mundo(sa, saliente(sa), za), en_mundo(sb, saliente(sb), zb),
                   en_mundo(sb, cara(sb), zb), en_mundo(sa, cara(sa), za)], mira)


def tambor(z0, z1, radio, lados=12):
    anillo = [(math.cos(math.pi * i / lados), math.sin(math.pi * i / lados))
              for i in range(lados + 1)]               # media columna, hacia fuera
    for (xa, ya), (xb, yb) in zip(anillo, anillo[1:]):
        q = [en_mundo(S0 + radio * x, fondo + GRUESO + radio * y, z)
             for x, y, z in ((xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1))]
        medio = (xa + xb) / 2, (ya + yb) / 2
        losa.cuad(q, Vector((T.x * medio[0] + N.x * medio[1], T.y * medio[0] + N.y * medio[1], 0)))
        for z, sentido in ((z0, -1), (z1, 1)):
            losa.tri(en_mundo(S0, fondo + GRUESO, z), en_mundo(S0 + radio * xa, fondo + GRUESO + radio * ya, z),
                     en_mundo(S0 + radio * xb, fondo + GRUESO + radio * yb, z), Vector((0, 0, sentido)))


alto_capitel = APICE - math.sqrt(3.0) * LANCETA
tambor(SILL_V, SILL_V + 0.14, 0.085)
tambor(SILL_V + 0.14, alto_capitel - 0.12, 0.050)
tambor(alto_capitel - 0.12, alto_capitel, 0.085)
traza = bpy.data.objects.new("Concatedral_ventana_W4_traceria",
                             bpy.data.meshes.new("Concatedral_ventana_W4_traceria"))
vano.users_collection[0].objects.link(traza)
traza.data.materials.append(lisa)
volcar(traza, losa, lisa, lambda p, n: tuple(c * 4.0 for c in uv_metros(p, n)))
traza["origen"] = "intervencion 16; forma vista en fotos de referencias/fotos_abside"
traza["provisional"] = "proporciones y fondos aproximados"

# 3. Vidrio detras de cada vano, con la cristalera de la intervencion 12.
cristales, cajas = Malla(), []
for lazo, tramo_v in zip(vanos, ((0.0, 1.0), (0.0, 1.0), (0.80, 1.0))):
    ss, zz = [s for s, _ in lazo], [z for _, z in lazo]
    antes_f = len(cristales.f)
    cristales.plano([lazo], lambda s: fondo + 0.004)
    cajas.append((antes_f, len(cristales.f), min(ss), max(ss), min(zz), max(zz), tramo_v))
volcar(vidrio, cristales, cristal, lambda p, n: (0.0, 0.0))
capa = vidrio.data.uv_layers["UVMap"]
for desde, hasta, s0, s1, z0, z1, (v0, v1) in cajas:
    for cara_m in vidrio.data.polygons[desde:hasta]:
        for li in cara_m.loop_indices:
            p = cristales.v[vidrio.data.loops[li].vertex_index]
            s = (p.xy - A).dot(T)
            capa.data[li].uv = ((s - s0) / (s1 - s0), v0 + (v1 - v0) * (p.z - z0) / (z1 - z0))
vidrio["origen"] = vidrio.get("origen", "") + "; repartida en tres vanos en la intervencion 16"
vano["origen"] = vano.get("origen", "") + "; abocinado ensanchado en la intervencion 16"
assert geometria().keys() >= antes.keys() and all(geometria()[k] == v for k, v in antes.items()), \
    "no se debe mover nada fuera de la ventana"

informe = {"hueco_del_muro": "sin cambios", "semiancho_traceria_m": MARCO,
           "lancetas": {"separacion_m": SEPARACION, "semiancho_m": LANCETA, "clave_z": APICE},
           "roseton": {"centro_z": ROSA_Z, "lobulos": 5},
           "triangulos": {o.name: len(o.data.polygons) for o in (vano, traza, vidrio)}}
DESPUES.mkdir(parents=True, exist_ok=True)
(DESPUES / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
print("INFORME", json.dumps(informe))

escena["intervencion"] = 16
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
    for o in escena.objects:                # los vecinos taparian la vista
        if o.name.startswith("Edificio"):
            o.hide_render = True
    centro_w = en_mundo(S0, d0, 8.4)
    for nombre, ojo, mira, focal, ancho, alto in (
            ("CAM_W4_cerca", centro_w + EJE_D * 7.5 + Vector((0, 0, -3.2)), centro_w, 55.0, 1100, 1550),
            ("CAM_W4_conjunto", Vector((16.0, 31.0, 2.6)), Vector((27.0, 15.0, 11.0)), 30.0, 1400, 1600)):
        c = bpy.data.cameras.new(nombre)
        c.lens, c.sensor_width = focal, 36.0
        cam = bpy.data.objects.new(nombre, c)
        escena.collection.objects.link(cam)
        cam.location = ojo
        cam.rotation_euler = (mira - ojo).to_track_quat("-Z", "Y").to_euler()
        escena.camera = cam
        escena.render.resolution_x, escena.render.resolution_y = ancho, alto
        escena.render.resolution_percentage = 100
        escena.cycles.samples = 40
        escena.render.filepath = str(DESPUES / f"{nombre}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", escena.render.filepath)
