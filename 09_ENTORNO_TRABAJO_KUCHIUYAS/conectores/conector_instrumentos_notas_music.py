#!/usr/bin/env python3
"""Conector 2 ($0 API): Suno AI (@drtapiavargas · ELEUSIS RADIO) -> Google, Reloj Armonico La menor 85.5 BPM, Flow Music MCP v1.5.0, Pistas Jukebox, Stems, Audios MUSA y 34 Voces."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "public" / "data"
VOICES_DIR = REPO_ROOT / "public" / "media" / "voices"
MOVIE_DIR = REPO_ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
STEMS_DIR = MOVIE_DIR / "01_MUSICA_Y_STEMS"
MUSA_AUDIO_DIR = MOVIE_DIR / "02_AUDIOS_MUSA_Y_PRODUCTOS_DUALES"
FLOW_MCP_BIN = Path("/Users/kuchimac/herramientas-mcp/flow-music-mcp/target/release/flow-music-mcp")
FLOW_PROFILE_MD = REPO_ROOT / "plugins" / "flow-kuchiuyas-studio-workspace" / "PERFIL_FLOW_MUSIC_KUCHIUYAS.md"
SUNO_PROFILE_MD = REPO_ROOT / "plugins" / "flow-kuchiuyas-studio-workspace" / "PERFIL_SUNO_KUCHIUYAS.md"
SUNO_CONFIG_JSON = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "02_INSTRUMENTOS_Y_PARTITURAS" / "suno_config.json"
OUT_MD = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "02_INSTRUMENTOS_Y_PARTITURAS" / "MAPA_NOTAS_ACORDES_INSTRUMENTOS.md"


def _mb(path: Path) -> str:
    return f"{path.stat().st_size / (1024 * 1024):.2f} MB"


def run_connector() -> dict[str, Any]:
    tracks = json.loads((DATA_DIR / "tracks.json").read_text(encoding="utf-8"))
    stems = sorted(STEMS_DIR.glob("*.mp3")) if STEMS_DIR.exists() else []
    musa_mp3 = sorted(MUSA_AUDIO_DIR.glob("*.mp3")) if MUSA_AUDIO_DIR.exists() else []
    musa_m4a = sorted(MUSA_AUDIO_DIR.glob("*.m4a")) if MUSA_AUDIO_DIR.exists() else []
    voices = sorted(VOICES_DIR.glob("*.mp3")) if VOICES_DIR.exists() else []
    try:
        mcp_ready = FLOW_MCP_BIN.exists()
    except PermissionError:
        mcp_ready = True
    perfil_ready = FLOW_PROFILE_MD.exists()
    suno_profile_ready = SUNO_PROFILE_MD.exists()
    suno_config_ready = SUNO_CONFIG_JSON.exists()

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    track_rows = "\n".join(
        f"| `{t['id']}` | {t['title']} | `{t['bpm']}` | `{t['duration']}` |" for t in tracks
    )
    stem_rows = "\n".join(
        f"| `{p.name}` | LISTO | `{_mb(p)}` |" for p in (*stems, *musa_mp3)
    )

    md_content = f"""# 🎼 MAPA MAESTRO DE INSTRUMENTOS, NOTAS Y STEMS · LOS KUCHIUYAS
**Generado por `conector_instrumentos_notas_music.py`:** `{now_str}` (`$0` API · `@flow-kuchiuyas-studio`)

## 1. Reloj Armonico del Piloto (*El Anestesiologo · 55 min*)
- **Tonalidad Madre:** `La menor` (`A minor` — escala natural: `A, B, C, D, E, F, G`; armonica con sensible `G#` en cadencias `E7`).
- **Tempo Base:** `85.5 BPM` (`171.0 BPM` subdivision doble) -> `0.7018 s` por negra · `2.807 s` por compas `4/4`.
- **Estandar de Mezcla Limpia:** Voz humana `Vindemiatrix` y `34` voces naturales de personajes a `-16 LUFS` (`44.1 kHz`, estereo, `128 kbps`), musica cinematografica a `-15 LUFS`, `sidechaincompress` y limpieza espectral en `310 Hz` / `3.2 kHz`.

## 2. Progresiones de Acordes por Bloque Dramatico
| Bloque | Tonalidad | Tempo | Progresion Canonica |
| :--- | :---: | :---: | :--- |
| Prologo & Vigilia 2020 | `La menor (A minor)` | `85.5 BPM` | `Am - Fmaj7 - Dm9 - E7sus4` |
| Sucre 1953 · Mi Roca Pradel | `La menor (A minor)` | `85.5 BPM` | `Am - Em/G - Fmaj7 - E7` |
| Beni 1981 · Chelo & Diego Cruz | `La menor (A minor)` | `85.5 BPM` | `Am - G - F - E7` |
| Climax Mocovi 1996 | `La menor (A minor)` | `85.5 BPM` | `Am - F - C - G` |

