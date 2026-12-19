#!/usr/bin/env bash
set -euo pipefail

# Deploy kuchiuyas.com public directory safely to Hostinger via SSH key alias `hostinger-kuchiuyas`.
# Never overwrites live SQLite DB or server-side 1080p MP4s.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOCAL_PUBLIC="${SCRIPT_DIR}/public/"
REMOTE_HOST="hostinger-kuchiuyas"
REMOTE_PUBLIC="/home/u485132360/domains/kuchiuyas.com/public_html/"

echo "==> Syncing ${LOCAL_PUBLIC} -> ${REMOTE_HOST}:${REMOTE_PUBLIC}"
rsync -avz --delete \
  --exclude='.DS_Store' \
  --exclude='Icon*' \
  --exclude='data/kuchiuyas.sqlite*' \
  --exclude='data/chain_cache.json' \
  --exclude='data/ecosystem_cache.json' \
  --exclude='data/social_sync_cache.json' \
  --exclude='media/videos/*FullHD_1080p.mp4' \
  --exclude='.well-known/acme-challenge/' \
  "${LOCAL_PUBLIC}" "${REMOTE_HOST}:${REMOTE_PUBLIC}"

echo "==> Ensuring server-side FullHD videos and writable data directory..."
ssh "${REMOTE_HOST}" bash -s <<'EOF'
set -euo pipefail
PUB="/home/u485132360/domains/kuchiuyas.com/public_html"
SRC_VID="/home/u485132360/domains/porno.kuchiuyas.com/public_html/wp-content/uploads/kuchiuyas_estirpes/mp4"
mkdir -p "${PUB}/media/videos" "${PUB}/data"
if [ -d "${SRC_VID}" ]; then
  cp -n "${SRC_VID}"/*.mp4 "${PUB}/media/videos/" 2>/dev/null || true
fi
chmod 755 "${PUB}/data" "${PUB}/api" "${PUB}/media" "${PUB}/media/videos" "${PUB}/media/nfts" "${PUB}/media/audio" "${PUB}/media/voices" "${PUB}/media/podcast" "${PUB}/media/branding" "${PUB}/media/historicos"
find "${PUB}" -type d -exec chmod 755 {} +
find "${PUB}" -type f -exec chmod 644 {} +
chmod 755 "${PUB}/data"
echo "Remote files synced. MP4 count in media/videos: $(ls -1 "${PUB}/media/videos/"*.mp4 2>/dev/null | wc -l)"
EOF

echo "==> Deploy complete!"
