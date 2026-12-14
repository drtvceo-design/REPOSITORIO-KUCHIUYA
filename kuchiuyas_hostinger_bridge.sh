#!/usr/bin/env zsh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SSH_ALIAS="hostinger-kuchiuyas"
DOMAINS_BASE="/home/u485132360/domains"
KUCHIUYAS_COM="${DOMAINS_BASE}/kuchiuyas.com/public_html"
KUCHIUYAS_WP="${DOMAINS_BASE}/porno.kuchiuyas.com/public_html"
UNIVERSO_WP="${DOMAINS_BASE}/info.universolife.com/public_html"

ACTION="${1:-status}"

case "$ACTION" in
  status)
    echo "=== [1] Dominios alojados en Hostinger (${SSH_ALIAS}) ==="
    ssh "$SSH_ALIAS" "ls -1 ${DOMAINS_BASE}"
    echo ""
    echo "=== [2] Estado de kuchiuyas.com (NFT ARC-3 & Solana Multi-Chain) ==="
    ssh "$SSH_ALIAS" "echo -n 'WebP NFTs: '; ls -1 ${KUCHIUYAS_COM}/media/nfts/*.webp 2>/dev/null | wc -l; \
      echo -n 'MP4 Videos: '; ls -1 ${KUCHIUYAS_COM}/media/videos/*.mp4 2>/dev/null | wc -l; \
      echo -n 'Suno MP3s: '; ls -1 ${KUCHIUYAS_COM}/media/audio/*.mp3 2>/dev/null | wc -l; \
      echo -n 'SQLite DB: '; ls -lh ${KUCHIUYAS_COM}/data/kuchiuyas.sqlite 2>/dev/null || echo 'pendiente de primer hit'"
    echo ""
    echo "=== [3] Últimas publicaciones en porno.kuchiuyas.com ==="
    ssh "$SSH_ALIAS" "wp --path=${KUCHIUYAS_WP} post list --post_type=post,page --posts_per_page=10 --fields=ID,post_title,post_name,post_type,post_status,post_date --format=table"
    ;;
  deploy-kuchiuyas-com)
    "${SCRIPT_DIR}/deploy.sh"
    ;;
  list-kuchiuyas)
    ssh "$SSH_ALIAS" "wp --path=${KUCHIUYAS_WP} post list --post_type=post,page --fields=ID,post_title,post_name,post_type,post_status,post_date --format=table"
    ;;
  publish-kuchiuyas)
    TITLE="${2:?Falta el título de la crónica}"
    CONTENT_FILE="${3:?Falta la ruta del archivo HTML/texto}"
    STATUS="${4:-publish}"
    REMOTE_TMP="/tmp/kuchiuyas_post_$$.html"
    scp -q "$CONTENT_FILE" "${SSH_ALIAS}:${REMOTE_TMP}"
    POST_ID=$(ssh "$SSH_ALIAS" "wp --path=${KUCHIUYAS_WP} post create ${REMOTE_TMP} --post_title=\"${TITLE}\" --post_status=${STATUS} --post_author=1 --porcelain && rm -f ${REMOTE_TMP}")
    URL=$(ssh "$SSH_ALIAS" "wp --path=${KUCHIUYAS_WP} post get ${POST_ID} --field=url")
    echo "PUBLICADO_OK: ID=${POST_ID} URL=${URL}"
    ;;
  backup)
    DOMAIN="${2:-porno.kuchiuyas.com}"
    WP_PATH="${DOMAINS_BASE}/${DOMAIN}/public_html"
    ssh "$SSH_ALIAS" "mkdir -p ~/backups_antigravity && chmod 700 ~/backups_antigravity && \
      DB_NAME=\$(wp --path=${WP_PATH} config get DB_NAME) && \
      DB_USER=\$(wp --path=${WP_PATH} config get DB_USER) && \
      DB_PASS=\$(wp --path=${WP_PATH} config get DB_PASSWORD) && \
      DB_HOST=\$(wp --path=${WP_PATH} config get DB_HOST) && \
      OUT=~/backups_antigravity/${DOMAIN}_\$(date +%Y%m%d_%H%M%S).sql.gz && \
      mariadb-dump --single-transaction --no-tablespaces -h\"\${DB_HOST}\" -u\"\${DB_USER}\" -p\"\${DB_PASS}\" \"\${DB_NAME}\" | gzip > \"\${OUT}\" && \
      chmod 600 \"\${OUT}\" && echo \"BACKUP_OK: \${OUT}\""
    ;;
  *)
    echo "Uso: $0 {status|deploy-kuchiuyas-com|list-kuchiuyas|publish-kuchiuyas <titulo> <archivo_html> [publish|draft]|backup [dominio]}"
    exit 1
    ;;
esac
