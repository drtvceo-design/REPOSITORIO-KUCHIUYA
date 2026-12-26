# Perfil Oficial de Suno AI · `@drtapiavargas` (`ELEUSIS RADIO`)

Configuración canónica sincronizada con `suno_config.json`, `kuchiuyas-musica-notas-stems`, `conector_suno_drtapiavargas.py` (Conector 8) y `scripts/suno_auto_pipeline.py` para **Los Kuchiuyas & Ariplantéater Studio**.

## 1. Datos de Perfil en `https://suno.com/@drtapiavargas`
- **Handle:** `drtapiavargas`
- **Display Name:** `ELEUSIS RADIO`
- **User ID:** `8befce57-14df-44fd-a973-18fcd93c763c`
- **Plan / Modelo actual (verificado `2026-12-22`):** `Pro` (`2,460` créditos disponibles · límite `20` descargas/mes · motor `v6.1` por defecto, más `v6.1-wild`, `v6`, `v6-wild`, `v6-mini`).
- **Suno Studio (`https://suno.com/studio`):** En plan `Pro` está en modo **`Preview` (solo vista previa)** con paywall a **`Premier`** (`$24 USD/mes` facturación anual: desbloquea edición multipista, exportación `Full Song / Selected Time Range / Multitrack`, `MIDI`, `Advanced Stems`, `10,000` créditos/mes y `60` descargas/mes).
- **Flujo óptimo sin pagar extra:** `Suno Create (v6.1 Pro)` → descargar pista (cuidando cuota `20/mes`) a `suno_inbox/` → masterización y cues de `8 s` locales con `ffmpeg` (`suno_auto_pipeline.py`) → subida automática a Google Drive (`00_MUSICA_SUNO_DRTAPIAVARGAS_A_GOOGLE`) → Google Flow ULTRA / Veo 3.1.
- **Biografía oficial (sin referencias pre-blockchain):**
  > Estudio musical multigénero de Los Kuchiuyas & Ariplantéater (Sudachonia) · ELEUSIS RADIO. Rock-ópera sinfónica, orquestal (El Anestesiólogo), cumbia-sátira, ska latino, corridos épicos y bolero noir concebidos para cine 35mm y Kuchi TV. kuchiuyas.com | youtube.com/@KUCHIUYA
- **Enlaces sociales oficiales:**
  - `https://kuchiuyas.com`
  - `https://www.youtube.com/@KUCHIUYA`
  - `https://www.facebook.com/kuchiuya/`

## 2. Automatización Activa (`$0` API · `ACTIVE_ZERO_MIX`)
- **Comportamiento por defecto:** Master local `ffmpeg` (`48 kHz/24-bit WAV -14 LUFS`, `320k MP3`, `128k M4A`, cues de `8 s` para Google Flow / Veo 3.1) + **subida automática a Google Drive** (`upload_drive: true`, `publish_jukebox: false`).
- **Cuenta Google Drive:** `drtvceo@gmail.com`
- **Carpeta destino Drive:** `00_MUSICA_SUNO_DRTAPIAVARGAS_A_GOOGLE` (`ID: 1LOVmtq5KcB7EzzHiraFdDhB4EGcAhis6`, dentro del Hub `1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc`).
- **Carpetas vigiladas automáticamente (`LaunchAgent com.kuchiuyas.suno-google-sync`):**
  1. `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_inbox/`
  2. `/Users/kuchimac/Mi unidad/SUNO/`
  3. `~/Downloads/` (solo audios con etiqueta `made with suno`)

## 3. 8 Presets Oficiales para Suno v6.1 Pro (Custom Mode)
Úsalos copiando `Style of Music` y `Exclude Styles` en `https://suno.com/create`, o invocando la herramienta MCP `preparar_prompt_suno_kuchiuya` con el parámetro `preset`:

| Preset ID | Estilo / Proyecto | BPM / Tonalidad | Exclude Styles |
| :--- | :--- | :---: | :--- |
| `anestesiologo_epico` | El Anestesiólogo · Épico Sinfónico | `85.5 BPM` · `A minor` | `muddy distortion wall, mumble vocals, lo-fi hiss, abrupt silence, clipping, autotune` |
| `anestesiologo_prologo` | El Anestesiólogo · Prólogo / Vigilia | `85.5 BPM` · `A minor` | `drums, vocals, electric guitar, heavy bass, EDM synth, distortion, crowd noise` |
| `anestesiologo_mocovi_climax` | El Anestesiólogo · Clímax Mocoví | `85.5 BPM` · `A minor` | `muddy mix, trap hi-hats, pop autotune, muffled drums, fade out` |
| `cumbia_satira_kuchiuya` | Kuchi TV · Cumbia-Sátira | `106 BPM` · `G minor` | `muffled vocals, muddy sub-bass, harsh clipping, monotonous drone, sad ballad` |
| `ska_merengue_comedia` | Kuchi TV · Ska / Merengue Sinfónico | `132 BPM` · `C minor` | `slow tempo, gloomy ambient, distorted wall of sound, robotic autotune, muddy percussion` |
| `corrido_mariachi_sudachonia` | Sudachonia · Corrido / Mariachi Épico | `116 BPM` · `D minor` | `electronic EDM drop, mumble rap, flat dynamics, lo-fi static, autotune` |
| `bolero_noir_cabaret` | Ariplantéater · Bolero Noir Cabaret | `92 BPM` · `A minor` | `heavy metal, fast EDM, harsh screaming, crowded distortion, robotic voice` |
| `mariachi_sinfonico_heroico` | Mariachi Sinfónico Épico Heroico (A Mi Ley) | `76 BPM` · `D minor -> E minor` | `autotune, trap hi-hats, EDM synth, reggaeton beat, lo-fi hiss, muddy distortion, flat pop vocals, robotic phrasing, fast club tempo, muffled trumpets` |

Los prompts completos `style_prompt` y `paired_flow_style` viven en `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_config.json`.

## 4. Guía de 6 Playlists y Workspaces en Suno
1. **`SP-01`** · `El Anestesiólogo · Banda Sonora Oficial`
2. **`SP-02`** · `Kuchi TV · Cumbia, Ska & Sátira`
3. **`SP-03`** · `Corridos & Crónicas de Sudachonia`
4. **`SP-04`** · `Himnos Ariplantéater · ELEUSIS RADIO`
5. **`SP-05`** · `Bolero Noir & Noches de Cabaret`
6. **`SP-06`** · `Instrumentales & Camas para Video / Voz`

**Consejo de Workspaces y Personas en Suno:**
- Crea un Workspace por proyecto (`El Anestesiologo`, `Kuchi TV`, `ELEUSIS RADIO`) para mantener separadas las versiones y stems.
- Guarda como **Persona** las voces insignia que mejor encajen en cada línea (narrativa dramática épica vs. voz picaresca de comedia) para mantener consistencia en toda la temporada.
