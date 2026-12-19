#!/usr/bin/env python3
"""Conector 1 ($0 API): Canon Ariplanteater, 54 NFTs ARC-3, Anagramas Matematicos, Multichain y DAO."""
from __future__ import annotations

import json
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "public" / "data"


def normalize_letters(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text or "")
    ascii_only = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return "".join(ch.upper() for ch in ascii_only if ch.isalpha())


def verify_anagram(a: str, b: str) -> bool:
    na, nb = normalize_letters(a), normalize_letters(b)
    return bool(na) and Counter(na) == Counter(nb)


def run_connector() -> dict[str, Any]:
    nfts = json.loads((DATA_DIR / "nfts.json").read_text(encoding="utf-8"))
    filosofia = json.loads((DATA_DIR / "filosofia.json").read_text(encoding="utf-8"))
    historia = json.loads((DATA_DIR / "historia.json").read_text(encoding="utf-8"))
    albures = json.loads((DATA_DIR / "albures.json").read_text(encoding="utf-8"))
    multichain = json.loads((DATA_DIR / "multichain.json").read_text(encoding="utf-8"))
    governance = json.loads((DATA_DIR / "governance.json").read_text(encoding="utf-8"))

    mismatches: list[str] = []
    races: Counter[str] = Counter()
    sins: Counter[str] = Counter()
    rarities: Counter[str] = Counter()

    for item in nfts:
        src = item.get("anagram_source", "")
        ana = item.get("exact_anagram", "")
        if not verify_anagram(src, ana):
            mismatches.append(f"{item.get('nft_id')}: {src} != {ana}")
        races[item.get("race_group", "Desconocido")] += 1
        sins[item.get("sin_tag", "Desconocido")] += 1
        rarities[item.get("rarity_tier", "Desconocido")] += 1

    chains: Counter[str] = Counter(entry.get("chain", "Otro") for entry in multichain)
    anagram_earth = verify_anagram("PLANETA TIERRA", "ARIPLANTEATER")

    return {
        "conector": "ariplanteater_nft_chain",
        "status": "OK" if anagram_earth and not mismatches else "WARN",
        "cost_usd": 0.0,
        "style_handle": "@flow-kuchiuyas-studio",
        "style_collection_id": "715aed3d-decc-4a56-8edd-7b5a17f1a66a",
        "anagrama_planeta_tierra_ariplanteater": anagram_earth,
        "nfts_total": len(nfts),
        "anagrams_math_ok": len(nfts) - len(mismatches),
        "anagram_mismatches": mismatches,
        "races": dict(races),
        "sins": dict(sins),
        "rarities": dict(rarities),
        "piramide_niveles": len(filosofia.get("piramide_placer", [])),
        "pecados_filosofia": len(filosofia.get("pecados", [])),
        "capitulos_historia": len(historia),
        "albures_total": len(albures),
        "multichain_registros": len(multichain),
        "chains": dict(chains),
        "roadmap_fases": len(governance.get("roadmap", [])),
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
