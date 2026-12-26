#!/usr/bin/env python3
"""Orquestador Central ($0 API): Ejecuta los 8 conectores de @flow-kuchiuyas-studio (incluyendo Suno @drtapiavargas, Codice 100 Historicos y Galeria Multimedia Acceso Rapido) y emite estado_conectores_kuchiuyas.json."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from conector_ariplanteater_nft_chain import run_connector as run_c1
from conector_drive_notebooklm_notas import run_connector as run_c4
from conector_flow_grafia_visual import run_connector as run_c3
from conector_galeria_multimedia_acceso import run_connector as run_c7
from conector_instrumentos_notas_music import run_connector as run_c2
from conector_redes_kuchitv_youtube import run_connector as run_c5
from conector_suno_drtapiavargas import run_connector as run_c8
from generar_100_personajes_historicos import build_codex, write_outputs

WORK_DIR = Path(__file__).resolve().parents[1]
STATE_JSON = WORK_DIR / "estado_conectores_kuchiuyas.json"


def run_c6_historicos() -> dict:
    recs = build_codex()
    write_outputs(recs)
    return {
        "conector": "codice_100_historicos_kuchiuyas",
        "status": "OK",
        "cost_usd": 0.0,
        "total_historicos": len(recs),
        "anagrams_math_ok": sum(1 for r in recs if r["anagram_verified_math"]),
        "canon_anatomico": "Piel humana + ojos humanos + estirpe racial humana + hocico y orejas de cerdo (35mm @flow-kuchiuyas-studio)",
        "output_json": "public/data/kuchiuyas_100_historicos.json",
        "output_md": "09_ENTORNO_TRABAJO_KUCHIUYAS/01_NOTAS_Y_DIARIO/01_CODICE_100_PERSONAJES_HISTORICOS_KUCHIUYAS.md",
    }


def sync_all() -> dict:
    results = [run_c1(), run_c2(), run_c3(), run_c4(), run_c5(), run_c6_historicos(), run_c7(), run_c8()]
    payload = {
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "version": "2.9.2",
        "total_api_spend_usd": sum(float(r.get("cost_usd", 0.0)) for r in results),
        "judicial_firewall": "ACTIVE_ZERO_MIX",
        "suno_studio": {
            "profile_url": "https://suno.com/@drtapiavargas",
            "handle": "drtapiavargas",
            "display_name": "ELEUSIS RADIO",
            "user_id": "8befce57-14df-44fd-a973-18fcd93c763c",
            "primary_music_engine": "Suno AI (@drtapiavargas) -> Google Flow/Drive/NotebookLM",
        },
        "style_studio": {
            "handle": "@flow-kuchiuyas-studio",
            "collection_id": "715aed3d-decc-4a56-8edd-7b5a17f1a66a",
            "morphological_canon": "Anthropomorphic humanoid with realistic human skin, human ethnic lineages, human eyes, porcine snout, and porcine ears (35mm live-action)",
        },
        "workspace_cloud": {
            "gemini_notebook_id": "notebooks/14f372ff-9fd1-44a0-9d90-c34eadda845b",
            "gemini_notebook_title": "FLOW KUCHIUYAS STUDIO · MUSA & ARIPLANTEATER",
            "google_drive_hub_id": "1jbN22hzWIM7zuXxFjq5vgKyLkAlGLUNc",
            "google_docs_hub_id": "1_1eLFld9RqJhyD5cu11tTA6RMNCNkbB7jD_h1hR-alY",
            "google_docs_capitulo1_id": "1PvQ1QKz9l6qK6aLGx9AJo3I6zGLEzrlluQd9PQGCGzM",
            "google_docs_youtube_playlists_id": "1dBF_MYb4yBX002HSUs2RwQTFhEWFT3RVdEQtbnLNt2c",
            "google_docs_codice_100_id": "1RDsHUgm_EL9ZUwIxPfOdQup3WgN70XH5kDXhDuEIjns",
            "google_docs_sprint1_master_scene_id": "1GTnh0Fwaq84yI-ChNCncF3FGoGcZHb_920x2TilVCaU",
            "google_tasks_prefix": "[FLOW-KUCHIUYAS]",
        },
        "conectores": results,
    }
    STATE_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Hub Central Unificado de Conectores @flow-kuchiuyas-studio ($0 API)")
    parser.add_argument("--sync-all", action="store_true", help="Ejecuta los 8 conectores en cadena y actualiza estado JSON")
    parser.parse_args()
    payload = sync_all()
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
