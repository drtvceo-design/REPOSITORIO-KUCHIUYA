#!/usr/bin/env python3
"""Conector 3 ($0 API): Grafia Visual @flow-kuchiuyas-studio, Storyboards y Cola Google Flow ULTRA."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
NFTS_MEDIA_DIR = REPO_ROOT / "public" / "media" / "nfts"
VIDEOS_MEDIA_DIR = REPO_ROOT / "public" / "media" / "videos"
KITS_DIR = REPO_ROOT / "07_KITS_CRECIMIENTO"
QUEUE_FILE = REPO_ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "03_COLA_SEGUNDO_PLANO_FLOW_Y_GEMINI" / "cola_piloto_55min.json"
OUT_MD = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "04_GRAFIA_Y_STORYBOARDS" / "GUIA_GRAFIA_Y_COLA_FLOW.md"


def _count_json_items(path: Path) -> int:
    if not path.exists():
        return 0
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        for key in ("shots", "clips", "scenes", "items", "planos"):
            if isinstance(data.get(key), list):
                return len(data[key])
    return 0


def run_connector() -> dict[str, Any]:
    webp_count = len(list(NFTS_MEDIA_DIR.glob("*.webp"))) if NFTS_MEDIA_DIR.exists() else 0
    videos_json = json.loads((REPO_ROOT / "public" / "data" / "videos.json").read_text(encoding="utf-8"))
    mp4_total_disk = len(list(VIDEOS_MEDIA_DIR.glob("*.mp4"))) if VIDEOS_MEDIA_DIR.exists() else 0
    planos_chelo = _count_json_items(KITS_DIR / "timeline_trailer_chelo_vargo.json")
    planos_dance = _count_json_items(KITS_DIR / "timeline_spanish_dance_kuchiuya.json")
    cola_jobs = _count_json_items(QUEUE_FILE)

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    md_content = f"""# 🎨 GUIA DE GRAFIA VISUAL, @flow-kuchiuyas-studio & GOOGLE FLOW ULTRA
**Generado por `conector_flow_grafia_visual.py`:** `{now_str}` (`$0` API)

## 1. Estilo Oficial Conectado (`@flow-kuchiuyas-studio`)
- **Handle en Gemini:** `@flow-kuchiuyas-studio` (`collection_id: 715aed3d-decc-4a56-8edd-7b5a17f1a66a`).
- **Paleta Oficial:** Obsidiana `#0B080D` · Oro Barroco `#F2B84B` · Crema Pergamino `#F8F1E4` · Carmesi Dramatico `#A8202A` · Esmeralda Tecnico `#2ED19E`.
- **Tipografias del Kit:** `Cinzel` (`700` Heading) y `Plus Jakarta Sans` (`400` Body).
- **Formatos de Salida:** `16:9` (`1920x1080`, YouTube `@KUCHIUYA` y Serie-Pelicula) · `9:16` (`1080x1920`, Kuchi TV Reels & Shorts) · `1:1` (`1080x1080`, portadas ARC-3).
- **Regla Anatomica Inflexible:** Cerdos y jabalies humanoides bipedos erguidos con manos de `5` dedos y cabeza porcina fotorrealista `35mm`; prohibido cuadrupedos, rostros humanos sin hocico o parecido a personas reales vivas.

## 2. Protocolo Seguro en Google Flow ULTRA (`drignaciodelatv@gmail.com`)
- **Salidas por clic:** `1` sola variacion por envio.
- **Pausa anti-bloqueo:** `60-120` segundos entre envios.
- **Candado de gasto:** Ejecutar unicamente bajo instruccion directa del usuario (`$0` API automatica).

## 3. Inventario Visual y Colas de Produccion Verificadas
- **Retratos NFT `.webp` en `public/media/nfts/`:** `{webp_count}` archivos
- **Videos `.mp4` en catalogo `videos.json` / en disco:** `{len(videos_json)}` catalogo (`{mp4_total_disk}` archivos `.mp4` en `public/media/videos/`)
- **Timeline Trailer *Chelo Vargo* (`timeline_trailer_chelo_vargo.json`):** `{planos_chelo}` planos
- **Timeline *Spanish Dance Kuchiuya* (`timeline_spanish_dance_kuchiuya.json`):** `{planos_dance}` planos
- **Cola en Segundo Plano del Piloto `55 min` (`cola_piloto_55min.json`):** `{cola_jobs}` trabajos en espera
"""
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md_content, encoding="utf-8")

    return {
        "conector": "flow_grafia_visual",
        "status": "OK",
        "cost_usd": 0.0,
        "style_handle": "@flow-kuchiuyas-studio",
        "webp_nfts": webp_count,
        "mp4_catalogo": len(videos_json),
        "mp4_disco_total": mp4_total_disk,
        "planos_trailer_chelo": planos_chelo,
        "planos_spanish_dance": planos_dance,
        "trabajos_cola_piloto": cola_jobs,
        "output_md": str(OUT_MD),
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
