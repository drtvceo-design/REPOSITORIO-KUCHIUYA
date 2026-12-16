# Dossier Oficial de Afiliación · CoinGecko, CoinMarketCap & Marketplaces NFT (`Los Kuchiuyas`)

Documento operativo con **direcciones on-chain verificadas** en `public/data/multichain.json` y endpoints técnicos desplegados en `https://kuchiuyas.com/` para tramitar la verificación e indexación oficial del ecosistema.

---

## 1. Endpoints Técnicos Exigidos (Ya Activos)
- **Total & Circulating Supply API (JSON completo):** `https://kuchiuyas.com/api/supply.php`
- **Endpoints en texto plano puro (`CoinGecko / CoinMarketCap`):**
  - `PANAS` (Algorand ASA `2970786979`):
    - Total Supply: `https://kuchiuyas.com/api/supply.php?token=panas&q=total` → `100000000`
    - Circulating Supply: `https://kuchiuyas.com/api/supply.php?token=panas&q=circulating` → `100000000`
  - `Kuchi` (BNB Smart Chain BEP-20 `0x21b227d8085B4522805b6A6Dc838e1A8206bAa91`):
    - Total Supply: `https://kuchiuyas.com/api/supply.php?token=kuchicoin-bsc&q=total` → `21000000`
    - Circulating Supply: `https://kuchiuyas.com/api/supply.php?token=kuchicoin-bsc&q=circulating` → `21000000`
  - `kuchicoin` (Solana Token-2022 `J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd`):
    - Total Supply: `https://kuchiuyas.com/api/supply.php?token=kuchicoin&q=total`
- **Acreditación y Dominios Verificados:** `https://kuchiuyas.com/.well-known/ecosystem-accreditation.json`
- **White Paper v2.0 & Gobernanza DAO:** `https://kuchiuyas.com/whitepaper.html`
- **Verificador de Contratos en Vivo:** `https://kuchiuyas.com/api/chain_verify.php`

---

## 2. Datos Verificados para Formularios de CoinGecko & CoinMarketCap

