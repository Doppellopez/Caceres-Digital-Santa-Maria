"""Intervencion 13: cubierta de la concatedral segun el LiDAR PNOA 2018.

Sustituye las cubiertas aproximadas de v0.3 (nave plana a 17,33) por nave central a
dos aguas, presbiterio mas alto, cabecera poligonal, naves laterales bajas y los
arbotantes que las cruzan. Cierra con silleria los huecos entre muros y cubierta.
Cotas leidas sobre cortes del LiDAR (herramientas/i13_lidar.py), redondeadas.

Las cubiertas anteriores no se borran: quedan ocultas. Copia previa:
blender/copias/santa_maria_i12.blend, y siempre trabaja desde esa copia.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/i13_cubierta.py
    ... -- --prueba        renders pequenos, sin guardar el maestro
    ... -- --sin-render
"""
import json
import math
import shutil
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
COPIA = RAIZ / "blender" / "copias" / "santa_maria_i12.blend"
PRUEBA = "--prueba" in sys.argv
SIN_RENDER = "--sin-render" in sys.argv
ANTES = RAIZ / "renders" / "i13_antes"
DESPUES = RAIZ / "renders" / ("i13_prueba" if PRUEBA else "i13_despues")

TEJA_UV = (3.84, 3.6)                      # repeticion de la teja (intervencion 9)
ANCHO_M, ALTO_M = 6.4, 3.2                 # repeticion de la silleria
VIEJAS = ("Concatedral_nave", "Concatedral_ala_norte", "Concatedral_ala_sur",
          "Concatedral_abside", "Concatedral_cubierta_cierre_provisional")

# Ejes de la iglesia: u hacia la cabecera, v hacia el noroeste.
ANGULO = math.radians(47.5)
C, S = math.cos(ANGULO), math.sin(ANGULO)
Z = Vector((0, 0, 1))


def a_xy(u, v):
    return (C * u - S * v, S * u + C * v)


def a_uv(x, y):
    return (C * x + S * y, -S * x + C * y)


def punto(u, v, z):
    return Vector((*a_xy(u, v), z))


# Contorno: borde exterior de las cubiertas anteriores (x, y locales).
CONTORNO = [
    (14.49, -9.8), (11.49, -12.77), (17.28, -18.61), (18.38, -19.45), (22.68, -23.64),
    (23.26, -24.2), (23.82, -24.75), (24.12, -24.42), (24.51, -24.01), (26.83, -21.53),
    (27.67, -20.64), (28.24, -21.16), (29.03, -20.27), (28.49, -19.77), (31.31, -16.76),
    (31.86, -17.27), (32.65, -16.38), (32.06, -15.88), (40.08, -8.36), (44.01, -3.38),
    (44.59, -3.96), (45.18, -3.32), (44.59, -2.8), (46.97, -0.18), (46.96, 0.41),
    (46.87, 3.69), (44.55, 5.82), (44.84, 6.81), (43.17, 6.91), (43.0, 11.76),
    (39.79, 15.73), (35.76, 15.09), (35.12, 16.37), (33.48, 15.63), (35.54, 18.47),
    (32.82, 20.85), (30.54, 18.45), (31.14, 17.32), (29.16, 17.32), (28.59, 17.32),
    (27.43, 17.27), (25.44, 14.89), (24.68, 15.46), (23.99, 14.57), (24.65, 14.07),
    (21.3, 10.23), (12.86, 0.35), (10.42, -2.37), (9.15, -1.75), (8.55, -2.44),
    (9.31, -3.11), (13.79, -9.13)]

