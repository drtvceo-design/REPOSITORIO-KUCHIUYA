#!/usr/bin/env python3
"""Conector 5 ($0 API): Centro Omnicanal Kuchi TV (55K+), Playlists YouTube @KUCHIUYA, WordPress Hostinger y Redes."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "public" / "data"
KITS_DIR = REPO_ROOT / "07_KITS_CRECIMIENTO"
CAL_DIR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "05_CALENDARIO_KUCHITV_YOUTUBE_REDES"
PLAYLISTS_JSON = CAL_DIR / "youtube_kuchiuya_playlists.json"
OUT_MD = CAL_DIR / "CENTRO_OMNICANAL_KUCHITV_YOUTUBE.md"


def run_connector() -> dict[str, Any]:
    videos = json.loads((DATA_DIR / "videos.json").read_text(encoding="utf-8"))
    tracks = json.loads((DATA_DIR / "tracks.json").read_text(encoding="utf-8"))
    podcasts_path = DATA_DIR / "podcasts.json"
    podcasts = json.loads(podcasts_path.read_text(encoding="utf-8")) if podcasts_path.exists() else []
    podcast_rss_ok = (REPO_ROOT / "public" / "podcast.xml").exists()
    feed_rss_ok = (REPO_ROOT / "public" / "feed.xml").exists()
    yt_data = json.loads(PLAYLISTS_JSON.read_text(encoding="utf-8")) if PLAYLISTS_JSON.exists() else {}
    reel_ok = (KITS_DIR / "REEL_9x16_KUCHITV_SOMOS_CERDOS_PROMO.mp4").exists()
    batch_ok = (KITS_DIR / "KUCHITV_BATCH_FLOW_PROMPTS_ENERO2027.md").exists()

    target_playlists = yt_data.get("target_playlists_architecture", [])
    active_playlists = yt_data.get("active_public_playlists", [])
    indexed_yt_videos = len({vid for pl in target_playlists for vid in pl.get("existing_video_ids", [])})

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    video_rows = "\n".join(
        f"| `{v['id']}` | {v['title']} | `{v['duration']}` | `{v['video_url']}` |" for v in videos
    )
    pl_rows = "\n".join(
        f"| `{pl['code']}` | **{pl['title']}** | `{len(pl.get('existing_video_ids', []))}` videos actuales | `{pl.get('playlist_id', 'Crear en YouTube Studio')}` |"
        for pl in target_playlists
    )

    md_content = f"""# 📡 CENTRO OMNICANAL: KUCHI TV (`55K+`), YOUTUBE `@KUCHIUYA` PLAYLISTS & REDES (`@flow-kuchiuyas-studio`)
**Generado por `conector_redes_kuchitv_youtube.py`:** `{now_str}` (`$0` API · Cero auto-despliegue)

## 1. Mapa de Canales Oficiales
| Canal | Destino | Formato Prioritario | Regla Editorial / Tecnica |
| :--- | :--- | :--- | :--- |
| **Kuchi TV (Facebook 55K+)** | `facebook.com/kuchiuya/` | `9:16 Reels / 16:9 nativo` | Mesa editorial: Dr. Agapito (036), Gral. Aquiles (035), Dr. Castro (034); video nativo con `@flow-kuchiuyas-studio` sin links salientes |
| **YouTube @KUCHIUYA** | `youtube.com/@KUCHIUYA/playlists` | `6 Playlists 16:9 + Shorts` | Canal `UC9gM7kV8JNR4As6a_ifoY1A` (*EL KUCHIUYA QUE TE DEFIENDE DE LOS BANCOS*): `{indexed_yt_videos}` videos propios organizados en `6` listas |
| **YouTube @ECONOMIAPANACEA** | `youtube.com/@ECONOMIAPANACEA` | `16:9` | Economia libertaria, Blockchain Algorand/Solana/Flow y critica satirica al Chanchofiat |
| **Web Oficial & White Paper** | `kuchiuyas.com` | `Web / ARC-3 / AR` | Portal interactivo 54 NFTs, camara local `/kuchiavatar` y `/whitepaper.html` |
| **Cronicas Literarias** | `porno.kuchiuyas.com` | `WordPress Hostinger` | Solo via `ssh hostinger-kuchiuyas` + `wp-cli` (prohibido auto-deploy) |
| **Telegram Bots** | `@Kuchiuya_bot` / `@DRAQUILES_bot` | `Canal / Bot` | Comunidad, propuestas KIP-2 y alertas de estrenos |

## 2. Arquitectura de 6 Playlists en YouTube `@KUCHIUYA` (`UC9gM7kV8JNR4As6a_ifoY1A`)
| Codigo | Playlist Oficial | Videos Propios Mapeados | ID / Estado en YouTube |
| :--- | :--- | :---: | :--- |
{pl_rows}

## 3. Videos Publicados en Portal Web (`public/data/videos.json`)
| ID | Titulo | Duracion | Ruta Web |
| :--- | :--- | :---: | :--- |
{video_rows}

## 4. Kit de Lanzamiento y Piezas Listas (`07_KITS_CRECIMIENTO/`)
- **Podcast RSS (`/podcast.xml`) & Feed (`/feed.xml`):** `{'ACTIVO' if podcast_rss_ok else 'PENDIENTE'}` / `{'ACTIVO' if feed_rss_ok else 'PENDIENTE'}` (`{len(podcasts)}` episodios)
- **Batch Prompts Kuchi TV (Enero 2027):** `{'PRESENTE' if batch_ok else 'PENDIENTE'}` (`KUCHITV_BATCH_FLOW_PROMPTS_ENERO2027.md`)
- **Reel `9:16` Promocional (*Somos Cerdos*):** `{'PRESENTE' if reel_ok else 'PENDIENTE'}` (`REEL_9x16_KUCHITV_SOMOS_CERDOS_PROMO.mp4`)
- **Pistas Jukebox listas para Shorts/Reels:** `{len(tracks)}`
"""
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md_content, encoding="utf-8")

    return {
        "conector": "redes_kuchitv_youtube",
        "status": "OK",
        "cost_usd": 0.0,
        "canales_activos": 6,
        "youtube_channel_id": "UC9gM7kV8JNR4As6a_ifoY1A",
        "youtube_active_public_playlists": len(active_playlists),
        "youtube_target_playlists": len(target_playlists),
        "youtube_videos_auditados": indexed_yt_videos,
        "videos_catalogo_web": len(videos),
        "tracks_catalogo": len(tracks),
        "podcasts_catalogo": len(podcasts),
        "podcast_rss_ok": podcast_rss_ok,
        "feed_rss_ok": feed_rss_ok,
        "reel_9x16_listo": reel_ok,
        "batch_enero2027_listo": batch_ok,
        "output_md": str(OUT_MD),
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
