---
name: kuchiuyas-personajes-historicos-100
description: Gestiona y audita el catálogo maestro de los 100 personajes históricos en versión Kuchiuya (HIST-KUCHIUYA-001 a 100), verificando matemáticamente 100/100 anagramas exactos, albur mexicano fino no explícito, estirpes humanas realistas con piel y ojos humanos + hocico y orejas de cerdo (35mm @flow-kuchiuyas-studio), retratos fotorealistas generados y el Guion Sprint 1 Capítulo 1 de MUSA. Usese al consultar, ampliar, ilustrar o validar personajes históricos de Ariplantéater.
---

# kuchiuyas-personajes-historicos-100

Custodia la colección de **`100` personajes históricos en versión Kuchiuya** (`HIST-KUCHIUYA-001` a `HIST-KUCHIUYA-100`), sus anagramas matemáticos exactos, albures mexicanos finos y prompts/retratos fotorrealistas `35mm`.

## Estándar Morfológico y Cultural Inmutable

1. **Anatomía realista por estirpe:** Cerdos humanoides con anatomía humana bípeda, **piel humana realista fiel a su estirpe racial histórica**, **ojos humanos expresivos**, y **hocico y orejas de cerdo integrados con naturalidad fotográfica `35mm`** (nunca caricatura burda ni máscara).
2. **Anagrama Exacto (`100/100`):** Cada `nombre_anagrama_exacto` cumple `Counter(norm(personaje_historico)) == Counter(norm(nombre_anagrama_exacto))` (sin espacios ni tildes, conservando `Ñ`).
3. **Albur Mexicano Fino:** Doble sentido ingenioso, picaresco y **no explícito** ligado al oficio o legado histórico del personaje; cero ofensas contra personas reales vivas y aislamiento judicial total (`ACTIVE_ZERO_MIX`).

## Archivos y Rutas Canónicas

- **Generador y validador (`100/100`):** `scripts/generar_100_personajes_historicos_kuchiuyas.py`
- **Catálogo Markdown:** `09_ENTORNO_TRABAJO_KUCHIUYAS/06_PERSONAJES_HISTORICOS_KUCHIUYAS/00_CATALOGO_100_PERSONAJES_HISTORICOS_KUCHIUYAS.md`
- **JSON local y web:** `09_ENTORNO_TRABAJO_KUCHIUYAS/06_PERSONAJES_HISTORICOS_KUCHIUYAS/personajes_historicos_100.json` y `public/data/personajes_historicos_100.json`
- **Retratos generados:** `09_ENTORNO_TRABAJO_KUCHIUYAS/06_PERSONAJES_HISTORICOS_KUCHIUYAS/retratos/HIST-KUCHIUYA-XXX.png` y `public/media/historicos/HIST-KUCHIUYA-XXX.jpg`
- **Conector `$0` API:** `09_ENTORNO_TRABAJO_KUCHIUYAS/conectores/conector_personajes_historicos_100.py`
- **Guion Sprint 1 Cap. 1 (MUSA):** `08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO/06_ECOSISTEMA_ESPECIALIZACION_MUSA/01_GUION_FINAL/02_SPRINT1_GUION_MASTER_SCENE_CAPITULO_1_MUSA_ARIPLANTEATER.md`

## Flujo de Trabajo

1. Ejecuta `python3 scripts/generar_100_personajes_historicos_kuchiuyas.py` tras cualquier edición o nuevo retrato para regenerar los JSON y la tabla Markdown.
2. Verifica con `python3 09_ENTORNO_TRABAJO_KUCHIUYAS/conectores/conector_personajes_historicos_100.py` o `hub_conectores_kuchiuyas.py --sync-all` que `anagrams_exact: 100`, `albures_ok: 100` y `cost_usd: 0.0`.
3. Al generar nuevos retratos con `image-generator` (Nano Banana) o Google Flow ULTRA (`$0` API), exige siempre en el prompt piel humana realista de su linaje, ojos humanos expresivos y hocico/orejas porcinas integradas en claroscuro barroco oro y obsidiana.
