# 📓 BITÁCORA MAESTRA DE TRABAJO: AGENTES, PLUGINS, SKILLS Y CONECTORES
**Fecha de consolidación:** `2026-12-16` · **Versión / Release:** `v2.3.0`  
**Alcance:** Ecosistema **Los Kuchiuyas & Ariplantéater** (`kuchiuyas.com`) + Estudio **MUSA · Serie-Película *El Anestesiólogo*** (`08_` & `09_`)  
**Regla de Higiene:** Cero mezcla con expedientes externos · Cero secretos expuestos · `$0` gasto API automático · Flujo Web/Redes autorizado con `deploy.sh`.

---

## 1. Plugins Globales Activos (`~/.gemini/config/plugins/`)

| Plugin (`dir`) | Rol Principal | Componentes | Estado Verificado |
| :--- | :--- | :--- | :--- |
| **`kuchiuyas-estudio-ariplanteater-musa`** *(Nuevo)* | Estudio integral MUSA: Ariplantéater, filosofía, música/instrumentos, grafía/Flow, Drive/NotebookLM, Kuchi TV y YouTube | `5` skills · `4` agentes orquestadores · `6` scripts conectores · `rules/AGENTS.md` | Activo (`disabled: false`, `GetAllPlugins` OK) |
| **`boveda-saga-kuchiuya-multicuenta`** | Recolección central en la Bóveda (`29,390` activos), bautizo NFT `ARC-3` y rotación multicuenta | `3` skills · `1` agente (`recolector-productor-multicuenta-kuchiuya`) · `rules/AGENTS.md` | Activo |
| **`ecosistema-digital-panacea`** | Distribución nocturna omnicanal, crónicas en `porno.kuchiuyas.com` (`SSH`/`WP-CLI`) y Hostinger | `4` skills · `9` agentes de redes/web · `README.md` | Activo |

---

## 2. Arquitectura Multiagente: Directora Creativa + 4 Líneas de Orquestadores + Especialistas

