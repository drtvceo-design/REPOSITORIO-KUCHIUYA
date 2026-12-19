#!/usr/bin/env python3
"""Conector 6 ($0 API): Validador de los 100 Personajes Históricos Kuchiuyas, Retratos 35mm y Guion Sprint 1."""
from __future__ import annotations

import json
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
HIST_DIR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "06_PERSONAJES_HISTORICOS_KUCHIUYAS"
HIST_JSON = HIST_DIR / "personajes_historicos_100.json"
RETRATOS_DIR = HIST_DIR / "retratos"
PUBLIC_HIST_JPG_DIR = REPO_ROOT / "public" / "media" / "historicos"
SPRINT1_MD = (
    REPO_ROOT
    / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
    / "06_ECOSISTEMA_ESPECIALIZACION_MUSA"
    / "01_GUION_FINAL"
    / "02_SPRINT1_GUION_MASTER_SCENE_CAPITULO_1_MUSA_ARIPLANTEATER.md"
)


def _norm(text: str) -> str:
    out: list[str] = []
    for ch in text.upper():
        if ch == "Ñ":
            out.append("Ñ")
            continue
        for base in unicodedata.normalize("NFD", ch):
            if unicodedata.category(base) != "Mn" and base.isalpha():
                out.append(base)
    return "".join(out)


def run_connector() -> dict[str, Any]:
    if not HIST_JSON.exists():
        return {
            "conector": "personajes_historicos_100",
            "status": "ERROR",
            "cost_usd": 0.0,
            "error": f"Falta {HIST_JSON}",
        }

    data = json.loads(HIST_JSON.read_text(encoding="utf-8"))
    personajes = data.get("personajes", [])
    anagrams_exact = sum(
        1
        for p in personajes
        if Counter(_norm(p["personaje_historico"])) == Counter(_norm(p["nombre_anagrama_exacto"]))
    )
    albures_ok = sum(1 for p in personajes if bool(str(p.get("albur_mexicano", "")).strip()))
    prompts_ok = sum(1 for p in personajes if bool(str(p.get("prompt_grafico_kuchiuya", "")).strip()))
    png_count = len(list(RETRATOS_DIR.glob("HIST-KUCHIUYA-*.png"))) if RETRATOS_DIR.exists() else 0
    jpg_count = len(list(PUBLIC_HIST_JPG_DIR.glob("HIST-KUCHIUYA-*.jpg"))) if PUBLIC_HIST_JPG_DIR.exists() else 0

    status = "OK" if (len(personajes) == 100 and anagrams_exact == 100 and albures_ok == 100) else "WARN"
    return {
        "conector": "personajes_historicos_100",
        "status": status,
        "cost_usd": 0.0,
        "total_personajes": len(personajes),
        "anagrams_exact": anagrams_exact,
        "albures_ok": albures_ok,
        "prompts_35mm_ok": prompts_ok,
        "retratos_png_locales": png_count,
        "retratos_jpg_web": jpg_count,
        "guion_sprint1_cap1_ok": SPRINT1_MD.exists(),
        "catalogo_md": str(HIST_DIR / "00_CATALOGO_100_PERSONAJES_HISTORICOS_KUCHIUYAS.md"),
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
