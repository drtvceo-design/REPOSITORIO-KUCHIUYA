#!/usr/bin/env python3
"""Conector 8 ($0 API): Sincroniza perfil publico Suno @drtapiavargas (ELEUSIS RADIO), inventario local deduplicado SHA-256 y fuente NotebookLM."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import requests
except ImportError:
    requests = None

try:
    from mutagen import File as MutagenFile
except ImportError:
    MutagenFile = None

REPO_ROOT = Path(__file__).resolve().parents[2]
WORK_DIR = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS"
MUSIC_DIR = WORK_DIR / "02_INSTRUMENTOS_Y_PARTITURAS"
SUNO_INBOX_DIR = MUSIC_DIR / "suno_inbox"
NOTEBOOK_DIR = WORK_DIR / "03_PAQUETES_NOTEBOOKLM"
DATA_DIR = REPO_ROOT / "public" / "data"

OUT_PUBLIC_JSON = DATA_DIR / "suno_drtapiavargas.json"
OUT_LOCAL_JSON = MUSIC_DIR / "suno_drtapiavargas_inventario_local.json"
OUT_CATALOG_MD = MUSIC_DIR / "CATALOGO_SUNO_DRTAPIAVARGAS.md"
OUT_NOTEBOOK_MD = NOTEBOOK_DIR / "05_FUENTE_NOTEBOOKLM_DISCOGRAFIA_SUNO_DRTAPIAVARGAS.md"

PROFILE_URL = "https://suno.com/@drtapiavargas"
CREATE_URL = "https://suno.com/create"
LABS_URL = "https://suno.com/labs"
HOOKS_URL = "https://suno.com/me/hooks"
HOOKS_CREATE_URL = "https://suno.com/hooks/create"
ALBUMS_URL = "https://suno.com/me/albums"
RADIO_WEB_URL = "https://kuchiuyas.com/radio"
KUCHI_TV_PLAYLIST_ID = "f5b96548-cdee-4776-b76a-9a34ff9c52e5"
KUCHI_TV_PLAYLIST_URL = f"https://suno.com/playlist/{KUCHI_TV_PLAYLIST_ID}"
KUCHI_TV_PLAYLIST_API = f"https://studio-api.prod.suno.com/api/playlist/{KUCHI_TV_PLAYLIST_ID}/?page={{page}}"
PROFILE_HANDLE = "drtapiavargas"
PROFILE_DISPLAY_NAME = "ELEUSIS RADIO"
PROFILE_USER_ID = "8befce57-14df-44fd-a973-18fcd93c763c"

MUSIC_VIDEOS_DIR = REPO_ROOT / "10_VIDEOS_MUSICALES_SUNO_KUCHIUYAS"
MUSIC_VIDEOS_INBOX = MUSIC_VIDEOS_DIR / "01_SUBIR_MUSICA_SUNO"
OUT_PLAYLIST_JSON = MUSIC_VIDEOS_DIR / "06_PLAYLIST_KUCHI_TV_SUNO" / "playlist_kuchi_tv_suno.json"
OUT_PLAYLIST_SNAPSHOT_JSON = MUSIC_VIDEOS_DIR / "06_PLAYLIST_KUCHI_TV_SUNO" / "playlist_kuchi_tv_snapshot_sesion.json"
OUT_PLAYLIST_MD = MUSIC_VIDEOS_DIR / "06_PLAYLIST_KUCHI_TV_SUNO" / "CATALOGO_PLAYLIST_KUCHI_TV.md"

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

SCAN_DIRS = [
    ("videos_musicales_suno", MUSIC_VIDEOS_INBOX),
    ("suno_inbox", SUNO_INBOX_DIR),
    ("drive_suno", Path("/Users/kuchimac/Mi unidad/SUNO")),
    (
        "boveda_suno",
        Path(
            "/Users/kuchimac/.gemini/antigravity/scratch/00_BOVEDA_CENTRAL_SAGA_KUCHIUYA_ARIPLANTEATER/10_MUSICA_SUNO_CANCIONES_STEMS_Y_VOCES"
        ),
    ),
    (
        "pelicula_stems",
        REPO_ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO" / "01_MUSICA_Y_STEMS",
    ),
]


def _is_blocked_filename(name: str) -> bool:
    low = name.lower()
    return any(term in low for term in JUDICIAL_BLOCK_TERMS)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def _format_mmss(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "—"
    total = int(round(seconds))
    m, s = divmod(total, 60)
    return f"{m}:{s:02d}"


def _extract_suno_id(comment: str | None) -> str | None:
    if not comment:
        return None
    m = re.search(r"id=([0-9a-f-]{36})", comment, re.I)
    return m.group(1).lower() if m else None


def _probe_audio(path: Path) -> dict[str, Any]:
    info: dict[str, Any] = {
        "duration_sec": None,
        "bitrate_kbps": None,
        "sample_rate_hz": None,
        "comment": None,
        "suno_clip_id": None,
    }
    if MutagenFile is not None:
        try:
            mf = MutagenFile(str(path))
            if mf is not None:
                if getattr(mf, "info", None) is not None:
                    dur = getattr(mf.info, "length", None)
                    if dur:
                        info["duration_sec"] = round(float(dur), 2)
                    br = getattr(mf.info, "bitrate", None)
                    if br:
                        info["bitrate_kbps"] = int(round(br / 1000))
                    sr = getattr(mf.info, "sample_rate", None)
                    if sr:
                        info["sample_rate_hz"] = int(sr)
                tags = getattr(mf, "tags", None)
                if tags:
                    for key in tags.keys():
                        kstr = str(key).lower()
                        if "comm" in kstr or kstr in ("©cmt", "comment"):
                            val = tags[key]
                            if isinstance(val, list):
                                txt = " ".join(str(x) for x in val)
                            else:
                                txt = str(val)
                            info["comment"] = txt[:240]
                            info["suno_clip_id"] = _extract_suno_id(txt)
                            if info["suno_clip_id"]:
                                break
        except Exception:
            pass

    if info["duration_sec"] is None or info["comment"] is None:
        try:
            res = subprocess.run(
                [
                    "ffprobe",
                    "-v",
                    "quiet",
                    "-print_format",
                    "json",
                    "-show_format",
                    "-show_streams",
                    str(path),
                ],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if res.returncode == 0 and res.stdout.strip():
                data = json.loads(res.stdout)
                fmt = data.get("format") or {}
                if info["duration_sec"] is None and fmt.get("duration"):
                    info["duration_sec"] = round(float(fmt["duration"]), 2)
                if info["bitrate_kbps"] is None and fmt.get("bit_rate"):
                    info["bitrate_kbps"] = int(round(int(fmt["bit_rate"]) / 1000))
                if info["sample_rate_hz"] is None:
                    for st in data.get("streams") or []:
                        if st.get("codec_type") == "audio" and st.get("sample_rate"):
                            info["sample_rate_hz"] = int(st["sample_rate"])
                            break
                tags = fmt.get("tags") or {}
                cmt = tags.get("comment") or tags.get("COMMENT")
                if cmt and not info["comment"]:
                    info["comment"] = str(cmt)[:240]
                    info["suno_clip_id"] = _extract_suno_id(str(cmt))
        except Exception:
            pass

    return info


def _fetch_suno_public_profile() -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    default_profile = {
        "user_id": PROFILE_USER_ID,
        "handle": PROFILE_HANDLE,
        "display_name": PROFILE_DISPLAY_NAME,
        "profile_url": PROFILE_URL,
        "avatar_image_url": None,
        "cover_photo_url": None,
        "bio": None,
    }
    if requests is None:
        return default_profile, [], "offline_no_requests"

    try:
        resp = requests.get(
            PROFILE_URL,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
                ),
                "Accept": "text/html,application/xhtml+xml",
            },
            timeout=15,
        )
        resp.raise_for_status()
        html = resp.text
    except Exception as exc:
        return default_profile, [], f"fallback_network_error: {exc.__class__.__name__}"

    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    full_text_parts: list[str] = []
    for c in chunks:
        try:
            full_text_parts.append(json.loads('"' + c + '"'))
        except Exception:
            full_text_parts.append(c)
    full_text = "".join(full_text_parts)

    idx = full_text.find('"dehydratedState"')
    if idx == -1:
        return default_profile, [], "fallback_no_dehydrated_state"

    start = full_text.rfind("{", 0, idx)
    try:
        obj, _ = json.JSONDecoder().raw_decode(full_text, start)
    except Exception:
        return default_profile, [], "fallback_json_decode_error"

    queries = (obj.get("dehydratedState") or {}).get("queries") or []
    profile = dict(default_profile)
    clips: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for q in queries:
        qk = q.get("queryKey") or []
        k0 = qk[0] if isinstance(qk, list) and qk else {}
        data = (q.get("state") or {}).get("data")
        if not isinstance(k0, dict) or not isinstance(data, dict):
            continue

        scope = k0.get("scope")
        if scope == "profiles":
            meta = data.get("metadata") or {}
            profile["user_id"] = data.get("user_id") or meta.get("user_id") or PROFILE_USER_ID
            profile["handle"] = meta.get("handle") or PROFILE_HANDLE
            profile["display_name"] = meta.get("display_name") or PROFILE_DISPLAY_NAME
            profile["avatar_image_url"] = meta.get("avatar_image_url")
            profile["cover_photo_url"] = meta.get("cover_photo_url")
            profile["bio"] = data.get("bio")
        elif scope == "clips":
            cid = str(data.get("id") or "").strip()
            if not cid or cid in seen_ids:
                continue
            seen_ids.add(cid)
            md = data.get("metadata") or {}
            dur = md.get("duration")
            raw_tags = md.get("tags")
            clean_tags = (
                raw_tags.strip()
                if isinstance(raw_tags, str) and not raw_tags.startswith("$")
                else ""
            )
            clips.append(
                {
                    "id": cid,
                    "title": (data.get("title") or "Sin título").strip(),
                    "duration_sec": round(float(dur), 2) if isinstance(dur, (int, float)) else None,
                    "duration": _format_mmss(float(dur)) if isinstance(dur, (int, float)) else "—",
                    "major_model_version": data.get("major_model_version"),
                    "model_name": data.get("model_name"),
                    "tags": clean_tags[:280],
                    "play_count": int(data.get("play_count") or 0),
                    "upvote_count": int(data.get("upvote_count") or 0),
                    "created_at": data.get("created_at"),
                    "image_url": data.get("image_url"),
                    "image_large_url": data.get("image_large_url"),
                    "song_url": f"https://suno.com/song/{cid}",
                    "is_public": bool(data.get("is_public", True)),
                }
            )

    clips.sort(key=lambda c: (c.get("created_at") or "", c.get("play_count") or 0), reverse=True)
    return profile, clips, "live_ok" if clips else "fallback_empty_clips"


def _dedupe_clips_by_title(clips: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Deduplica clips por título normalizado eligiendo mayor play_count y luego mayor duración."""
    best: dict[str, dict[str, Any]] = {}
    for c in clips:
        key = re.sub(r"[^a-z0-9áéíóúñ]+", " ", str(c.get("title") or "").lower()).strip()
        if not key:
            key = str(c.get("id") or "")
        score = (int(c.get("play_count") or 0), float(c.get("duration_sec") or 0.0))
        prev = best.get(key)
        if prev is None:
            best[key] = c
        else:
            pscore = (int(prev.get("play_count") or 0), float(prev.get("duration_sec") or 0.0))
            if score > pscore:
                best[key] = c
    unique = sorted(
        best.values(),
        key=lambda x: (x.get("created_at") or "", int(x.get("play_count") or 0)),
        reverse=True,
    )
    return unique, max(0, len(clips) - len(unique))


