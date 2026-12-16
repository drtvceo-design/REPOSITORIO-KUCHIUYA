# 🎬 LÍNEA DE TRABAJO MAESTRA — PELÍCULA «EL ANESTESIÓLOGO: EL COLLA QUE DOBLEGÓ AL BENI»
> **Sede de Producción:** [`08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO)  
> **Panel Interactivo Chrome:** [`04_LINEA_DE_TRABAJO_ESTUDIO_CHELO_VARGO.html`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/04_LINEA_DE_TRABAJO_ESTUDIO_CHELO_VARGO.html)  
> **Canon Cerrado:** **Tonalidad `La menor (A minor)` · `85.5 / 171.0 BPM` · `1952 Revolución Agraria → 2020 Pandemia (Muerte de Chelo)` · `8 Hijos en el Beni` · `$0` AI Studio API.**

---

## 1. Mapa de Archivos de la Línea de Producción

| Módulo | Archivo / Carpeta | Función |
| :--- | :--- | :--- |
| **Audio & Stems (`A minor`)** | [`01_MUSICA_Y_STEMS/`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/01_MUSICA_Y_STEMS) | Remaster limpio `-16 LUFS`, Medley Tráiler `02:48`, Bed Instrumental `-18 LUFS` y Guía Vocal + Prompts Flow Music |
| **Procesador `ffmpeg`** | [`scripts/procesar_pista_cinematica_chelo.py`](file:///Users/kuchimac/Desktop/kuchiuyas.com/scripts/procesar_pista_cinematica_chelo.py) | Genera y mide los 4 stems directamente desde el WAV de `78.71 MB` sin pérdida |
| **Modelos de Personajes** | [`02_MODELOS_DE_CREACION_Y_TIPIFICACION_PERSONAJES.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/02_MODELOS_DE_CREACION_Y_TIPIFICACION_PERSONAJES.md) | Chelo Vargo (`4` edades), Diego Cruz (`3` edades), **Prole de 8 Hijos en el Beni** y Antagonistas |
| **Línea Temporal Histórica** | [`03_LINEA_TIEMPO_HISTORICA_1952_A_2020_PANDEMIA.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/03_LINEA_TIEMPO_HISTORICA_1952_A_2020_PANDEMIA.md) | 7 Eras (`1932–1935` → `1952–53` → `1970` → `1981` → `1996` → `2006` → `2020`) |
| **Estudio HTML5** | [`04_LINEA_DE_TRABAJO_ESTUDIO_CHELO_VARGO.html`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/04_LINEA_DE_TRABAJO_ESTUDIO_CHELO_VARGO.html) | Comparador A/B de stems, prompts Flow Music/ULTRA en 1 clic, filtros por agente y cronología interactiva |
| **Tráiler Oficial (`22` Planos)** | [`07_KITS_CRECIMIENTO/PANEL_PRODUCCION_TRAILER_CHELO_VARGO.html`](file:///Users/kuchimac/Desktop/kuchiuyas.com/07_KITS_CRECIMIENTO/PANEL_PRODUCCION_TRAILER_CHELO_VARGO.html) | Cockpit beat-sync del tráiler con cronómetro anti-baneo y ensamblador `ffmpeg` |

---

## 2. Escuadrón de 5 Agentes Especialistas (`.agents/agents/`)

| Agente | Ámbito Exclusivo | Archivo |
| :--- | :--- | :--- |
| **`agente-chelo-vargo-vergoglio`** | Protagonista Dr. Chelo Vargo Vergoglio (`KUCHIUYA-NFT-033`, `1953 / 1970 / 1981 / 2020`) | [`.agents/agents/agente-chelo-vargo-vergoglio.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents/agente-chelo-vargo-vergoglio.md) |
| **`agente-diego-cruz-mocovi`** | Amigo cuatrero Diego «El Chato» / Joshe Cruz (`KUCHIUYA-NFT-053`, `1981 / 1996 / 2020`) | [`.agents/agents/agente-diego-cruz-mocovi.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents/agente-diego-cruz-mocovi.md) |
| **`agente-prole-8-hijos-beni`** | Los **8 Hijos en el Beni** (`HIJO-01` al `HIJO-08`, incl. `#4` Dr. Elmer Vargo `1996`) | [`.agents/agents/agente-prole-8-hijos-beni.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents/agente-prole-8-hijos-beni.md) |
| **`agente-antagonistas-y-eras-ariplanteater`** | Núcleo Sucre `1953`, Marcial Fabricano, Rosa, Osmaro Melayev, Dijous, Xelvir y eras | [`.agents/agents/agente-antagonistas-y-eras-ariplanteater.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents/agente-antagonistas-y-eras-ariplanteater.md) |
| **`agente-director-musical-cinematico-chelo`** | Stems `A minor · 85.5 BPM`, Flow Music sin saturación y mezcla cinematográfica | [`.agents/agents/agente-director-musical-cinematico-chelo.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents/agente-director-musical-cinematico-chelo.md) |

---

## 3. Sprints de Ejecución Activos
1. **Sprint 1 — Audio Limpio & Rearreglo (`A minor · 85.5 BPM`):** Audicionar stems `01–04` en el Estudio HTML5 y correr el Prompt #1 en Flow Music (Pestaña 34) para tener una pista orquestal aún más aireada.
2. **Sprint 2 — Cierre de Nombres de los 8 Hijos:** Confirmar o editar los nombres de `HIJO-01..03` y `05..08` con `agente-prole-8-hijos-beni` (dejando fijo a `HIJO-04 Dr. Elmer Vargo`).
3. **Sprint 3 — Producción del Tráiler (`02:48` · 22 clips):** Generar `T01–T22` en Google Flow ULTRA (90 s entre clics) usando la música limpia `02_EL_ANESTESIOLOGO_TRAILER_MEDLEY_CINEMATICO_LIMPIO_2m48.mp3`.
4. **Sprint 4 — Guion Literario y Clips de la Película (`1952 → 2020`, `68 min`):** Delegar escena por escena a los 4 agentes de personajes + `drtapia-voz`.
5. **Sprint 5 — Ensamblaje Final `ffmpeg`:** Montar película maestra `16:9` y cortes verticales `9:16` para YouTube `@KUCHIUYA` y KuchiTV.