| Token | Red / Estándar | Contrato / Asset ID | Decimales | Suministro Verificado | Explorador / DEX |
|---|---|---|---|---|---|
| **Panas Token (`PANAS`)** | Algorand ASA | `2970786979` | `0` | `100,000,000` | [Allo](https://allo.info/asset/2970786979) · [Tinyman](https://app.tinyman.org/#/swap?asset_out=2970786979) |
| **Kuchicoin (`Kuchi`)** | BNB Smart Chain BEP-20 | `0x21b227d8085B4522805b6A6Dc838e1A8206bAa91` | `18` | `21,000,000` | [BscScan](https://bscscan.com/token/0x21b227d8085B4522805b6A6Dc838e1A8206bAa91) · [PancakeSwap](https://pancakeswap.finance/swap?outputCurrency=0x21b227d8085B4522805b6A6Dc838e1A8206bAa91) |
| **kuchiuyas coin (`kuchicoin`)** | Solana Token-2022 | `J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd` | `9` | `99,999.99` | [Solscan](https://solscan.io/token/J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd) · [Jupiter](https://jup.ag/tokens/J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd) |
| **Bivoras Molin (`kuchicoin`)** | Solana SPL / Metaplex | `GbSfQRUZJAN2FLi5vMVsPn8LyeJAV7dVMrvMSiuVd8wp` | `6` | `99,912.00` | [Solscan](https://solscan.io/token/GbSfQRUZJAN2FLi5vMVsPn8LyeJAV7dVMrvMSiuVd8wp) · [Jupiter](https://jup.ag/tokens/GbSfQRUZJAN2FLi5vMVsPn8LyeJAV7dVMrvMSiuVd8wp) |
| **VASER TOKEN (`VASER`)** | Solana SPL / Metaplex | `FrsW6JC2Em2iEjNyKtEmFpw5jRdjcuZ1Gbx4kAK4xX1S` | `8` | `993,997,668.72` | [Solscan](https://solscan.io/token/FrsW6JC2Em2iEjNyKtEmFpw5jRdjcuZ1Gbx4kAK4xX1S) · [Jupiter](https://jup.ag/tokens/FrsW6JC2Em2iEjNyKtEmFpw5jRdjcuZ1Gbx4kAK4xX1S) |
| **VASER LIPOESCULTURE (`LIPO`)** | Solana SPL / Metaplex | `CfgECJCqVyCe6d9XouaReA7c9nJ2oNeCGCAjN6Jn1AZh` | `6` | `952,924,742.48` | [Solscan](https://solscan.io/token/CfgECJCqVyCe6d9XouaReA7c9nJ2oNeCGCAjN6Jn1AZh) · [Jupiter](https://jup.ag/tokens/CfgECJCqVyCe6d9XouaReA7c9nJ2oNeCGCAjN6Jn1AZh) |
| **Chave Guera (`kuchicoin`)** | Solana SPL / Metaplex | `3JaHy92QMnXuaQ63toKjMQVnGFP1ttpYFBi2HfDtGEDd` | `6` | `97,950.93` | [Solscan](https://solscan.io/token/3JaHy92QMnXuaQ63toKjMQVnGFP1ttpYFBi2HfDtGEDd) · [Jupiter](https://jup.ag/tokens/3JaHy92QMnXuaQ63toKjMQVnGFP1ttpYFBi2HfDtGEDd) |
| **SMART GLOBAL TOKEN (`GS`)** | Solana Token-2022 | `A1keUDicm5qfjipjjwhabK5eQtvBKkcdWGvDXMqvbZ3w` | `9` | `998,574.09` | [Solscan](https://solscan.io/token/A1keUDicm5qfjipjjwhabK5eQtvBKkcdWGvDXMqvbZ3w) · [Jupiter](https://jup.ag/tokens/A1keUDicm5qfjipjjwhabK5eQtvBKkcdWGvDXMqvbZ3w) |

### Requisitos previos antes de pulsar "Submit" en CoinGecko / CoinMarketCap
1. **Liquidez activa y volumen orgánico en DEX:** CoinGecko y CoinMarketCap no listan tokens sin pool activo ni operaciones verificables en DEX públicos (**Tinyman** para `PANAS`, **PancakeSwap** para `Kuchi`, **Jupiter / Raydium** para `kuchicoin`). Asegura que el pool elegido tenga liquidez estable y transacciones recientes antes de enviar el ticket.
2. **Logo cuadrado (`200×200 PNG` transparente):** disponible para exportar desde `https://kuchiuyas.com/media/nfts/KUCHIUYA-NFT-022.webp` o `KUCHIUYA-NFT-038.webp`.
3. **Descripción corta oficial (para pegar en inglés en CoinGecko/CMC):**
   > *Los Kuchiuyas (Ariplanteater) is a cross-chain cultural Web3 ecosystem uniting 54 ARC-3 & Solana NFTs, mathematical name-anagrams, non-explicit picaresque satire, Suno AI music, and community governance tokens across Algorand, Solana, BNB Smart Chain, and Flow EVM (Chain ID 747).*
4. **Enlaces oficiales del formulario:**
   - Website: `https://kuchiuyas.com/`
   - Whitepaper: `https://kuchiuyas.com/whitepaper.html`
   - GitHub: `https://github.com/drtvceo-design/REPOSITORIO-KUCHIUYA`
   - Facebook: `https://www.facebook.com/kuchiuya/`
   - YouTube: `https://www.youtube.com/@KUCHIUYA`
   - Security / Accreditation: `https://kuchiuyas.com/.well-known/security.txt` · `https://kuchiuyas.com/.well-known/ecosystem-accreditation.json`

---

## 3. Marketplaces NFT y Exploradores Blockchain

### A. Algorand (`ARC-3` · 54 NFTs + NFDs)
- **NFDomains verificados:** `kuchiuyas.algo` (`2611660553`), `kuchicoin.algo` (`2609963448`), `vaser.algo` (`2614605476`), `vaserlipo.algo` (`2614552312`).
- **Metadato ARC-3 público por pieza:** `https://kuchiuyas.com/api/arc3.php?id=KUCHIUYA-NFT-000` (hasta `053` / piezas activas en `nfts.json`).
- **Fichas SEO individuales:** `https://kuchiuyas.com/nft/KUCHIUYA-NFT-000` ... `053`.
- **Dónde registrar/verificar:**
  1. **Pera Explorer / Allo.info:** vincular la cuenta creadora con `kuchiuyas.algo` y verificar el bloque de metadatos ARC-3.
  2. **Rand Gallery & Exa Market:** solicitar verificación de colección con enlace a `https://kuchiuyas.com/whitepaper.html`, `https://kuchiuyas.com/.well-known/ecosystem-accreditation.json` y cuenta creadora `kuchiuyas.algo`.

### B. Solana (`Token-2022` & `SPL / Metaplex`)
- **Solscan Token Update:** solicitar actualización de metadatos/redes sociales en Solscan para `J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd` vinculando `https://kuchiuyas.com/` y GitHub `drtvceo-design/REPOSITORIO-KUCHIUYA`.
- **Jupiter Strict / Community List:** PR en GitHub `jup-ag/token-list` aportando logo SVG/PNG, mint `J36yDUPw3VNU4bpZdYaQ19bHFur3TnxbbBQqoKxu57Cd`, y enlaces a `kuchiuyas.com/api/supply.php?token=kuchicoin`.
- **Magic Eden / Tensor:** para colección NFT en Solana, publicar la colección verificada con autoridad Metaplex (MCC / Certified Collection) apuntando a las 54 piezas y enlazar `https://kuchiuyas.com/`.

### C. BNB Smart Chain (`BEP-20`) & Flow (`EVM Chain ID 747`)
- **BscScan Token Info Update:** firmar mensaje con el `owner/deployer` del contrato `0x21b227d8085B4522805b6A6Dc838e1A8206bAa91` y adjuntar `https://kuchiuyas.com/api/supply.php?token=kuchicoin-bsc&q=total`.
- **Flow EVM (`Chain ID 747` / `0x2eb`):** RPC `https://mainnet.evm.nodes.onflow.org` · Explorador `https://evm.flowscan.io` · Cadence REST `https://rest-mainnet.onflow.org` (listo para verificación ERC-721 / `MetadataViews` del puente de los 54 NFTs).
