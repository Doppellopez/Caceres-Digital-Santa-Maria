"""Video: sobrevuelo de la concatedral dando una vuelta completa.

La camara gira una vez alrededor de la iglesia (empieza al noroeste), subiendo y
acercandose suavemente, siempre mirandola. Se ven los edificios vecinos y el terreno
de la maqueta. Sol fijo desde el oeste-suroeste. Se renderiza fotograma a fotograma
(se puede interrumpir y continuar) y el video se monta con ffmpeg. No guarda el .blend.

Uso (desde la raiz del proyecto):
    blender -b --factory-startup -P herramientas/video_sobrevuelo.py
    ... -- --prueba              ocho fotogramas sueltos, para revisar el recorrido
    ... -- --motor eevee         usa EEVEE en vez de Cycles
Montaje:
    ffmpeg -framerate 24 -i renders/video/fotogramas/f_%04d.png -c:v libx264
           -pix_fmt yuv420p -crf 20 renders/video/sobrevuelo_santa_maria.mp4
"""
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

RAIZ = Path(__file__).resolve().parents[1]
BLEND = RAIZ / "blender" / "santa_maria.blend"
PRUEBA = "--prueba" in sys.argv
EEVEE = "--motor" in sys.argv and sys.argv[sys.argv.index("--motor") + 1] == "eevee"
SALIDA = RAIZ / "renders" / "video" / ("prueba" if PRUEBA else "fotogramas")
FPS, SEGUNDOS = 24, 20
TOTAL = FPS * SEGUNDOS
ANCHO, ALTO = 1280, 720
CENTRO = Vector((28.0, -3.0, 12.0))

bpy.ops.wm.open_mainfile(filepath=str(BLEND))
escena = bpy.context.scene
datos = bpy.data.cameras.new("CAM_video")
datos.lens, datos.sensor_width, datos.clip_end = 32.0, 36.0, 3000.0
cam = bpy.data.objects.new("CAM_video", datos)
escena.collection.objects.link(cam)
escena.camera = cam
sol = escena.objects["Sol_base"]
sol.rotation_euler = Vector((-0.85, -0.25, 0.8)).normalized().to_track_quat("Z", "Y").to_euler()


def colocar(i):
    t = i / TOTAL                                   # 0..1, vuelta cerrada
    suave = 0.5 - 0.5 * math.cos(2 * math.pi * t)   # 0 al principio y al final, 1 en medio
    angulo = math.radians(135.0) + 2 * math.pi * t  # desde el noroeste, antihorario
    radio = 82.0 - 18.0 * suave
    altura = 38.0 + 24.0 * suave
    ojo = Vector((CENTRO.x + radio * math.cos(angulo), CENTRO.y + radio * math.sin(angulo), altura))
    cam.location = ojo
    cam.rotation_euler = (CENTRO - ojo).to_track_quat("-Z", "Y").to_euler()


escena.render.resolution_x, escena.render.resolution_y = ANCHO, ALTO
escena.render.resolution_percentage = 100
escena.render.image_settings.file_format = "PNG"
if EEVEE:
    escena.render.engine = "BLENDER_EEVEE"
    escena.eevee.taa_render_samples = 32
else:
    escena.cycles.samples = 12
    escena.cycles.use_denoising = True
    escena.render.use_persistent_data = True        # no recargar la escena cada fotograma
SALIDA.mkdir(parents=True, exist_ok=True)
indices = range(0, TOTAL, TOTAL // 8) if PRUEBA else range(TOTAL)
for i in indices:
    ruta = SALIDA / f"f_{i + 1:04d}.png"
    if ruta.exists() and not PRUEBA:
        continue
    colocar(i)
    escena.render.filepath = str(ruta)
    inicio = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"FOTOGRAMA {i + 1}/{TOTAL} en {time.time() - inicio:.1f} s", flush=True)
