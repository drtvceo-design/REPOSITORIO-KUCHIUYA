#!/usr/bin/env python3
"""
Empaquetador del Banco Maestro de Escenas de Relleno (B-Roll) en 5 Líneas Narrativas
Película / Serie: «El Anestesiólogo: El Colla que Doblegó al Beni» (1953–2020)

Por cada escena en cada línea genera automáticamente 3 versiones listas para edición:
  1) 01_SIN_SONIDO/          -> Video puro 1280x720 30fps sin pista de audio (-an)
  2) 02_CON_SONIDO_AMBIENTE/ -> Con sonido ambiente nativo de Flow (o cama ambiental suave si el clip es mudo)
  3) 03_CON_CANCION_PELICULA/-> Con el tramo musical exacto de la canción de la película correspondiente a su línea

Además genera:
  - 5 Compilados por Línea en 00_COMPILADOS_POR_LINEA/ (con la canción de la película)
  - 00_CATALOGO_RELLENOS_5_LINEAS.html (visor interactivo en 1 clic)
Costo API: $0 (100% ffmpeg local).
"""

from __future__ import annotations

import html
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
PELI = ROOT / "08_PELICULA_CHELO_VARGO_EL_ANESTESIOLOGO"
FLOW_CAP1 = PELI / "05_EXTERIORES_FLOW_ULTRA_CAP1"
YT_CLIPS = PELI / "04_ESCENAS_YOUTUBE_JINETES_CABALLO" / "01_CLIPS_CABALLO_Y_ESCENAS"
STEMS = PELI / "01_MUSICA_Y_STEMS"
SPLIT = STEMS / "08_CANCION_DIVIDIDA_POR_ACTOS"
OUT_BASE = PELI / "06_BANCO_ESCENAS_RELLENO_BROLL_POR_LINEAS"
COMP_DIR = OUT_BASE / "00_COMPILADOS_POR_LINEA"

# Tracks de la película asignados por línea narrativa
AUDIO_L1_SUCRE = SPLIT / "01_PARTE_1_INTRO_Y_VERSO_SUCRE_1m07.mp3"
AUDIO_L2_CLASICA = STEMS / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL.mp3"
AUDIO_L3_BENI = SPLIT / "02_PARTE_2_CORO_BENI_Y_ARIPLANTEATER_1m44.mp3"
AUDIO_L3_MOCOVI = SPLIT / "03_PARTE_3_DIEGO_CRUZ_MOCOVI_Y_SUCRE_1m20.mp3"
AUDIO_L4_CLASICA = STEMS / "05_EL_ANESTESIOLOGO_VERSION_INSTRUMENTAL_CLASICA_ORQUESTAL.mp3"
AUDIO_L5_PANDEMIA = SPLIT / "04_PARTE_4_PANDEMIA_PROFECIA_Y_SOLO_FINAL_1m09.mp3"

W, H, FPS = 1280, 720, 30


def run(cmd: list[str], desc: str, capture: bool = False) -> subprocess.CompletedProcess:
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode != 0:
        print(f"[ERROR] {desc}:\n{p.stderr[-1600:]}", file=sys.stderr)
        sys.exit(1)
    return p


def get_dur(path: Path) -> float:
    return float(
        run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            f"dur {path.name}",
            capture=True,
        ).stdout.strip()
    )


def has_audio_stream(path: Path) -> bool:
    out = run(
        ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(path)],
        f"has_audio {path.name}",
        capture=True,
    ).stdout.strip()
    return bool(out)


