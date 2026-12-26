#!/bin/bash
set -euo pipefail
cd "/Users/kuchimac/Desktop/kuchiuyas.com"

echo "=== 1. Sincronizando RSS (podcast.xml, feed.xml), Sitemap y Conectores ($0 API) ==="
python3 scripts/sync_omnicanal_web_fb_yt.py

echo "=== 2. Validando catálogos JSON y APIs PHP de Kuchi TV ==="
./kuchiuyas_workspace.sh check

echo "=== 3. Publicando en vivo en Hostinger (kuchiuyas.com/kuchitv) ==="
./deploy.sh

echo "=== 4. Abriendo carpeta de los 3 Shorts 9:16, Tablero 1-Clic, YouTube Studio y Facebook ==="
open "/Users/kuchimac/Mi unidad/SUNO/00_VIDEOCLIP_CAJA_NACIONAL_CINE_REALISTA/06_YOUTUBE_SHORTS_Y_REELS_9x16"
open "/Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/05_CALENDARIO_KUCHITV_YOUTUBE_REDES/TABLERO_PUBLICACIONES_1CLIC.html"
open "https://studio.youtube.com/video/4lPEMRp8w8o/edit"
open "https://studio.youtube.com/channel/UC9gM7kV8JNR4As6a_ifoY1A/videos/upload?d=ud"
open "https://www.facebook.com/kuchiuya/"

echo "=== ¡Publicación de Justicia de Papel (Web + 3 Shorts + YouTube + Facebook) lista! ==="
