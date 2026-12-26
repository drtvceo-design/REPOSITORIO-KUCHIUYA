# Suno Inbox · `@drtapiavargas` (`ELEUSIS RADIO`) → Google

Coloca aquí los archivos de audio descargados desde tu cuenta oficial de Suno AI:
- **Perfil oficial:** https://suno.com/@drtapiavargas (`ELEUSIS RADIO`)
- **Formatos permitidos:** `.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg`
- **Cortafuegos judicial (`ACTIVE_ZERO_MIX`):** no colocar PDFs ni documentos ajenos a la música.

## Flujo Suno → Google (`$0` API)

1. Sincronizar perfil público + inventario local + paquete NotebookLM:
   ```bash
   ./kuchiuyas_workspace.sh suno
   ```

2. Preparar una canción descargada de Suno para **Google Flow ULTRA / Veo 3.1 / YouTube / Drive / Jukebox**:
   ```bash
   ./kuchiuyas_workspace.sh suno-google \
     --input "09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_inbox/MI_CANCION.mp3" \
     --title "Título de la Canción"
   ```

3. Opciones adicionales (solo si deseas ejecutarlas):
   - `--dry-run`: inspecciona duración, metadatos y bloques de 8 s sin escribir archivos.
   - `--publish-jukebox`: copia el master `320 kbps` a `public/media/audio/` y actualiza `public/data/tracks.json`.
   - `--upload-drive`: sube los masters y la hoja de cues al Hub Central de Google Drive (`1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc`, subcarpeta `00_MUSICA_SUNO_DRTAPIAVARGAS_A_GOOGLE`).