def process_clip(
    src: Path,
    line_dir: Path,
    slug: str,
    song_path: Path,
    song_offset: float,
) -> dict:
    """Genera las 3 versiones (sin sonido, sonido ambiente, con canción) + miniatura JPG."""
    d_mute = line_dir / "01_SIN_SONIDO"
    d_amb = line_dir / "02_CON_SONIDO_AMBIENTE"
    d_song = line_dir / "03_CON_CANCION_PELICULA"
    d_thumb = line_dir / "_thumbs"
    for d in (d_mute, d_amb, d_song, d_thumb):
        d.mkdir(parents=True, exist_ok=True)

    dur = get_dur(src)
    fo = max(0.5, dur - 0.8)

    out_mute = d_mute / f"{slug}_SIN_SONIDO.mp4"
    out_amb = d_amb / f"{slug}_CON_AMBIENTE.mp4"
    out_song = d_song / f"{slug}_CON_CANCION.mp4"
    out_thumb = d_thumb / f"{slug}.jpg"

    vf = (
        f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={W}:{H},eq=saturation=1.12:contrast=1.04:brightness=0.01,"
        f"fps={FPS},format=yuv420p"
    )

    # 1. SIN SONIDO (-an)
    run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(src), "-an",
            "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mute),
        ],
        f"mute {slug}",
    )

    # 2. CON SONIDO AMBIENTE (nativo de Flow normalizado o viento/atmósfera orgánica muy sutil si el clip YT es mudo)
    if has_audio_stream(src):
        af_amb = f"loudnorm=I=-18:TP=-1.5:LRA=9,afade=t=in:st=0:d=0.3,afade=t=out:st={fo:.2f}:d=0.7"
        run(
            [
                "ffmpeg", "-y", "-v", "error", "-i", str(out_mute), "-i", str(src),
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                "-af", af_amb, "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest", str(out_amb),
            ],
            f"amb native {slug}",
        )
        amb_kind = "Sonido nativo de Flow ULTRA"
    else:
        # Cama orgánica sutil de brisa/pampa filtrada (-26 dB) para rellenos mudos de YouTube
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(out_mute),
                "-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.06:sample_rate=48000:duration={dur:.2f}",
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                "-af", f"highpass=f=60,lowpass=f=420,tremolo=f=0.22:d=0.45,volume=-14dB,afade=t=in:st=0:d=0.5,afade=t=out:st={fo:.2f}:d=0.8",
                "-c:a", "aac", "-b:a", "128k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest", str(out_amb),
            ],
            f"amb wind {slug}",
        )
        amb_kind = "Brisa ambiental orgánica sutil"

    # 3. CON CANCIÓN DE LA PELÍCULA (acoplada al tramo exacto de su línea narrativa)
    song_dur = get_dur(song_path)
    ss = song_offset % max(1.0, song_dur - dur - 1.0)
    af_song = f"loudnorm=I=-15:TP=-1.2:LRA=9,afade=t=in:st=0:d=0.4,afade=t=out:st={fo:.2f}:d=0.8"
    run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(out_mute),
            "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", str(song_path),
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
            "-af", af_song, "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-movflags", "+faststart", "-shortest", str(out_song),
        ],
        f"song {slug}",
    )

    # Thumbnail limpio
    run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{min(2.5, dur * 0.4):.2f}", "-i", str(out_mute), "-frames:v", "1", "-vf", "scale=640:-2", "-q:v", "3", str(out_thumb)],
        f"thumb {slug}",
    )

    return {
        "slug": slug,
        "dur": dur,
        "amb_kind": amb_kind,
        "song_name": song_path.name,
        "mute": out_mute,
        "amb": out_amb,
        "song": out_song,
        "thumb": out_thumb,
    }


def build_line_compilation(line_id: str, title: str, items: list[dict], song_path: Path) -> Path | None:
    """Compila todos los rellenos de una línea en una secuencia continua con la canción de la película."""
    if not items:
        return None
    COMP_DIR.mkdir(parents=True, exist_ok=True)
    out_comp = COMP_DIR / f"COMPILADO_{line_id}.mp4"
    with tempfile.TemporaryDirectory(prefix=f"comp_{line_id}_") as td:
        tmp = Path(td)
        clist = tmp / "list.txt"
        clist.write_text("\n".join(f"file '{it['mute']}'" for it in items) + "\n", encoding="utf-8")
        raw_v = tmp / "raw.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(clist), "-c", "copy", str(raw_v)], f"concat {line_id}")
        cdur = get_dur(raw_v)
        fo = max(1.0, cdur - 1.6)
        run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(raw_v), "-stream_loop", "-1", "-i", str(song_path),
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", f"fade=t=in:st=0:d=0.4,fade=t=out:st={fo:.2f}:d=1.6,format=yuv420p",
                "-af", f"atrim=0:{cdur:.2f},loudnorm=I=-14.5:TP=-1.0:LRA=9,afade=t=in:st=0:d=0.4,afade=t=out:st={fo:.2f}:d=1.6",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest",
                str(out_comp),
            ],
            f"mux comp {line_id}",
        )
    print(f"  [COMPILADO] {out_comp.name} ({get_dur(out_comp):.1f}s, {out_comp.stat().st_size / 1e6:.2f} MB)")
    return out_comp


