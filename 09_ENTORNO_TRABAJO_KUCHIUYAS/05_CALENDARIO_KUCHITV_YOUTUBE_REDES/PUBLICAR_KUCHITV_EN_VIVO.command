#!/bin/bash
set -euo pipefail
cd "/Users/kuchimac/Desktop/kuchiuyas.com"

echo "=== 1. Sincronizando RSS (podcast.xml, feed.xml), Sitemap y 7 Conectores ($0 API) ==="
python3 scripts/sync_omnicanal_web_fb_yt.py

echo "=== 2. Validando catálogos JSON y APIs PHP de Kuchi TV ==="
./kuchiuyas_workspace.sh check

echo "=== 3. Publicando en vivo en Hostinger (kuchiuyas.com/kuchitv) ==="
./deploy.sh

echo "=== 4. Sincronizando repositorio GitHub (REPOSITORIO-KUCHIUYA · v2.8.1) ==="
if [ -n "$(git status --porcelain)" ]; then
  git add -A
  git commit -m "chore(omnicanal,v2.8.1): sincronizacion RSS, sitemap y catalogos Kuchi TV" || true
fi
git push origin HEAD || echo "[AVISO] git push requiere revisión manual de credenciales en Terminal."

echo "=== 5. Copiando copy #00A al portapapeles y abriendo Tablero 1-Clic, Facebook Kuchi TV y YouTube Studio ==="
cat << 'EOF_COPY' | pbcopy
🎺🔥 ¡Estreno musical explosivo en Kuchi TV! (134 BPM)

Cuando en la oficina del corral todos hacen teatro —el jefe presume de gallo, la doctora extiende receta, el cura reza y el comandante flamea bandera—, al final del día solo una persona resuelve el escritorio bailando.

¡Súbele el volumen a «El Escándalo — La Secretaria Resuelve»! 🐷💃🎶

¿Quién saca las papas del fuego en tu oficina? Etiqueta o comenta abajo 👇
EOF_COPY

open "/Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/05_CALENDARIO_KUCHITV_YOUTUBE_REDES/TABLERO_PUBLICACIONES_1CLIC.html"
open "https://www.facebook.com/kuchiuya/"
open "https://studio.youtube.com/channel/UC9gM7kV8JNR4As6a_ifoY1A"

echo "=== ¡Publicación Omnicanal Kuchi TV v2.8.1 completada con éxito! ==="