# --- forma de la cubierta (u, v, cota) --------------------------------------------
CUMBRERA = -22.0
ALERO_NO, ALERO_SE = -16.3, -27.9
FIN_NAVE, FIN_PRESB, CAIDA = 27.4, 33.0, 31.0
Z_NAVE, Z_ALERO_NO, Z_ALERO_SE = 20.55, 18.1, 18.15
Z_PRESB, Z_ALERO_P = 21.15, 18.9
# Perfil transversal de las naves laterales: (v, cota).
LATERAL_NO = [(-16.3, 16.15), (-14.0, 16.5), (-12.0, 16.15), (-10.5, 15.75), (-7.0, 14.8)]
LATERAL_SE = [(-27.9, 16.35), (-30.3, 16.75), (-32.3, 16.3), (-34.0, 15.75), (-36.5, 15.1)]
BAJADA = 0.3                                # m por m desde u = CAIDA, hacia la cabecera


def facetas():
    """Lista de (parte, [(u, v, z), ...]); cada poligono es convexo y plano."""
    f = []

    def mas(parte, *p):
        f.append((parte, list(p)))

    # faldon oeste y encuentro con la torre
    a, b, c = (-3, CUMBRERA, 18.15), (3, CUMBRERA, Z_NAVE), (3, ALERO_NO, 19.35)
    mas("nave", a, b, c)
    mas("nave", a, c, (-3, ALERO_NO, 18.2))
    mas("nave", b, (5.8, CUMBRERA, Z_NAVE), (5.8, ALERO_NO, Z_ALERO_NO))
    mas("nave", b, (5.8, ALERO_NO, Z_ALERO_NO), c)
    mas("nave", a, (-3, ALERO_SE, 18.15), b)
    # dos aguas
    mas("nave", (5.8, CUMBRERA, Z_NAVE), (FIN_NAVE, CUMBRERA, Z_NAVE),
        (FIN_NAVE, ALERO_NO, Z_ALERO_NO), (5.8, ALERO_NO, Z_ALERO_NO))
    mas("nave", (-3, ALERO_SE, Z_ALERO_SE), (FIN_NAVE, ALERO_SE, Z_ALERO_SE),
        (FIN_NAVE, CUMBRERA, Z_NAVE), (3, CUMBRERA, Z_NAVE))
    for alero in (ALERO_NO, ALERO_SE):
        mas("presbiterio", (FIN_NAVE, CUMBRERA, Z_PRESB), (FIN_PRESB, CUMBRERA, Z_PRESB),
            (FIN_PRESB, alero, Z_ALERO_P), (FIN_NAVE, alero, Z_ALERO_P))
    # cabecera: abanico desde el final de la cumbrera
    pico = (FIN_PRESB, CUMBRERA, Z_PRESB)
    for p, q in zip(ANILLO, ANILLO[1:]):
        mas("cabecera", pico, (*p, Z_ALERO_P), (*q, Z_ALERO_P))
    # cuna junto a la cabecera, entre el anillo y el contorno
    mas("lateral_SE", (33.6, -27.9, 15.57), (36.5, -27.9, 14.7),
        (36.5, -26.0, 14.7), (34.4, -27.2, 15.33))
    # laterales
    for parte, perfil in (("lateral_NO", LATERAL_NO), ("lateral_SE", LATERAL_SE)):
        for (va, za), (vb, zb) in zip(perfil, perfil[1:]):
            for u0, u1 in ((-3.0, CAIDA), (CAIDA, 40.0)):
                d0, d1 = (BAJADA * max(0.0, u - CAIDA) for u in (u0, u1))
                mas(parte, (u0, va, za - d0), (u1, va, za - d1),
                    (u1, vb, zb - d1), (u0, vb, zb - d0))
    return f


ANILLO = [(33.0, -16.3), (35.4, -16.3), (38.6, -18.7), (37.9, -23.9), (34.4, -27.2),
          (33.6, -27.9), (33.0, -27.9)]


def area2(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))


def antihorario(p):
    return p if area2(p) > 0 else p[::-1]


