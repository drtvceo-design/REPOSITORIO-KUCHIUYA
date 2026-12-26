---
name: kuchiuyas-musica-notas-stems
description: Dirige la arquitectura musical multigenero con Suno AI (https://suno.com/@drtapiavargas · ELEUSIS RADIO) como motor principal hacia Google Flow/Veo/Drive/NotebookLM, reloj armonico en La menor a 85.5 BPM para El Anestesiologo, perfil auxiliar Flow Music (flow-music-mcp v1.5.0), stems limpios en ffmpeg, audios MUSA (voz Vindemiatrix) y 34 voces humanas naturales (-16 LUFS, 44.1 kHz). Usese cuando el usuario trabaje en musica, Suno AI, Flow Music, acordes, instrumentos, mezcla de trailers, locuciones TTS o stems del entorno Kuchiuyas.
---

# kuchiuyas-musica-notas-stems

Coordina la direccion musical y audiovisual **multigenero** (siempre vibrante, epica y concebida **con video** 35mm full-color) del ecosistema `kuchiuyas.com`, de **Google Flow Music** (`PERFIL_FLOW_MUSIC_KUCHIUYAS.md` y `flow-music-mcp v1.5.0`) y del Estudio **MUSA** (`08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO` y `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS`), manteniendo mezcla limpia de estudio y cero gasto no autorizado.

## Principio Audiovisual Rector (Multigenero + Musica SIEMPRE con Video)

1. **Multigenero abierto (cero encierro en un solo genero):** El estudio produce rock-opera sinfonica, orquestal clasica, ska latino sensual, merengue-salsa tropical, western amazonico, corrido epico, bolero noir, folk metal y fusiones latinas, siempre con sonido **vibrante, epico y cinematografico**.
2. **Musica siempre con video:** Toda pista, arreglo, letra y distribucion se concibe desde el inicio para acoplarse a **video cinematografico 35mm full-color** (`16:9` y `9:16`), con cortes beat-sync, pausas dramaticas para planos visuales (incluyendo las escenas de los dos personajes a caballo de `https://youtu.be/B4bx89nx5Vg`), exteriores y vocalizacion realista en camara.
3. **Preservacion de la misma musica:** Cuando el creador solicite mejorar una pista existente (*"la misma musica, solo mejorala"*), se conserva intacta su melodia, pulso y caracter original, elevando claridad vocal (`Mid/Side`), pegada, rango dinamico y sincronia con video.

## When to Use

- Al componer, arreglar, configurar perfil/Producer o generar prompts para **Flow Music** (`flowmusic.app` y servidor local `flow-music-mcp`) y **Suno AI** dentro del universo *Los Kuchiuyas* o la Serie-Pelicula *El Anestesiologo*.
- Al trabajar con el reloj armonico del Piloto de 55 minutos (`La menor / A minor`, `85.5 BPM`, negra = `0.7018 s`, compas `4/4` = `2.807 s`) o producciones multigenero con video (`92–136 BPM`).
- Al auditar o sincronizar las 7 pistas del Jukebox (`public/data/tracks.json`), los 4 stems limpios de `01_MUSICA_Y_STEMS/`, los 7 productos de audio de **MUSA** (`02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES/`) o las 34 voces naturales de personajes (`public/media/voices/`).

## Steps

### 1. Aplicar el Reloj Armonico y Paleta Multigenero con Video

1. Para la linea cinematografica de *El Anestesiologo* en **La menor (`A minor`)** a **`85.5 BPM`** (`171.0 BPM` en subdivision doble):
   - **Prologo y Vigilia 2020:** `Am - Fmaj7 - Dm9 - E7sus4` (guitarra espanola nylon `Mi2-Sol5` + contrabajo acustico `Mi1-Sol3`).
   - **Sucre 1953 (Mi Roca Pradel):** `Am - Em/G - Fmaj7 - E7` (arpegios barrocos secos y cuerda intima).
   - **Beni 1981 (Chelo y Diego Cruz):** `Am - G - F - E7` (cello solista `Do2-La4` y pulso amazonico).
   - **Climax Mocovi 1996 (Escenas a caballo `B4bx89nx5Vg`):** `Am - F - C - G` (cornos franceses graves `Fa2-Fa4`, taiko/bombo leguero seco `60-140 Hz` y guitarra baritono electrica `Si1-Re5`).
2. Para el resto de generos con video (ska latino sensual, merengue-salsa tropical, corrido epico, bolero noir, himnos del Jukebox *Somos Cerdos*, *Pajaro Quema Maiz*, *El Espejo No Miente*, *La Verdad Material*, *Fandango Porcino*, *El Escandalo*), utiliza arreglos vibrantes y epicos entre `92` y `136 BPM` con metales brillantes, voces claras y dinamica pensada para videoclip.

### 2. Respetar Estandares de Ingenieria de Audio y Separacion Dual

1. Separa siempre los entregables del estudio en dos productos limpios:
   - **Producto A (Tema Musical Cinematico Generico):** Instrumental puro a `-15 LUFS`, amplio y sin colision vocal.
   - **Producto B (Trailer Narrado / Audio MUSA):** Locucion humana real `Vindemiatrix` normalizada a `-16 LUFS` (`44.1 kHz`, estereo, `128 kbps`), aplicando `sidechaincompress` sobre la cama instrumental y limpieza espectral en `310 Hz` y `3.2 kHz`, exportando par `.mp3` + `_WHATSAPP.m4a`.
2. Verifica que las 34 locuciones de personajes en `public/media/voices/` conserven hashes `SHA-256` unicos (cero duplicados) enlazados en `public/data/nfts.json`.

### 3. Sincronizar Cuenta Suno `@drtapiavargas` → Google, Conector `$0` API y `flow-music-mcp`

1. **Motor Musical Principal — Suno AI (`https://suno.com/@drtapiavargas` · `ELEUSIS RADIO`):** Crea la música primero en Suno, descárgala a `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_inbox/` y ejecuta:
   - `./kuchiuyas_workspace.sh suno` (Conector 8: actualiza `public/data/suno_drtapiavargas.json`, `CATALOGO_SUNO_DRTAPIAVARGAS.md` y la fuente NotebookLM `05_FUENTE_NOTEBOOKLM_DISCOGRAFIA_SUNO_DRTAPIAVARGAS.md`).
   - `./kuchiuyas_workspace.sh suno-google --input "<archivo>" --title "<titulo>"` (genera masters `48 kHz/24-bit WAV`, `320k MP3`, `128k M4A` y hoja de cues de `8 s` para **Google Flow ULTRA / Veo 3.1**, con flags opcionales `--publish-jukebox` y `--upload-drive`).
2. Ejecuta `./kuchiuyas_workspace.sh sync` (o `.venv/bin/python 09_ENTORNO_TRABAJO_KUCHIUYAS/conectores/conector_instrumentos_notas_music.py`) para auditar pistas de `tracks.json`, stems en disco, audios de MUSA (`.mp3` y `.m4a`) y las 34 voces naturales, regenerando `02_INSTRUMENTOS_Y_PARTITURAS/MAPA_NOTAS_ACORDES_INSTRUMENTOS.md`.
3. **Auxiliar — Google Flow Music:** Opera `PERFIL_FLOW_MUSIC_KUCHIUYAS.md` y `/Users/kuchimac/herramientas-mcp/flow-music-mcp/target/release/flow-music-mcp` (`v1.5.0`, perfil aislado `--home /Users/kuchimac/.flow-music-mcp`), manteniendo `ffmpeg` local (`$0`) y cero llamadas pagas no autorizadas a APIs de audio/voz.

## Gotchas

- **Cero muro de distorsion:** Evita mezclas saturadas o voces superpuestas sobre narracion; usa siempre la cama instrumental limpia (`03_EL_ANESTESIOLOGO_BED_INSTRUMENTAL_CINE.mp3`) debajo de cualquier voz hablada.
- **Consistencia de tempo en edicion:** Corta los planos de video sobre multiplos exactos de `0.7018 s` (negra) o `2.807 s` (compas `4/4`) para mantener sincronia beat-sync en `ffmpeg`.
