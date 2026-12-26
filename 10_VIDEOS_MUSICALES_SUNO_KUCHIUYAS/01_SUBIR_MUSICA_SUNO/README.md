# Bandeja de Subida · Música Creada en Suno (`01_SUBIR_MUSICA_SUNO`)

Suelta aquí (o sube desde el Control Remoto `http://127.0.0.1:8790` / `http://192.168.1.13:8790`) las canciones descargadas desde:
- **Crear:** https://suno.com/create
- **Playlist `kuchi tv`:** https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5

## Reglas de la Bandeja
- **Formatos permitidos:** `.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg`.
- **Cortafuegos judicial (`ACTIVE_ZERO_MIX`):** solo archivos de música creativa; cualquier nombre con términos judiciales será rechazado automáticamente.
- **Automatización `$0` API:** al detectar un archivo nuevo, el pipeline `scripts/suno_auto_pipeline.py` (y el LaunchAgent `com.kuchiuyas.suno-google-sync`) genera automáticamente:
  1. `*_GOOGLE_FLOW_MASTER_48KHZ_24BIT.wav` (`-14 LUFS`, `48 kHz / 24-bit PCM`)
  2. `*_STUDIO_320K.mp3` (`-14 LUFS`, `44.1 kHz / 320 kbps`)
  3. `*_WHATSAPP_128K.m4a` (`-16 LUFS`, `44.1 kHz / 128 kbps`)
  4. `*_GOOGLE_FLOW_VIDEO_CUES.md` (hoja de bloques de `8 s` con prompts 35mm de videoclip interpretado por personajes Kuchiuyas)

Todo se guarda en `../03_MASTERS_AUDIO_Y_CUES_FLOW/<slug>/`.