def recortar(sujeto, convexo):
    """Sutherland-Hodgman en (u, v)."""
    salida = list(sujeto)
    for a, b in zip(convexo, convexo[1:] + convexo[:1]):
        def lado(p):
            return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        entrada, salida = salida, []
        for p, q in zip(entrada, entrada[1:] + entrada[:1]):
            lp, lq = lado(p), lado(q)
            if lp >= 0:
                salida.append(p)
            if lp * lq < 0:
                t = lp / (lp - lq)
                salida.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        if not salida:
            break
    return salida


def plano(pts):
    """Coeficientes (a, b, c) de z = a u + b v + c."""
    m = np.array([(u, v, 1.0) for u, v, _ in pts])
    z = np.array([p[2] for p in pts])
    coef, *_ = np.linalg.lstsq(m, z, rcond=None)
    assert np.abs(m @ coef - z).max() < 0.02, ("faceta no plana", pts)
    return tuple(float(c) for c in coef)


FACETAS = [(parte, antihorario([(u, v) for u, v, _ in p]), plano(p)) for parte, p in facetas()]


def dentro(p, convexo, margen=1e-6):
    return all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -margen
               for a, b in zip(convexo, convexo[1:] + convexo[:1]))


def cota(u, v):
    for _, poli, (a, b, c) in FACETAS:
        if dentro((u, v), poli):
            return a * u + b * v + c
    return None


# --- mallas -----------------------------------------------------------------------
class Malla:
    def __init__(self):
        self.v, self.f, self.indice = [], [], {}

    def vert(self, p):
        k = tuple(round(c, 3) for c in p)
        if k not in self.indice:
            self.indice[k] = len(self.v)
            self.v.append(Vector(p))
        return self.indice[k]

    def cara(self, pts, mira):
        ids = []
        for p in pts:
            i = self.vert(p)
            if i not in ids:
                ids.append(i)
        if len(ids) < 3:
            return
        q = [self.v[i] for i in ids]
        n = sum(((q[k] - q[0]).cross(q[k + 1] - q[0]) for k in range(1, len(q) - 1)), Vector())
        if n.length < 2e-4:
            return
        self.f.append(ids if n.dot(mira) > 0 else ids[::-1])


def volcar(nombre, malla, mat, supuesto, col, teja=False):
    completo = "Concatedral_" + nombre
    assert completo not in bpy.data.objects, completo
    me = bpy.data.meshes.new(completo)
    me.from_pydata(malla.v, [], malla.f)
    me.update()
    capa = me.uv_layers.new(name="UVMap")
    for cara in me.polygons:
        n = cara.normal
        if teja:                              # como en la intervencion 9
            t = Z.cross(n).normalized()
            s = n.cross(t).normalized()
            escala = TEJA_UV
        else:
            t = Vector((-n.y, n.x, 0.0))
            t = t.normalized() if t.length > 0.3 else Vector((1, 0, 0))
            s = Z if abs(n.z) < 0.9 else Vector((0, 1, 0))
            escala = (ANCHO_M, ALTO_M)
        for li in cara.loop_indices:
            p = me.vertices[me.loops[li].vertex_index].co
            capa.data[li].uv = (p.dot(t) / escala[0], p.dot(s) / escala[1])
    o = bpy.data.objects.new(completo, me)
    col.objects.link(o)
    me.materials.append(mat)
    o["origen"] = "intervencion 13; LiDAR PNOA 2018 (CNIG/IGN) y contorno de v0.3"
    o["provisional"] = supuesto
    return o


def cubiertas(contorno):
    partes = {}
    triangulos = [antihorario([contorno[i] for i in t]) for t in
                  tessellate_polygon([[Vector((u, v, 0)) for u, v in contorno]])]
    cubierta_m2 = 0.0
    for parte, poli, (a, b, c) in FACETAS:
        malla = partes.setdefault(parte, Malla())
        for t in triangulos:
            r = recortar(t, poli)
            if len(r) >= 3:
                cubierta_m2 += abs(area2(r)) / 2
                malla.cara([punto(u, v, a * u + b * v + c) for u, v in r], Z)
    planta = sum(abs(area2(t)) / 2 for t in triangulos)
    return partes, planta, cubierta_m2


