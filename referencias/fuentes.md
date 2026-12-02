# Referencias fotográficas

Registrar aquí URL, autor, licencia, fecha y elemento representado. Los PNG existentes proceden de los modelos y cartografía locales.

## Concatedral, fachada noroeste (Puerta del Evangelio)

Wikimedia Commons, 2026-11-25. Descarga aprobada por Jorge. En `referencias/fotos/` hay tres (SHA-1 igual al publicado por Commons): *Santa María, Cáceres*, *J29 199* y *Concatedral 02*. **Faltan** *West façade* y *exteriores 04*: el servidor limitó las peticiones (HTTP 429).

| Archivo | Autor | Licencia | Fecha de la foto | Píxeles / tamaño | Qué muestra |
|---|---|---|---|---|---|
| [Santa María, Cáceres.JPG](https://commons.wikimedia.org/wiki/File:Santa_Mar%C3%ADa,_C%C3%A1ceres.JPG) | Jesusccastillo | [CC BY-SA 3.0 ES](https://creativecommons.org/licenses/by-sa/3.0/es/) | 2012-01-28 | 4288×2848, 5,26 MB | Fachada casi de frente, portada y torre |
| [J29 199 iglesia de Santa María.jpg](https://commons.wikimedia.org/wiki/File:J29_199_iglesia_de_Santa_Mar%C3%ADa.jpg) | Falk2 | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 2017-06-09 | 4392×3246, 3,47 MB | Portada y torre |
| [Concatedral de Santa María 02.jpg](https://commons.wikimedia.org/wiki/File:Concatedral_de_Santa_Mar%C3%ADa_02.jpg) | Edurne Castillo Prieto | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 2017-09-16 | 4160×3120, 2,47 MB | Fachada hacia la cabecera |
| [Cáceres Co-Cathedral 2023 - West façade.jpg](https://commons.wikimedia.org/wiki/File:C%C3%A1ceres_Co-Cathedral_2023_-_West_fa%C3%A7ade.jpg) | Fernando (usuario de Commons) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 2023-10-17 | 3898×3898, 10,89 MB | Esquina de la torre, fachadas oeste y noroeste |
| [Caceres - Catedral, exteriores 04.jpg](https://commons.wikimedia.org/wiki/File:Caceres_-_Catedral,_exteriores_04.jpg) | Zarateman | [CC BY-SA 3.0 ES](https://creativecommons.org/licenses/by-sa/3.0/es/) | 2011-09-15 | 1200×1600, 0,28 MB | Detalle de la portada |

**Aviso de licencia:** CC BY-SA obliga a atribuir y a compartir las obras derivadas con la misma licencia. Se usan para comprobar formas y proporciones. Antes de convertir cualquiera en textura del modelo, Jorge debe decidir si acepta esa obligación; la alternativa son fotos propias o CC0.

`renders/h1_i1_comparacion/foto_con_lineas.png` es obra derivada de *Santa María, Cáceres.JPG* (Jesusccastillo, CC BY-SA 3.0 ES): reducida y con líneas del modelo dibujadas encima. Se comparte con esa misma licencia.

## Textura de prueba

`renders/prueba_piedra*/silleria_*.png` se generan por código (`herramientas/prueba_piedra.py`). No incorporan fotografías. La imagen de sillería que Jorge pegó en el chat (marca de agua de Adobe Stock, n.º 454989721) solo sirvió de referencia visual para la prueba clara: no se guardó ni se usó como textura.

`renders/h1_i2_comparacion/foto_con_lineas.png` es la misma obra derivada tras la intervención 2, con la misma atribución y licencia. Las medidas de contrafuertes y remates se tomaron sobre *Santa María, Cáceres.JPG* y se contrastaron a la vista con *Concatedral de Santa María 02*.

`renders/h1_i3_comparacion/foto_con_lineas.png`: misma obra derivada tras la intervención 3, con la misma atribución y licencia. La portada se midió sobre *Santa María, Cáceres.JPG*.

`renders/h1_i4_comparacion/foto_con_lineas.png`: misma obra derivada tras la intervención 4, con la misma atribución y licencia. *Concatedral de Santa María 02* (Edurne Castillo Prieto, CC BY-SA 4.0) se usó para comprobar a la vista la ventana apuntada.

## Textura del maestro

`texturas/concatedral/silleria_dorada_*.png`: generadas por código (`herramientas/silleria.py`), sin fotografías. El tono se ajustó a ojo mirando las fotos de la concatedral.

## Casco antiguo (ampliación LiDAR, 2026-11-25)

Origen: Centro de Descargas del CNIG/IGN, archivos ya presentes en `../../Research/Source/CNIG` (filas DATA-001 y DATA-002 de `../../Research/ASSET_LICENSES.csv`).

- LiDAR PNOA 2018, cuadro 726-4374, clase 6: cubiertas.
- MDT02 2ª cobertura, hoja 0704-1, ETRS89 HU29: relieve.

Licencia registrada allí: CC BY 4.0, pendiente de confirmar en la ficha de cada producto. Citar origen y propiedad (CNIG/IGN).

`renders/h1_i6_comparacion/foto_con_lineas.png`: misma obra derivada tras la intervención 6, con la misma atribución y licencia. La torre se midió sobre *Santa María, Cáceres.JPG*; la cara noreste se estimó en *J29 199 iglesia de Santa María* (Falk2, CC BY-SA 4.0).

## Red topográfica municipal 2009 (RedPol)

`datos/originales/redpol_2009/`: `RedPol_2009_WEB.dwg`, descargado por Jorge de https://sig.caceres.es/red_pol/red_pol_09/Grafico_de_Red/RedPol_2009_WEB.zip el 2026-11-25. Convertido a DXF con LibreDWG 0.14. Coordenadas en ED50 / UTM 29N. Contiene puntos, visuales y rótulos de la red topográfica; no edificios. Publicado en GitHub el 2026-11-26 por decisión expresa de Jorge. Licencia: ver la declaración al final.

## Fotos propias (Jorge)

`referencias/fotos_jorge/`: copiadas el 2026-11-26 de `G:\Mi unidad\Qaxrix fotos`, a petición de Jorge. Galaxy S25 Ultra, 2026-11-25, 18:46 a 18:49, de noche; sin posición GPS. Se tratan como fotos de Jorge (autoría pendiente de confirmar por él). En 184811 salen personas reconocibles o parcialmente visibles: revisar antes de publicar las fotos.

| Archivo | Qué muestra (identificación a la vista) | Uso |
|---|---|---|
| 20261125_184623.jpg | Mampostería con luz artificial; edificio sin identificar | ninguno |
| 20261125_184632.jpg | Detalle de mampostería; edificio sin identificar | ninguno |
| 20261125_184811.jpg | Fachada noroeste y torre | texturas de puerta y medallón |
| 20261125_184905.jpg | Fachada con rosetón y portada pequeña, torre (no es la noroeste) | ninguno todavía |
| 20261125_184908.jpg | La misma fachada, parte baja | variación de tono entre sillares |
| 20261125_184911.jpg | La misma fachada hacia su contrafuerte y el edificio contiguo | ninguno todavía |
| 20261125_184935.jpg | Primer plano de sillería de granito; se supone de la concatedral | grano de la piedra y color del mortero |

No se copió `Santa María.jpg` de la misma carpeta: no tiene datos de cámara y parece una copia reducida de la foto de Commons de Jesusccastillo (CC BY-SA 3.0 ES).

Texturas del maestro desde la intervención 7 (`texturas/concatedral/*_foto*.png`): derivadas de estas fotos (`herramientas/texturas_foto.py`). El despiece de la sillería es generado; el tono medio sigue siendo el ajustado a ojo, porque las fotos son nocturnas. Sustituyen a `silleria_dorada_*.png`, que se conservan en disco.

## Teja de cubierta (intervención 9)

`texturas/cubiertas/teja_arabe_*.png`: generadas por código (`herramientas/i9_tejas.py`), sin fotografías. Jorge indicó como modelo visual una imagen de producto (https://media.adeo.com/media/1826893/media.png), de autor y licencia sin comprobar: no se guardó ni se usó como textura. Tamaño de teja (24 cm entre canales, 36 cm vistos) y color, supuestos.

## Fachada suroeste (intervención 10)

Medidas sobre las fotos propias 184905, 184908 y 184911. Texturas recortadas de ellas: `texturas/concatedral/puerta_SO_foto.png` y `roseton_SO_foto.png` (184908) y `medallon_SO_foto.png` (184905). Con esto dejan de estar sin uso en la tabla anterior.

## Cristalera de la torre (intervención 11)

`texturas/concatedral/cristalera_torre_color.png`: generada por código (`herramientas/i11_cristalera_torre.py`), sin fotografías. El diseño es inventado.

## Cristaleras de la nave noroeste (intervención 12)

`texturas/concatedral/cristalera_W1_color.png` a `_W4_color.png`: generadas por código (`herramientas/i12_cristaleras_nave.py`), sin fotografías. Diseño inventado.

## Licencia de uso de los datos cartográficos

Declaración de Jorge, 2026-11-26: «tengo licencia de uso de los datos cartográficos».

No constan todavía el concedente, el nombre o tipo de licencia, el texto de atribución ni si permite redistribuir los archivos originales, publicados en el repositorio. No se ha visto el documento. No cambia lo anotado para las fotografías ni para los datos del CNIG/IGN.

## Cubierta de la concatedral (intervención 13)

LiDAR PNOA 2018, cuadro 726-4374 (CNIG/IGN), el mismo archivo ya registrado para el casco antiguo (`../../Research/Source/CNIG/PNOA_2018_EXT_N_726-4374_ORT-CLA-IRC.laz`, solo lectura). Se usan las cotas de los primeros retornos para leer cumbreras, aleros y arbotantes. Licencia registrada allí: CC BY 4.0, pendiente de confirmar en la ficha del producto; citar origen y propiedad (CNIG/IGN). El color y el material de la cubierta no salen de estos datos.

## Concatedral, extremo noreste (2026-11-30)

Wikimedia Commons, descarga aprobada por Jorge, en `referencias/fotos_abside/` (SHA-1 igual al publicado por Commons).

| Archivo | Autor | Licencia | Fecha de la foto | Píxeles / tamaño | Qué muestra |
|---|---|---|---|---|---|
| [Ábside de Santa María, Cáceres.JPG](https://commons.wikimedia.org/wiki/File:%C3%81bside_de_Santa_Mar%C3%ADa,_C%C3%A1ceres.JPG) | Jesusccastillo | [CC BY-SA 3.0 ES](https://creativecommons.org/licenses/by-sa/3.0/es/) | 2011-12-05 | 4288×2848, 6,16 MB | Crujía de la ventana W4, contrafuertes y gárgolas |
| [Caceres - Catedral, exteriores 07.jpg](https://commons.wikimedia.org/wiki/File:Caceres_-_Catedral,_exteriores_07.jpg) | Zarateman | [CC BY-SA 3.0 ES](https://creativecommons.org/licenses/by-sa/3.0/es/) | 2011-09-15 | 1173×1588, 0,18 MB | La misma crujía desde la calle |

Uso: comprobar a la vista dónde hay gárgolas (intervención 14). No se ha recortado ninguna textura de ellas. Las posiciones de las gárgolas se comprobaron también en *Santa María, Cáceres*, *Concatedral 02*, *J29 199* (tablas de arriba) y en las fotos propias 184811, 184905 y 184911. Las formas se generan por código (`herramientas/i14_gargolas.py`).

Ventana W4 (intervención 16): la disposición de la tracería (dos lancetas, columnilla y rosetón de cinco lóbulos) y sus proporciones aproximadas se tomaron a la vista de *Ábside de Santa María, Cáceres* (Jesusccastillo) y *Caceres - Catedral, exteriores 07* (Zarateman), ambas CC BY-SA 3.0 ES. No se ha recortado textura.

## Concatedral, vistas desde altura de las zonas noreste y sureste (2026-11-30)

Wikimedia Commons, descarga aprobada por Jorge, en `referencias/fotos_noreste/` y `referencias/fotos_sureste/` (SHA-1 igual al publicado por Commons).

| Archivo | Autor | Licencia | Fecha de la foto | Píxeles / tamaño | Qué muestra |
|---|---|---|---|---|---|
| [Concatedral de Santa María de Cáceres.jpg](https://commons.wikimedia.org/wiki/File:Concatedral_de_Santa_Mar%C3%ADa_de_C%C3%A1ceres.jpg) | Alonso de Mendoza | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | 2011-01-01 | 2560×1920, 1,55 MB | Cabecera con su tejado, lateral noroeste con arbotantes y torre; la parte baja de la cabecera queda tapada |
| [Iglesia de Santa María de Cáceres.jpg](https://commons.wikimedia.org/wiki/File:Iglesia_de_Santa_Mar%C3%ADa_de_C%C3%A1ceres.jpg) | Elemaki; pide citar «José Porras» | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) | 2010-03-31 | 800×676, 0,69 MB | Fachada suroeste y parte alta del lado sureste: tejado, azoteas, arbotantes y pináculos |

Uso: referencia. No se ha modificado la maqueta ni recortado ninguna textura.

## Azoteas (intervención 19, 2026-11-30)

Que son de piedra se comprobó en las dos fotos desde altura (tabla anterior); el gris se eligió a ojo sobre la sureste. La textura sale de `texturas/concatedral/granito_foto_color.png` (foto propia) y no recorta ninguna imagen de terceros.

## Pináculos de la torre (intervención 20, 2026-11-30)

Alturas medidas sobre las dos fotos desde altura (Alonso de Mendoza, CC BY-SA 4.0; Elemaki, «José Porras», CC BY-SA 3.0) con las cámaras de `herramientas/comparar_alturas.py`. Geometría generada por código; no se recorta ninguna textura de ellas.

## Coronación de los pilares (intervención 21, 2026-11-30)

Forma tomada a la vista de las dos fotos desde altura (Alonso de Mendoza, CC BY-SA 4.0; Elemaki, «José Porras», CC BY-SA 3.0); el borde donde asoman las gárgolas se comprobó en *Santa María, Cáceres* (Jesusccastillo). Geometría generada por código, sin textura recortada.

## Arcos de los arbotantes (intervención 22, 2026-11-30)

Que van abiertos con arco se ve en las dos fotos desde altura (Alonso de Mendoza, CC BY-SA 4.0; Elemaki, «José Porras», CC BY-SA 3.0). Geometría generada por código, sin textura recortada.

## Ventanas del muro sureste (intervención 23, 2026-11-30)

Existencia y forma apuntada vistas en *Iglesia de Santa María de Cáceres* (Elemaki, «José Porras», CC BY-SA 3.0). Geometría generada por código, sin textura recortada.

## Ventanal noreste (intervención 29, provisional, 2026-11-30)

Sin fuente: pieza inventada a petición de Jorge, copiando la ventana W4 de la maqueta. Debe sustituirse cuando haya una foto propia o con licencia compatible. No se ha usado Street View ni Google Maps.

## Plaza de San Jorge, balaustrada, bancos y pavimento (2026-12-02)

Wikimedia Commons, descargadas con permiso de Jorge en `referencias/fotos_plaza/` (SHA-1 igual al publicado por Commons). Solo se miden formas y proporciones; no se copian píxeles al modelo.

| Archivo | Autor | Licencia | Fecha de la foto | Tamaño | Qué muestra |
|---|---|---|---|---|---|
| [J29 224 Plaza de San Jorge.jpg](https://commons.wikimedia.org/wiki/File:J29_224_Plaza_de_San_Jorge.jpg) | Falk2 | CC BY-SA 4.0 | 2017-06-10 | 7,98 MB | Plaza desde la terraza: balaustre con bolas, barandilla de hierro, bancos de granito, pavimento |
| [Cáceres - Plaza de San Jorge 1.jpg](https://commons.wikimedia.org/wiki/File:C%C3%A1ceres_-_Plaza_de_San_Jorge_1.jpg) | Zarateman | CC0 | 2016-09-21 | 0,30 MB | La plaza (sin revisar el encuadre) |
| [Cáceres - Plaza de San Jorge 2.jpg](https://commons.wikimedia.org/wiki/File:C%C3%A1ceres_-_Plaza_de_San_Jorge_2.jpg) | Zarateman | CC0 | 2016-09-21 | 0,23 MB | Torre y bancos con pretil de pilares y bolas |
| [St George's Square, Caceres.jpg](https://commons.wikimedia.org/wiki/File:St_George%27s_Square,_Caceres.jpg) | John Martin PERRY | CC BY-SA 3.0 | 2010-07-10 | 3,87 MB | Detalle del balaustre: pilar, bola, pretil y barandilla de hierro con faroles |
| [Cáceres - View from San Francisco Javier.jpg](https://commons.wikimedia.org/wiki/File:C%C3%A1ceres_-_View_from_San_Francisco_Javier.jpg) | Benjamin Smith | CC BY-SA 4.0 | 2024-04-02 | 14,26 MB | Revisada 2026-12-02: casa-torre con balcón sobre mensulas, Calle Cuesta del Marqués y fila de bancos de granito con pretil, pilares con bola y barandilla de hierro; solo se usan proporciones de bancos y balaustre |

**Aviso de licencia:** CC BY-SA obliga a atribuir y a compartir las obras derivadas con la misma licencia; las dos de Zarateman son CC0. Las capturas de Google Street View que envió Jorge no son CC y no se usan.

Fotos que Jorge pasó en `Qazrix/Photos`: se comprobó en Commons que *Caceres, Spain Old City - Plaza de San Jorge from Above* es de Barco42 (CC BY-SA 4.0) y que *J29 224* es de Falk2 (CC BY-SA 4.0). El resto (incluidas las de la iglesia y la estatuilla) tienen origen y licencia sin comprobar.


## Plaza e iglesia de San Jorge: segunda tanda de fotos de Commons (2026-12-02)

Wikimedia Commons, resultados de la búsqueda «San Jorge Cáceres» que Jorge indicó; descargadas en `referencias/fotos_plaza/` (SHA-1 igual al de Commons; registro en `meta_descargas.json` y `descarga.log`). Solo se miden formas y proporciones; no se copian píxeles al modelo.

| Archivo (Commons) | Autor | Licencia | Fecha de la foto | Tamaño | Nombre guardado |
|---|---|---|---|---|---|
| [Caceres, Spain Old City - Plaza de San Jorge from Above.jpg](https://commons.wikimedia.org/wiki/File%3ACaceres,_Spain_Old_City_-_Plaza_de_San_Jorge_from_Above.jpg) | Barco42 | CC BY-SA 4.0 | 2016-07-18 | 0.87 MB, 1537×2049 | `Caceres_Spain_Old_City_-_Plaza_de_San_Jorge_from_Above.jpg` |
| [Caceres - Iglesia de San Francisco Javier 01.jpg](https://commons.wikimedia.org/wiki/File%3ACaceres_-_Iglesia_de_San_Francisco_Javier_01.jpg) | Zarateman | CC0 | 2010-04-22 | 0.28 MB, 1200×1486 | `Caceres_-_Iglesia_de_San_Francisco_Javier_01.jpg` |
| [Caceres - Iglesia de San Francisco Javier 02.jpg](https://commons.wikimedia.org/wiki/File%3ACaceres_-_Iglesia_de_San_Francisco_Javier_02.jpg) | Zarateman | CC0 | 2010-04-22 | 0.27 MB, 1600×1200 | `Caceres_-_Iglesia_de_San_Francisco_Javier_02.jpg` |
| [Caceres - Iglesia de San Francisco Javier 03.jpg](https://commons.wikimedia.org/wiki/File%3ACaceres_-_Iglesia_de_San_Francisco_Javier_03.jpg) | Zarateman | CC0 | 2010-04-22 | 0.32 MB, 1200×1600 | `Caceres_-_Iglesia_de_San_Francisco_Javier_03.jpg` |
| [Caceres - Iglesia de San Francisco Javier 04.jpg](https://commons.wikimedia.org/wiki/File%3ACaceres_-_Iglesia_de_San_Francisco_Javier_04.jpg) | Zarateman | CC0 | 2010-04-22 | 0.38 MB, 1200×1600 | `Caceres_-_Iglesia_de_San_Francisco_Javier_04.jpg` |
| [Caceres - Iglesia de San Francisco Javier 06.jpg](https://commons.wikimedia.org/wiki/File%3ACaceres_-_Iglesia_de_San_Francisco_Javier_06.jpg) | Zarateman | CC0 | 2010-04-22 | 0.18 MB, 1200×1600 | `Caceres_-_Iglesia_de_San_Francisco_Javier_06.jpg` |
| [Centro histórico de Cáceres (9840588914).jpg](https://commons.wikimedia.org/wiki/File%3ACentro_hist%C3%B3rico_de_C%C3%A1ceres_(9840588914).jpg) | Emilio J. Rodríguez Posada | CC BY-SA 2.0 | 2009-12-02 | 1.59 MB, 2048×1536 | `Centro_historico_de_Caceres_9840588914.jpg` |
| [Centro histórico de Cáceres (9840696013).jpg](https://commons.wikimedia.org/wiki/File%3ACentro_hist%C3%B3rico_de_C%C3%A1ceres_(9840696013).jpg) | Emilio J. Rodríguez Posada | CC BY-SA 2.0 | 2009-12-02 | 1.79 MB, 2048×1536 | `Centro_historico_de_Caceres_9840696013.jpg` |
| [Eglise San Francisco Javier depuis la Plaza de San Jorge (8284514103).jpg](https://commons.wikimedia.org/wiki/File%3AEglise_San_Francisco_Javier_depuis_la_Plaza_de_San_Jorge_(8284514103).jpg) | Nicolas Vollmer from Munich llemagne] | CC BY 2.0 | 2012-09-12 | 7.84 MB, 4272×2848 | `Eglise_San_Francisco_Javier_depuis_la_Plaza_de_San_Jorge_8284514103.jpg` |
| [Estatua de San Jorge en Cáceres.jpg](https://commons.wikimedia.org/wiki/File%3AEstatua_de_San_Jorge_en_C%C3%A1ceres.jpg) | Qazrix99 | CC BY-SA 4.0 | 2021-03-19 | 1.03 MB, 3120×4160 | `Estatua_de_San_Jorge_en_Caceres.jpg` |
| [Iglesia Conventual de San Francisco Javier, Cáceres 01.jpg](https://commons.wikimedia.org/wiki/File%3AIglesia_Conventual_de_San_Francisco_Javier,_C%C3%A1ceres_01.jpg) | Millars | CC BY-SA 4.0 | 2020-01-01 | 1.55 MB, 2976×3968 | `Iglesia_Conventual_de_San_Francisco_Javier_Caceres_01.jpg` |
| [Iglesia de San Francisco Javier en Cáceres.jpg](https://commons.wikimedia.org/wiki/File%3AIglesia_de_San_Francisco_Javier_en_C%C3%A1ceres.jpg) | Rpmayor | CC BY-SA 3.0 es | 2009-05-03 | 0.42 MB, 2560×1920 | `Iglesia_de_San_Francisco_Javier_en_Caceres.jpg` |
| [J29 187 iglesia San Francisco Javier, Plaza San Jorge.jpg](https://commons.wikimedia.org/wiki/File%3AJ29_187_iglesia_San_Francisco_Javier,_Plaza_San_Jorge.jpg) | Falk2 | CC BY-SA 4.0 | 2017-06-09 | 3.26 MB, 2616×4718 | `J29_187_iglesia_San_Francisco_Javier_Plaza_San_Jorge.jpg` |
| [San Jorge enparantza, Cáceres - Plaza de San Jorge, Cáceres - Tagzania - 1787765975114.jpg](https://commons.wikimedia.org/wiki/File%3ASan_Jorge_enparantza,_C%C3%A1ceres_-_Plaza_de_San_Jorge,_C%C3%A1ceres_-_Tagzania_-_1787765975114.jpg) | Eneko (Tagzania user ID: 19610) | CC BY-SA 4.0 | 2026-08-26 | 0.71 MB, 1773×2364 | `San_Jorge_enparantza_Caceres_-_Plaza_de_San_Jorge_Caceres_-_Tagzania_-_1787765975114.jpg` |
| [San Jorge enparantza, Cáceres - Plaza de San Jorge, Cáceres - Tagzania - 1787765975413.jpg](https://commons.wikimedia.org/wiki/File%3ASan_Jorge_enparantza,_C%C3%A1ceres_-_Plaza_de_San_Jorge,_C%C3%A1ceres_-_Tagzania_-_1787765975413.jpg) | Eneko (Tagzania user ID: 19610) | CC BY-SA 4.0 | 2026-08-26 | 0.80 MB, 1773×2364 | `San_Jorge_enparantza_Caceres_-_Plaza_de_San_Jorge_Caceres_-_Tagzania_-_1787765975413.jpg` |
| [San Jorge enparantza, Cáceres - Plaza de San Jorge, Cáceres - Tagzania - 1787765976085.jpg](https://commons.wikimedia.org/wiki/File%3ASan_Jorge_enparantza,_C%C3%A1ceres_-_Plaza_de_San_Jorge,_C%C3%A1ceres_-_Tagzania_-_1787765976085.jpg) | Eneko (Tagzania user ID: 19610) | CC BY-SA 4.0 | 2026-08-26 | 1.44 MB, 1773×2364 | `San_Jorge_enparantza_Caceres_-_Plaza_de_San_Jorge_Caceres_-_Tagzania_-_1787765976085.jpg` |

**Aviso de licencia:** CC BY y CC BY-SA obligan a atribuir al autor; CC BY-SA, además, a compartir las obras derivadas con la misma licencia. Las de Zarateman son CC0. *Estatua de San Jorge en Cáceres.jpg* la sube el usuario de Commons Qazrix99 (sin comprobar que sea Jorge). Quedaron sin bajar por el límite de peticiones del servidor (HTTP 429): *Iglesia San Fco Javier.jpg*, *J29 192*, y una de las fotos de Eneko (…675). Las fotos de `Qazrix/Photos` que Jorge aportó (iglesia, escalinata, estatuilla) y las capturas de Google Street View NO se incluyen en el repositorio.
