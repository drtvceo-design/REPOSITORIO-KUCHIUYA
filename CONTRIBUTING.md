# Guía de Contribución & Forks · Los Kuchiuyas (`REPOSITORIO-KUCHIUYA`)

¡Bienvenido al repositorio oficial de **Los Kuchiuyas · Ariplanteater** (`https://kuchiuyas.com/`)!  
Este proyecto impulsa un ecosistema cultural, satírico, audiovisual y multichain abierto a la comunidad mediante **forks**, **Pull Requests** y propuestas **KIP** ante el Consejo de Ariplanteater DAO.

---

## 1. Cómo hacer tu Fork y colaborar paso a paso
1. **Haz Fork** en GitHub desde [`drtvceo-design/REPOSITORIO-KUCHIUYA`](https://github.com/drtvceo-design/REPOSITORIO-KUCHIUYA).
2. **Clona tu fork** en local y crea una rama temática limpia:
   - `feat/<funcion>`: mejoras en el portal web, reproductor Suno/Flow o laboratorio AR.
   - `lore/<personaje>`: nuevas propuestas de personajes para la **Serie III** o crónicas de Ariplanteater.
   - `i18n/<idioma>`: traducciones en `public/data/i18n.json` (`es`, `en`, `fr`, `pt`, `zh`, `qu` u otros idiomas).
   - `kip/<numero>`: propuestas de gobernanza para el **Consejo de Ariplanteater DAO**.
3. **Valida localmente** antes de abrir tu Pull Request:
   ```bash
   node --check public/assets/js/app.js
   php -l public/api/chain_verify.php
   php -l public/api/ecosystem_audit.php
   ```
4. **Abre un Pull Request** hacia `main` explicando el cambio, capturas si hay UI nueva y enlace a las pruebas realizadas.

---

## 2. Principio Fundacional Kuchiuya & Checklist de PR
**Filosofía Fundacional:** *Naces minipig, cerdito adorable, y el tiempo delata lo Kuchiuya que eres y lo que dejas mostrar: tu pecado delata tu cara de Kuchiuya y tu rostro revela tu esencia.* Tener un avatar Kuchiuya **no tiene el propósito de insultar ni ofender**; se concibe como una **caricatura artística normal, amigable y festiva**, basada en crear el **anagrama + albur ingenioso de tu nombre junto con tu característica de personalidad Kuchiuya**.

Todo PR o fork oficial integrado al repositorio debe cumplir sin excepción:
- **100% Cerdos y Jabalíes Humanoides Bípedos:** no se aceptan animales cuadrúpedos ni rostros puramente humanos en la colección canónica ARC-3.
- **Anagrama + Personalidad Sin Ofensa:** cada personaje nuevo debe incluir su anagrama comprobado letra por letra (`public/data/nfts.json` y `public/data/arc3/`) y reflejar un rasgo de personalidad Kuchiuya con humor cordial, nunca un ataque o insulto.
- **Sátira Picaresca No Explícita:** albur mexicano ingenioso y crítica social/financiera sin contenido sexual explícito ni discurso de odio.
- **Cero Promesas Financieras:** todo token o NFT descrito en la plataforma es exclusivamente de uso cultural y comunitario (*non-security*).
- **Cero Secretos ni Datos Privados:** jamás incluir claves de API, tokens, contraseñas, bases `.sqlite` ni datos ajenos privados en commits.

---

## 3. Áreas Abiertas para Crecimiento Comunitario
- **Serie III de NFTs ARC-3 / Flow EVM 747:** diseño de nuevas estirpes manteniendo fidelidad anatómica ([`PROMPT_MAESTRO_UNIFICADO_KUCHIUYAS.md`](./PROMPT_MAESTRO_UNIFICADO_KUCHIUYAS.md)).
- **Kuchi TV & Flow Music / Suno AI:** guiones satíricos, pistas musicales originales (`16:9` YouTube `@KUCHIUYA` y `9:16` Facebook Kuchi TV).
- **Adaptadores Multichain & Verificadores:** lectura transparente de activos en Algorand, Solana, BNB Smart Chain y Flow MainNet (`Chain ID 747`).
