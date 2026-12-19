---
name: kuchiuyas-musica-notas-stems
description: Dirige la arquitectura musical cinematografica en La menor a 85.5 BPM para la Serie-Pelicula El Anestesiologo, el perfil y Producer de Google Flow Music (con flow-music-mcp v1.5.0 en ~/.flow-music-mcp), el Jukebox Suno AI (7 pistas publicadas), los 4 stems limpios en ffmpeg, los 7 audios hablados de MUSA (voz Vindemiatrix) y la auditoria de 34 voces humanas naturales de personajes (-16 LUFS, 44.1 kHz). Usese cuando el usuario trabaje en musica, perfil de Flow Music, acordes, instrumentos, Suno AI, mezcla de trailers, locuciones TTS o stems del entorno Kuchiuyas.
---

# kuchiuyas-musica-notas-stems

Coordina la direccion musical, armonica, instrumental y vocal del ecosistema `kuchiuyas.com`, de **Google Flow Music** (`PERFIL_FLOW_MUSIC_KUCHIUYAS.md` y `flow-music-mcp v1.5.0`) y del Estudio **MUSA** (`08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO` y `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS`), manteniendo mezcla limpia de estudio y cero gasto no autorizado.

## When to Use

- Al componer, arreglar, configurar perfil/Producer o generar prompts para **Flow Music** (`flowmusic.app` y servidor local `flow-music-mcp`) y **Suno AI** dentro del universo *Los Kuchiuyas* o la Serie-Pelicula *El Anestesiologo*.
- Al trabajar con el reloj armonico del Piloto de 55 minutos (`La menor / A minor`, `85.5 BPM`, negra = `0.7018 s`, compas `4/4` = `2.807 s`).
- Al auditar o sincronizar las 7 pistas del Jukebox (`public/data/tracks.json`), los 4 stems limpios de `01_MUSICA_Y_STEMS/`, los 7 productos de audio de **MUSA** (`02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES/`) o las 34 voces naturales de personajes (`public/media/voices/`).

## Steps

### 1. Aplicar el Reloj Armonico y Paleta Instrumental por Bloque Dramatico

1. Mantiene la tonalidad madre en **La menor (`A minor`)** a **`85.5 BPM`** (`171.0 BPM` en subdivision doble) para toda pieza cinematografica de *El Anestesiologo*:
   - **Prologo y Vigilia 2020:** `Am - Fmaj7 - Dm9 - E7sus4` (guitarra espanola nylon `Mi2-Sol5` + contrabajo acustico `Mi1-Sol3`).
   - **Sucre 1953 (Mi Roca Pradel):** `Am - Em/G - Fmaj7 - E7` (arpegios barrocos secos y cuerda intima).
   - **Beni 1981 (Chelo y Diego Cruz):** `Am - G - F - E7` (cello solista `Do2-La4` y pulso amazonico).
   - **Climax Mocovi 1996:** `Am - F - C - G` (cornos franceses graves `Fa2-Fa4`, taiko/bombo leguero seco `60-140 Hz` y guitarra baritono electrica `Si1-Re5`).
2. Para himnos festivos y satiricos del Jukebox (*Somos Cerdos*, *Pajaro Quema Maiz*, *El Espejo No Miente*, *La Verdad Material*, *Fandango Porcino*), utiliza metales brillantes, guitarra acustica, bajo punzante y percusion latina entre `104` y `128 BPM` sin saturacion ruidosa.

### 2. Respetar Estandares de Ingenieria de Audio y Separacion Dual

1. Separa siempre los entregables del estudio en dos productos limpios:
   - **Producto A (Tema Musical Cinematico Generico):** Instrumental puro a `-15 LUFS`, amplio y sin colision vocal.
   - **Producto B (Trailer Narrado / Audio MUSA):** Locucion humana real `Vindemiatrix` normalizada a `-16 LUFS` (`44.1 kHz`, estereo, `128 kbps`), aplicando `sidechaincompress` sobre la cama instrumental y limpieza espectral en `310 Hz` y `3.2 kHz`, exportando par `.mp3` + `_WHATSAPP.m4a`.
2. Verifica que las 34 locuciones de personajes en `public/media/voices/` conserven hashes `SHA-256` unicos (cero duplicados) enlazados en `public/data/nfts.json`.

### 3. Sincronizar Inventario con el Conector Local `$0` API y `flow-music-mcp`

1. Ejecuta `python3 conectores/conector_instrumentos_notas_music.py` en `09_ENTORNO_TRABAJO_KUCHIUYAS` para auditar automaticamente pistas de `tracks.json`, stems en disco, audios de MUSA (`.mp3` y `.m4a`) y las 34 voces naturales, regenerando `02_INSTRUMENTOS_Y_PARTITURAS/MAPA_NOTAS_ACORDES_INSTRUMENTOS.md`.
2. Opera **Google Flow Music** mediante `PERFIL_FLOW_MUSIC_KUCHIUYAS.md` y el servidor MCP local `/Users/kuchimac/herramientas-mcp/flow-music-mcp/target/release/flow-music-mcp` (`v1.5.0`, perfil aislado `--home /Users/kuchimac/.flow-music-mcp` y descargas automaticas en `~/.flow-music-mcp/downloads`), manteniendo `ffmpeg` local (`$0`) y cero llamadas pagas no autorizadas a APIs de audio/voz.

## Gotchas

- **Cero muro de distorsion:** Evita mezclas saturadas o voces superpuestas sobre narracion; usa siempre la cama instrumental limpia (`03_EL_ANESTESIOLOGO_BED_INSTRUMENTAL_CINE.mp3`) debajo de cualquier voz hablada.
- **Consistencia de tempo en edicion:** Corta los planos de video sobre multiplos exactos de `0.7018 s` (negra) o `2.807 s` (compas `4/4`) para mantener sincronia beat-sync en `ffmpeg`.
