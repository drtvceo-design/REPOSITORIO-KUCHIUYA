---
name: kuchiuyas-omnicanal-kuchitv-hostinger
description: Orquesta el lanzamiento y distribucion omnicanal en 4 verticales IA y 4 olas hacia Kuchi TV (Facebook 55K+ facebook.com/kuchiuya/), YouTube (@KUCHIUYA y @ECONOMIAPANACEA), cronicas WordPress en porno.kuchiuyas.com (via ssh hostinger-kuchiuyas y wp-cli), bots de Telegram (@Kuchiuya_bot, @DRAQUILES_bot) y el portal web kuchiuyas.com. Usese al planificar publicaciones, preparar guiones de Kuchi TV Enero 2027, auditar canales o validar pre-despliegue Hostinger.
---

# kuchiuyas-omnicanal-kuchitv-hostinger

Coordina la parrilla editorial, los formatos nativos de alto alcance y la verificacion tecnica pre-despliegue en los 6 canales oficiales del ecosistema **Los Kuchiuyas**, bajo conduccion de **MUSA** y el trio satirico de **Kuchi TV**.

## When to Use

- Al redactar capsulas, guiones o copys nativos para **Kuchi TV** (`https://www.facebook.com/kuchiuya/`, `55K+` seguidores) protagonizados por **Dr. Agapito Velez Ovando (`NFT-036`)**, **Gral. Aquiles Baeza Parada (`NFT-035`)** y **Dr. Aquiles Castro Vergara (`NFT-034`)**.
- Al estructurar lanzamientos en las 4 verticales IA: (1) Historias cortas `9:16`, (2) Novelas y cronicas en `porno.kuchiuyas.com`, (3) Peliculas `16:9` (*El Anestesiologo* Piloto 55 min en `@KUCHIUYA`), y (4) Series episodicas Temporada 1 + DAO Web3.
- Al preparar articulos para `porno.kuchiuyas.com` via `ssh hostinger-kuchiuyas` + `wp-cli` o auditar `public/` antes de autorizar `deploy.sh`.

## Steps

### 1. Aplicar Reglas Editoriales y Algoritmo de Maximo Alcance por Canal

1. **Kuchi TV (`facebook.com/kuchiuya/`):**
   - Sube siempre video nativo `9:16` (Reels) o `16:9` y galerias nativas; **cero enlaces salientes** en el cuerpo del post para no penalizar alcance organico y **cero texto crudo de prompts IA**.
   - Linea editorial segura (Enero 2027): investigacion ciudadana sobre documentos publicos verificables de interes general con derecho a replica (cero emboscadas y cero expedientes propios en tramite) combinada con conduccion satirica en estudio.
2. **YouTube (`@KUCHIUYA` y `@ECONOMIAPANACEA`):**
   - `@KUCHIUYA`: estrenos `16:9` Full HD de videoclips Suno AI, trailer oficial, Piloto 55 min de *El Anestesiologo* y Shorts educativos.
   - `@ECONOMIAPANACEA`: analisis de economia libertaria, critica satirica al *Chanchofiat*/anatocismo y arquitectura multichain Algorand/Solana/BNB/Flow.
3. **Cronicas Literarias (`porno.kuchiuyas.com`):**
   - Administra exclusivamente por terminal mediante `ssh hostinger-kuchiuyas` y `wp-cli` para publicar capitulos de *Cronicas de Sudachonia* y ensayos filosoficos del Dr. Aquiles Castro Vergara.
4. **Telegram (`@Kuchiuya_bot` y `@DRAQUILES_bot`):**
   - Canaliza debates de propuestas `KIP-2`, avisos de estrenos y duelos de albur fino.

### 2. Validar Pre-Despliegue Web (`kuchiuyas.com`) sin Auto-Deploy

1. Antes de cualquier publicacion en `kuchiuyas.com`, verifica integridad de `public/index.html`, `public/whitepaper.html`, `public/data/*.json`, cabeceras de seguridad (`HSTS`, `Permissions-Policy: camera=(self)`, `/.well-known/security.txt`) y `generate_sitemap.py`.
2. Ejecuta `python3 conectores/hub_conectores_kuchiuyas.py --sync-all` en `09_ENTORNO_TRABAJO_KUCHIUYAS` para confirmar que los 5 conectores reportan `status: "OK"` y `total_api_spend_usd: 0.0` en `estado_conectores_kuchiuyas.json`.
3. Presenta el resumen listo al usuario y espera su autorizacion explicita antes de correr `./deploy.sh` o comandos remotos en Hostinger.

## Gotchas

- **Prohibido auto-ejecutar `./deploy.sh` o `git push`:** Toda subida a produccion en Hostinger o publicacion remota en WordPress requiere confirmacion expresa del usuario.
- **Cero secretos en frontend o repositorios:** Verifica que ningun archivo HTML, JS, PHP versionado o JSON en `public/` contenga tokens, claves SSH o credenciales de bases de datos.
