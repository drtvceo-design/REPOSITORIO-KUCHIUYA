# Suno Hooks `9:16` (`07_SUNO_HOOKS_9x16`)

Carpeta dedicada para almacenar **videos musicales verticales `9:16`** listos para subir a **Suno Hooks** (https://suno.com/hooks/create) y administrar en https://suno.com/me/hooks.

## Especificación Oficial de Suno Hooks (verificada en `@drtapiavargas` · `2026-12-22`)
- **Proporción:** `9:16` vertical (`1080 × 1920 px`)
- **Duración:** entre **`10 s`** y **`4 min` (`240 s`)**
- **Peso máximo:** **`200 MB`** (el conversor local apunta a `< 180 MB` para margen seguro)
- **Códec recomendado:** `H.264` (`yuv420p`, `+faststart`) + `AAC 192 kbps / 48 kHz`

## Uso Rápido (`$0` API)
1. **Desde el Control Remoto (`http://127.0.0.1:8790`):** en cualquier clip o video de `04_` o `05_`, pulsa **«📱 Convertir a Hook 9:16 ($0)»**.
2. **Desde Terminal:**
   ```bash
   ./kuchiuyas_workspace.sh suno-hook \
     --input "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS/05_VIDEOS_MUSICALES_FINALES/MI_VIDEO.mp4" \
     --title "Mi Hook Kuchiuya"
   ```
   *(Opcional: `--audio "ruta/a/pista_suno.mp3"` para reemplazar el audio normalizado a `-14 LUFS`, `--start 12`, `--duration 30`.)*
3. Sube el archivo generado en https://suno.com/hooks/create, selecciona tu canción de Suno, activa **Show Lyrics / Sync Audio With Video**, elige portada y publica.
