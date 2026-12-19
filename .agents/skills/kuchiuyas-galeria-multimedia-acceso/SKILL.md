---
name: kuchiuyas-galeria-multimedia-acceso
description: Gestiona, organiza, deduplica por SHA-256 (con clonacion APFS 0 bytes extra y cero borrado de originales) y mantiene al acceso inmediato en 1 clic todas las fotos y videos del ecosistema Los Kuchiuyas & Ariplanteater dentro de 00_GALERIA_FOTOS_Y_VIDEOS/, incluyendo fotogramas PNG limpios sin marca de agua para Google Flow / Veo 3.1, montajes ffmpeg $0 API y el visor interactivo 00_ABRIR_GALERIA_VISUAL.html.
---

# kuchiuyas-galeria-multimedia-acceso

Skill operativa (`v2.8.0`) conectada a `conector_galeria_multimedia_acceso.py` y `./kuchiuyas_workspace.sh galeria`.

## 1. Propósito y Reglas de Seguridad
- **Acceso Directo 1 Clic:** Centraliza en `/Users/kuchimac/Desktop/kuchiuyas.com/00_GALERIA_FOTOS_Y_VIDEOS/` la totalidad de fotos (`PNG`, `JPEG`, `WebP`) y videos (`MP4` `16:9`, `9:16` y `1:1`) sin depender de enlaces simbólicos hacia carpetas ocultas (`~/.gemini`).
- **Cero Gasto de Disco y Cero Ruptura de Rutas:** Utiliza clonación nativa APFS (`cp -c -p`) manteniendo intactas las rutas originales de producción (`public/media/`, `07_KITS_CRECIMIENTO/`, `08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/`, `09_ENTORNO_TRABAJO_KUCHIUYAS/`).
- **Deduplicación Estricta `SHA-256`:** Jamás elimina originales; detecta copias byte-por-byte idénticas y las documenta en `00_INVENTARIO_SHA256.csv` y `00_INDICE_MAESTRO_MULTIMEDIA.md`.
- **Cortafuegos Judicial y Candado `$0` API:** `100%` aislado de expedientes legales y ejecutado localmente sin llamadas a APIs de pago.

## 2. Estructura de `00_GALERIA_FOTOS_Y_VIDEOS/`
1. `00_ABRIR_GALERIA_VISUAL.html` — Visor oscuro/dorado (`@flow-kuchiuyas-studio`) con filtros instantáneos, reproductor `<video>`, visor ampliado y botón **Copiar ruta**.
2. `00_DOCUMENTACION_MAESTRA_GALERIA_Y_FLUJO_VIDEO.md` — Manual completo de arquitectura, trazabilidad de archivos y flujo de creación de videos (`Google Flow / Veo 3.1` + `ffmpeg`).
3. `00_INDICE_MAESTRO_MULTIMEDIA.md` y `00_INVENTARIO_SHA256.csv` — Manifiesto auditable con dimensiones, duraciones, pesos y hashes `SHA-256`.
4. `01_VIDEOS_CLIPS_E_INSUMOS/` — Clips base (`Jefe`, `Secretaria`, `musica.mp4`, planos `Google Flow Ultra`).
5. `02_VIDEOS_TERMINADOS_16x9_Y_REELS_9x16/` — Videos maestros `16:9` y Reels `9:16` listos para publicar, incluidos los `3` montajes unificados del duelo *Jefe vs. Secretaria* (`Plano-Contraplano 16:9`, `Pantalla Dividida 16:9` y `Reel Vertical 9:16`).
6. `03_FOTOS_PERSONAJES_E_INGREDIENTES_FLOW/` — Retratos PNG de referencia, **fotogramas PNG limpios sin marca de agua** para `Ingredients to Video` en Google Flow, escenas Kuchi TV y retratos únicos importados de `Fotos MÚLTIPLES`.
7. `04_FOTOS_PERSONAJES_HISTORICOS_ALTA_RES/` — Los `21` retratos maestros PNG de Serie 1, los `3` retratos históricos Gemini de alta resolución y los `8` maestros PNG del Códice de `100` Históricos.
8. `05_COLECCION_54_NFTS_ARC3/` — Los `54` retratos `.webp` nombrados por personaje.
9. `06_PORTADAS_BANNERS_Y_MINIATURAS/` — Banners oficiales de YouTube, Facebook Kuchi TV, Podcast y pósters.
10. `08_VIDEOS_SERIE1_1080P_Y_REELS_KUCHITV_9x16/` — Los `21` videos FullHD `1080p` de Serie 1 y las `8` cápsulas verticales `9:16` de Kuchi TV.

## 3. Comandos Rápidos
- Re-indexar y validar toda la galería (`$0` API): `./kuchiuyas_workspace.sh sync`
- Abrir la galería interactiva en el navegador: `./kuchiuyas_workspace.sh galeria`
