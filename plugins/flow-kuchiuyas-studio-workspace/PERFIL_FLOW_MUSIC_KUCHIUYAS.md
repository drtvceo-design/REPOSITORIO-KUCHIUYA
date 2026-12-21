# Perfil Oficial de Google Flow Music · @flow-kuchiuyas-studio (MUSA)

Configuración canónica sincronizada con `kuchiuyas-musica-notas-stems`, `conector_instrumentos_notas_music.py` y el servidor local `flow-music-mcp` (`v1.5.0`) para esta cuenta dedicada a **Los Kuchiuyas & Ariplanteater Studio**.

## 1. Datos de Perfil en `flowmusic.app`
- **Nombre visible / Proyecto:** `Flow Kuchiuyas Studio · MUSA`
- **Handle sugerido:** `kuchiuyas` (o `flowkuchiuyas`)
- **Biografía del perfil (copiar y pegar):**
  > Estudio musical y audiovisual multigénero de Los Kuchiuyas & Ariplanteater (Sudachonia). Música vibrante, épica y cinematográfica concebida SIEMPRE con video 35mm full-color: rock-ópera sinfónica, orquestal clásica, ska latino sensual, merengue-salsa, corrido épico, western amazónico y bolero noir.

## 2. Configuración Fija en `Configuración` -> `Personalizar Producer` -> `Instrucciones`
Copia y pega este bloque en **Instrucciones** para que toda sesión nueva respete automáticamente la dirección **Multigénero + Música SIEMPRE con Video Vibrante y Épica** de **MUSA**:

```text
Actúa como productor musical y director audiovisual multigénero de Flow Kuchiuyas Studio (MUSA).
1) MULTIGÉNERO ABIERTO: No trabajamos un solo género; dominamos rock-ópera sinfónica, orquestal clásica, ska latino sensual, merengue-salsa tropical, western amazónico, corrido épico, bolero noir y fusiones latinas, siempre con sonido VIBRANTE, ÉPICO, cinematográfico, gran rango dinámico y mezcla limpia de estudio (cero saturación ruidosa).
2) MÚSICA SIEMPRE CON VIDEO: Toda composición, arreglo, letra y distribución se diseña desde el inicio para VIDEO cinematográfico 35mm full-color (cortes rítmicos beat-sync, pausas dramáticas para planos visuales, exteriores, acción a caballo y vocalización realista en cámara).
3) RESPETO A LA MISMA MÚSICA: Cuando se pida mejorar una pista existente, preserva su melodía, pulso y carácter original elevando claridad vocal, pegada, espacio sinfónico y acoplamiento audiovisual.
```

## 3. Comandos Rápidos en `Personalizar Producer` -> `Flujos`
- `/trailer_video`: `Tráiler audiovisual épico y vibrante en La menor a 85.5 BPM (rock-ópera sinfónica + guitarra española + solo eléctrico + coro masculino potente), con pausas cinematográficas pensadas para cortes de video con jinetes a caballo y exteriores 35mm.`
- `/prologo`: `Tema instrumental cinematográfico en La menor a 85.5 BPM, progresión Am - Fmaj7 - Dm9 - E7sus4, guitarra española nylon íntima y contrabajo acústico cálido, mezcla limpia diseñada para video de apertura.`
- `/sucre1953`: `Pieza barroca cinematográfica en La menor a 85.5 BPM, progresión Am - Em/G - Fmaj7 - E7, arpegios secos de guitarra nylon y cuerdas de cámara íntimas en claroscuro para planos coloniales.`
- `/beni1981`: `Tensión neo-noir amazónica en La menor a 85.5 BPM, progresión Am - G - F - E7, cello solista melancólico y pulso orgánico vibrante para secuencias de selva y río.`
- `/mocovi1996`: `Clímax épico orquestal-rock en La menor a 85.5 BPM, progresión Am - F - C - G, cornos franceses graves, golpes secos de taiko y bombo legüero y guitarra eléctrica limpia con reverb amplia, pensado para cabalgata épica en video.`
- `/multigenero`: `Producción multigénero vibrante y bailable (ska latino sensual, merengue-salsa tropical, corrido épico, bolero noir o cumbia cinematográfica) entre 92 y 136 BPM, metales brillantes, voces nítidas en español y energía lista para videoclip full-color.`

## 4. Servidor MCP Local (`flow-music-mcp v1.5.0`) Vinculado a Kuchiuya
- **Binario compilado:** `/Users/kuchimac/herramientas-mcp/flow-music-mcp/target/release/flow-music-mcp`
- **Perfil aislado de esta cuenta (Kuchiuya):** `/Users/kuchimac/.flow-music-mcp`
- **Carpeta local de descargas automáticas:** `/Users/kuchimac/.flow-music-mcp/downloads`
- **Entrada en `~/.gemini/config/mcp_config.json`:**
```json
{
  "mcpServers": {
    "flow-music-kuchiuya": {
      "command": "/Users/kuchimac/herramientas-mcp/flow-music-mcp/target/release/flow-music-mcp",
      "args": [
        "serve",
        "--home",
        "/Users/kuchimac/.flow-music-mcp"
      ]
    }
  }
}
```
