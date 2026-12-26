#!/usr/bin/env python3
"""Pipeline automático idempotente ($0 API): vigila descargas Suno (@drtapiavargas), masteriza con ffmpeg y sincroniza con Google Drive / NotebookLM / Jukebox."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
CONNECTORS_DIR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "conectores"
MUSIC_DIR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "02_INSTRUMENTOS_Y_PARTITURAS"
SUNO_INBOX_DIR = MUSIC_DIR / "suno_inbox"
SUNO_CONFIG_PATH = MUSIC_DIR / "suno_config.json"
SUNO_PROFILE_MD = MUSIC_DIR / "PERFIL_SUNO_KUCHIUYAS.md"
DRIVE_SUNO_DIR = Path("/Users/kuchimac/Mi unidad/SUNO")
DOWNLOADS_DIR = Path.home() / "Downloads"

MUSIC_VIDEOS_INBOX = (
    REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS" / "01_SUBIR_MUSICA_SUNO"
)
MUSIC_VIDEOS_MASTERS = (
    REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS" / "03_MASTERS_AUDIO_Y_CUES_FLOW"
)
STATE_PATH = MUSIC_DIR / "suno_auto_state.json"
LOG_PATH = MUSIC_DIR / "suno_auto_sync.log"

PUBLIC_JSON = REPO_ROOT / "public" / "data" / "suno_drtapiavargas.json"
CATALOG_MD = MUSIC_DIR / "CATALOGO_SUNO_DRTAPIAVARGAS.md"
NOTEBOOK_MD = (
    REPO_ROOT
    / "09_ENTORNO_TRABAJO_KUCHIUYAS"
    / "03_PAQUETES_NOTEBOOKLM"
    / "05_FUENTE_NOTEBOOKLM_DISCOGRAFIA_SUNO_DRTAPIAVARGAS.md"
)

# Import local sibling modules
sys.path.insert(0, str(REPO_ROOT / "scripts"))
sys.path.insert(0, str(CONNECTORS_DIR))

import conector_suno_drtapiavargas as suno_conn  # noqa: E402
import suno_a_google_bridge as bridge  # noqa: E402

AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}
JUDICIAL_BLOCK_TERMS = (
    "sirej",
    "nurej",
    "cud",
    "memorial",
    "decreto",
    "expediente",
    "auto ",
    "auto_",
    "auto-",
    "juzgado",
    "sentencia",
)


def _log(msg: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:
        pass


def _is_blocked(path: Path) -> bool:
    if path.suffix.lower() not in AUDIO_EXTS:
        return True
    low = path.name.lower()
    return any(term in low for term in JUDICIAL_BLOCK_TERMS)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def _is_suno_tagged_audio(path: Path) -> bool:
    """For ~/Downloads only: require 'made with suno' in metadata tags."""
    try:
        meta = suno_conn._probe_audio(path)
        cmt = str(meta.get("comment") or "").lower()
        if "made with suno" in cmt or meta.get("suno_clip_id"):
            return True
    except Exception:
        pass
    try:
        res = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", str(path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if res.returncode == 0 and res.stdout.strip():
            raw = res.stdout.lower()
            if "made with suno" in raw or "suno.com" in raw or "suno.ai" in raw:
                return True
    except Exception:
        pass
    return False


def _clean_title_from_filename(path: Path) -> str:
    stem = re.sub(r"[_\-]+", " ", path.stem).strip()
    stem = re.sub(r"\s+", " ", stem)
    return stem[:90] or "Suno Track"


def _load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        try:
            data = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data.setdefault("processed_sha256", {})
                data.setdefault("known_public_clip_ids", [])
                data.setdefault("drive_folder_id", None)
                return data
        except Exception:
            pass
    return {
        "processed_sha256": {},
        "known_public_clip_ids": [],
        "last_run_utc": None,
        "drive_folder_id": None,
        "judicial_firewall": "ACTIVE_ZERO_MIX",
    }


def _save_state(state: dict[str, Any]) -> None:
    state["last_run_utc"] = datetime.now(timezone.utc).isoformat()
    state["judicial_firewall"] = "ACTIVE_ZERO_MIX"
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _discover_candidate_files() -> list[tuple[str, Path]]:
    found: list[tuple[str, Path]] = []
    sources = [
        ("videos_musicales_suno", MUSIC_VIDEOS_INBOX, False),
        ("suno_inbox", SUNO_INBOX_DIR, False),
        ("drive_suno", DRIVE_SUNO_DIR, False),
        ("downloads_suno", DOWNLOADS_DIR, True),
    ]
    for label, directory, require_suno_tag in sources:
        if not directory.exists():
            continue
        try:
            entries = sorted(directory.iterdir())
        except PermissionError:
            _log(f"WARN sin permiso para leer {directory}")
            continue
        for entry in entries:
            if entry.is_dir():
                continue
            if _is_blocked(entry):
                continue
            try:
                if entry.stat().st_size < 1024:
                    continue
            except OSError:
                continue
            if require_suno_tag and not _is_suno_tagged_audio(entry):
                continue
            found.append((label, entry))
    return found


def _load_suno_config() -> dict[str, Any]:
    if SUNO_CONFIG_PATH.exists():
        try:
            data = json.loads(SUNO_CONFIG_PATH.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {}


def _sync_global_docs_to_drive(account: str) -> dict[str, Any]:
    files = [
        p
        for p in (CATALOG_MD, NOTEBOOK_MD, PUBLIC_JSON, SUNO_CONFIG_PATH, SUNO_PROFILE_MD)
        if p.exists()
    ]
    if not files:
        return {"status": "skipped_no_global_docs"}
    return bridge.sync_files_to_drive(files=files, account=account, subfolder=None)


def run_cycle(
    bootstrap: bool = False,
    upload_drive: bool = False,
    publish_jukebox: bool = False,
    drive_account: str = "drtvceo@gmail.com",
) -> dict[str, Any]:
    SUNO_INBOX_DIR.mkdir(parents=True, exist_ok=True)
    MUSIC_VIDEOS_INBOX.mkdir(parents=True, exist_ok=True)
    MUSIC_VIDEOS_MASTERS.mkdir(parents=True, exist_ok=True)
    state = _load_state()
    processed: dict[str, Any] = state["processed_sha256"]
    known_clips: set[str] = set(state.get("known_public_clip_ids") or [])

    _log(
        f"Iniciando ciclo Suno->Google (bootstrap={bootstrap}, upload_drive={upload_drive}, "
        f"publish_jukebox={publish_jukebox}, account={drive_account})"
    )

    # 1. Sync public profile + local inventory via Connector 8
    conn_res = suno_conn.run_connector()
    public_data = json.loads(PUBLIC_JSON.read_text(encoding="utf-8"))
    current_clip_ids = [str(c["id"]) for c in public_data.get("public_clips") or [] if c.get("id")]
    new_public_clips = [cid for cid in current_clip_ids if cid not in known_clips]
    if new_public_clips and not bootstrap:
        _log(f"Nuevos clips públicos detectados en @drtapiavargas: {len(new_public_clips)} -> {new_public_clips[:5]}")
    state["known_public_clip_ids"] = sorted(set(current_clip_ids) | known_clips)

    summary: dict[str, Any] = {
        "status": "OK",
        "mode": "bootstrap" if bootstrap else "once",
        "cost_usd": 0.0,
        "judicial_firewall": "ACTIVE_ZERO_MIX",
        "connector_sync_mode": conn_res.get("sync_mode"),
        "public_clips_total": len(current_clip_ids),
        "new_public_clips": len(new_public_clips) if not bootstrap else 0,
        "bootstrapped_hashes": 0,
        "newly_processed_tracks": [],
        "drive_global_sync": None,
        "errors": [],
    }

    # 2. Bootstrap baseline hashes from Connector 8 local inventory + watched dirs
    if bootstrap:
        local_inv_path = MUSIC_DIR / "suno_drtapiavargas_inventario_local.json"
        added = 0
        if local_inv_path.exists():
            local_inv = json.loads(local_inv_path.read_text(encoding="utf-8"))
            for item in local_inv.get("items") or []:
                sha = item.get("sha256")
                if sha and sha not in processed:
                    processed[sha] = {
                        "filename": item.get("filename"),
                        "source": item.get("source_group"),
                        "status": "baseline_bootstrap",
                        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
                    }
                    added += 1
        for label, path in _discover_candidate_files():
            try:
                sha = _sha256(path)
                if sha not in processed:
                    processed[sha] = {
                        "filename": path.name,
                        "source": label,
                        "status": "baseline_bootstrap",
                        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
                    }
                    added += 1
            except Exception as exc:
                _log(f"WARN bootstrap hash {path.name}: {exc}")
        summary["bootstrapped_hashes"] = added
        _log(f"Bootstrap completado: {added} hashes históricos registrados (total={len(processed)}).")
    else:
        # 3. Normal --once cycle: process only new audio files
        candidates = _discover_candidate_files()
        seen_in_cycle: set[str] = set()
        for label, path in candidates:
            try:
                sha = _sha256(path)
            except Exception as exc:
                summary["errors"].append(f"hash_error:{path.name}:{exc}")
                continue
            if sha in processed or sha in seen_in_cycle:
                continue
            seen_in_cycle.add(sha)

            title = _clean_title_from_filename(path)
            slug = bridge.slugify(title)
            is_mv = label == "videos_musicales_suno"
            out_dir = (MUSIC_VIDEOS_MASTERS / slug) if is_mv else (bridge.DEFAULT_OUT_ROOT / slug)
            drive_sub = f"VIDEOS_MUSICALES_KUCHI_TV/{slug}" if is_mv else slug
            _log(f"Nueva pista Suno detectada [{label}]: {path.name} -> slug='{slug}' (mv={is_mv})")
            try:
                bridge.check_firewall(path)
                info = bridge.probe_audio(path)
                wav_out, mp3_out, m4a_out = bridge.run_ffmpeg_masters(path, out_dir, slug, title)
                cue_md = bridge.build_cue_sheet(
                    title=title,
                    slug=slug,
                    source_name=path.name,
                    bpm="Variable BPM",
                    duration_sec=info["duration_sec"],
                    wav_name=wav_out.name,
                    mp3_name=mp3_out.name,
                    m4a_name=m4a_out.name,
                    music_video_mode=is_mv,
                )
                cue_path = out_dir / f"{slug}_GOOGLE_FLOW_VIDEO_CUES.md"
                cue_path.write_text(cue_md, encoding="utf-8")

                track_res: dict[str, Any] = {
                    "filename": path.name,
                    "source": label,
                    "title": title,
                    "slug": slug,
                    "sha256": sha,
                    "duration": info["duration"],
                    "outputs": {
                        "wav": str(wav_out),
                        "mp3": str(mp3_out),
                        "m4a": str(m4a_out),
                        "cue_md": str(cue_path),
                    },
                }

                if publish_jukebox:
                    track_res["jukebox"] = bridge.publish_to_jukebox(
                        mp3_out,
                        slug,
                        title,
                        "Suno AI (@drtapiavargas · ELEUSIS RADIO)",
                        "Variable BPM",
                        info["duration"],
                    )

                if upload_drive:
                    try:
                        dres = bridge.sync_files_to_drive(
                            [wav_out, mp3_out, m4a_out, cue_path],
                            account=drive_account,
                            subfolder=drive_sub,
                        )
                        track_res["drive"] = dres
                        if dres.get("root_folder_id"):
                            state["drive_folder_id"] = dres["root_folder_id"]
                        if dres.get("status") != "OK":
                            _log(f"WARN upload Drive pista {slug}: {dres}")
                    except Exception as dexc:
                        _log(f"WARN upload Drive pista {slug}: {dexc}")
                        track_res["drive"] = {"status": "warn", "error": str(dexc)}

                processed[sha] = {
                    "filename": path.name,
                    "source": label,
                    "slug": slug,
                    "status": "processed",
                    "processed_at_utc": datetime.now(timezone.utc).isoformat(),
                }
                summary["newly_processed_tracks"].append(track_res)
            except Exception as exc:
                err_msg = f"process_error:{path.name}:{exc}"
                _log(f"ERROR {err_msg}")
                summary["errors"].append(err_msg)

    # 4. Sync global index/NotebookLM docs to Drive when requested (on bootstrap, new clips, or new tracks)
    if upload_drive and (
        bootstrap or summary["newly_processed_tracks"] or summary["new_public_clips"] > 0
    ):
        try:
            gres = _sync_global_docs_to_drive(drive_account)
            summary["drive_global_sync"] = gres
            if gres.get("root_folder_id"):
                state["drive_folder_id"] = gres["root_folder_id"]
            if gres.get("status") != "OK":
                _log(f"WARN upload docs globales Drive: {gres}")
            else:
                _log(
                    f"Drive OK: carpeta {gres.get('folder_id')} ({len(gres.get('synced', []))} archivos sincronizados)."
                )
        except Exception as exc:
            _log(f"WARN upload docs globales Drive: {exc}")
            summary["drive_global_sync"] = {"status": "warn", "error": str(exc)}
    elif upload_drive:
        summary["drive_global_sync"] = {"status": "skipped_no_changes"}

    _save_state(state)
    _log(
        f"Ciclo terminado: {len(summary['newly_processed_tracks'])} pistas nuevas procesadas, "
        f"{summary['new_public_clips']} clips públicos nuevos, {len(summary['errors'])} errores."
    )
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Pipeline automático Suno (@drtapiavargas) -> Google Drive / Flow / Jukebox ($0 API)"
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--bootstrap",
        action="store_true",
        help="Registra hashes históricos como línea base sin remasterizar y sincroniza docs globales",
    )
    mode.add_argument(
        "--once",
        action="store_true",
        help="Ejecuta un ciclo único de sincronización y detección de pistas nuevas (default)",
    )
    mode.add_argument(
        "--watch",
        action="store_true",
        help="Mantiene el pipeline vigilando en primer plano cada --interval segundos",
    )
    parser.add_argument("--interval", type=int, default=30, help="Segundos entre ciclos en --watch")
    parser.add_argument(
        "--upload-drive",
        action="store_true",
        default=None,
        help="Sube/actualiza archivos en 00_MUSICA_SUNO_DRTAPIAVARGAS_A_GOOGLE (por defecto lee suno_config.json)",
    )
    parser.add_argument(
        "--no-upload-drive",
        action="store_true",
        help="Desactiva la subida automática a Google Drive para este ciclo",
    )
    parser.add_argument(
        "--publish-jukebox",
        action="store_true",
        default=None,
        help="Publica automáticamente pistas nuevas en public/media/audio/ y tracks.json (por defecto lee suno_config.json)",
    )
    parser.add_argument(
        "--drive-account",
        default=None,
        help="Cuenta Google conectada para gdrive CLI (por defecto lee suno_config.json)",
    )
    args = parser.parse_args()

    cfg = _load_suno_config()
    auto_cfg = cfg.get("automation") or {}
    drive_account = args.drive_account or str(auto_cfg.get("drive_account") or "drtvceo@gmail.com")
    upload_drive = (
        False
        if args.no_upload_drive
        else (bool(args.upload_drive) if args.upload_drive is not None else bool(auto_cfg.get("upload_drive", True)))
    )
    publish_jukebox = (
        bool(args.publish_jukebox)
        if args.publish_jukebox is not None
        else bool(auto_cfg.get("publish_jukebox", False))
    )

    if args.watch:
        _log(
            f"Modo --watch activo cada {max(5, args.interval)} s "
            f"(upload_drive={upload_drive}, publish_jukebox={publish_jukebox}, account={drive_account})."
        )
        try:
            while True:
                run_cycle(
                    bootstrap=False,
                    upload_drive=upload_drive,
                    publish_jukebox=publish_jukebox,
                    drive_account=drive_account,
                )
                time.sleep(max(5, args.interval))
        except KeyboardInterrupt:
            _log("Modo --watch detenido por el usuario.")
            return 0

    res = run_cycle(
        bootstrap=args.bootstrap,
        upload_drive=upload_drive,
        publish_jukebox=publish_jukebox,
        drive_account=drive_account,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