def write_html_catalog(catalog: list[dict]) -> Path:
    html_path = OUT_BASE / "00_CATALOGO_RELLENOS_5_LINEAS.html"
    sections_html = []
    for line in catalog:
        comp_link = ""
        if line["compiled"]:
            rel_c = line["compiled"].relative_to(OUT_BASE)
            comp_link = f'<a class="btn-comp" href="{html.escape(str(rel_c))}" target="_blank">▶ Ver Compilado de esta Línea ({line["comp_dur"]:.0f}s)</a>'

        cards = []
        for it in line["items"]:
            rel_t = it["thumb"].relative_to(OUT_BASE)
            rel_m = it["mute"].relative_to(OUT_BASE)
            rel_a = it["amb"].relative_to(OUT_BASE)
            rel_s = it["song"].relative_to(OUT_BASE)
            cards.append(f"""
            <div class="card">
              <img src="{html.escape(str(rel_t))}" alt="{html.escape(it['slug'])}">
              <div class="card-body">
                <h3>{html.escape(it['label'])}</h3>
                <p class="meta">{it['dur']:.1f} s · {html.escape(it['amb_kind'])}</p>
                <div class="btns">
                  <a href="{html.escape(str(rel_m))}" target="_blank">🔇 Sin Sonido</a>
                  <a href="{html.escape(str(rel_a))}" target="_blank">🌬 Ambiente</a>
                  <a class="gold" href="{html.escape(str(rel_s))}" target="_blank">🎵 Con Canción</a>
                </div>
              </div>
            </div>""")

        sections_html.append(f"""
        <section class="line-sec">
          <div class="sec-head">
            <div>
              <h2>{html.escape(line['title'])}</h2>
              <p class="sub">{html.escape(line['desc'])} · {len(line['items'])} escenas de relleno</p>
            </div>
            {comp_link}
          </div>
          <div class="grid">{''.join(cards)}</div>
        </section>""")

    doc = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Banco de Escenas de Relleno (7 Líneas) — El Anestesiólogo</title>
