# Sabry Download 3.3.33

Actualización: se agregan **DivaScans** y **NewXToon5**.

Sitios compatibles: Omega Scans, Manhwa18, MangaDistrict, Manga18FX, DivaScans, NewXToon5, Naver Webtoon, LINE WEBTOON y MangaDex.

Sitios excluidos: XComic, Ero18x, Comix.to y Lezhin.

Enlaces:
- DivaScans: `/series/comic/slug` o `/series/comic/slug/chapter/id`.
- NewXToon5: `/comics/ID` o `/comics/ID/chapters/ID`. El enlace `/comics` solo abre el catálogo.

NewXToon5 usa IDs internos no consecutivos. Sabry lee los enlaces reales del menú de capítulos; no calcula el siguiente ID sumando uno. Si la página no muestra el número de capítulo, conserva el orden publicado por el sitio.

No se usan VPN ni proxies para saltar bloqueos regionales. Si NewXToon5 devuelve HTTP 403/451 o no permite acceder desde tu conexión, Sabry avisa y no intenta evadir la restricción.

Las pruebas automatizadas cubren reconocimiento de enlaces, detección de capítulos con IDs dinámicos, orden del listado, extracción de imágenes HTML/JSON y manejo de HTTP 403. Las webs reales no pudieron validarse desde el entorno de compilación; falta probar una descarga real desde una conexión que permita acceder normalmente a ambas páginas.

Para obtener el EXE: abre **Actions → Build Sabry Download for Windows**, espera a que termine correctamente y descarga el artefacto `SabryDownload-3.3.33-Windows`.
