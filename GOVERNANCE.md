# Gobernanza · Consejo de Ariplanteater DAO (`2026-12-18 · v2.5`)

Este documento define el marco oficial de gobernanza comunitaria del ecosistema **Los Kuchiuyas · Ariplanteater** (sincronizado con [`public/data/governance.json`](./public/data/governance.json), [`public/whitepaper.html`](./public/whitepaper.html) y las tablas SQLite `dao_proposals` / `dao_votes` en [`public/api/db.php`](./public/api/db.php)).

---

## 1. Modelo Bicameral (50% Identidad / 50% Economía)

| Cámara | Activos Participantes | Peso | Ámbito de Decisión |
|---|---|---|---|
| **Cámara de Estirpes (Identidad)** | `54` NFTs ARC-3 (`34` con voz humana real) + NFDs Algorand (`kuchiuyas.algo`, `kuchicoin.algo`, `vaser.algo`, `vaserlipo.algo`) | **50%** | Lore canónico de Ariplanteater, admisión de personajes **Serie III**, Piloto *El Anestesiólogo*, guiones de **Kuchi TV** y curaduría del Laboratorio de Albur. |
| **Cámara Económica (Comunidad)** | `PANAS` (Algorand ASA `2970786979`), `KUCHICOIN` (Solana SPL/Token-2022 & BNB BEP-20), puente Flow EVM `747` | **50%** | Prioridades técnicas multichain, recompensas comunitarias, festivales audiovisuales y colaboraciones abiertas. |

---

## 2. Ciclo de Propuestas KIP (*Kuchiuya Improvement Proposals*)
1. **`KIP-1 · Borrador:`** Cualquier titular o colaborador de un fork redacta una propuesta técnica, cultural o multichain mediante Issue/PR (`kip/<nombre>`).
2. **`KIP-2 · Debate Público (7 días):`** Discusión abierta en GitHub, Hub Telegram (`@Kuchiuya_bot`, `@Panas_token_bot`) y verificación técnica de seguridad/cumplimiento.
3. **`KIP-3 · Votación:`** Requiere **quórum mínimo del 15%** de participación y aprobación **>= 60% ponderada** entre ambas cámaras.
4. **`KIP-4 · Ejecución y Transparencia:`** Publicación del resultado en las tablas `dao_proposals` y `dao_votes` (`kuchiuyas.sqlite`), actualización de manifiestos JSON (`nfts.json`, `governance.json`, `arc3/`) y registro público en `kuchiuyas.com/#gobernanza` coordinado por `orquestador-web-nft-blockchain-dao` bajo MUSA.

---

## 3. Cláusula Inmutable: Principio No-Ofensivo & Veto de Integridad
**Filosofía y Principio Cultural Fundacional:** *Naces minipig —cerdito adorable— y el tiempo delata lo Kuchiuya que eres y lo que dejas mostrar: tu pecado delata tu cara de Kuchiuya y tu rostro revela tu esencia.* Tener un avatar Kuchiuya se entiende como una **caricatura normal, simpática y sin nada de ofensa**, cuyo espíritu es unir el **anagrama y albur ingenioso de tu nombre con tu característica de personalidad Kuchiuya** — jamás insultar.

Ninguna propuesta KIP podrá ser ejecutada si:
- Se usa para insultar, ofender o atacar a personas reales.
- Vulnera el estándar editorial de **sátira picaresca no explícita**.
- Introduce promesas de rendimiento financiero o publicidad engañosa.
- Expone credenciales, secretos o datos privados ajenos al universo creativo.
- Debilita las cabeceras de seguridad (`HSTS`, `Permissions-Policy`, bloqueo de DB) declaradas en [`SECURITY.md`](./SECURITY.md) y [`public/.well-known/security.txt`](./public/.well-known/security.txt).

---

## 4. Verificabilidad Pública On-Chain
- **Algorand PANAS ASA (`2970786979`) & NFD (`2611660553`):** verificados vía `mainnet-idx.algonode.cloud` ([Allo.info](https://allo.info/asset/2970786979)).
- **Solana SPL & Token-2022 (6 mints):** verificados vía RPC MainNet ([Solscan](https://solscan.io/)).
- **BNB Smart Chain BEP-20 (`0x21b227d8085B4522805b6A6Dc838e1A8206bAa91`):** verificado vía `bsc-dataseed.binance.org` ([BscScan](https://bscscan.com/token/0x21b227d8085B4522805b6A6Dc838e1A8206bAa91)).
- **Flow MainNet (EVM Chain ID `747` & Cadence REST):** verificado en tiempo real en `/api/chain_verify.php` ([Flowscan](https://evm.flowscan.io)).