<style>
  body {{ margin:0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background:#0B080D; color:#F8F1E4; padding:28px; }}
  header {{ border-bottom:1px solid #F2B84B55; padding-bottom:16px; margin-bottom:28px; }}
  h1 {{ margin:0 0 6px; color:#F2B84B; font-size:28px; }}
  .lead {{ margin:0; color:#d8cbb8; font-size:15px; }}
  .line-sec {{ margin-bottom:36px; background:#151019; border:1px solid #F2B84B33; border-radius:14px; padding:20px; }}
  .sec-head {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:16px; }}
  h2 {{ margin:0; color:#F2B84B; font-size:20px; }}
  .sub {{ margin:4px 0 0; color:#bfb29f; font-size:13px; }}
  .btn-comp {{ background:#A8202A; color:#fff; text-decoration:none; padding:9px 14px; border-radius:8px; font-weight:600; font-size:13px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(270px, 1fr)); gap:16px; }}
  .card {{ background:#1D1723; border:1px solid #ffffff14; border-radius:10px; overflow:hidden; }}
  .card img {{ width:100%; height:152px; object-fit:cover; display:block; }}
  .card-body {{ padding:12px; }}
  .card h3 {{ margin:0 0 6px; font-size:14px; color:#F8F1E4; }}
  .meta {{ margin:0 0 10px; font-size:12px; color:#a99b88; }}
  .btns {{ display:flex; gap:6px; flex-wrap:wrap; }}
  .btns a {{ flex:1; text-align:center; background:#2B2333; color:#F8F1E4; text-decoration:none; padding:6px 6px; border-radius:6px; font-size:11.5px; font-weight:600; border:1px solid #ffffff1a; }}
  .btns a.gold {{ background:#F2B84B; color:#0B080D; border-color:#F2B84B; }}
</style>
</head>
<body>
  <header>
    <h1>🎬 Banco de Escenas de Relleno (B-Roll) en 7 Líneas — El Anestesiólogo</h1>
    <p class="lead">Cada escena incluye 3 pistas listas para montar: <b>Sin Sonido</b>, <b>Con Sonido Ambiente</b> y <b>Con la Canción de la Película</b> (1280×720 · 30 fps · $0 API).</p>
  </header>
  {''.join(sections_html)}
</body>
</html>"""
    html_path.write_text(doc, encoding="utf-8")
    return html_path


def main() -> None:
    lines_spec = [
        {
            "id": "LINEA_01_SUCRE_MI_ROCA_PRADEL_1953",
            "title": "Línea 01 · Sucre & Hacienda Mi Roca Pradel (1953–1968)",
            "desc": "Arquitectura terracota y blanco, pututus, balcón padre/hijo, Ciudad Blanca y claustro universitario",
            "song": AUDIO_L1_SUCRE,
            "clips": [
                ("01_dron_mi_roca_pradel_1953", "Dron Hacienda Mi Roca Pradel (1953)", FLOW_CAP1 / "01_dron_mi_roca_pradel_1953.mp4", 0.0),
                ("02_corredor_campanario_el_romeral", "Corredor, Maizal y Campanario (Flow ULTRA)", FLOW_CAP1 / "05_relleno_L1_corredor_campanario_1953.mp4", 8.0),
                ("03_campesinos_pututus_hacienda", "Campesinos con Pututus hacia la Hacienda", FLOW_CAP1 / "02_campesinos_pututus_hacienda_1953.mp4", 18.0),
                ("04_ventana_balcon_padre_chelo", "Ventana Terracota: Padre y Chelo Adolescente", FLOW_CAP1 / "03_ventana_balcon_padre_chelo_1953.mp4", 34.0),
                ("05_sucre_catedral_dron_yt", "Dron Catedral y Techos Blancos de Sucre", YT_CLIPS / "09_sucre_catedral_dron.mp4", 44.0),
                ("06_joven_kuchiuya_patio_rifle", "Joven Kuchiuya en Patio Colonial", YT_CLIPS / "03_joven_kuchiuya_rifle.mp4", 52.0),
                ("07_suc_ciudad_blanca_dron", "Dron Ciudad Blanca de Sucre (Flow ULTRA)", FLOW_CAP1 / "14_suc_ciudad_blanca_dron.mp4", 12.0),
                ("08_suc_claustro_universidad_1968", "Claustro Universitario de Piedra 1968 (Flow ULTRA)", FLOW_CAP1 / "15_suc_claustro_universidad_1968.mp4", 26.0),
                ("09_suc_calle_empedrada_faroles", "Calle Empedrada Nocturna con Faroles (Flow ULTRA)", FLOW_CAP1 / "16_suc_calle_empedrada_faroles.mp4", 40.0),
            ],
        },
        {
            "id": "LINEA_02_TRINIDAD_BENI_1980_1982_Y_ALBA",
            "title": "Línea 02 · Trinidad, Calle 9 de Abril (1980–1982) & Alba en Sombras",
            "desc": "Dron tropical, lluvia en galería colonial y amanecer poético en sombras PG-13",
            "song": AUDIO_L2_CLASICA,
            "clips": [
                ("01_dron_trinidad_calle_9_de_abril", "Dron Trinidad · Calle 9 de Abril (1980–82)", FLOW_CAP1 / "04_dron_trinidad_calle_9_de_abril.mp4", 0.0),
                ("02_alba_sombras_mosquitero_pg13", "Alba en Sombras tras Mosquitero (PG-13)", FLOW_CAP1 / "06_relleno_L2A_alba_sombras_mosquitero.mp4", 14.0),
                ("03_lluvia_nocturna_galeria_trinidad", "Lluvia Nocturna en Galería de Trinidad", FLOW_CAP1 / "07_relleno_L2B_lluvia_galeria_trinidad.mp4", 34.0),
                ("04_alba_01_siluetas_mosquitero_ventilador", "ALBA_01 · Siluetas bajo Mosquitero y Ventilador (PG-13 · Flow ULTRA)", FLOW_CAP1 / "46_alba_01_siluetas_mosquitero_ventilador.mp4", 18.0),
                ("05_alba_02_manos_perfil_trasluz_tul", "ALBA_02 · Manos y Perfiles a Trasluz de Tul (PG-13 · Flow ULTRA)", FLOW_CAP1 / "47_alba_02_manos_perfil_trasluz_tul.mp4", 32.0),
                ("06_alba_03_sombras_pared_cal_amanecer", "ALBA_03 · Sombras en Pared de Cal al Amanecer (PG-13 · Flow ULTRA)", FLOW_CAP1 / "48_alba_03_sombras_pared_cal_amanecer.mp4", 46.0),
                ("07_alba_04_amanecer_sereno_reposo_mosquitero", "ALBA_04 · Amanecer Sereno tras Mosquitero (PG-13 · Flow ULTRA)", FLOW_CAP1 / "49_alba_04_amanecer_sereno_reposo_mosquitero.mp4", 60.0),
            ],
        },
        {
            "id": "LINEA_03_PAMPA_BENI_CABALLOS_CHELO_DIEGO",
            "title": "Línea 03 · Pampa del Beni, Río Mamoré, Estancia El Teniente & Cabalgata (1981–1996)",
            "desc": "Llano abierto, tormenta, tropa de caballos, pista 1996 y todas las tomas de los dos jinetes",
            "song": AUDIO_L3_BENI,
            "clips": [
                ("01_rio_mamore_atardecer_beni", "Dron Río Mamoré y Sabana Inundada (Flow ULTRA)", FLOW_CAP1 / "08_relleno_L3_rio_mamore_atardecer.mp4", 0.0),
                ("02_beni_ganado_pampa", "Ganado en la Pampa Beniana", YT_CLIPS / "10_beni_ganado_pampa.mp4", 6.0),
                ("03_jinete_caballo_negro_palmeras", "Jinete en Caballo Negro bajo Palmeras", YT_CLIPS / "11_jinete_caballo_negro_palmeras.mp4", 14.0),
                ("04_dos_jinetes_sabana_palmeras", "Chelo y Diego en la Sabana Dorada", YT_CLIPS / "04_dos_jinetes_sabana_palmeras.mp4", 22.0),
                ("05_dos_jinetes_contraluz_galope", "Galope a Contraluz al Amanecer", YT_CLIPS / "05_dos_jinetes_contraluz_galope.mp4", 32.0),
                ("06_dos_jinetes_polvo_dorado", "Cabalgata Levantando Polvo Dorado", YT_CLIPS / "06_dos_jinetes_polvo_dorado.mp4", 44.0),
                ("07_dos_jinetes_carga_caballeria", "Carga en la Llanura Abierta", YT_CLIPS / "07_dos_jinetes_carga_caballeria.mp4", 56.0),
                ("08_dos_jinetes_selva_verde_rifles", "Chelo y Diego Cruzando la Selva Verde", YT_CLIPS / "13_dos_jinetes_selva_verde_rifles.mp4", 68.0),
                ("09_dos_jinetes_atardecer_heroico", "Dúo Heroico al Atardecer Beniano", YT_CLIPS / "12_dos_jinetes_atardecer_heroico.mp4", 78.0),
                ("10_fabricano_multitud_banderas", "Asedio en la Estancia (Multitud y Banderas)", YT_CLIPS / "08_fabricano_multitud_banderas.mp4", 86.0),
                ("11_ben_tormenta_pampa_inundada", "Tormenta Eléctrica sobre Sabana Inundada 1981 (Flow ULTRA)", FLOW_CAP1 / "17_ben_tormenta_pampa_inundada.mp4", 16.0),
                ("12_ben_estancia_teniente_caballos", "Estancia El Teniente al Alba con Caballos (Flow ULTRA)", FLOW_CAP1 / "18_ben_estancia_teniente_caballos.mp4", 38.0),
                ("13_ben_pista_avioneta_1996", "Pista Selvática y Avioneta Vintage 1996 (Flow ULTRA)", FLOW_CAP1 / "19_ben_pista_avioneta_1996.mp4", 60.0),
                ("14_ext_moc_puesto_mocovi_crepusculo", "Puesto Fronterizo de Mocoví al Crepúsculo (Flow ULTRA)", FLOW_CAP1 / "21_ext_moc_puesto_mocovi_crepusculo.mp4", 4.0),
                ("15_ext_gua_guayaramerin_mamore_noche", "Embarcadero Guayaramerín / Río Mamoré Nocturno (Flow ULTRA)", FLOW_CAP1 / "22_ext_gua_guayaramerin_mamore_noche.mp4", 28.0),
                ("16_ext_pro_ocho_herederos_beni_1996", "Los 8 Herederos del Beni al Atardecer 1996 (Flow ULTRA)", FLOW_CAP1 / "23_ext_pro_ocho_herederos_beni_1996.mp4", 50.0),
                ("17_cab_01_tropa_7_jinetes", "CAB_01 · Tropa de 7 Jinetes Kuchiuyas en la Pampa (Flow ULTRA)", FLOW_CAP1 / "26_cab_01_tropa_7_jinetes.mp4", 0.0),
                ("18_cab_02_tropa_5_cruce_rio", "CAB_02 · 5 Jinetes Cruzando Río del Beni (Flow ULTRA)", FLOW_CAP1 / "27_cab_02_tropa_5_cruce_rio.mp4", 10.0),
                ("19_cab_03_tropa_4_tormenta", "CAB_03 · 4 Jinetes bajo Tormenta y Palmeras (Flow ULTRA)", FLOW_CAP1 / "28_cab_03_tropa_4_tormenta.mp4", 20.0),
                ("20_cab_04_duo_dron_alto", "CAB_04 · Dron Alto: Solo 2 Jinetes en la Sabana (Flow ULTRA)", FLOW_CAP1 / "29_cab_04_duo_dron_alto.mp4", 32.0),
                ("21_cab_05_duo_perfil_lateral", "CAB_05 · Perfil Lateral Galope Chelo y Diego (Flow ULTRA)", FLOW_CAP1 / "30_cab_05_duo_perfil_lateral.mp4", 44.0),
                ("22_cab_06_duo_trasero_sol", "CAB_06 · Tres Cuartos Trasero hacia el Ocaso (Flow ULTRA)", FLOW_CAP1 / "31_cab_06_duo_trasero_sol.mp4", 56.0),
                ("23_cab_07_separacion_dos_a_uno", "CAB_07 · Separación al Alba: Dos a Uno (Flow ULTRA)", FLOW_CAP1 / "32_cab_07_separacion_dos_a_uno.mp4", 68.0),
                ("24_cab_08_solo_chelo_ocaso", "CAB_08 · Chelo Solo en Caballo Negro al Ocaso (Flow ULTRA)", FLOW_CAP1 / "33_cab_08_solo_chelo_ocaso.mp4", 80.0),
                ("25_duo_01_cruce_rio_atardecer", "DUO_01 · Chelo y Diego Cruzando Río al Atardecer (Flow ULTRA)", FLOW_CAP1 / "34_duo_01_cruce_rio_atardecer.mp4", 4.0),
                ("26_duo_02_selva_rayos_sol", "DUO_02 · Chelo y Diego en Selva con Rayos de Sol (Flow ULTRA)", FLOW_CAP1 / "35_duo_02_selva_rayos_sol.mp4", 16.0),
                ("27_duo_03_galope_tormenta_relampagos", "DUO_03 · Galope bajo Tormenta y Relámpagos (Flow ULTRA)", FLOW_CAP1 / "36_duo_03_galope_tormenta_relampagos.mp4", 28.0),
                ("28_duo_04_noche_luna_llena", "DUO_04 · Cabalgata Nocturna bajo Luna Llena (Flow ULTRA)", FLOW_CAP1 / "37_duo_04_noche_luna_llena.mp4", 42.0),
                ("29_duo_05_primer_plano_complicidad", "DUO_05 · Primer Plano de Complicidad (Flow ULTRA)", FLOW_CAP1 / "38_duo_05_primer_plano_complicidad.mp4", 54.0),
                ("30_duo_06_llegada_estancia_tranquera", "DUO_06 · Llegada a la Tranquera de la Estancia (Flow ULTRA)", FLOW_CAP1 / "39_duo_06_llegada_estancia_tranquera.mp4", 66.0),
            ],
        },
        {
            "id": "LINEA_04_QUIROFANO_ANESTESIA_1981_1996",
            "title": "Línea 04 · Quirófano, Hospital Materno Infantil & Anestesia (1981–1996)",
            "desc": "Hospital Materno Infantil, lámpara quirúrgica vintage, frasco de anestesia, Dr. Chelo y Dr. Elmer Vargo",
            "song": AUDIO_L4_CLASICA,
            "clips": [
                ("01_quirofano_vintage_lampara_anestesia", "Quirófano Vintage y Frasco de Anestesia (Flow ULTRA)", FLOW_CAP1 / "09_relleno_L4_quirofano_anestesia.mp4", 56.0),
                ("02_dr_chelo_quirofano_yt", "Dr. Chelo Vargo con Bata y Estetoscopio", YT_CLIPS / "01_dr_chelo_quirofano.mp4", 72.0),
                ("03_ext_hmi_hospital_materno_trinidad", "Hospital Materno Infantil de Trinidad 1980s (Flow ULTRA)", FLOW_CAP1 / "20_ext_hmi_hospital_materno_trinidad.mp4", 24.0),
                ("04_ext_elm_dr_elmer_quirofano_1996", "Dr. Elmer Vargo en Quirófano Acero-Azul 1996 (Flow ULTRA)", FLOW_CAP1 / "25_ext_elm_dr_elmer_quirofano_1996.mp4", 40.0),
            ],
        },
        {
            "id": "LINEA_05_PANDEMIA_2020_Y_ANFITRION_NOIR",
            "title": "Línea 05 · Pandemia 2020, El Anfitrión sin Nombre & Clímax Final",
            "desc": "Ventanal con lluvia nocturna, pulso de monitor, silueta noir del Anfitrión y acción final",
            "song": AUDIO_L5_PANDEMIA,
            "clips": [
                ("01_lluvia_2020_anfitrion_penumbra", "Ventanal con Lluvia y Anfitrión en Penumbra (Flow ULTRA)", FLOW_CAP1 / "10_relleno_L5_pandemia_anfitrion_noir.mp4", 0.0),
                ("02_jinete_revolver_sol_final", "Jinete Apuntando contra el Sol del Ocaso", YT_CLIPS / "02_jinete_revolver_sol.mp4", 44.0),
            ],
        },
        {
            "id": "LINEA_06_LA_PAZ_ALTIPLANO_Y_YUNGAS_1970_1982",
            "title": "Línea 06 · La Paz, Illimani, Yungas & Chapare (1970–1982)",
            "desc": "Hoya paceña e Illimani, plaza colonial en neblina 1980, descenso por Yungas y ruta del Chapare bajo lluvia",
            "song": AUDIO_L3_MOCOVI,
            "clips": [
                ("01_lpz_illimani_amanecer", "Dron La Paz e Illimani al Amanecer (Flow ULTRA)", FLOW_CAP1 / "11_lpz_illimani_amanecer.mp4", 0.0),
                ("02_lpz_plaza_murillo_1980", "Plaza Colonial La Paz en Neblina 1980 (Flow ULTRA)", FLOW_CAP1 / "12_lpz_plaza_murillo_1980.mp4", 22.0),
                ("03_lpz_yungas_descenso_beni", "Descenso Andes → Yungas → Trópico (Flow ULTRA)", FLOW_CAP1 / "13_lpz_yungas_descenso_beni.mp4", 44.0),
                ("04_ext_cha_chapare_lluvia_1981", "Ruta del Chapare bajo Lluvia Torrencial 1981 (Flow ULTRA)", FLOW_CAP1 / "24_ext_cha_chapare_lluvia_1981.mp4", 58.0),
            ],
        },
        {
            "id": "LINEA_07_ESCENAS_CON_DIALOGO_ESPANOL",
            "title": "Línea 07 · Escenas con Diálogo en Español — Personajes Kuchiuyas (1953–1996)",
            "desc": "100% cerdos/jabalíes humanoides antropomórficos hablando en español con sincronía labial (sin subtítulos)",
            "song": AUDIO_L4_CLASICA,
            "clips": [
                ("01_dial_01_balcon_1953_padre_hijo", "DIAL_01 · Balcón 1953: Don Maclovio y Chelo (Flow ULTRA)", FLOW_CAP1 / "40_dial_01_balcon_1953_padre_hijo.mp4", 0.0),
                ("02_dial_02_maestro_discipulo_1970", "DIAL_02 · Sucre 1970: Dr. Zacarías y Chelo (Flow ULTRA)", FLOW_CAP1 / "41_dial_02_maestro_discipulo_1970.mp4", 12.0),
                ("03_dial_03_pacto_chelo_diego_1981", "DIAL_03 · Beni 1981: Pacto Chelo y Diego Cruz (Flow ULTRA)", FLOW_CAP1 / "42_dial_03_pacto_chelo_diego_1981.mp4", 24.0),
                ("04_dial_04_hospital_trinidad_chelo_rosa", "DIAL_04 · Trinidad 1982: Dr. Chelo y Enf. Rosa (Flow ULTRA)", FLOW_CAP1 / "43_dial_04_hospital_trinidad_chelo_rosa.mp4", 38.0),
                ("05_dial_05_quirofano_1996_chelo_elmer", "DIAL_05 · Quirófano 1996: Chelo y Dr. Elmer (Flow ULTRA)", FLOW_CAP1 / "44_dial_05_quirofano_1996_chelo_elmer.mp4", 52.0),
                ("06_dial_06_prole_hijos_mesa_estancia", "DIAL_06 · Estancia 1996: Chelo y los 8 Hijos (Flow ULTRA)", FLOW_CAP1 / "45_dial_06_prole_hijos_mesa_estancia.mp4", 68.0),
            ],
        },
    ]

    catalog_data = []
    total_clips = 0
    for spec in lines_spec:
        line_dir = OUT_BASE / spec["id"]
        print(f"\n=== {spec['title']} ===", flush=True)
        built_items = []
        for slug, label, src_path, offset in spec["clips"]:
            if not src_path.is_file():
                print(f"  [PENDIENTE] Falta aún en disco: {src_path.name}")
                continue
            info = process_clip(src_path, line_dir, slug, spec["song"], offset)
            info["label"] = label
            built_items.append(info)
            total_clips += 1
            print(f"  [OK] {slug} ({info['dur']:.1f}s) -> Sin Sonido + Ambiente + Canción")

        comp = build_line_compilation(spec["id"], spec["title"], built_items, spec["song"])
        catalog_data.append(
            {
                "id": spec["id"],
                "title": spec["title"],
                "desc": spec["desc"],
                "items": built_items,
                "compiled": comp,
                "comp_dur": get_dur(comp) if comp else 0.0,
            }
        )

    cat_html = write_html_catalog(catalog_data)
    print(f"\n=== ¡BANCO DE RELLENOS COMPLETADO: {total_clips} ESCENAS × 3 MODOS = {total_clips * 3} CLIPS! ===")
    print(f"  Catálogo interactivo: {cat_html}")


if __name__ == "__main__":
    main()
