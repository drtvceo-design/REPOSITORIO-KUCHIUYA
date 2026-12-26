# Estudio de Videos Musicales Suno × Los Kuchiuyas (`10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS`)

Espacio dedicado para producir **canciones creadas en Suno AI con letras y estilos musicales libres (distintos al lore de Los Kuchiuyas)**, cuyos **videoclips cinematográficos 35mm son cantados, tocados e interpretados en cámara por personajes Kuchiuyas** (`@flow-kuchiuyas-studio`).

## Enlaces Oficiales 1 Clic
- **Crear canciones en Suno:** https://suno.com/create
- **Playlist oficial `kuchi tv` en Suno:** https://suno.com/playlist/f5b96548-cdee-4776-b76a-9a34ff9c52e5
- **Suno Labs:** https://suno.com/labs *(Genre Wheel · Listen and Rank · MILO-1080 · Blue Days)*
- **Suno Hooks (`9:16`, `10 s–4 min`, `≤200 MB`):** https://suno.com/me/hooks · Crear Hook: https://suno.com/hooks/create
- **Álbumes Suno:** https://suno.com/me/albums · **ELEUSIS RADIO Facebook Live:** https://www.facebook.com/live/producer (`facebook.com/kuchiuya/`) · **Web:** https://kuchiuyas.com/radio
- **Perfil oficial Suno (`ELEUSIS RADIO`):** https://suno.com/@drtapiavargas
- **Control Remoto Local (Mac):** http://127.0.0.1:8790
- **Control Remoto Wi-Fi (iPad / Celular):** http://192.168.1.13:8790 (código QR en la cabecera del panel)
- **Cuaderno Gemini Notebook (*compositor y creador musical*):** https://notebook.google.com/notebook/75f9d976-09a9-4274-a13a-b610041ca6fb
- **Google Flow ULTRA (Clips 35mm):** https://flow.google.com/project/c50f2548-f458-4bac-9765-2318764fe94f

## Estructura de Carpetas
| Carpeta | Propósito |
| :--- | :--- |
| `01_SUBIR_MUSICA_SUNO/` | Bandeja principal para subir o soltar audios (`.mp3`, `.wav`, `.m4a`, `.flac`, `.ogg`) creados en `suno.com/create`. Vigilada automáticamente por `com.kuchiuyas.suno-google-sync`. |
| `02_LETRAS_Y_PROMPTS_SUNO/` | Letras libres, prompts de estilo (`Title`, `Style of Music`, `Exclude Styles`, `Lyrics`) y dirección de videoclip Kuchiuya. Incluye 3 **Hits Bailables** listos para pegar en Suno. |
| `03_MASTERS_AUDIO_Y_CUES_FLOW/` | Salida automática de masters `ffmpeg` (`$0` API): `48 kHz / 24-bit WAV (-14 LUFS)`, `320k MP3`, `128k M4A` y hoja de cues de `8 s` para videoclips Kuchiuyas. |
| `04_CLIPS_VIDEO_INTERPRETADOS_KUCHIUYAS/` | Escenas de canto, banda y coreografía de personajes Kuchiuyas generadas en Google Flow ULTRA / Veo 3.1. |
| `05_VIDEOS_MUSICALES_FINALES/` | Videoclips terminados en `16:9` (YouTube `@KUCHIUYA` / Kuchi TV) y `9:16` (Reels / Shorts / TikTok). |
| `06_PLAYLIST_KUCHI_TV_SUNO/` | Espejo en vivo (`playlist_kuchi_tv_suno.json` y `CATALOGO_PLAYLIST_KUCHI_TV.md`) sincronizado por el Conector 8. |
| `07_SUNO_HOOKS_9x16/` | Videos musicales verticales `9:16` (`1080×1920`, `10 s–4 min`, `≤200 MB`) listos para subir a https://suno.com/hooks/create (`./kuchiuyas_workspace.sh suno-hook`). |
| `08_ELEUSIS_RADIO_FACEBOOK/` | Estación **ELEUSIS RADIO · Kuchi TV 24/7** (`RTMPS` Facebook Live + guía + rotación + preview `720p`, `./kuchiuyas_workspace.sh radio`). |

## Accesos Directos y Comandos (`$0` API)
```bash
# Abrir Control Remoto (puerto 8790) en la Mac
./kuchiuyas_workspace.sh remote open

# Ver estado y URL Wi-Fi LAN del Control Remoto
./kuchiuyas_workspace.sh remote status
./kuchiuyas_workspace.sh remote url

# Abrir esta carpeta en Finder
./kuchiuyas_workspace.sh videos-suno

# Sincronizar playlist kuchi tv y los 8 conectores
./kuchiuyas_workspace.sh sync
```
También puedes hacer doble clic en `00_ABRIR_CONTROL_REMOTO_SUNO.command` o abrir `00_ACCESO_DIRECTO_ESTUDIO.html`.

## Skills y Agente de Composición Integrados
- Agente maestro: `.agents/agents/agente-compositor-epico-suno.md`
- Skill principal (Rutas A/B/C/D): `.agents/skills/compositor-epico-suno/SKILL.md`
- Referencia de riffs, armonía y modelos: `.agents/skills/compositor-epico-suno/references/catalogo-riffs-y-modelo.md`
- 7 módulos de balada épica (`48` compases): `balada-epica-orquestador-maestro`, `balada-epica-lirica-triunfo`, `balada-epica-apertura-recitativo`, `balada-epica-estrofa-walking`, `balada-epica-estribillo-ola1`, `balada-epica-repliegue-riser`, `balada-epica-climax-coda`.

> **Candados:** `$0.00` gasto API de pago · Cortafuegos Judicial `ACTIVE_ZERO_MIX` (no subir PDFs ni documentos ajenos a la música) · Regla editorial pre-blockchain vigente.
