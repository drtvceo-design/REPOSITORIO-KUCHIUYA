# Los Kuchiuyas · Plataforma Interactiva Multi-Cadena (`kuchiuyas.com`)

Plataforma web dinámica e interactiva de arte digital, sátira picaresca no explícita, albur mexicano fino, filosofía porcina (*Ariplanteater*) y tokenización multi-cadena desplegada en producción en **https://kuchiuyas.com/**.

## Módulos Principales

- **Galería de 72 NFTs ARC-3 & Solana SPL (`KUCHIUYA-NFT-000` – `071`):** retratos WebP optimizados, **anagramas matemáticos exactos verificados**, albur mexicano fino, psicología de la *Pirámide del Placer*, filosofía de Ariplanteater, 21 clips FullHD 1080p, 22 locuciones neuronales y descarga individual JSON ARC-3.
- **Historia & Crónicas de Ariplanteater (`#historia`):** línea de tiempo interactiva de las *Tres Edades* (*Inocencia → Conflicto → Encarnación*) y lector de 6 capítulos canónicos.
- **Códice de los 7 Pecados Capitales y Filosofía (`#filosofia`):** explorador interactivo de *Soberbia, Avaricia, Lujuria, Ira, Gula, Envidia y Pereza* junto a los 3 niveles de la *Pirámide del Placer* (*Cerebro Reptil, Humano y Político-Social*), enlazado directamente al filtrado de galería.
- **Estudio AR «Kuchiuyízate» (`#camara-avatar`):** transformación local en navegador usando cámara web (`getUserMedia`) o foto subida, 6 estirpes, filtros artísticos, accesorios, descarga PNG `720×720` y envío directo a la Forja NFT.
- **Laboratorio de Albur Mexicano (50+), Anagramas & Forja (`#laboratorio`):** repertorio buscable de 50 albures finos, calambures y nombres estilo Tepito con *Contralbur* revelable; verificador matemático letra por letra de anagramas; forja en `<canvas>` de tarjeta PNG + JSON ARC-3 con `SHA-256`; y Muro Comunitario persistido en SQLite.
- **Ecosistema Multi-Cadena Verificado On-Chain (`#tokenizacion`):** consulta RPC en vivo (`api/chain_verify.php`) de **10 activos** en 4 blockchains reales:
  - **Solana MainNet (SPL & Token-2022):** `kuchiuyas coin`, `Bivoras Molin`, `VASER TOKEN`, `VASER LIPOESCULTURE TOKEN`, `Chave Guera (kuchicoin)` y `SMART GLOBAL TOKEN (GS)`.
  - **BNB Smart Chain (BEP-20):** `Kuchicoin` (`0x21b227d8085B4522805b6A6Dc838e1A8206bAa91`) con botón `wallet_watchAsset` para MetaMask.
  - **Algorand MainNet (ASA / NFD / ARC-3):** `Panas Token` (`2970786979`) y dominios `.algo` verificados.
  - **Flow MainNet (Flow EVM Chain ID `747` & Cadence REST):** verificación en vivo de bloques EVM/Cadence, conexión `wallet_addEthereumChain` (`0x2eb`) y simulador multi-cadena.
- **Colección de NFT de Impacto (`#impacto` · `@KUCHIUYA`):** calculadora educativa interactiva de anatocismo vs. interés simple, guía ciudadana en 3 pasos y directorio oficial del ecosistema.
- **Jukebox Suno AI, Cinemateca KuchiTV (`#ocio`) y Duelo Relámpago 60s (`#duelo`).**

## Estructura del Repositorio

- `public/index.html`, `public/assets/css/styles.css`, `public/assets/js/app.js`: Frontend interactivo.
- `public/api/`: Backend PHP 8.3 + SQLite (`db.php`, `state.php`, `interact.php`, `albur_wall.php`, `score.php`, `arc3.php`, `chain_verify.php`).
- `public/data/`: Catálogos JSON (`nfts.json`, `albures.json`, `historia.json`, `filosofia.json`, `multichain.json`, `tracks.json`, `arc3/*.json`).
- `public/media/`: Retratos WebP, pistas MP3 Suno AI, voces neuronales y tráiler MP4.
- `build_assets.py`, `deploy.sh`, `kuchiuyas_hostinger_bridge.sh`: Scripts de construcción de activos y despliegue seguro hacia Hostinger.
