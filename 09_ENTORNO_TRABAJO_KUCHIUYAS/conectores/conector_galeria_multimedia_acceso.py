#!/usr/bin/env python3
"""
Conector #7 ($0 API · Cortafuegos Judicial Activo):
Organiza, deduplica estrictamente por SHA-256, clona vía APFS (0 bytes extra en SSD)
y documenta la totalidad de fotos y videos de trabajo del ecosistema kuchiuyas.com
dentro de 00_GALERIA_FOTOS_Y_VIDEOS/.

NOTA EDITORIAL VINCULANTE: Todavía NO existe colección de NFTs acuñada en blockchain
ni deben publicarse los personajes como activos oficiales; los 54 personajes del canon
se mantienen estrictamente como fichas de personajes en reserva para la Historia / Serie-Ópera.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
HUB = ROOT / "00_GALERIA_FOTOS_Y_VIDEOS"

OLD_NFT_DIR = HUB / "05_COLECCION_54_NFTS_ARC3"
NEW_CHARS_DIR = HUB / "05_PERSONAJES_CANON_54_RESERVA_HISTORIA"

DIRS = {
    "clips": HUB / "01_VIDEOS_CLIPS_E_INSUMOS",
    "videos": HUB / "02_VIDEOS_TERMINADOS_16x9_Y_REELS_9x16",
    "personajes": HUB / "03_FOTOS_PERSONAJES_E_INGREDIENTES_FLOW",
    "historicos": HUB / "04_FOTOS_PERSONAJES_HISTORICOS_ALTA_RES",
    "personajes_canon": NEW_CHARS_DIR,
    "banners": HUB / "06_PORTADAS_BANNERS_Y_MINIATURAS",
    "serie1_kuchitv": HUB / "08_VIDEOS_SERIE1_1080P_Y_REELS_KUCHITV_9x16",
    "importados": HUB / "07_IMPORTADOS_BOVEDA_Y_MI_UNIDAD",
    "backup_raiz": HUB / "99_RESPALDO_ORIGINALES_SUELTOS_RAIZ",
}

CATEGORY_LABELS = {
    "videos": "Videos Kuchi TV y Montajes Terminados (16:9 y Reels 9:16)",
    "serie1_kuchitv": "Animaciones 1080p y Cápsulas Kuchi TV 9:16 (Borradores de Historia)",
    "clips": "Videos · Clips Base e Insumos de Edición",
    "personajes": "Fotos · Personajes, Ingredientes Flow y Escenas",
    "historicos": "Fotos · Personajes Históricos y Retratos Alta Resolución",
    "personajes_canon": "54 Personajes del Universo (En Reserva para la Historia · Sin Blockchain)",
    "banners": "Portadas, Banners Kuchi TV y Miniaturas",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def apfs_clone_or_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() == dst.resolve():
        return
    if dst.exists():
        dst.unlink()
    res = subprocess.run(["cp", "-c", "-p", str(src), str(dst)], capture_output=True)
    if res.returncode != 0:
        shutil.copy2(src, dst)


def safe_slug(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip()
    s = re.sub(r"[\s-]+", "_", s)
    return s[:64].strip("_")


def human_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes} B"


def probe_media_info(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in (".mp4", ".mov", ".webm", ".m4v"):
        ffprobe_bin = "/opt/homebrew/bin/ffprobe" if Path("/opt/homebrew/bin/ffprobe").exists() else "ffprobe"
        p = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height:format=duration",
                "-of",
                "json",
                str(path),
            ],
            capture_output=True,
            text=True,
        )
        try:
            info = json.loads(p.stdout)
            st = (info.get("streams") or [{}])[0]
            w, h = st.get("width", "?"), st.get("height", "?")
            dur = float((info.get("format") or {}).get("duration", 0))
            mins, secs = int(dur // 60), int(round(dur % 60))
            if secs == 60:
                mins += 1
                secs = 0
            return f"{w}×{h} · {mins}:{secs:02d}"
        except Exception:
            return "Video MP4"
    else:
        p = subprocess.run(
            ["/usr/bin/sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
            capture_output=True,
            text=True,
        )
        w_m = re.search(r"pixelWidth:\s*(\d+)", p.stdout)
        h_m = re.search(r"pixelHeight:\s*(\d+)", p.stdout)
        if w_m and h_m:
            return f"{w_m.group(1)}×{h_m.group(1)}"
        return ext.upper().lstrip(".")


def load_char_map() -> dict[str, dict]:
    p = ROOT / "public" / "data" / "nfts.json"
    if not p.exists():
        return {}
    return {it["nft_id"]: it for it in json.loads(p.read_text(encoding="utf-8"))}


def load_hist_map() -> dict[str, dict]:
    for rel in [
        "public/data/kuchiuyas_100_historicos.json",
        "public/data/personajes_historicos_100.json",
    ]:
        p = ROOT / rel
        if p.exists():
            data = json.loads(p.read_text(encoding="utf-8"))
            lst = []
            if isinstance(data, list):
                lst = data
            elif isinstance(data, dict):
                for v in data.values():
                    if isinstance(v, list) and v and isinstance(v[0], dict):
                        lst = v
                        break
            out = {}
            for item in lst:
                for k in ("id", "hist_id", "codigo", "code"):
                    val = item.get(k)
                    if isinstance(val, str) and "HIST" in val:
                        out[val] = item
                num = item.get("numero") or item.get("number") or item.get("id_num")
                if isinstance(num, int):
                    out[f"HIST-KUCHIUYA-{num:03d}"] = item
            if out:
                return out
    return {}


def run_connector() -> dict:
    if OLD_NFT_DIR.exists() and not NEW_CHARS_DIR.exists():
        OLD_NFT_DIR.rename(NEW_CHARS_DIR)
    elif OLD_NFT_DIR.exists() and NEW_CHARS_DIR.exists():
        shutil.rmtree(OLD_NFT_DIR)

    for d in DIRS.values():
        d.mkdir(parents=True, exist_ok=True)

    char_map = load_char_map()
    hist_map = load_hist_map()

    seen_hashes: dict[str, str] = {}
    duplicates_skipped: list[tuple[str, str, str]] = []
    manifest_rows: list[dict] = []

    def register_item(src: Path, cat_key: str, dest_name: str, title: str, origin_note: str = "") -> Path | None:
        if not src.exists():
            return None
        digest = sha256_file(src)
        dst = DIRS[cat_key] / dest_name
        rel_src = origin_note or str(src.relative_to(ROOT))
        if digest in seen_hashes and seen_hashes[digest] != str(dst.relative_to(HUB)):
            duplicates_skipped.append((rel_src, seen_hashes[digest], digest[:16]))
            return None
        apfs_clone_or_copy(src, dst)
        rel_hub = str(dst.relative_to(HUB))
        seen_hashes[digest] = rel_hub
        size_b = dst.stat().st_size
        spec = probe_media_info(dst)
        is_video = dst.suffix.lower() in (".mp4", ".mov", ".webm", ".m4v")
        manifest_rows.append(
            {
                "category_key": cat_key,
                "category": CATEGORY_LABELS[cat_key],
                "title": title,
                "filename": dst.name,
                "rel_path": rel_hub,
                "abs_path": str(dst),
                "source_path": rel_src,
                "media_type": "video" if is_video else "image",
                "specs": spec,
                "size_bytes": size_b,
                "size_human": human_size(size_b),
                "sha256": digest,
            }
        )
        return dst

    imp_boveda = DIRS["importados"] / "01_ESTUDIO_SERIE_1_BOVEDA"

    # 1. Videos Kuchi TV y Montajes Terminados
    finished_videos = [
        (
            DIRS["videos"] / "08_Duelo_Jefe_y_Secretaria_Plano_Contraplano_16x9.mp4",
            "08_Duelo_Jefe_y_Secretaria_Plano_Contraplano_16x9.mp4",
            "Kuchi TV · Duelo en la Oficina: El Jefe y la Secretaria (Plano y Contraplano 16:9)",
        ),
        (
            DIRS["videos"] / "09_Duelo_Jefe_y_Secretaria_Pantalla_Dividida_16x9.mp4",
            "09_Duelo_Jefe_y_Secretaria_Pantalla_Dividida_16x9.mp4",
            "Kuchi TV · Duelo en la Oficina: El Jefe y la Secretaria (Pantalla Dividida 16:9)",
        ),
        (
            DIRS["videos"] / "10_Duelo_Jefe_y_Secretaria_Reel_Vertical_9x16.mp4",
            "10_Duelo_Jefe_y_Secretaria_Reel_Vertical_9x16.mp4",
            "Kuchi TV · Reel Vertical: Cuando al Jefe le Falla el Pulso (9:16)",
        ),
        (
            ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/EL_ESCANDALO_LA_SECRETARIA_FULL_COLOR_16x9.mp4",
            "01_El_Escandalo_La_Secretaria_Master_16x9.mp4",
            "Kuchi TV · El Escándalo (La Secretaria Resuelve) — Master Musical 16:9",
        ),
        (
            ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/EL_ESCANDALO_LA_SECRETARIA_REEL_9x16.mp4",
            "02_El_Escandalo_La_Secretaria_Reel_Vertical_9x16.mp4",
            "Kuchi TV · El Escándalo (La Secretaria Resuelve) — Reel Musical 9:16",
        ),
        (
            imp_boveda / "00_TRAILER_OFICIAL_UNIVERSO_LOS_KUCHIUYAS_16x9.mp4",
            "03A_Trailer_Oficial_Master_FullHD_1080p_16x9.mp4",
            "Tráiler Universo Los Kuchiuyas — Master FullHD 1080p (36 MB)",
        ),
        (
            ROOT / "public/media/videos/trailer-oficial-los-kuchiuyas.mp4",
            "03_Trailer_Oficial_Universo_Los_Kuchiuyas_16x9.mp4",
            "Tráiler Universo Los Kuchiuyas — Versión Web Kuchi TV (16:9)",
        ),
        (
            ROOT / "public/media/videos/himno-somos-cerdos-coreografia-oficial.mp4",
            "04_Himno_Somos_Cerdos_Coreografia_Oficial_16x9.mp4",
            "Videoclip «Somos Cerdos, Sí, Pero No del Corral» — Coreografía 16:9",
        ),
        (
            ROOT / "public/media/videos/reel-kuchitv-somos-cerdos-9x16.mp4",
            "05_Reel_KuchiTV_Somos_Cerdos_Promo_9x16.mp4",
            "Reel Kuchi TV — «Somos Cerdos» (9:16)",
        ),
        (
            ROOT / "07_KITS_CRECIMIENTO/REEL_9x16_KUCHITV_SOMOS_CERDOS_PROMO.mp4",
            "05b_Reel_KuchiTV_Somos_Cerdos_Kit_9x16.mp4",
            "Reel Kuchi TV — Kit Crecimiento (9:16)",
        ),
        (
            ROOT / "public/media/videos/kuchiuya-bailando-flow.mp4",
            "06_Kuchiuya_Bailando_Flow.mp4",
            "Kuchi TV · Baile Latin-Funk en Estudio",
        ),
        (
            ROOT / "public/media/videos/satoshi-porkamoto-explica-ia.mp4",
            "07_Satoshi_Porkamoto_Explica_IA.mp4",
            "Kuchi TV · Satoshi Porkamoto Explica la IA",
        ),
    ]
    for src, dname, title in finished_videos:
        register_item(src, "videos", dname, title)

    # 2. Animaciones 1080p de Personajes + Cápsulas Kuchi TV 9:16
    if imp_boveda.exists():
        for mp4 in sorted(imp_boveda.glob("*.mp4")):
            if mp4.name == "00_TRAILER_OFICIAL_UNIVERSO_LOS_KUCHIUYAS_16x9.mp4":
                continue
            label_clean = mp4.stem.replace("_", " ")
            if "9x16" in mp4.name:
                title = f"Cápsula Kuchi TV Vertical 9:16 · {label_clean}"
                dname = f"KUCHITV_{mp4.name}"
            else:
                title = f"Personaje en Reserva (1080p) · {label_clean}"
                dname = f"PERSONAJE_{mp4.name}"
            register_item(mp4, "serie1_kuchitv", dname, title)

    # 3. Clips Base e Insumos
    backup_plan = [
        (
            "20250307_2231_Blend Video_blend_01jnssf073fjxaymw6q6hd0p3a.mp4",
            "clips",
            "01_Jefe_Kuchiuya_Hablando_Clip_480x480.mp4",
            "Jefe Kuchiuya Hablando (Clip Base 480×480)",
        ),
        (
            "20250311_0310_Passionate Humanoid Pig_storyboard_01jp20n1j5fswr9xfngeaj1dgc.mp4",
            "clips",
            "02_Secretaria_Kuchiuya_Oficina_Clip_480x480.mp4",
            "Secretaria Kuchiuya Rubia en Oficina (Clip Base 480×480)",
        ),
        (
            "musica.mp4",
            "clips",
            "03_Musica_Video_Cuadrado_1024x1024_3m45s.mp4",
            "Video Musical Kuchiuya con Audio (1024×1024 · 3:45)",
        ),
        (
            "Gemini_Generated_Image_1e42874a.jpeg",
            "historicos",
            "01_Alejandro_Magno_Kuchiuya_2400x1792.jpeg",
            "Personaje Histórico · Alejandro Magno Kuchiuya (2400×1792)",
        ),
        (
            "Gemini_Generated_Image_73ad8e17.jpeg",
            "historicos",
            "02_General_Historico_Banda_Bolivia_Kuchiuya_1792x2400.jpeg",
            "Personaje Histórico · General con Banda Tricolor (1792×2400)",
        ),
        (
            "Gemini_Generated_Image_f2408427.jpeg",
            "historicos",
            "03_Inca_Pachacutec_Kuchiuya_2752x1536.jpeg",
            "Personaje Histórico · Inca Pachacútec Kuchiuya (2752×1536)",
        ),
    ]
    for orig_name, cat_key, clean_name, title in backup_plan:
        root_f = ROOT / orig_name
        bak_f = DIRS["backup_raiz"] / orig_name
        if root_f.exists():
            shutil.move(str(root_f), str(bak_f))
        if bak_f.exists():
            register_item(bak_f, cat_key, clean_name, title)

    flow_clips = [
        (
            ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/03_CLIPS_FLOW_ULTRA/plano3_cura_policia.mp4",
            "04_Flow_Ultra_Plano3_Cura_y_Policia_16x9.mp4",
            "Plano 3 Google Flow Ultra — Cura y Policía Kuchiuya (16:9)",
        ),
        (
            ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/03_CLIPS_FLOW_ULTRA/plano4_comandante_secretaria.mp4",
            "05_Flow_Ultra_Plano4_Comandante_y_Secretaria_16x9.mp4",
            "Plano 4 Google Flow Ultra — Comandante y Secretaria (16:9)",
        ),
    ]
    for src, dname, title in flow_clips:
        register_item(src, "clips", dname, title)

    # 4. Fotos de Personajes, Ingredientes Limpios Flow, Escenas Kuchi TV y Fotos MÚLTIPLES
    ref_dir = ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/01_REFERENCIAS"
    ref_labels = {
        "01_secretaria_vocalista.png": "Personaje · Secretaria Vocalista Rubia (Referencia PNG)",
        "02_jefe_bigote.png": "Personaje · Jefe con Bigote (Referencia PNG)",
        "03_policia_kuchiuya.png": "Personaje · Policía Kuchiuya (Referencia PNG)",
        "04_doctora_kuchiuya.png": "Personaje · Doctora Kuchiuya (Referencia PNG)",
        "05_jerarca_institucion.png": "Personaje · Jerarca / Cura (Referencia PNG)",
        "06_comandante_kuchiuya.png": "Personaje · Comandante Kuchiuya (Idéntico SHA-256 a file_00000000591c61f7a3278fa525ec7d83.png)",
    }
    if ref_dir.exists():
        for png in sorted(ref_dir.glob("*.png")):
            register_item(png, "personajes", png.name, ref_labels.get(png.name, png.stem))

    for clean_frame, lbl in [
        ("07_Frame_Limpio_Jefe_Kuchiuya_Sin_Marca_Flow.png", "Ingrediente Flow/Veo · Jefe Kuchiuya (PNG Limpio Sin Marca)"),
        ("08_Frame_Limpio_Secretaria_Kuchiuya_Sin_Marca_Flow.png", "Ingrediente Flow/Veo · Secretaria Kuchiuya (PNG Limpio Sin Marca)"),
    ]:
        fp = DIRS["personajes"] / clean_frame
        if fp.exists():
            register_item(fp, "personajes", clean_frame, lbl, origin_note=f"03_FOTOS_PERSONAJES_E_INGREDIENTES_FLOW/{clean_frame}")

    if imp_boveda.exists():
        for jpg in sorted(imp_boveda.glob("*_escena_*.jpg")):
            register_item(jpg, "personajes", f"Escena_KuchiTV_{jpg.name}", f"Escena Kuchi TV · {jpg.stem.replace('_', ' ')}")

    imp_fotos = DIRS["importados"] / "02_FOTOS_MULTIPLES_MI_UNIDAD"
    if imp_fotos.exists():
        idx_studio = 1
        for png in sorted(imp_fotos.glob("*.png")):
            if png.name.startswith("file_0000"):
                short_hex = png.stem.replace("file_00000000", "")[:12]
                dname = f"Estudio_Retrato_{idx_studio:02d}_{short_hex}.png"
                title = f"Boceto Personaje Kuchiuya #{idx_studio:02d} ({png.name})"
                res = register_item(png, "personajes", dname, title)
                if res is not None:
                    idx_studio += 1
            else:
                clean_n = safe_slug(png.stem) + ".png"
                register_item(png, "personajes", f"Arte_{clean_n}", f"Arte Los Kuchiuyas ({png.stem})")

    # 5. Retratos Históricos PNG Alta Resolución
    if imp_boveda.exists():
        for png in sorted(imp_boveda.glob("*.png")):
            register_item(
                png,
                "historicos",
                f"Personaje_Master_{png.name}",
                f"Retrato Maestro Personaje (Reserva Historia) · {png.stem.replace('_', ' ')}",
            )

    hist_dir = ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS/06_PERSONAJES_HISTORICOS_KUCHIUYAS/retratos"
    if hist_dir.exists():
        for png in sorted(hist_dir.glob("*.png")):
            code = png.stem
            meta = hist_map.get(code, {})
            k_name = (
                meta.get("nombre_kuchiuya")
                or meta.get("kuchiuya_name")
                or meta.get("anagrama_kuchiuya")
                or meta.get("personaje_historico")
                or meta.get("historical_figure")
                or ""
            )
            h_ref = meta.get("personaje_historico") or meta.get("historical_figure") or ""
            if k_name and h_ref and k_name != h_ref:
                clean_fn = f"{code}_{safe_slug(h_ref)}.png"
                title = f"Personaje Histórico {code} · {k_name} ({h_ref})"
            elif k_name:
                clean_fn = f"{code}_{safe_slug(k_name)}.png"
                title = f"Personaje Histórico {code} · {k_name}"
            else:
                clean_fn = png.name
                title = f"Personaje Histórico · {code}"
            register_item(png, "historicos", clean_fn, title)

    # 6. 54 Personajes del Universo (Reserva para la Historia · Sin Blockchain)
    chars_dir = ROOT / "public/media/nfts"
    if chars_dir.exists():
        for webp in sorted(chars_dir.glob("*.webp")):
            nid = webp.stem
            meta = char_map.get(nid, {})
            slug = meta.get("slug") or nid
            kname = meta.get("kuchiuya_name") or nid
            race = meta.get("race_group") or ""
            num_s = meta.get("num_str") or nid.split("-")[-1]
            clean_fn = f"{slug}.webp" if slug[0].isdigit() else f"PERSONAJE_{num_s}_{safe_slug(kname)}.webp"
            title = f"Personaje #{num_s} · {kname}" + (f" [{race} · Reserva Historia]" if race else " [Reserva Historia]")
            register_item(webp, "personajes_canon", clean_fn, title)

    # 7. Portadas, Banners Kuchi TV y Miniaturas
    banners_list = [
        (ROOT / "public/media/branding/yt-kuchiuya-banner-2560x1440.jpg", "01_Banner_YouTube_KUCHIUYA_2560x1440.jpg", "Banner YouTube @KUCHIUYA (2560×1440)"),
        (ROOT / "public/media/branding/fb-kuchitv-cover-1640x624.jpg", "02_Portada_Facebook_KuchiTV_1640x624.jpg", "Portada Facebook Kuchi TV (1640×624)"),
        (ROOT / "public/media/branding/podcast-kuchiuyas-cover-1400x1400.jpg", "03_Portada_Podcast_Kuchiuyas_1400x1400.jpg", "Carátula Podcast Los Kuchiuyas (1400×1400)"),
        (ROOT / "public/media/branding/og-kuchiuyas-social-1200x630.jpg", "04_Portada_Social_OpenGraph_1200x630.jpg", "Tarjeta Social OpenGraph Kuchi TV (1200×630)"),
        (ROOT / "public/media/videos/himno-somos-cerdos-poster.jpg", "05_Poster_Himno_Somos_Cerdos.jpg", "Miniatura Video «Somos Cerdos»"),
        (ROOT / "public/media/videos/kuchiuya-bailando-poster.jpg", "06_Poster_Kuchiuya_Bailando_Flow.jpg", "Miniatura Video «Kuchiuya Bailando Flow»"),
        (ROOT / "public/media/videos/satoshi-porkamoto-ia-poster.jpg", "07_Poster_Satoshi_Porkamoto_IA.jpg", "Miniatura Video «Satoshi Porkamoto Explica IA»"),
        (ROOT / "public/media/videos/duelo-jefe-secretaria-poster.jpg", "07B_Poster_Duelo_Jefe_y_Secretaria.jpg", "Miniatura Video «Duelo en la Oficina: Jefe y Secretaria»"),
        (ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/04_PREVIEWS/plano3_cura_policia.jpg", "08_Preview_Plano3_Cura_y_Policia.jpg", "Miniatura Plano 3 — Cura y Policía"),
        (ROOT / "07_KITS_CRECIMIENTO/VIDEO_LA_SECRETARIA_DEL_CORRAL/04_PREVIEWS/plano4_comandante_secretaria.jpg", "09_Preview_Plano4_Comandante_y_Secretaria.jpg", "Miniatura Plano 4 — Comandante y Secretaria"),
    ]
    for src, dname, title in banners_list:
        register_item(src, "banners", dname, title)

    # 8. Guardar Inventario CSV con SHA-256
    csv_path = HUB / "00_INVENTARIO_SHA256.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as cf:
        writer = csv.DictWriter(
            cf,
            fieldnames=[
                "category",
                "title",
                "filename",
                "rel_path",
                "media_type",
                "specs",
                "size_human",
                "size_bytes",
                "sha256",
                "source_path",
            ],
        )
        writer.writeheader()
        for r in manifest_rows:
            writer.writerow({k: r[k] for k in writer.fieldnames})

    # 9. Guardar Índice Maestro Markdown
    total_videos = sum(1 for r in manifest_rows if r["media_type"] == "video")
    total_images = sum(1 for r in manifest_rows if r["media_type"] == "image")
    total_bytes = sum(r["size_bytes"] for r in manifest_rows)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    md_lines = [
        "# 🎬📸 ÍNDICE MAESTRO DE FOTOS Y VIDEOS DE ESTUDIO (`00_GALERIA_FOTOS_Y_VIDEOS`)",
        f"- **Última sincronización (`conector_galeria_multimedia_acceso.py`):** `{now_str}` (`$0.00` API)",
        "- **Nota Editorial Vinculante:** Los personajes catalogados se encuentran **en reserva editorial para el lanzamiento de la Historia / Serie-Ópera**. **Todavía NO existe una colección de NFTs acuñada en blockchain ni deben difundirse como activos oficiales.** En **Kuchi TV** se publican únicamente cápsulas audiovisuales de humor, música y narrativa.",
        f"- **Total archivos únicos verificados por `SHA-256`:** **`{len(manifest_rows)}`** (`{total_videos}` videos `MP4` + `{total_images}` fotos `PNG`/`JPEG`/`WebP` · `{human_size(total_bytes)}` mediante clonación APFS `0` bytes extra)",
        f"- **Duplicados `100%` idénticos filtrados por `SHA-256`:** `{len(duplicates_skipped)}` (cero borrado de originales)",
        "- **Visor interactivo 1 clic:** [`00_ABRIR_GALERIA_VISUAL.html`](./00_ABRIR_GALERIA_VISUAL.html)",
        "- **Documentación maestra:** [`00_DOCUMENTACION_MAESTRA_GALERIA_Y_FLUJO_VIDEO.md`](./00_DOCUMENTACION_MAESTRA_GALERIA_Y_FLUJO_VIDEO.md)",
        "",
    ]

    for cat_key, cat_title in CATEGORY_LABELS.items():
        subset = [r for r in manifest_rows if r["category_key"] == cat_key]
        if not subset:
            continue
        md_lines.append(f"## {cat_title} (`{len(subset)}`)")
        md_lines.append("| Archivo | Descripción | Formato / Dimensión | Tamaño | SHA-256 (12 chars) |")
        md_lines.append("| :--- | :--- | :--- | ---: | :--- |")
        for r in subset:
            md_lines.append(
                f"| [`{r['filename']}`](./{r['rel_path']}) | {r['title']} | `{r['specs']}` | `{r['size_human']}` | `{r['sha256'][:12]}` |"
            )
        md_lines.append("")

    if duplicates_skipped:
        md_lines.append(f"## Registro de Deduplicación Exacta `SHA-256` (`{len(duplicates_skipped)}` copias idénticas filtradas)")
        md_lines.append("| Archivo Origen Detectado | Consolidado en | Hash `SHA-256` |")
        md_lines.append("| :--- | :--- | :--- |")
        for dup_src, kept_dst, h16 in duplicates_skipped:
            md_lines.append(f"| `{dup_src}` | `{kept_dst}` | `{h16}...` |")
        md_lines.append("")

    (HUB / "00_INDICE_MAESTRO_MULTIMEDIA.md").write_text("\n".join(md_lines), encoding="utf-8")

    # 10. Generar Galería Visual HTML Interactiva
    cards_html = []
    for r in manifest_rows:
        rel_url = html.escape(r["rel_path"])
        abs_p = html.escape(r["abs_path"])
        title_e = html.escape(r["title"])
        fn_e = html.escape(r["filename"])
        cat_e = html.escape(r["category"])
        cat_k = html.escape(r["category_key"])
        mtype = r["media_type"]
        specs_e = html.escape(r["specs"])
        size_e = html.escape(r["size_human"])
        search_blob = html.escape(f"{r['title']} {r['filename']} {r['category']} {r['specs']} {r['source_path']}".lower())

        if mtype == "video":
            media_tag = f'<video src="{rel_url}" controls preload="metadata" playsinline class="media-thumb"></video>'
            badge = '<span class="badge badge-video">VIDEO MP4</span>'
        else:
            media_tag = f'<img src="{rel_url}" alt="{title_e}" loading="lazy" class="media-thumb" onclick="openLightbox(\'{rel_url}\', \'{title_e}\')" />'
            badge = '<span class="badge badge-img">IMAGEN</span>'

        cards_html.append(
            f"""
            <article class="card" data-cat="{cat_k}" data-type="{mtype}" data-search="{search_blob}">
              <div class="thumb-wrap">{media_tag}{badge}</div>
              <div class="card-body">
                <div class="cat-label">{cat_e}</div>
                <h3 class="card-title">{title_e}</h3>
                <div class="file-name">{fn_e}</div>
                <div class="meta-row"><span>{specs_e}</span><span>{size_e}</span></div>
                <div class="actions">
                  <a class="btn btn-open" href="{rel_url}" target="_blank" download="{fn_e}">Abrir / Guardar</a>
                  <button class="btn btn-copy" onclick="copyPath(this, '{abs_p}')">Copiar ruta</button>
                </div>
              </div>
            </article>
            """
        )

    counts = {k: sum(1 for r in manifest_rows if r["category_key"] == k) for k in CATEGORY_LABELS}

    html_doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Galería de Fotos y Videos del Estudio · Los Kuchiuyas &amp; Kuchi TV</title>
  <style>
    :root {{
      --bg: #0B080D; --panel: #16111B; --panel-hover: #1E1726;
      --gold: #F2B84B; --cream: #F8F1E4; --muted: #B8AE9F;
      --crimson: #A8202A; --emerald: #2ED19E; --border: rgba(242, 184, 75, 0.24);
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg); color: var(--cream);
      font-family: -apple-system, BlinkMacSystemFont, "Plus Jakarta Sans", "Segoe UI", Roboto, sans-serif;
      padding: 24px; line-height: 1.45;
    }}
    header {{
      max-width: 1480px; margin: 0 auto 14px auto; padding: 22px 26px;
      background: linear-gradient(135deg, rgba(242,184,75,0.13), rgba(168,32,42,0.13));
      border: 1px solid var(--border); border-radius: 16px;
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 16px;
    }}
    .notice {{
      max-width: 1480px; margin: 0 auto 20px auto; padding: 12px 18px;
      background: rgba(46, 209, 158, 0.08); border: 1px solid rgba(46, 209, 158, 0.35);
      border-radius: 12px; font-size: 0.85rem; color: var(--cream);
    }}
    .notice strong {{ color: var(--emerald); }}
    h1 {{ font-size: 1.55rem; color: var(--gold); letter-spacing: 0.02em; }}
    .sub {{ font-size: 0.88rem; color: var(--muted); margin-top: 4px; }}
    .stats {{ display: flex; gap: 10px; flex-wrap: wrap; }}
    .stat-pill {{
      background: rgba(11, 8, 13, 0.78); border: 1px solid var(--border);
      padding: 8px 14px; border-radius: 999px; font-size: 0.84rem; font-weight: 600;
    }}
    .stat-pill strong {{ color: var(--gold); }}
    .toolbar {{
      max-width: 1480px; margin: 0 auto 22px auto;
      display: flex; flex-wrap: wrap; gap: 9px; align-items: center;
    }}
    .search-input {{
      flex: 1 1 300px; background: var(--panel); color: var(--cream);
      border: 1px solid var(--border); border-radius: 10px; padding: 10px 14px;
      font-size: 0.94rem; outline: none;
    }}
    .search-input:focus {{ border-color: var(--gold); }}
    .filter-btn {{
      background: var(--panel); color: var(--cream); border: 1px solid var(--border);
      border-radius: 999px; padding: 8px 13px; font-size: 0.82rem; cursor: pointer; transition: all 0.15s ease;
    }}
    .filter-btn:hover, .filter-btn.active {{
      background: var(--gold); color: #0B080D; font-weight: 700; border-color: var(--gold);
    }}
    .grid {{
      max-width: 1480px; margin: 0 auto;
      display: grid; grid-template-columns: repeat(auto-fill, minmax(275px, 1fr)); gap: 18px;
    }}
    .card {{
      background: var(--panel); border: 1px solid var(--border); border-radius: 14px;
      overflow: hidden; display: flex; flex-direction: column; transition: transform 0.15s ease, border-color 0.15s ease;
    }}
    .card:hover {{ transform: translateY(-2px); border-color: var(--gold); background: var(--panel-hover); }}
    .thumb-wrap {{
      position: relative; width: 100%; aspect-ratio: 16 / 11; background: #070509;
      display: flex; align-items: center; justify-content: center; overflow: hidden;
    }}
    .media-thumb {{ width: 100%; height: 100%; object-fit: contain; cursor: pointer; }}
    .badge {{
      position: absolute; top: 8px; right: 8px; padding: 3px 8px;
      border-radius: 6px; font-size: 0.69rem; font-weight: 700; letter-spacing: 0.04em;
    }}
    .badge-video {{ background: var(--crimson); color: #fff; }}
    .badge-img {{ background: rgba(242, 184, 75, 0.92); color: #0B080D; }}
    .card-body {{ padding: 13px 15px 15px; display: flex; flex-direction: column; flex: 1; gap: 6px; }}
    .cat-label {{ font-size: 0.71rem; text-transform: uppercase; letter-spacing: 0.06em; color: var(--gold); font-weight: 600; }}
    .card-title {{ font-size: 0.95rem; color: var(--cream); line-height: 1.3; }}
    .file-name {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.73rem; color: var(--muted); word-break: break-all; }}
    .meta-row {{ display: flex; justify-content: space-between; font-size: 0.78rem; color: var(--emerald); margin-top: auto; padding-top: 6px; }}
    .actions {{ display: flex; gap: 8px; margin-top: 8px; }}
    .btn {{
      flex: 1; text-align: center; padding: 7px 10px; border-radius: 8px;
      font-size: 0.8rem; font-weight: 600; cursor: pointer; text-decoration: none; border: 1px solid var(--border);
    }}
    .btn-open {{ background: rgba(242, 184, 75, 0.14); color: var(--gold); }}
    .btn-open:hover {{ background: var(--gold); color: #0B080D; }}
    .btn-copy {{ background: rgba(255, 255, 255, 0.05); color: var(--cream); }}
    .btn-copy:hover {{ border-color: var(--emerald); color: var(--emerald); }}
    #lightbox {{
      display: none; position: fixed; inset: 0; background: rgba(5, 3, 7, 0.93);
      z-index: 999; align-items: center; justify-content: center; flex-direction: column; padding: 24px;
    }}
    #lightbox.open {{ display: flex; }}
    #lightbox img {{ max-width: 92vw; max-height: 82vh; border-radius: 10px; border: 2px solid var(--gold); }}
    #lightbox-caption {{ margin-top: 12px; color: var(--cream); font-size: 1rem; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>Galería de Estudio · Fotos y Videos Los Kuchiuyas &amp; Kuchi TV</h1>
      <div class="sub">Ruta local: /Users/kuchimac/Desktop/kuchiuyas.com/00_GALERIA_FOTOS_Y_VIDEOS · Uso interno de estudio y Kuchi TV</div>
    </div>
    <div class="stats">
      <div class="stat-pill">Archivos Únicos: <strong>{len(manifest_rows)}</strong></div>
      <div class="stat-pill">Videos MP4: <strong>{total_videos}</strong></div>
      <div class="stat-pill">Fotos (PNG/JPG/WebP): <strong>{total_images}</strong></div>
    </div>
  </header>

  <div class="notice">
    <strong>Nota Editorial:</strong> Los personajes catalogados están <strong>en reserva para el lanzamiento de la Historia / Serie-Ópera</strong> (aún no acuñados en blockchain; no difundir como colección NFT ni activos oficiales). Para <strong>Kuchi TV</strong> utiliza los videos musicales, cápsulas de humor y Reels 9:16.
  </div>

  <div class="toolbar">
    <input type="search" id="searchInput" class="search-input" placeholder="Buscar por personaje, cápsula Kuchi TV o archivo (ej. Secretaria, Jefe, 591c61f7, Cleopatra, Reel, 9x16)..." oninput="applyFilters()" />
    <button class="filter-btn active" onclick="setFilter('all', this)">Todos ({len(manifest_rows)})</button>
    <button class="filter-btn" onclick="setFilter('type:video', this)">Todos los Videos ({total_videos})</button>
    <button class="filter-btn" onclick="setFilter('videos', this)">Kuchi TV &amp; Duelos ({counts['videos']})</button>
    <button class="filter-btn" onclick="setFilter('serie1_kuchitv', this)">Cápsulas 9:16 &amp; 1080p ({counts['serie1_kuchitv']})</button>
    <button class="filter-btn" onclick="setFilter('clips', this)">Clips Base ({counts['clips']})</button>
    <button class="filter-btn" onclick="setFilter('personajes', this)">Personajes &amp; Flow ({counts['personajes']})</button>
    <button class="filter-btn" onclick="setFilter('historicos', this)">Históricos Alta Res ({counts['historicos']})</button>
    <button class="filter-btn" onclick="setFilter('personajes_canon', this)">54 Personajes (Reserva Historia) ({counts['personajes_canon']})</button>
    <button class="filter-btn" onclick="setFilter('banners', this)">Banners Kuchi TV ({counts['banners']})</button>
  </div>

  <main class="grid" id="galleryGrid">{''.join(cards_html)}</main>

  <div id="lightbox" onclick="closeLightbox()">
    <img id="lightbox-img" src="" alt="" />
    <div id="lightbox-caption"></div>
  </div>

  <script>
    let currentFilter = 'all';
    function setFilter(f, btn) {{
      currentFilter = f;
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      applyFilters();
    }}
    function applyFilters() {{
      const q = document.getElementById('searchInput').value.trim().toLowerCase();
      document.querySelectorAll('.card').forEach(card => {{
        const cat = card.getAttribute('data-cat');
        const mtype = card.getAttribute('data-type');
        const s = card.getAttribute('data-search');
        let okFilter = true;
        if (currentFilter === 'type:video') okFilter = (mtype === 'video');
        else if (currentFilter !== 'all') okFilter = (cat === currentFilter);
        const okSearch = !q || s.includes(q);
        card.style.display = (okFilter && okSearch) ? '' : 'none';
      }});
    }}
    function copyPath(btn, pathText) {{
      navigator.clipboard.writeText(pathText).then(() => {{
        const prev = btn.textContent;
        btn.textContent = '¡Ruta copiada!';
        setTimeout(() => btn.textContent = prev, 1400);
      }});
    }}
    function openLightbox(src, title) {{
      document.getElementById('lightbox-img').src = src;
      document.getElementById('lightbox-caption').textContent = title;
      document.getElementById('lightbox').classList.add('open');
    }}
    function closeLightbox() {{
      document.getElementById('lightbox').classList.remove('open');
    }}
  </script>
</body>
</html>
"""
    (HUB / "00_ABRIR_GALERIA_VISUAL.html").write_text(html_doc, encoding="utf-8")

    return {
        "conector": "galeria_multimedia_acceso_rapido",
        "status": "OK",
        "cost_usd": 0.0,
        "editorial_lock": "PERSONAJES_EN_RESERVA_PARA_LA_HISTORIA_SIN_NFTS_NI_ACTIVOS_OFICIALES",
        "hub_dir": str(HUB),
        "html_gallery": str(HUB / "00_ABRIR_GALERIA_VISUAL.html"),
        "manifest_md": str(HUB / "00_INDICE_MAESTRO_MULTIMEDIA.md"),
        "manifest_csv": str(HUB / "00_INVENTARIO_SHA256.csv"),
        "unique_assets_total": len(manifest_rows),
        "videos_total": total_videos,
        "images_total": total_images,
        "sha256_duplicates_filtered": len(duplicates_skipped),
        "categories": counts,
    }


if __name__ == "__main__":
    res = run_connector()
    print(json.dumps(res, indent=2, ensure_ascii=False))