def cortes(a, b, paso=0.4):
    """Puntos de a hasta b: cada paso y en cada linea donde cambia la cubierta."""
    ts = {0.0, 1.0}
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / paso) + 1)
    ts.update(i / n for i in range(n + 1))
    lineas_u = (-3, 3, 5.8, FIN_NAVE, CAIDA, FIN_PRESB)
    lineas_v = [CUMBRERA] + [v for v, _ in LATERAL_NO + LATERAL_SE]
    for eje, lineas in ((0, lineas_u), (1, lineas_v)):
        d = b[eje] - a[eje]
        if abs(d) > 1e-6:
            ts.update(t for t in ((x - a[eje]) / d for x in lineas) if 0 < t < 1)
    return [(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])) for t in sorted(ts)]


def tramo(malla, a, b, fuera, abajo, arriba):
    """Pano vertical entre a y b; abajo y arriba son funciones de (u, v)."""
    pts = cortes(a, b)
    mira = Vector((*a_xy(*fuera), 0.0))
    for p, q in zip(pts, pts[1:]):
        e = 1e-4
        pi = (p[0] + (q[0] - p[0]) * e, p[1] + (q[1] - p[1]) * e)
        qi = (q[0] + (p[0] - q[0]) * e, q[1] + (p[1] - q[1]) * e)
        zp0, zq0, zp1, zq1 = abajo(*pi), abajo(*qi), arriba(*pi), arriba(*qi)
        if zp1 - zp0 < 0.03 and zq1 - zq0 < 0.03:
            continue
        malla.cara([punto(*p, zp0), punto(*q, zq0), punto(*q, max(zq1, zq0)),
                    punto(*p, max(zp1, zp0))], mira)


def muros(contorno, arbol):
    malla = Malla()
    # 1. Escalon entre la nave central y las laterales.
    for alero, hacia, u0, u1 in ((ALERO_NO, 1.0, 2.6, 35.4), (ALERO_SE, -1.0, -1.85, 33.6)):
        tramo(malla, (u0, alero), (u1, alero), (0.0, hacia),
              lambda u, v, h=hacia: cota(u, v + h * 0.01) - 0.15,
              lambda u, v, h=hacia: cota(u, v - h * 0.01))
    p, q = ANILLO[4], ANILLO[5]
    tramo(malla, p, q, (0.7, -0.7), lambda u, v: cota(u + 0.01, v - 0.01) - 0.15,
          lambda u, v: Z_ALERO_P)
    # 2. Escalon entre la nave y el presbiterio.
    tramo(malla, (FIN_NAVE, ALERO_SE), (FIN_NAVE, ALERO_NO), (-1.0, 0.0),
          lambda u, v: cota(u - 0.01, v) - 0.05, lambda u, v: cota(u + 0.01, v))
    # 3. Perimetro: del remate del muro existente hasta la cubierta.
    sentido = 1.0 if area2(contorno) > 0 else -1.0
    sin_muro = []
    for a, b in zip(contorno, contorno[1:] + contorno[:1]):
        med = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if (a[0] < -1.4 and b[0] < -1.4) or (med[0] < 5.9 and med[1] > -17.6):
            continue                          # fachada suroeste (i10) y torre
        largo = math.hypot(b[0] - a[0], b[1] - a[1])
        if largo < 0.05:
            continue
        n = (sentido * (b[1] - a[1]) / largo, -sentido * (b[0] - a[0]) / largo)

        def arriba(u, v, n=n):
            for d in (0.02, 0.08, 0.3):
                z = cota(u - n[0] * d, v - n[1] * d)
                if z is not None:
                    return z
            raise AssertionError((u, v))

        def abajo(u, v, n=n, arriba=arriba):
            techo = arriba(u, v)
            desde = Vector((*a_xy(u + n[0] * 0.35, v + n[1] * 0.35), 0.0))
            hacia = -Vector((*a_xy(*n), 0.0))
            z = techo
            while z > 12.5:
                desde.z = z
                if arbol.ray_cast(desde, hacia, 0.8)[0] is not None:
                    if u > FIN_PRESB:             # cabecera: hasta bajo la tapa
                        return min(z - 0.15, TAPA_Z - 0.05)
                    return techo if z > techo - 0.08 else z - 0.15
                z -= 0.05
            sin_muro.append((round(u, 1), round(v, 1)))
            return min(13.9, techo)

        dentro_a = (a[0] - n[0] * 0.02, a[1] - n[1] * 0.02)
        dentro_b = (b[0] - n[0] * 0.02, b[1] - n[1] * 0.02)
        tramo(malla, dentro_a, dentro_b, n, abajo, arriba)
    return malla, sin_muro


