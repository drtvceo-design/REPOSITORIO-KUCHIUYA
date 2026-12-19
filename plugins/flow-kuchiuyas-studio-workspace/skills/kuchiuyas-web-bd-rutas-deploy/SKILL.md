---
name: kuchiuyas-web-bd-rutas-deploy
description: Gestiona el portal web kuchiuyas.com, la base de datos SQLite en public/api/db.php (tablas nft_likes, albur_wall, game_scores, dao_proposals, dao_votes), parches PHP/HTML, rutas limpias en .htaccess, sitemap.xml, ecosistema/.well-known y el despliegue controlado hacia Hostinger mediante deploy.sh sin tocar jamás apple-technology.com ni expedientes externos.
---

# kuchiuyas-web-bd-rutas-deploy

Completa las skills del entorno `.agents/skills/` encargándose de la infraestructura web, rutas HTTP, base de datos SQLite y verificación pre-despliegue de `kuchiuyas.com`.

## Cuándo usarla
- Al modificar `public/api/db.php` o endpoints PHP (`state.php`, `interact.php`, `chain_verify.php`, `supply.php`, `ecosystem_audit.php`).
- Al agregar rutas o módulos en `public/.htaccess`, `public/en-desarrollo.php`, `public/whitepaper.html` o `public/sitemap.xml`.
- Al validar sintaxis (`php -l`, `python3 -m json.tool`) antes de ejecutar `./deploy.sh` hacia `hostinger-kuchiuyas`.

## Reglas obligatorias
1. **Validación previa:** Correr siempre `php -l` sobre archivos PHP editados y `python3 -m json.tool` sobre JSONs en `public/data/` y `public/.well-known/`.
2. **Integridad de BD en Producción:** `deploy.sh` nunca sobreescribe `public/data/kuchiuyas.sqlite*`; las migraciones en `public/api/db.php` deben usar `CREATE TABLE IF NOT EXISTS` e `INSERT OR IGNORE`.
3. **Cero mezcla y cero despliegue no autorizado:** Prohibido mezclar archivos privados o jurídicos, y prohibido modificar `apple-technology.com`. Ejecutar `./deploy.sh` o `git push` solo con autorización expresa del usuario.
