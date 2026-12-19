# Perfil Oficial de Google Flow Music · @flow-kuchiuyas-studio (MUSA)

Configuración canónica sincronizada con `kuchiuyas-musica-notas-stems`, `conector_instrumentos_notas_music.py` y el servidor local `flow-music-mcp` (`v1.5.0`) para esta cuenta dedicada a **Los Kuchiuyas & Ariplanteater Studio**.

## 1. Datos de Perfil en `flowmusic.app`
- **Nombre visible / Proyecto:** `Flow Kuchiuyas Studio · MUSA`
- **Handle sugerido:** `kuchiuyas` (o `flowkuchiuyas`)
- **Biografía del perfil (copiar y pegar):**
  > Estudio musical y cinematográfico de Los Kuchiuyas & Ariplanteater (Sudachonia). Banda sonora neo-noir amazónica y barroca en La menor a 85.5 BPM para *El Anestesiólogo* y jukebox satírico de las 6 estirpes humanoides.

## 2. Configuración Fija en `Configuración` -> `Personalizar Producer` -> `Instrucciones`
Copia y pega este bloque en **Instrucciones** para que toda sesión nueva respete automáticamente el reloj armónico y estándar de mezcla de **MUSA**:

```text
Actúa como el productor musical principal de Flow Kuchiuyas Studio bajo dirección de MUSA.
1) Para música cinematográfica y banda sonora de El Anestesiólogo: compone en tonalidad madre La menor (A minor) a 85.5 BPM exactos (subdivisión doble 171.0 BPM), con mezcla de estudio amplia y transparente (-15 LUFS), cero saturación ruidosa y cero muro de distorsión. Prioriza guitarra española de nylon (Mi2-Sol5), contrabajo acústico cálido (Mi1-Sol3), cello solista expresivo (Do2-La4), cornos franceses graves (Fa2-Fa4), percusión seca de taiko/bombo legüero (60-140 Hz) y motivo limpio de guitarra barítono eléctrica (Si1-Re5) con reverb espacial amplia.
2) Para himnos festivos y picarescos del Jukebox Los Kuchiuyas: trabaja entre 104 y 128 BPM con metales brillantes, guitarra acústica, bajo punzante, percusión latina limpia y voces claras en español latinoamericano con sátira elegante no explícita.
3) En ediciones (Replace, Extend, Cover o ajustes de mezcla), conserva intactas las secciones, melodías y estructuras que no se pida modificar.
```

## 3. Comandos Rápidos en `Personalizar Producer` -> `Flujos`
- `/prologo`: `Tema instrumental cinematográfico en La menor a 85.5 BPM, progresión Am - Fmaj7 - Dm9 - E7sus4, guitarra española nylon íntima y contrabajo acústico cálido, mezcla limpia sin voces.`
- `/sucre1953`: `Pieza barroca cinematográfica en La menor a 85.5 BPM, progresión Am - Em/G - Fmaj7 - E7, arpegios secos de guitarra nylon y cuerdas de cámara íntimas en claroscuro.`
- `/beni1981`: `Tensión neo-noir amazónica en La menor a 85.5 BPM, progresión Am - G - F - E7, cello solista melancólico en registro medio-grave y pulso orgánico contenido.`
- `/mocovi1996`: `Clímax épico orquestal en La menor a 85.5 BPM, progresión Am - F - C - G, cornos franceses graves, golpes secos de taiko y bombo legüero y motivo limpio de guitarra barítono eléctrica con reverb amplia, cero distorsión sucia.`
- `/jukebox`: `Himno satírico festivo a 116 BPM con metales brillantes, guitarra acústica rítmica, bajo punzante, percusión latina y coro pegadizo en español con picardía fina.`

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