# Los muros de la cabecera acaban en la cota 14,13 y no siguen el contorno de la
# cubierta; esta tapa cierra las rendijas que quedaban vistas desde arriba.
TAPA_Z = 14.12
TAPA = [(35.12, 16.37), (35.76, 15.09), (38.37, 15.15), (39.59, 15.18), (39.79, 15.73),
        (40.58, 15.43), (40.31, 14.67), (43.0, 11.76), (43.79, 12.1), (44.19, 11.31),
        (43.54, 11.01), (43.54, 7.31), (43.17, 6.91), (43.76, 6.41), (44.0, 7.1),
        (44.84, 6.81), (44.55, 5.82), (46.87, 3.69), (46.97, -0.18), (44.59, -2.8),
        (41.26, 5.83), (34.3, 12.44), (33.48, 15.63)]


def tapa():
    malla = Malla()
    pts = [Vector((x, y, TAPA_Z)) for x, y in TAPA]
    for t in tessellate_polygon([pts]):
        malla.cara([pts[i] for i in t], Z)
    return malla


def caja(malla, u0, u1, v0, v1, z0, z1):
    """z0 y z1: (cota en v0, cota en v1)."""
    p = [punto(u, v, z) for u in (u0, u1) for v, z in ((v0, z0[0]), (v1, z0[1]))]
    q = [punto(u, v, z) for u in (u0, u1) for v, z in ((v0, z1[0]), (v1, z1[1]))]
    centro = sum(p + q, Vector()) / 8
    for cara in ((p[0], p[1], q[1], q[0]), (p[2], p[3], q[3], q[2]),
                 (p[0], p[2], q[2], q[0]), (p[1], p[3], q[3], q[1]),
                 (q[0], q[1], q[3], q[2]), (p[0], p[1], p[3], p[2])):
        malla.cara(list(cara), sum(cara, Vector()) / 4 - centro)


def arbotantes():
    malla = Malla()
    def base(u, v):                       # siempre sobre la nave lateral, no la central
        v = min(v, ALERO_SE - 0.01) if v < CUMBRERA else max(v, ALERO_NO + 0.01)
        return cota(u, v) - 0.2

    # Noroeste: en la vertical de los remates B5 a B2 de la intervencion 2.
    for u in (9.35, 15.6, 21.5, 27.5):
        paradas = [(-16.3, 17.55), (-14.0, 17.35), (-12.0, 17.1), (-10.5, 16.85), (-9.6, 16.6)]
        for (va, za), (vb, zb) in zip(paradas, paradas[1:]):
            caja(malla, u - 0.4, u + 0.4, va, vb, (base(u, va), base(u, vb)), (za, zb))
    # Sureste: posiciones del LiDAR, con cuerpo de remate en el extremo.
    for u in (4.6, 9.6, 15.9, 21.8, 27.8):
        paradas = [(-27.9, 17.8), (-30.3, 17.55), (-32.3, 17.4), (-33.1, 17.35)]
        for (va, za), (vb, zb) in zip(paradas, paradas[1:]):
            caja(malla, u - 0.4, u + 0.4, va, vb, (base(u, va), base(u, vb)), (za, zb))
        caja(malla, u - 0.55, u + 0.55, -33.1, -34.3,
             (base(u, -33.1), base(u, -34.3)), (18.0, 18.0))
    return malla