def _load_cached_playlist() -> dict[str, Any] | None:
    if not OUT_PLAYLIST_JSON.exists():
        return None
    try:
        return json.loads(OUT_PLAYLIST_JSON.read_text(encoding="utf-8"))
    except Exception:
        return None


def _load_playlist_snapshot() -> dict[str, Any] | None:
    if not OUT_PLAYLIST_SNAPSHOT_JSON.exists():
        return None
    try:
        return json.loads(OUT_PLAYLIST_SNAPSHOT_JSON.read_text(encoding="utf-8"))
    except Exception:
        return None


def _fetch_suno_playlist(playlist_id: str = KUCHI_TV_PLAYLIST_ID) -> tuple[dict[str, Any], str]:
    base_url = f"https://suno.com/playlist/{playlist_id}"
    snap = _load_playlist_snapshot() or {}
    snap_clips = list(snap.get("clips") or [])
    default_pl: dict[str, Any] = {
        "id": playlist_id,
        "name": snap.get("playlist_name") or "Kuchi TV · ELEUSIS RADIO",
        "description": snap.get("description") or "",
        "image_url": snap.get("image_url"),
        "url": base_url,
        "create_url": CREATE_URL,
        "clips_count": len(snap_clips),
        "clips_public": 0,
        "clips_private_snapshot": len(snap_clips),
        "clips": snap_clips,
    }
    if requests is None:
        cached = _load_cached_playlist()
        return (cached or default_pl), "offline_no_requests"

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json",
    }
    clips: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    pl_name = str(snap.get("playlist_name") or "kuchi tv")
    pl_desc = str(snap.get("description") or "")
    pl_img = snap.get("image_url")
    try:
        for page in range(1, 11):
            api_url = f"https://studio-api.prod.suno.com/api/playlist/{playlist_id}/?page={page}"
            resp = requests.get(api_url, headers=headers, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            if page == 1:
                pl_name = str(data.get("name") or pl_name).strip()
                pl_desc = str(data.get("description") or "").strip()
                pl_img = data.get("image_url") or pl_img
            raw_items = data.get("playlist_clips") or []
            if not raw_items:
                break
            added_on_page = 0
            for item in raw_items:
                c = (item.get("clip") if isinstance(item, dict) else None) or {}
                cid = str(c.get("id") or "").strip()
                if not cid or cid in seen_ids:
                    continue
                seen_ids.add(cid)
                md = c.get("metadata") or {}
                dur = md.get("duration")
                clips.append(
                    {
                        "id": cid,
                        "title": (c.get("title") or "Sin título").strip(),
                        "duration_sec": round(float(dur), 2) if isinstance(dur, (int, float)) else None,
                        "duration": _format_mmss(float(dur)) if isinstance(dur, (int, float)) else "—",
                        "tags": str(md.get("tags") or "")[:300],
                        "prompt": str(md.get("prompt") or "")[:2000],
                        "song_url": f"https://suno.com/song/{cid}",
                        "audio_url": c.get("audio_url"),
                        "video_url": c.get("video_url"),
                        "image_url": c.get("image_url"),
                        "created_at": c.get("created_at"),
                        "play_count": int(c.get("play_count") or 0),
                        "is_public": True,
                        "visibility": "public_in_suno",
                    }
                )
                added_on_page += 1
            if added_on_page < 20:
                break

        public_count = len(clips)
        private_added = 0
        for sc in snap_clips:
            sid = str(sc.get("id") or "").strip()
            if sid and sid not in seen_ids:
                seen_ids.add(sid)
                clips.append(sc)
                private_added += 1

        playlist_obj = {
            "id": playlist_id,
            "name": pl_name,
            "description": pl_desc,
            "image_url": pl_img,
            "url": base_url,
            "create_url": CREATE_URL,
            "clips_count": len(clips),
            "clips_public": public_count,
            "clips_private_snapshot": private_added,
            "clips": clips,
        }
        return playlist_obj, "live_ok"
    except Exception as exc:
        cached = _load_cached_playlist()
        if cached:
            return cached, f"cache_fallback ({exc.__class__.__name__})"
        return default_pl, f"fallback_network_error ({exc.__class__.__name__})"


def _write_playlist_outputs(
    playlist_obj: dict[str, Any],
    playlist_sync_mode: str,
    local_items: list[dict[str, Any]],
) -> None:
    now_iso = datetime.now(timezone.utc).isoformat()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    inbox_items = [x for x in local_items if x.get("source_group") == "videos_musicales_suno"]
    payload = {
        "updated_at_utc": now_iso,
        "sync_mode": playlist_sync_mode,
        "editorial_concept": (
            "Canciones creadas en Suno con letras y música libres/distintas al lore de Los Kuchiuyas, "
            "cuyos videoclips 35mm son interpretados en cámara por personajes Kuchiuyas."
        ),
        "playlist": playlist_obj,
        "local_uploaded_count": len(inbox_items),
        "local_uploaded_tracks": [
            {
                "filename": x["filename"],
                "duration": x["duration"],
                "size_mb": x["size_mb"],
                "suno_clip_id": x["suno_clip_id"],
                "sha256": x["sha256"],
            }
            for x in inbox_items
        ],
    }
    OUT_PLAYLIST_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_PLAYLIST_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    clips = playlist_obj.get("clips") or []
    clip_rows = "\n".join(
        f"| [{c['title'].replace('|', '/')}]({c['song_url']}) | `{c['duration']}` | "
        f"`{'Pública' if c.get('is_public') else 'Privada (Suno)'}` | `{c.get('play_count', 0)}` | "
        f"{(c.get('tags') or '—').replace('|', '/').replace(chr(10), ' ')[:90]} |"
        for c in clips
    ) or "| — | — | — | — | La playlist está lista; agrega tus temas desde [suno.com/create](https://suno.com/create). |"

    local_rows = "\n".join(
        f"| `{x['filename']}` | `{x['duration']}` | `{x['size_mb']} MB` | "
        f"`{x['suno_clip_id'][:8] if x['suno_clip_id'] else '—'}` |"
        for x in inbox_items
    ) or "| — | — | — | Sube tus audios en `01_SUBIR_MUSICA_SUNO/` o vía Control Remoto `http://127.0.0.1:8790`. |"

    md = f"""# 📀 Playlist Suno `{playlist_obj.get('name', 'Kuchi TV · ELEUSIS RADIO')}` — Videos Musicales Interpretados por Los Kuchiuyas
- **Actualizado:** `{now_str}` (`$0` API · modo: `{playlist_sync_mode}`)
- **Descripción:** {playlist_obj.get('description') or '—'}
- **Portada:** {playlist_obj.get('image_url') or '—'}
- **Playlist oficial:** [{playlist_obj.get('url')}]({playlist_obj.get('url')})
- **Crear canción nueva:** [{CREATE_URL}]({CREATE_URL})
- **Suno Labs:** [{LABS_URL}]({LABS_URL}) *(Genre Wheel · Listen & Rank · MILO-1080 · Blue Days)*
- **Suno Hooks (`9:16`, `10 s–4 min`, `≤200 MB`):** [{HOOKS_URL}]({HOOKS_URL}) · [Crear Hook]({HOOKS_CREATE_URL})
- **Álbumes Suno:** [{ALBUMS_URL}]({ALBUMS_URL}) · **Radio Web:** [{RADIO_WEB_URL}]({RADIO_WEB_URL})
- **Perfil oficial:** [{PROFILE_URL}]({PROFILE_URL})
- **Control Remoto:** http://127.0.0.1:8790 (Wi-Fi LAN: http://192.168.1.13:8790)

## Canciones en la Playlist (`{len(clips)}` total · `{playlist_obj.get('clips_public', 0)}` públicas API · `{playlist_obj.get('clips_private_snapshot', 0)}` privadas snapshot)
| Canción | Duración | Visibilidad | Plays | Estilo / Tags |
| :--- | :---: | :---: | :---: | :--- |
{clip_rows}

## Audios Subidos en `01_SUBIR_MUSICA_SUNO/` (`{len(inbox_items)}`)
| Archivo | Duración | Peso | Suno ID |
| :--- | :---: | :---: | :---: |
{local_rows}
"""
    OUT_PLAYLIST_MD.write_text(md, encoding="utf-8")


def _load_cached_public() -> dict[str, Any] | None:
    if not OUT_PUBLIC_JSON.exists():
        return None
    try:
        return json.loads(OUT_PUBLIC_JSON.read_text(encoding="utf-8"))
    except Exception:
        return None


def _scan_local_audio(jukebox_tracks: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int, int]:
    jukebox_by_stem = {
        Path(str(t.get("audio_url", ""))).stem.lower(): t for t in jukebox_tracks
    }
    by_sha: dict[str, dict[str, Any]] = {}
    blocked_count = 0
    duplicates_count = 0

    for label, directory in SCAN_DIRS:
        try:
            if not directory.exists():
                continue
            dir_entries = sorted(directory.iterdir())
        except PermissionError:
            continue
        for entry in dir_entries:
            if entry.is_dir():
                continue
            name = entry.name
            if _is_blocked_filename(name):
                blocked_count += 1
                continue
            if entry.suffix.lower() not in AUDIO_EXTS:
                continue
            if not entry.exists():
                continue
            try:
                resolved = entry.resolve()
                size_bytes = resolved.stat().st_size
                if size_bytes < 1024:
                    continue
                sha = _sha256_file(resolved)
            except Exception:
                continue

            if sha in by_sha:
                duplicates_count += 1
                by_sha[sha]["aliases"].append(f"{label}/{name}")
                continue

            meta = _probe_audio(resolved)
            stem_norm = entry.stem.lower()
            matched_track = jukebox_by_stem.get(stem_norm)
            by_sha[sha] = {
                "filename": name,
                "source_group": label,
                "path": str(entry),
                "resolved_path": str(resolved),
                "ext": entry.suffix.lower(),
                "size_mb": round(size_bytes / (1024 * 1024), 2),
                "sha256": sha,
                "duration_sec": meta["duration_sec"],
                "duration": _format_mmss(meta["duration_sec"]),
                "bitrate_kbps": meta["bitrate_kbps"],
                "sample_rate_hz": meta["sample_rate_hz"],
                "suno_clip_id": meta["suno_clip_id"],
                "comment": meta["comment"],
                "published_jukebox": matched_track is not None,
                "jukebox_track_id": matched_track["id"] if matched_track else None,
                "aliases": [],
            }

    items = sorted(by_sha.values(), key=lambda x: (x["source_group"], x["filename"].lower()))
    return items, blocked_count, duplicates_count


def _write_markdown_outputs(
    profile: dict[str, Any],
    clips: list[dict[str, Any]],
    sync_mode: str,
    local_items: list[dict[str, Any]],
    duplicates_count: int,
    blocked_count: int,
    jukebox_tracks: list[dict[str, Any]],
) -> None:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    total_plays = sum(int(c.get("play_count") or 0) for c in clips)
    total_likes = sum(int(c.get("upvote_count") or 0) for c in clips)
    local_suno_id_hits = sum(1 for x in local_items if x.get("suno_clip_id"))

    clip_rows = "\n".join(
        f"| [{c['title'].replace('|', '/')}]({c['song_url']}) | `{c.get('major_model_version') or '—'}` | "
        f"`{c['duration']}` | `{c['play_count']}` | `{str(c.get('created_at') or '')[:10]}` | "
        f"{(c.get('tags') or '—').replace('|', '/').replace(chr(10), ' ')[:85]} |"
        for c in clips
    )
    if not clip_rows:
        clip_rows = "| — | — | — | — | — | Sin clips públicos sincronizados aún |"

    local_rows = "\n".join(
        f"| `{x['source_group']}` | `{x['filename']}` | `{x['duration']}` | `{x['size_mb']} MB` | "
        f"`{x['suno_clip_id'][:8] if x['suno_clip_id'] else '—'}` | "
        f"{'✅ ' + str(x['jukebox_track_id']) if x['published_jukebox'] else 'Local'} |"
        for x in local_items
    )

    catalog_md = f"""# 🎵 CATÁLOGO SUNO AI · `@drtapiavargas` (`{profile['display_name']}`) → GOOGLE
**Actualizado:** `{now_str}` (`$0` API · Modo perfil: `{sync_mode}` · Cortafuegos Judicial: `ACTIVE_ZERO_MIX`)

## 1. Cuenta Oficial Suno (Motor Musical Principal)
- **Perfil:** [{profile['profile_url']}]({profile['profile_url']})
- **Display Name:** `{profile['display_name']}` (`handle: @{profile['handle']}`)
- **User ID:** `{profile['user_id']}`
- **Flujo Oficial:** **Suno AI (`@drtapiavargas`) → Master local `ffmpeg` (`$0`) → Google Flow ULTRA / Veo 3.1 / Google Drive Hub / NotebookLM / `kuchiuyas.com`**
- **Resumen Público:** `{len(clips)}` clips públicos · `{total_plays}` reproducciones · `{total_likes}` likes
- **Inventario Local Deduplicado (`SHA-256`):** `{len(local_items)}` audios únicos (`{local_suno_id_hits}` con `clip_id` Suno en metadatos, `{duplicates_count}` duplicados agrupados, `{blocked_count}` archivos no-audio/bloqueados por cortafuegos ignorados)
- **Pistas Publicadas en Jukebox (`public/data/tracks.json`):** `{len(jukebox_tracks)}`

## 2. Canciones Públicas en `https://suno.com/@drtapiavargas`
| Título | Modelo | Duración | Plays | Fecha | Estilo / Tags |
| :--- | :---: | :---: | :---: | :---: | :--- |
{clip_rows}

## 3. Puente Suno → Google (`scripts/suno_a_google_bridge.py`)
```bash
# 1. Descarga el WAV o MP3 desde https://suno.com/@drtapiavargas a:
#    09_ENTORNO_TRABAJO_KUCHIUYAS/02_INSTRUMENTOS_Y_PARTITURAS/suno_inbox/

# 2. Prepara masters para Google Flow / Veo 3.1 / YouTube / WhatsApp y cues de 8 s:
./kuchiuyas_workspace.sh suno-google \\
  --input "/Users/kuchimac/Mi unidad/SUNO/LA CUMBIA KUCHIUYA.m4a" \\
  --title "La Cumbia Kuchiuya" \\
  --dry-run

# 3. Opcional: publicar en Jukebox web y/o subir al Hub Central de Google Drive:
./kuchiuyas_workspace.sh suno-google --input "<archivo>" --title "<titulo>" --publish-jukebox --upload-drive
```

## 4. Inventario Local de Audio (Deduplicado por SHA-256 · Cero PDFs/Judiciales)
| Origen | Archivo | Duración | Peso | Suno ID | Jukebox |
| :--- | :--- | :---: | :---: | :---: | :--- |
{local_rows}
"""
    OUT_CATALOG_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_CATALOG_MD.write_text(catalog_md, encoding="utf-8")

    # Fuente limpia para NotebookLM (sin rutas locales privadas)
    nb_clips = "\n".join(
        f"- **{c['title']}** ({c['duration']}, Suno `{c.get('major_model_version') or 'v?'}`): "
        f"{c['song_url']} — _{(c.get('tags') or 'estilo libre').replace(chr(10), ' ')[:140]}_"
        for c in clips
    )
    nb_jukebox = "\n".join(
        f"- **{t['title']}** (`{t['id']}`, `{t.get('bpm', '—')}`, `{t.get('duration', '—')}`): {t.get('subtitle', '')}"
        for t in jukebox_tracks
    )
    notebook_md = f"""# FUENTE NOTEBOOKLM · DISCOGRAFÍA SUNO AI `@drtapiavargas` ({profile['display_name']})

- **Perfil oficial:** {profile['profile_url']}
- **Flujo de producción:** La música se compone en **Suno AI (`@drtapiavargas`)**, se masteriza localmente con `ffmpeg` (`-14 LUFS`, `48 kHz / 24-bit` WAV para video y `320 kbps` MP3 para web), y luego se integra a **Google Flow ULTRA / Veo 3.1**, **Google Drive Hub**, **NotebookLM** y **kuchiuyas.com / Kuchi TV**.
- **Actualizado:** `{now_str}` · `{len(clips)}` clips públicos en Suno · `{len(jukebox_tracks)}` pistas en Jukebox web · `{len(local_items)}` audios locales únicos (`SHA-256`).
- **Cortafuegos:** Contenido estrictamente creativo (`ACTIVE_ZERO_MIX`).

## Canciones Públicas en Suno (`@drtapiavargas`)
{nb_clips}

## Pistas Publicadas en Jukebox (`kuchiuyas.com`)
{nb_jukebox}
"""
    OUT_NOTEBOOK_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_NOTEBOOK_MD.write_text(notebook_md, encoding="utf-8")


def run_connector() -> dict[str, Any]:
    SUNO_INBOX_DIR.mkdir(parents=True, exist_ok=True)
    MUSIC_VIDEOS_INBOX.mkdir(parents=True, exist_ok=True)
    jukebox_tracks = json.loads((DATA_DIR / "tracks.json").read_text(encoding="utf-8"))

    profile, clips, sync_mode = _fetch_suno_public_profile()
    if not clips:
        cached = _load_cached_public()
        if cached and cached.get("public_clips"):
            clips = cached["public_clips"]
            profile = cached.get("profile") or profile
            sync_mode = f"cache_fallback ({sync_mode})"

    playlist_obj, playlist_sync_mode = _fetch_suno_playlist(KUCHI_TV_PLAYLIST_ID)

    local_items, blocked_count, duplicates_count = _scan_local_audio(jukebox_tracks)
    _write_playlist_outputs(playlist_obj, playlist_sync_mode, local_items)

    total_plays = sum(int(c.get("play_count") or 0) for c in clips)
    total_likes = sum(int(c.get("upvote_count") or 0) for c in clips)
    clips_unique, public_dups_filtered = _dedupe_clips_by_title(clips)
    now_iso = datetime.now(timezone.utc).isoformat()

    public_payload = {
        "updated_at_utc": now_iso,
        "sync_mode": sync_mode,
        "create_url": CREATE_URL,
        "labs_url": LABS_URL,
        "hooks_url": HOOKS_URL,
        "hooks_create_url": HOOKS_CREATE_URL,
        "albums_url": ALBUMS_URL,
        "radio_web_url": RADIO_WEB_URL,
        "kuchi_tv_playlist": {
            "id": playlist_obj["id"],
            "name": playlist_obj["name"],
            "description": playlist_obj.get("description", ""),
            "image_url": playlist_obj.get("image_url"),
            "url": playlist_obj["url"],
            "sync_mode": playlist_sync_mode,
            "clips_count": len(playlist_obj.get("clips") or []),
            "clips_public": playlist_obj.get("clips_public", 0),
            "clips_private_snapshot": playlist_obj.get("clips_private_snapshot", 0),
            "clips": playlist_obj.get("clips") or [],
        },
        "workflow": "Suno AI (@drtapiavargas) -> Master local ffmpeg ($0) -> Google Flow ULTRA / Drive Hub / NotebookLM / kuchiuyas.com",
        "profile": profile,
        "stats": {
            "public_clips": len(clips),
            "public_clips_unique": len(clips_unique),
            "public_duplicates_filtered": public_dups_filtered,
            "playlist_kuchi_tv_clips": len(playlist_obj.get("clips") or []),
            "total_plays": total_plays,
            "total_likes": total_likes,
            "jukebox_tracks": len(jukebox_tracks),
            "local_unique_audio": len(local_items),
            "local_with_suno_id": sum(1 for x in local_items if x.get("suno_clip_id")),
        },
        "public_clips": clips,
        "public_clips_unique": clips_unique,
        "jukebox_linked_tracks": [
            {
                "id": t["id"],
                "title": t["title"],
                "subtitle": t.get("subtitle", ""),
                "bpm": t.get("bpm", ""),
                "duration": t.get("duration", ""),
                "audio_url": t.get("audio_url", ""),
            }
            for t in jukebox_tracks
        ],
    }
    OUT_PUBLIC_JSON.write_text(
        json.dumps(public_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    local_payload = {
        "updated_at_utc": now_iso,
        "judicial_firewall": "ACTIVE_ZERO_MIX",
        "scan_dirs": {label: str(p) for label, p in SCAN_DIRS},
        "stats": {
            "unique_audio_files": len(local_items),
            "duplicates_grouped": duplicates_count,
            "blocked_or_judicial_skipped": blocked_count,
            "with_suno_clip_id": sum(1 for x in local_items if x.get("suno_clip_id")),
        },
        "items": local_items,
    }
    OUT_LOCAL_JSON.write_text(
        json.dumps(local_payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    _write_markdown_outputs(
        profile=profile,
        clips=clips,
        sync_mode=sync_mode,
        local_items=local_items,
        duplicates_count=duplicates_count,
        blocked_count=blocked_count,
        jukebox_tracks=jukebox_tracks,
    )

    return {
        "conector": "suno_drtapiavargas",
        "status": "OK",
        "cost_usd": 0.0,
        "sync_mode": sync_mode,
        "profile_url": profile["profile_url"],
        "display_name": profile["display_name"],
        "user_id": profile["user_id"],
        "public_clips": len(clips),
        "public_clips_unique": len(clips_unique),
        "public_duplicates_filtered": public_dups_filtered,
        "kuchi_tv_playlist_url": KUCHI_TV_PLAYLIST_URL,
        "kuchi_tv_playlist_clips": len(playlist_obj.get("clips") or []),
        "kuchi_tv_playlist_sync_mode": playlist_sync_mode,
        "create_url": CREATE_URL,
        "labs_url": LABS_URL,
        "hooks_url": HOOKS_URL,
        "hooks_create_url": HOOKS_CREATE_URL,
        "albums_url": ALBUMS_URL,
        "radio_web_url": RADIO_WEB_URL,
        "total_plays": total_plays,
        "total_likes": total_likes,
        "local_unique_audio": len(local_items),
        "local_with_suno_id": sum(1 for x in local_items if x.get("suno_clip_id")),
        "duplicates_grouped": duplicates_count,
        "blocked_skipped": blocked_count,
        "output_public_json": "public/data/suno_drtapiavargas.json",
        "output_local_json": str(OUT_LOCAL_JSON),
        "output_playlist_json": str(OUT_PLAYLIST_JSON),
        "output_playlist_md": str(OUT_PLAYLIST_MD),
        "output_catalog_md": str(OUT_CATALOG_MD),
        "output_notebook_md": str(OUT_NOTEBOOK_MD),
    }


if __name__ == "__main__":
    print(json.dumps(run_connector(), indent=2, ensure_ascii=False))
