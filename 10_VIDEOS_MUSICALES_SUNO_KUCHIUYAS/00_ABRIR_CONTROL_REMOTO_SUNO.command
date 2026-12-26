#!/usr/bin/env bash
set -euo pipefail

PLIST="$HOME/Library/LaunchAgents/com.kuchiuyas.suno-remote-control.plist"
URL="http://127.0.0.1:8790"
LABEL="gui/$(id -u)/com.kuchiuyas.suno-remote-control"

if ! curl -sf --max-time 2 "$URL/api/ping" >/dev/null 2>&1; then
  if [ -f "$PLIST" ]; then
    launchctl bootout "$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST" 2>/dev/null || true
  fi
  for _ in $(seq 1 15); do
    if curl -sf --max-time 1 "$URL/api/ping" >/dev/null 2>&1; then
      break
    fi
    sleep 0.3
  done
fi

open "$URL"
echo "Control Remoto Suno Videos Musicales abierto en: $URL"