# --- renders ----------------------------------------------------------------------
def camara(nombre, ojo, mira, focal=35.0, orto=None):
    datos = bpy.data.cameras.new(nombre)
    datos.lens, datos.sensor_width, datos.clip_end = focal, 36.0, 2000.0
    if orto:
        datos.type, datos.ortho_scale = "ORTHO", orto
    cam = bpy.data.objects.new(nombre, datos)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = ojo
    cam.rotation_euler = (Vector(mira) - Vector(ojo)).to_track_quat("-Z", "Y").to_euler()
    return cam


def renderizar(carpeta):
    """Camaras creadas al vuelo; se llama sin guardar despues el .blend."""
    escena = bpy.context.scene
    carpeta.mkdir(parents=True, exist_ok=True)
    c = Vector((28.0, -2.0, 15.0))
    vistas = [
        (camara("CAM_aerea_SO", c + Vector((-55, -55, 52)), c, 45.0), 1800, 1260),
        (camara("CAM_aerea_NE", c + Vector((55, 55, 52)), c, 45.0), 1800, 1260),
        (camara("CAM_aerea_NO", c + Vector((-55, 55, 45)), c, 45.0), 1800, 1260),
        (camara("CAM_aerea_SE", c + Vector((55, -55, 52)), c, 45.0), 1800, 1260),
        (camara("CAM_cenital_cubierta", (28, -2, 200), (28, -2, 0), orto=58.0), 1600, 1600),
    ]
    vistas += [(o, 1600, 1000) for o in (escena.objects.get("CAM_peaton_noroeste"),
                                         escena.objects.get("CAM_general")) if o]
    for cam, ancho, alto in vistas:
        escena.camera = cam
        escena.render.resolution_x, escena.render.resolution_y = ancho, alto
        escena.render.resolution_percentage = 50 if PRUEBA else 100
        escena.cycles.samples = 16 if PRUEBA else 48
        escena.render.filepath = str(carpeta / f"{cam.name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", escena.render.filepath)


def alturas(ruta):
    """Cota vista desde arriba de la concatedral, para comparar con el LiDAR."""
    v, f = [], []
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral"):
            base = len(v)
            v += [o.matrix_world @ p.co for p in o.data.vertices]
            f += [[base + i for i in p.vertices] for p in o.data.polygons]
    arbol = BVHTree.FromPolygons(v, f)
    us, vs = np.arange(-3, 40, 0.25), np.arange(-37, -7, 0.25)
    z = np.full((len(vs), len(us)), np.nan, np.float32)
    for j, vv in enumerate(vs):
        for i, uu in enumerate(us):
            toque = arbol.ray_cast(punto(uu, vv, 100.0), Vector((0, 0, -1)))[0]
            if toque is not None:
                z[j, i] = toque.z
    np.savez_compressed(ruta, z=z, u=us, v=vs, angulo=math.degrees(ANGULO))


# --- ejecucion --------------------------------------------------------------------
if not COPIA.exists():
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 12, "el maestro no es el de la intervencion 12"
    shutil.copy2(BLEND, COPIA)
if not (SIN_RENDER or ANTES.exists()):
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    assert bpy.context.scene.get("intervencion") == 12, "no se puede sacar el 'antes'"
    renderizar(ANTES)
bpy.ops.wm.open_mainfile(filepath=str(COPIA))
escena = bpy.context.scene
assert escena.get("intervencion") == 12
# La copia esta una carpeta mas abajo: se apuntan las texturas mientras se trabaja.
rutas = {}
for img in bpy.data.images:
    if img.filepath.replace("\\", "/").startswith("//../"):
        rutas[img.name] = img.filepath
        img.filepath = str(RAIZ / img.filepath.replace("\\", "/")[5:])
        img.reload()


