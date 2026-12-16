#!/usr/bin/env python3
"""Background multi-account Gemini API + Flow queue orchestrator (ZERO secret leakage)."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO_DIR = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
QUEUE_DIR = STUDIO_DIR / "03_COLA_SEGUNDO_PLANO_FLOW_Y_GEMINI"
STATUS_JSON = QUEUE_DIR / "estado_cuentas_flow_y_gemini.json"
QUEUE_JSON = QUEUE_DIR / "cola_piloto_55min.json"
OUT_ASSETS_DIR = QUEUE_DIR / "salidas_segundo_plano"

KEY_ENV = Path.home() / ".config" / "gemini-api" / "key.env"
EXTRA_ENV = Path.home() / ".config" / "gemini-api" / "claves_extra.env"
GEMINI_API_BIN = Path("/Users/kuchimac/.local/bin/gemini-api")

MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=100"


def _parse_env_file(path: Path) -> dict[str, str]:
    """Parse KEY=VAL or export KEY=VAL lines purely in-memory."""
    result: dict[str, str] = {}
    if not path.is_file():
        return result
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v:
            result[k] = v
    return result


def load_account_slots() -> list[dict]:
    """Load the 4 Gemini API slots in memory without exposing key values."""
    main_env = _parse_env_file(KEY_ENV)
    extra_env = _parse_env_file(EXTRA_ENV)

    specs = [
        ("Cuenta 1 · Principal", "GEMINI_API_KEY", main_env.get("GEMINI_API_KEY", "")),
        ("Cuenta 2 · Extra", "GEMINI_API_KEY_CUENTA2", extra_env.get("GEMINI_API_KEY_CUENTA2", "")),
        ("Cuenta 3 · Extra", "GEMINI_API_KEY_CUENTA3", extra_env.get("GEMINI_API_KEY_CUENTA3", "")),
        ("Cuenta 4 · Extra", "GEMINI_API_KEY_CUENTA4", extra_env.get("GEMINI_API_KEY_CUENTA4", "")),
    ]
    slots = []
    for idx, (label, var_name, key_val) in enumerate(specs, 1):
        slots.append({
            "slot": idx,
            "label": label,
            "env_var": var_name,
            "configured": bool(key_val),
            "_secret": key_val,
        })
    return slots


def check_gemini_slots(slots: list[dict]) -> list[dict]:
    """Run read-only $0 GET /v1beta/models check across all 4 slots (ZERO secrets stored)."""
    results = []
    for s in slots:
        entry = {
            "slot": s["slot"],
            "label": s["label"],
            "env_var": s["env_var"],
            "configured": s["configured"],
            "status": "NO_CONFIGURADA",
            "http_status": 0,
            "model_count": 0,
            "has_tts": False,
            "has_image": False,
            "has_video_veo": False,
            "has_lyria": False,
            "note": "",
        }
        if not s["configured"]:
            results.append(entry)
            continue

        req = urllib.request.Request(
            MODELS_URL,
            headers={"x-goog-api-key": s["_secret"]},
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                entry["http_status"] = int(resp.status)
                payload = json.loads(resp.read().decode("utf-8"))
                models = payload.get("models", [])
                names = [str(m.get("name", "")).lower() for m in models]
                entry["model_count"] = len(names)
                entry["has_tts"] = any("tts" in n for n in names)
                entry["has_image"] = any("imagen" in n or "image" in n or "nano-banana" in n for n in names)
                entry["has_video_veo"] = any("veo" in n for n in names)
                entry["has_lyria"] = any("lyria" in n for n in names)
                entry["status"] = "ACTIVA"
                entry["note"] = "Listo para ejecucion en segundo plano"
        except urllib.error.HTTPError as he:
            entry["http_status"] = int(he.code)
            entry["status"] = f"HTTP_{he.code}"
            entry["note"] = f"Error HTTP {he.code} al validar modelos"
        except Exception as exc:
            entry["status"] = "ERROR_RED"
            entry["note"] = type(exc).__name__
        results.append(entry)
    return results


def build_initial_queue() -> list[dict]:
    """Create the initial Pilot 55-min + Trailer B background queue."""
    return [
        {
            "id": "JOB_MUS_01",
            "title": "Tema Genérico Serie-Película (La menor · 85.5 BPM)",
            "engine": "flow_music_web",
            "status": "queued",
            "ref_nft": "",
            "output_rel": "01_MUSICA_Y_STEMS/flow_music_tema_generico_aminor.mp3",
            "prompt": (
                "Universal cinematic Western-Amazonian orchestral theme in A minor at 85.5 BPM, "
                "wide transparent studio mix, zero vocal clutter, zero wall of noisy distortion. "
                "Solo nylon Spanish guitar, deep cello ostinato, noble French horns, dry taiko drums, "
                "clean baritone electric guitar motif at climax."
            ),
        },
        {
            "id": "JOB_IMG_01",
            "title": "Keyframe Piloto 1 · Patriarca Anestesiólogo (1981)",
            "engine": "gemini_api_image",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-033",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-033.webp",
            "output_rel": "03_COLA_SEGUNDO_PLANO_FLOW_Y_GEMINI/salidas_segundo_plano/KF_01_PATRIARCA_1981.png",
            "prompt": (
                "35mm anamorphic cinema frame, 16:9 widescreen, hyper-realistic bipedal humanoid wild-boar "
                "aristocrat doctor of Ariplanteater in humid midnight colonial bedroom mist behind sheer white "
                "mosquito netting, amber lamp rim light, carved wooden shadows, moody film grain, no text."
            ),
        },
        {
            "id": "JOB_IMG_02",
            "title": "Keyframe Piloto 2 · Amigo Leal Cuatrero de Mocoví (1981)",
            "engine": "gemini_api_image",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-053",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-053.webp",
            "output_rel": "03_COLA_SEGUNDO_PLANO_FLOW_Y_GEMINI/salidas_segundo_plano/KF_02_AMIGO_PAMPA_MOCOVI.png",
            "prompt": (
                "35mm anamorphic cinema frame, 16:9 widescreen, hyper-realistic bipedal humanoid borderland pig "
                "tracker of Ariplanteater wearing weathered wide-brim leather hat and mud-dusted poncho beside a "
                "glowing savanna campfire in misty floodplains, coiled rope in five-fingered hand, noir lighting."
            ),
        },
        {
            "id": "JOB_IMG_03",
            "title": "Keyframe Piloto 3 · Cuarto Hijo Cirujano y Piloto (1996)",
            "engine": "gemini_api_image",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-011",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-011.webp",
            "output_rel": "03_COLA_SEGUNDO_PLANO_FLOW_Y_GEMINI/salidas_segundo_plano/KF_03_CUARTO_HIJO_QUIROFANO_1996.png",
            "prompt": (
                "35mm anamorphic cinema frame, 16:9 widescreen, young hyper-realistic bipedal humanoid wild-boar "
                "surgeon-pilot in sterile green scrubs under cool overhead operating theater lamps, five-fingered "
                "gloved hands steady above emerald glowing vital monitor, crisp 1996 film aesthetic, no text."
            ),
        },
        {
            "id": "JOB_IMG_04",
            "title": "Keyframe Piloto 4 · Presagio Terapia Intensiva (2020)",
            "engine": "gemini_api_image",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-033",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-033.webp",
            "output_rel": "03_COLA_SEGUNDO_PLANO_FLOW_Y_GEMINI/salidas_segundo_plano/KF_04_PANDEMIA_2020.png",
            "prompt": (
                "35mm anamorphic cinema frame, 16:9 widescreen, venerable 87-year-old silver-bristled bipedal "
                "humanoid wild-boar elder beside rain-streaked glass reflecting emerald vital monitors and faint "
                "golden cathedral bell haze in deep tragic chiaroscuro, photorealistic, no text."
            ),
        },
        {
            "id": "JOB_VID_01",
            "title": "Tráiler B Plano 1 · Apertura Mosquitero Trópico",
            "engine": "flow_ultra_web",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-033",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-033.webp",
            "output_rel": "output/trailer_chelo_vargo/clips/T01.mp4",
            "prompt": (
                "35mm anamorphic slow push-in through white mosquito-netting mist toward hyper-realistic bipedal "
                "humanoid wild-boar patriarch in pinstripe silk robe illuminated by warm amber lamp, 24fps."
            ),
        },
        {
            "id": "JOB_VID_02",
            "title": "Tráiler B Plano 2 · Mocoví Fogata y Lazo",
            "engine": "flow_ultra_web",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-053",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-053.webp",
            "output_rel": "output/trailer_chelo_vargo/clips/T10.mp4",
            "prompt": (
                "35mm gritty tracking side dolly around hyper-realistic bipedal humanoid pig tracker in worn "
                "leather hat beside riverside campfire smoke and savanna mist at night, 24fps."
            ),
        },
        {
            "id": "JOB_VID_03",
            "title": "Tráiler B Plano 3 · Las 8 Sombras en Formación V",
            "engine": "flow_ultra_web",
            "status": "queued",
            "ref_nft": "KUCHIUYA-NFT-071",
            "ref_image_rel": "public/media/nfts/KUCHIUYA-NFT-071.webp",
            "output_rel": "output/trailer_chelo_vargo/clips/T20.mp4",
            "prompt": (
                "35mm blockbuster climax push-in, eight hyper-realistic bipedal humanoid wild-boar and pig heirs "
                "walking forward in ominous V-formation through golden storm haze and mud road, 24fps."
            ),
        },
    ]


def run_worker(engine: str, max_jobs: int, slots: list[dict], statuses: list[dict]) -> int:
    """Execute capped background jobs for a Gemini API engine with round-robin key rotation."""
    if not QUEUE_JSON.is_file():
        print("ERROR: Queue file missing. Run --init-queue first.", file=sys.stderr)
        return 1
    if not GEMINI_API_BIN.is_file():
        print(f"ERROR: gemini-api binary missing at {GEMINI_API_BIN}", file=sys.stderr)
        return 1

    active_slots = [
        s for s, st in zip(slots, statuses)
        if st.get("status") == "ACTIVA" and s.get("_secret")
    ]
    if not active_slots:
        print("ERROR: No active Gemini API keys available.", file=sys.stderr)
        return 1

    queue = json.loads(QUEUE_JSON.read_text(encoding="utf-8"))
    pending = [j for j in queue if j.get("engine") == engine and j.get("status") == "queued"]
    if not pending:
        print(f"No queued jobs found for engine={engine}.")
        return 0

    OUT_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    to_run = pending[: max(1, max_jobs)]
    processed = 0

    for idx, job in enumerate(to_run):
        slot = active_slots[idx % len(active_slots)]
        out_path = (ROOT / job["output_rel"]).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        env = os.environ.copy()
        env["GEMINI_API_KEY"] = slot["_secret"]

        if engine == "gemini_api_image":
            cmd = [
                str(GEMINI_API_BIN), "image",
                job["prompt"],
                "--aspect", "16:9",
                "--out", str(out_path),
            ]
            ref_rel = job.get("ref_image_rel")
            if ref_rel and (ROOT / ref_rel).is_file():
                cmd.extend(["--input", str((ROOT / ref_rel).resolve())])
        elif engine == "gemini_api_tts":
            cmd = [
                str(GEMINI_API_BIN), "tts",
                "-m", "gemini-3.8-flash-tts",
                "-v", "Vindemiatrix",
                "--language", "es-419",
                job["prompt"],
                "--out", str(out_path),
            ]
        elif engine == "gemini_api_music":
            cmd = [
                str(GEMINI_API_BIN), "music",
                job["prompt"],
                "--out", str(out_path),
            ]
        elif engine == "gemini_api_video":
            cmd = [
                str(GEMINI_API_BIN), "video",
                job["prompt"],
                "--aspect", "16:9",
                "--out", str(out_path),
            ]
        else:
            print(f"Unsupported worker engine: {engine}", file=sys.stderr)
            return 1

        print(f"[{idx + 1}/{len(to_run)}] Running {job['id']} on {slot['label']} ({slot['env_var']})...")
        job["status"] = "running"
        job["slot_used"] = slot["env_var"]
        QUEUE_JSON.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")

        try:
            subprocess.run(cmd, env=env, check=True, timeout=300, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            job["status"] = "done"
            job["completed_at"] = datetime.now(timezone.utc).isoformat()
            processed += 1
            print(f"   -> DONE: {out_path}")
        except Exception as exc:
            job["status"] = "error"
            job["error"] = type(exc).__name__
            print(f"   -> ERROR on {job['id']}: {type(exc).__name__}", file=sys.stderr)

        QUEUE_JSON.write_text(json.dumps(queue, indent=2, ensure_ascii=False), encoding="utf-8")
        if idx < len(to_run) - 1:
            time.sleep(15)

    print(f"Worker completed {processed}/{len(to_run)} jobs cleanly.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-account Flow + Gemini API background orchestrator")
    parser.add_argument("--check", action="store_true", help="Verify all 4 Gemini API accounts read-only ($0)")
    parser.add_argument("--init-queue", action="store_true", help="Write initial Pilot 55-min background queue")
    parser.add_argument(
        "--run-worker",
        action="store_true",
        help="Run capped background worker for a specific Gemini API engine",
    )
    parser.add_argument(
        "--engine",
        choices=["gemini_api_tts", "gemini_api_image", "gemini_api_music", "gemini_api_video"],
        default="gemini_api_image",
        help="Engine for --run-worker",
    )
    parser.add_argument("--max-jobs", type=int, default=1, help="Safety cap on jobs per background batch")
    args = parser.parse_args()

    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    OUT_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    slots = load_account_slots()
    statuses = check_gemini_slots(slots) if (args.check or args.run_worker or not STATUS_JSON.is_file()) else json.loads(STATUS_JSON.read_text(encoding="utf-8")).get("gemini_api_accounts", [])

    if args.check or not STATUS_JSON.is_file():
        report = {
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "gemini_api_accounts": statuses,
            "flow_web_accounts": [
                {
                    "engine": "Google Flow ULTRA (Video & Imagen)",
                    "url": "https://labs.google/fx/tools/flow",
                    "account": "drignaciodelatv@gmail.com",
                    "chrome_tab_hint": "Tab 33",
                },
                {
                    "engine": "Google Flow Music (Música / Bandas)",
                    "url": "https://www.flowmusic.app/",
                    "account": "drtvceo@gmail.com",
                    "chrome_tab_hint": "Tab 34",
                },
            ],
        }
        STATUS_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print("=== GEMINI API ACCOUNTS HEALTH ($0 CHECK) ===")
        for st in statuses:
            print(
                f"  Slot {st['slot']} ({st['env_var']}): {st['status']} | "
                f"models={st['model_count']} | tts={st['has_tts']} | img={st['has_image']} | veo={st['has_video_veo']} | lyria={st['has_lyria']}"
            )

    if args.init_queue or not QUEUE_JSON.is_file():
        q = build_initial_queue()
        QUEUE_JSON.write_text(json.dumps(q, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Queue initialized: {QUEUE_JSON} ({len(q)} jobs)")

    if args.run_worker:
        return run_worker(args.engine, args.max_jobs, slots, statuses)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