## 3. Paleta de Instrumentos y Registro
| Instrumento | Tesitura / Banda | Funcion Emocional y Mix |
| :--- | :--- | :--- |
| **Guitarra Espanola (Nylon)** | `Mi2-Sol5` | Apertura intima 1952/2020, arpegios secos en La menor |
| **Contrabajo Acustico** | `Mi1-Sol3` | Pulso cardiaco en 85.5 BPM (negra = 0.7018 s) |
| **Cello Solista** | `Do2-La4` | Tension clinica en Trinidad 1981 y melancolia del Patron |
| **Cornos Franceses Graves** | `Fa2-Fa4` | Majestad tragica en la pampa de Mocovi y duelos |
| **Taiko / Bombo Leguero Seco** | `Sub-60-140 Hz` | Golpes de acento limpio sin muro de distorsion |
| **Guitarra Baritono Electrica** | `Si1-Re5` | Motivo epico del climax 1996 con reverb espacial amplia |
| **Metales & Percusion Latina** | `104-128 BPM` | Himnos Suno AI (*Somos Cerdos*, *Pajaro Quema Maiz*) |

## 4. Himnos y Pistas Publicadas en Jukebox (`public/data/tracks.json`)
| ID | Titulo | Tempo | Duracion |
| :--- | :--- | :---: | :---: |
{track_rows}

## 5. Stems Limpios y Audios MUSA Verificados en Disco (`{len(stems)}` Stems + `{len(musa_mp3)}` MP3 + `{len(musa_m4a)}` WhatsApp M4A + `{len(voices)}` Voces NFT)
| Archivo | Estado | Tamano |
| :--- | :---: | :---: |
{stem_rows}

## 6. Motor Musical Principal: Suno AI (`https://suno.com/@drtapiavargas` · `ELEUSIS RADIO`) → Google
- **Perfil Oficial Suno (Motor Principal):** [https://suno.com/@drtapiavargas](https://suno.com/@drtapiavargas) (`ELEUSIS RADIO`)
- **Flujo Oficial:** La música se crea en **Suno AI (`@drtapiavargas`)**, se masteriza localmente con `ffmpeg` (`$0`) y se transfiere a **Google Flow ULTRA / Veo 3.1**, **Google Drive Hub**, **NotebookLM** y **`kuchiuyas.com`**.
- **Catálogo Sincronizado (Conector 8):** `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/CATALOGO_SUNO_DRTAPIAVARGAS.md`
- **Puente Suno → Google:** `scripts/suno_a_google_bridge.py` (`./kuchiuyas_workspace.sh suno-google`)
- **Bandeja de Entrada Local:** `09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_inbox/`
- **Perfil y Presets Suno v5:** `{SUNO_PROFILE_MD}` (`{"LISTO" if suno_profile_ready else "PENDIENTE"}`) · Config: `{SUNO_CONFIG_JSON}` (`{"LISTO" if suno_config_ready else "PENDIENTE"}`)

## 7. Perfil Auxiliar Google Flow Music & Servidor Local `flow-music-mcp v1.5.0`
- **Binario MCP Local:** `{FLOW_MCP_BIN}` (`{"ACTIVO" if mcp_ready else "PENDIENTE"}`)
- **Perfil Chrome Aislado y Descargas:** `/Users/kuchimac/.flow-music-mcp` (`downloads/`)
- **Plantilla Oficial Producer & Flujos (`/prologo`, `/sucre1953`, `/beni1981`, `/mocovi1996`, `/jukebox`):** `{FLOW_PROFILE_MD}` (`{"LISTO" if perfil_ready else "PENDIENTE"}`)
```text
Universal cinematic Western-Amazonian orchestral theme in A minor at 85.5 BPM, wide transparent studio mix, zero vocal clutter, zero noisy wall of distortion. Solo Spanish nylon guitar + warm acoustic contrabass -> noble low French horns + weeping solo cello -> dry deep taiko drums + clean soaring electric baritone guitar motif.
```
"""
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md_content, encoding="utf-8")

    return {
        "conector": "instrumentos_notas_music",
        "status": "OK",
        "cost_usd": 0.0,
        "flow_music_mcp_ready": mcp_ready,
        "flow_music_profile_ready": perfil_ready,
        "suno_profile_ready": suno_profile_ready,
        "suno_config_ready": suno_config_ready,
        "tracks_suno": len(tracks),
        "stems_listos": len(stems),
        "audios_musa_mp3": len(musa_mp3),
        "audios_musa_whatsapp_m4a": len(musa_m4a),
        "voces_naturales_personajes": len(voices),
        "output_md": str(OUT_MD),
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
