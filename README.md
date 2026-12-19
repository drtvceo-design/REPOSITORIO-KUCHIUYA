# Los Kuchiuyas · Plataforma Interactiva Multi-Cadena (`kuchiuyas.com` · `v2.5.0`)

Plataforma web dinámica e interactiva de arte digital, sátira picaresca no explícita, albur mexicano fino, filosofía porcina (*Ariplantéater* ↔ *Planeta Tierra*), cine/música con IA y tokenización multi-cadena desplegada en **https://kuchiuyas.com/**.

> **Actualizado al `2026-12-18`:** `54` NFTs ARC-3 depurados · `34` voces humanas reales (`gemini-3.8-flash-tts`, `44.1 kHz` estéreo) · `7` pistas oficiales · Estudio **MUSA** (*El Anestesiólogo*) · Gobernanza DAO con tablas SQLite `KIP`.

## Módulos Principales

- **Galería de `54` NFTs ARC-3 & Solana SPL (`KUCHIUYA-NFT-000` – `071`):** retratos WebP optimizados, **anagramas matemáticos exactos verificados (`54/54`)**, albur mexicano fino, psicología de la *Pirámide del Placer*, filosofía de *Ariplantéater*, `21` clips FullHD 1080p, **`34` voces humanas naturales narrativas** (`KUCHIUYA-NFT-000..020`, `022..026`, `028`, `031`, `033`, `034`, `035`, `037`, `038`, `053`) y descarga individual JSON ARC-3.
- **White Paper v2.5, Roadmap (`2025–2027`) & Gobernanza DAO (`/whitepaper`, `/roadmap`, `/dao`):** marco bicameral `50/50` (*Cámara de Estirpes* + *Cámara Económica*), ciclo `KIP-1..4`, Veto de Integridad no-ofensivo y tablas SQLite `dao_proposals` / `dao_votes` con semillas `KIP-001` y `KIP-002`.
- **Historia & Crónicas de Ariplantéater (`#historia`):** línea de tiempo interactiva de las *Tres Edades* (*Inocencia → Conflicto → Encarnación*) y lector de `6` capítulos canónicos.
- **Códice de los `7` Pecados Capitales y Filosofía (`#filosofia`):** explorador interactivo de *Soberbia, Avaricia, Lujuria, Ira, Gula, Envidia y Pereza* junto a los `3` pisos de la *Pirámide del Placer* (*Cerebro Reptil, Humano y Político-Social*).
- **Estudio AR «Kuchiuyízate» (`/kuchiavatar` y `#camara-avatar`):** transformación local en navegador usando cámara web (`getUserMedia`, procesamiento `100%` cliente sin subida al servidor), `6` estirpes, descarga PNG y envío a la Forja NFT.
- **Laboratorio de `90` Albures Mexicanos, Anagramas & Forja (`#laboratorio`):** repertorio buscable de albur fino sin ofensa, verificador matemático letra por letra de anagramas, forja en `<canvas>` PNG + JSON ARC-3 con `SHA-256` y Muro Comunitario en SQLite.
- **Ecosistema Multi-Cadena Verificado On-Chain (`#tokenizacion` · `api/chain_verify.php`):** auditoría RPC en vivo de **`10` registros activos** en `4` blockchains:
  - **Solana MainNet (SPL & Token-2022):** `kuchicoin` (Token-2022), `Bivoras Molin`, `VASER TOKEN`, `VASER LIPOESCULTURE TOKEN`, `Chave Guera (kuchicoin)` y `SMART GLOBAL TOKEN (GS)`.
  - **BNB Smart Chain (BEP-20):** `Kuchicoin` (`0x21b227d8085B4522805b6A6Dc838e1A8206bAa91`, `21,000,000 Kuchi`).
  - **Algorand MainNet (ASA / NFD / ARC-3):** `Panas Token` (`2970786979`), `4` dominios `.algo` (`kuchiuyas.algo`, `kuchicoin.algo`, `vaser.algo`, `vaserlipo.algo`) y `54` NFTs ARC-3.
  - **Flow MainNet (Flow EVM Chain ID `747` & Cadence REST):** verificación en vivo de bloques EVM/Cadence y conexión `wallet_addEthereumChain` (`0x2eb`).
- **Serie-Película *El Anestesiólogo* (`/pelicula`) & Jukebox (`7` Pistas):** módulos dedicados en `/en-desarrollo.php`, `5` himnos Suno AI + `2` pistas cinematográficas de *El Anestesiólogo* (`La menor · 85.5 BPM`), Cinemateca Kuchi TV (`#ocio`) y Duelo Relámpago 60s (`#duelo`).

## Estructura del Repositorio y Ecosistema Creativo

- `public/index.html`, `public/whitepaper.html`, `public/en-desarrollo.php`, `public/nft.php`, `public/kuchiavatar/`: Portal principal, White Paper, rutas limpias (`.htaccess`) y módulo AR.
- `public/api/`: Backend PHP 8.3 + SQLite (`db.php` con tablas `nft_likes`, `like_events`, `albur_wall`, `game_scores`, `dao_proposals`, `dao_votes`; `state.php`, `interact.php`, `albur_wall.php`, `score.php`, `arc3.php`, `chain_verify.php`, `supply.php`, `ecosystem_audit.php`).
- `public/data/`: Catálogos JSON (`nfts.json`, `albures.json`, `historia.json`, `filosofia.json`, `governance.json`, `multichain.json`, `tracks.json`, `videos.json`, `i18n.json`, `arc3/*.json`).
- `public/media/`: `54` retratos `.webp`, `34` voces humanas reales `.mp3`, pistas musicales `.mp3` y videos `.mp4`.
- `08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/`: Estudio **MUSA** con `6` Mesas de Especialización, *Cerebro Maestro Ariplantéater*, `4` sets análogos, `5` líneas de tiempo por escenario, `9` secuencias aéreas tipo dron, `4` stems `ffmpeg` y `8` audios hablados de MUSA (`Vindemiatrix`).
- `09_ENTORNO_TRABAJO_KUCHIUYAS/`: Cuaderno de notas creativas, partituras/auditoría de `34` voces, paquetes para Google NotebookLM, guías Flow/Grafía, calendario omnicanal Kuchi TV/YouTube, mapeo de área de trabajo y bitácora viva.
- `.agents/`: **`6`** agentes especialistas (`agente-musa-creatividad-kuchiuya` + `5` ejes cinematográficos) + **`8`** skills locales de workspace, coordinados junto al plugin global `kuchiuyas-estudio-ariplanteater-musa` (`4` líneas de orquestadores, `5` skills y `6` conectores Python a `$0` gasto API).
- `build_assets.py`, `deploy.sh`, `scripts/`: Construcción de activos, generadores locales y despliegue controlado hacia Hostinger (`hostinger-kuchiuyas`).