| Nivel | Identificador de Agente | Ruta | Dominio Exacto |
| :--- | :--- | :--- | :--- |
| **Directora Creativa** | `agente-musa-creatividad-kuchiuya` (**MUSA**, `7` pilares, voz `Vindemiatrix`) | [`.agents/agents/agente-musa-creatividad-kuchiuya.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents/agente-musa-creatividad-kuchiuya.md) | Guion, escenografía, música `La menor / 85.5 BPM`, Ariplantéater (`PLANETA TIERRA`), Bolivia en Sudachonia, `6` razas, filosofía, NFT/Blockchain DAO y psicologia/neurociencias (respuestas siempre también en audio). |
| **Orquestador Línea 1** | `orquestador-canon-razas-anagramas-albur` | [`agents/orquestador-canon-razas-anagramas-albur.md`](file:///Users/kuchimac/.gemini/config/plugins/kuchiuyas-estudio-ariplanteater-musa/agents/orquestador-canon-razas-anagramas-albur.md) | Cosmología de `10` continentes, *Minipigs → Kuchiuyas*, `6` razas, anagramas matemáticos exactos, albur fino sin ofensa y *Pirámide del Placer*. |
| **Orquestador Línea 2** | `orquestador-serie-pelicula-el-anestesiologo` | [`agents/orquestador-serie-pelicula-el-anestesiologo.md`](file:///Users/kuchimac/.gemini/config/plugins/kuchiuyas-estudio-ariplanteater-musa/agents/orquestador-serie-pelicula-el-anestesiologo.md) | Coordina las `6` Mesas del Piloto `55 min` y los `5` especialistas de `.agents/agents/`. |
| **Orquestador Línea 3** | `orquestador-web-nft-blockchain-dao` | [`agents/orquestador-web-nft-blockchain-dao.md`](file:///Users/kuchimac/.gemini/config/plugins/kuchiuyas-estudio-ariplanteater-musa/agents/orquestador-web-nft-blockchain-dao.md) | Alinea `kuchiuyas.com`, Roadmap (`Fases 1–5`), White Paper v2.0, Gobernanza Bicameral `50/50`, `54` NFTs `ARC-3`, Algorand/Solana/BNB y Flow EVM `747`. |
| **Orquestador Línea 4** | `orquestador-flow-musica-notebooklm-kuchitv` | [`agents/orquestador-flow-musica-notebooklm-kuchitv.md`](file:///Users/kuchimac/.gemini/config/plugins/kuchiuyas-estudio-ariplanteater-musa/agents/orquestador-flow-musica-notebooklm-kuchitv.md) | Orquesta conectores `$0` API, Google Flow ULTRA (`Tab 39`), Flow Music (`Tab 40`), Drive/NotebookLM, Kuchi TV y YouTube (`@KUCHIUYA`). |
| **Especialistas `.agents/`** | `agente-chelo-vargo-vergoglio` · `agente-diego-cruz-mocovi` · `agente-prole-8-hijos-beni` · `agente-antagonistas-y-eras-ariplanteater` · `agente-director-musical-cinematico-chelo` | [`.agents/agents/`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/agents) | Custodia de Chelo (`4` edades), Diego Cruz (`3` edades), prole de `8` hijos en el Beni (`#4 Dr. Elmer Vargo` `1996`), eras `1932–2020` y `4` stems limpios `ffmpeg`. |

---

## 3. Las 5 Skills y 6 Conectores Python (`$0` API)

| # | Skill (`SKILL.md`) | Script Conector (`scripts/`) | Entregable que Sincroniza |
| :---: | :--- | :--- | :--- |
| **1** | `kuchiuyas-ariplanteater-filosofia-nft-psicologia` | `conector_ariplanteater_nft_chain.py` | Valida `54/54` anagramas matemáticos, `PLANETA TIERRA = ARIPLANTÉATER`, `6` razas, `90` albures, `10` registros multichain y `5` fases Roadmap. |
| **2** | `kuchiuyas-instrumentos-notas-flow-music` | `conector_instrumentos_notas_music.py` | Genera [`MAPA_NOTAS_ACORDES_INSTRUMENTOS.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/MAPA_NOTAS_ACORDES_INSTRUMENTOS.md) (`La menor · 85.5 BPM`, `7` pistas Jukebox web, `4/4` stems limpios y audios MUSA). |
| **3** | `kuchiuyas-google-flow-grafia-visual` | `conector_flow_grafia_visual.py` | Genera [`GUIA_GRAFIA_Y_COLA_FLOW.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/04_GRAFIA_Y_STORYBOARDS/GUIA_GRAFIA_Y_COLA_FLOW.md) (`54` `.webp`, `4` `.mp4`, `22` planos tráiler *Chelo*, `16` escenas *Spanish Dance*, `8` trabajos en cola). |
| **4** | `kuchiuyas-drive-notebooklm-notas` | `conector_drive_notebooklm_notas.py` | Compila fuentes para **NotebookLM** (`drtvceo`, `delatapiaemir`, `drignaciodelatv`) e índice del Hub Drive `1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc` en [`03_PAQUETES_NOTEBOOKLM/`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/03_PAQUETES_NOTEBOOKLM). |
| **5** | `kuchiuyas-redes-kuchitv-youtube` | `conector_redes_kuchitv_youtube.py` | Genera [`CENTRO_OMNICANAL_KUCHITV_YOUTUBE.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/05_CALENDARIO_KUCHITV_YOUTUBE_REDES/CENTRO_OMNICANAL_KUCHITV_YOUTUBE.md) y articula el [`00_PLAN_LANZAMIENTO_HISTORIAS_NOVELAS_PELICULAS_SERIES_IA.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/05_CALENDARIO_KUCHITV_YOUTUBE_REDES/00_PLAN_LANZAMIENTO_HISTORIAS_NOVELAS_PELICULAS_SERIES_IA.md). |
| **6** | Orquestador Central (`hub_conectores_kuchiuyas.py`) | `hub_conectores_kuchiuyas.py --sync-all` | Ejecuta los `5` conectores en cadena y emite [`estado_conectores_kuchiuyas.json`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/estado_conectores_kuchiuyas.json). |

---

## 4. Entregables de la Jornada (`16/12/2026`)
- **Estudio MUSA (`08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/`):**
  - `6` Mesas de Especialización + Cerebro Maestro Ariplantéater (`00_CEREBRO_MAESTRO...md`).
  - `4` Sets Análogos de Bolivia en Sudachonia (`01_DISENO_MUSA...md`), `5` Líneas de Tiempo paralelas por escenario + entorno histórico (`02_LINEAS_DE_TIEMPO...md`) y **`9` Secuencias Aéreas Tipo Dron** (`03_SECUENCIAS_DRON...md` + `.json`, incluyendo arquitectura observada de *Hacienda El Romeral* y *Hospital Materno Infantil de Trinidad*).
  - `7` audios generados en `02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES/` (`01` Opinión MUSA, `02` Producto A Tema Genérico, `03` Producto B Tráiler Narrado, `04` Audio Final Ecosistema, `05` Audio Escenografía Análoga, `06` Audio 5 Líneas de Tiempo, `07` Audio 9 Secuencias Dron) con voz humana real `Vindemiatrix` (`gemini-3.8-flash-tts`), integrados en `04_LINEA_DE_TRABAJO_ESTUDIO_CHELO_VARGO.html` (`Tab 38` Chrome).
- **Entorno Unificado (`09_ENTORNO_TRABAJO_KUCHIUYAS/`):** Cuaderno vivo de notas, paquetes NotebookLM (`25 KB` + `21 KB`), mapas musicales/gráficos y plan de lanzamiento omnicanal en `4` verticales IA + `4` olas.
- **Publicación Web (`https://kuchiuyas.com/`, Releases `v2.3.0` → `v2.4.0`):**
  - Añadidas al Jukebox oficial (`public/data/tracks.json`) las `2` pistas de *El Anestesiólogo*: `el-anestesiologo-tema-cinematico.mp3` (`85.5 BPM` · `2:56`) y `el-anestesiologo-chelo-vargo.mp3` (`85.5 BPM` · `7:10`), llegando a **`7` pistas oficiales**.
  - Actualizada `Fase 4 · Ene–Mar 2027` en `public/data/governance.json` incorporando el lanzamiento del Piloto `55 min` de *El Anestesiólogo*.
  - **Actualización de Casting Vocal (`v2.4.0`):** Reemplazadas las `22` voces sintéticas heredadas (`edge-tts`, corrigiendo el duplicado `003`/`031`) y sumadas `12` nuevas voces de protagonistas clave (`34` voces humanas reales en `gemini-3.8-flash-tts`, `9` timbres distintos, `44.1 kHz` estéreo `128 kbps`, `-16 LUFS`), auditadas en [`AUDITORIA_VOCES_NATURALES_34_PERSONAJES.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/AUDITORIA_VOCES_NATURALES_34_PERSONAJES.md) y enlazadas en `public/data/nfts.json`.

---

## 5. Corte de Actualización Integral (`2026-12-18` · `v2.5.0`)
- **Roadmap, White Paper, Gobernanza & Acreditación:** Actualizados [`public/data/governance.json`](file:///Users/kuchimac/Desktop/kuchiuyas.com/public/data/governance.json), [`public/whitepaper.html`](file:///Users/kuchimac/Desktop/kuchiuyas.com/public/whitepaper.html), [`GOVERNANCE.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/GOVERNANCE.md) y [`ecosystem-accreditation.json`](file:///Users/kuchimac/Desktop/kuchiuyas.com/public/.well-known/ecosystem-accreditation.json) a `v2.5` (`34` voces humanas, `7` pistas Jukebox, Piloto `55 min` *El Anestesiólogo*, `9` secuencias dron y tablas SQLite DAO).
- **Base de Datos SQLite (`public/api/db.php`):** Agregadas tablas idempotentes `dao_proposals` y `dao_votes` con semillas `KIP-001` y `KIP-002`, corregidos `3` anagramas semilla verificados en `albur_wall` (`anagram_verified = 1`) y actualizado `nft_likes` a `KUCHIUYA-NFT-033` (*Dr. Chelo Vargo*).
- **Parches y Rutas Web (`public/en-desarrollo.php`, `.htaccess`, `sitemap.xml`):** Reparado enlace de imagen en módulo `kuchitv` (`KUCHIUYA-NFT-035.webp`), añadidas pistas de *El Anestesiólogo* en `musica`, creado módulo `/pelicula` (`/anestesiologo`, `/serie`, `/musa`), rutas limpias `/whitepaper` y `/roadmap`, y actualizado `sitemap.xml` + [`README.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/README.md).
- **Skills, Mapeo y Workspaces (`share.gemini.google/B8u2PedWpYz6`):** Auditado el enlace compartido (*Configuración de entorno de trabajo*, respuesta pública vacía vinculada al entorno local con `7` skills + `plugins/flow-kuchiuyas-studio-workspace` + `conectores/` creados hoy `07:11–07:19 a.m.`), añadida la `8ª` skill de workspace [`kuchiuyas-web-bd-rutas-deploy`](file:///Users/kuchimac/Desktop/kuchiuyas.com/.agents/skills/kuchiuyas-web-bd-rutas-deploy/SKILL.md) y creado [`00_MAPEO_AREA_TRABAJO_SKILLS_Y_CONECTORES_18DIC2026.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/00_MAPEO_AREA_TRABAJO_SKILLS_Y_CONECTORES_18DIC2026.md).
- **Orquestadores & Voz MUSA (`Audio 08`):** Actualizados `orquestador-web-nft-blockchain-dao` y `orquestador-flow-musica-notebooklm-kuchitv`, y sintetizado el informe completo de situación y `4` líneas paralelas en voz humana real `Vindemiatrix`.

---

## 6. Corte de Actualización Integral (`2026-12-19` · `v2.8.0`): `28` Personajes Canónicos en Mesa 4 (`8/8` Hijos del Beni), Perfil Google Flow Music y `flow-music-mcp v1.5.0`
- **Mesa 4 de MUSA Completada (`04_DESCRIPCION_PERSONAJES_Y_PSICOLOGIA/`):**
  - Creado y ejecutado [`generar_biblia_personajes_musa.py`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_ECOSISTEMA_ESPECIALIZACION_MUSA/04_DESCRIPCION_PERSONAJES_Y_PSICOLOGIA/generar_biblia_personajes_musa.py) (`$0.00` API) generando [`01_BIBLIA_MAESTRA_PERSONAJES_6_CAPAS_EL_ANESTESIOLOGO.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_ECOSISTEMA_ESPECIALIZACION_MUSA/04_DESCRIPCION_PERSONAJES_Y_PSICOLOGIA/01_BIBLIA_MAESTRA_PERSONAJES_6_CAPAS_EL_ANESTESIOLOGO.md), [`00_MATRIZ_NEUROPSICOLOGICA_PERSONAJES.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_ECOSISTEMA_ESPECIALIZACION_MUSA/04_DESCRIPCION_PERSONAJES_Y_PSICOLOGIA/00_MATRIZ_NEUROPSICOLOGICA_PERSONAJES.md) y [`01_personajes_canonicos_musa.json`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_ECOSISTEMA_ESPECIALIZACION_MUSA/04_DESCRIPCION_PERSONAJES_Y_PSICOLOGIA/01_personajes_canonicos_musa.json).
  - Verificados matemáticamente **`28/28` anagramas exactos letra por letra** (`Counter(origen) == Counter(anagrama)`), completando las `6` capas de MUSA (morfología `35mm` `@flow-kuchiuyas-studio` en 3 edades, estirpe canónica, anagrama + albur fino, neuropsicología *Pirámide del Placer* + 7 Pecados, arco dramático `1932–2020`, prompt `35mm` para Google Flow ULTRA y firma musical `La menor · 85.5 BPM`), incluyendo por primera vez las fichas individuales completas de **los `8` hijos de Chelo Vargo en el Beni (`HIJO-01` a `HIJO-08`, con `#4 Dr. Elmer Vargo` fijo)**.
- **Servidor Local `flow-music-mcp v1.5.0` y Perfil Oficial de Google Flow Music:**
  - Compilado en Rust `/Users/kuchimac/herramientas-mcp/flow-music-mcp/target/release/flow-music-mcp` (`v1.5.0`), autenticado en el perfil Chrome aislado `~/.flow-music-mcp` y agregado como raíz `10_SERVIDOR_MCP_FLOW_MUSIC_KUCHIUYAS` en [`KUCHIUYAS_KUCHITV_MASTER_MULTICUENTA_MULTIAGENTE.code-workspace`](file:///Users/kuchimac/Desktop/kuchiuyas.com/KUCHIUYAS_KUCHITV_MASTER_MULTICUENTA_MULTIAGENTE.code-workspace).
  - Creado [`PERFIL_FLOW_MUSIC_KUCHIUYAS.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/plugins/flow-kuchiuyas-studio-workspace/PERFIL_FLOW_MUSIC_KUCHIUYAS.md) y sincronizadas en espejo las skills `kuchiuyas-musica-notas-stems` (`.agents/skills/` y `plugins/`) y `conector_instrumentos_notas_music.py` (`flow_music_mcp_ready: true`, `flow_music_profile_ready: true`, `6/6` conectores en `[OK]`, gasto `$0.00`).

---

## 7. Corte de Sincronización Transversal con Holding Eleusis Ícono S.A. (`2026-12-19` · `v2.8.2` ↔ Holding `v1.5.0`)
- **Consolidación Narrativa y Audiovisual (`v2.8.1` → `v2.8.2`):**
  - Incorporados al árbol maestro de MUSA el **Sprint 2 del Guion Master Scene (Actos I y II)** en [`03_SPRINT_2_GUION_MASTER_SCENE_ACTOS_I_Y_II_MUSA.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_ECOSISTEMA_ESPECIALIZACION_MUSA/01_GUION_FINAL/03_SPRINT_2_GUION_MASTER_SCENE_ACTOS_I_Y_II_MUSA.md), el paquete [`04_CANON_UNIFICADO_3_CUADERNOS_ARIPLANTEATER_DINASTIA_VARGO.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/03_PAQUETES_NOTEBOOKLM/04_CANON_UNIFICADO_3_CUADERNOS_ARIPLANTEATER_DINASTIA_VARGO.md) para Gemini Notebook y la pauta editorial [`CAPSULA_KUCHITV_V281_MESA_EDITORIAL_Y_ADELANTO_ANESTESIOLOGO_19DIC2026.md`](file:///Users/kuchimac/Desktop/kuchiuyas.com/09_ENTORNO_TRABAJO_KUCHIUYAS/05_CALENDARIO_KUCHITV_YOUTUBE_REDES/CAPSULA_KUCHITV_V281_MESA_EDITORIAL_Y_ADELANTO_ANESTESIOLOGO_19DIC2026.md).
  - Verificados los `7` conectores locales `$0` API (`183` activos únicos `SHA-256` en `00_GALERIA_FOTOS_Y_VIDEOS/`: `45` videos `MP4` y `138` fotos, `100/100` personajes históricos con anagrama matemático exacto y candado editorial `PERSONAJES_EN_RESERVA_PARA_LA_HISTORIA_SIN_NFTS_NI_ACTIVOS_OFICIALES`).
- **Coordinación Multi-Motor con Holding Eleusis Ícono S.A. (`v1.5.0`):**
  - Sincronizada la bitácora corporativa [`BITACORA_HOLDING_CASARED_CENTENIAL_Y_MOTOR_MUSA_19DIC2026.md`](file:///Users/kuchimac/Desktop/Eleusis%20icono%20SA/08_CENSO_Y_AUDITORIA_VIVA/BITACORA_HOLDING_CASARED_CENTENIAL_Y_MOTOR_MUSA_19DIC2026.md) articulando al **Motor MUSA (`Motor B · AVA-02`)** en paralelo con el `Motor A` médico (Copiloto 90/10 en `CONN-07` con estado `COORDINADO_CON_MOTOR_MUSA_V2_8_2`, cero mezcla de canales), **Casared S.R.L.** (*Carpeta Modelo* de tokenización inmobiliaria RWA bajo `Ley N° 1543`, `D.S. N° 5384` y Regla `50/30/20`) y **El Centenial S.R.L.** (biotecnología de Química Verde `ALKA-VASER-2026` en *Hacienda El Romeral*).
  - **Deslinde Ficción / Industria y Cortafuegos (`ACTIVE_ZERO_MIX`):** La arquitectura colonial de *Hacienda El Romeral* inspira exclusivamente en clave plástica `35mm` (`@flow-kuchiuyas-studio`) la hacienda ficticia *Mi Roca Pradel* (`1932–1952`, Secuencia Dron #2 en *Sudachonia*), manteniendo separación absoluta respecto a la planta piloto agro-biotecnológica de `El Centenial S.R.L.` y aislamiento total frente a cualquier repositorio externo restringido.