def geometria():
    return {o.name: [tuple(v.co) for v in o.data.vertices]
            for o in escena.objects if o.type == "MESH"}


antes = geometria()
DESPUES.mkdir(parents=True, exist_ok=True)
alturas(DESPUES / "alturas_antes.npz")
teja = bpy.data.materials["Teja_arabe_cubiertas"]
granito = bpy.data.materials["Granito_silleria_concatedral"]
col = bpy.data.objects["Concatedral_nave"].users_collection[0]
for nombre in VIEJAS:
    o = bpy.data.objects[nombre]
    o.hide_render = True
    o.hide_viewport = True
    o["sustituida"] = "intervencion 13"

contorno = [a_uv(x, y) for x, y in CONTORNO]
v_muro, f_muro = [], []
for o in escena.objects:
    if (o.type == "MESH" and not o.hide_render and o.name.startswith("Concatedral")
            and not any(n in o.name for n in ("contrafuerte", "remate"))):
        base = len(v_muro)
        v_muro += [o.matrix_world @ p.co for p in o.data.vertices]
        f_muro += [[base + i for i in p.vertices] for p in o.data.polygons]
arbol_muros = BVHTree.FromPolygons(v_muro, f_muro)

partes, planta, cubierta_m2 = cubiertas(contorno)
assert abs(cubierta_m2 - planta) < 0.01 * planta, ("cubierta incompleta", planta, cubierta_m2)
nuevos = [volcar(f"cubierta_i13_{parte}", m, teja, "cotas redondeadas del LiDAR", col, teja=True)
          for parte, m in partes.items()]
paredes, sin_muro = muros(contorno, arbol_muros)
nuevos.append(volcar("i13_muros_altos", paredes, granito, "panos lisos sin vanos", col))
nuevos.append(volcar("i13_arbotantes", arbotantes(), granito,
                     "macizos; ancho 0,8 m supuesto", col))
nuevos.append(volcar("i13_tapa_cabecera", tapa(), granito,
                     "cierre para tapar rendijas; no existe como elemento real", col))
# La azotea de la torre era la unica cara sin textura: la silleria de las fotos propias.
torre = bpy.data.objects["Concatedral_torre_cubierta"]
azotea = torre.data
azotea.materials.clear()
azotea.materials.append(granito)
if "UVMap" not in azotea.uv_layers:
    azotea.uv_layers.new(name="UVMap")
capa = azotea.uv_layers["UVMap"]
for cara in azotea.polygons:
    cara.material_index = 0
    for li in cara.loop_indices:
        p = torre.matrix_world @ azotea.vertices[azotea.loops[li].vertex_index].co
        capa.data[li].uv = (p.x / ANCHO_M, p.y / ALTO_M)
azotea.uv_layers.active = azotea.uv_layers["UVMap"]
azotea.uv_layers["UVMap"].active_render = True
despues = geometria()
assert all(despues[n] == v for n, v in antes.items()), "no se deben mover vertices anteriores"

alturas(DESPUES / "alturas_despues.npz")
informe = {"planta_m2": round(planta, 1), "cubierta_en_planta_m2": round(cubierta_m2, 1),
           "ocultas": list(VIEJAS), "perimetro_sin_muro_debajo": len(sin_muro),
           "objetos": {o.name: len(o.data.polygons) for o in nuevos}}
print("INFORME", json.dumps(informe))
(DESPUES / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")

escena["intervencion"] = 13
if not PRUEBA:
    for nombre, ruta in rutas.items():
        bpy.data.images[nombre].filepath = ruta
    escena.camera = bpy.data.objects["CAM_general"]
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND), compress=True, relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(BLEND))
    for img in bpy.data.images:
        if img.filepath.startswith("//"):
            assert Path(bpy.path.abspath(img.filepath)).exists(), img.filepath
if not SIN_RENDER:
    renderizar(DESPUES)   # no se guarda el .blend despues
