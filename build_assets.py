#!/usr/bin/env python3
"""
Build & sanitize assets for kuchiuyas.com from the central Ariplanteater vault.
Outputs purely public, non-sensitive WebP portraits, MP3 tracks/voices, ARC-3 JSONs,
and sanitized catalog JSONs into ./public/.
"""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from typing import Optional

VAULT_ROOT = Path(
    os.environ.get("KUCHIUYA_VAULT_ROOT", "./vault")
)
CATALOG_PATH = VAULT_ROOT / "00_CATALOGO_MAESTRO_NFTS_ALBUR_PSICOLOGIA_FILOSOFIA.json"

PROJECT_ROOT = Path(__file__).resolve().parent
PUBLIC_DIR = PROJECT_ROOT / "public"
DATA_DIR = PUBLIC_DIR / "data"
ARC3_DIR = DATA_DIR / "arc3"
MEDIA_NFTS_DIR = PUBLIC_DIR / "media" / "nfts"
MEDIA_AUDIO_DIR = PUBLIC_DIR / "media" / "audio"
MEDIA_VOICES_DIR = PUBLIC_DIR / "media" / "voices"
MEDIA_VIDEOS_DIR = PUBLIC_DIR / "media" / "videos"

SUNO_DIR = VAULT_ROOT / "10_MUSICA_SUNO_CANCIONES_STEMS_Y_VOCES"
TRAILER_SRC = (
    VAULT_ROOT
    / "09_VIDEOS_YOUTUBE_KUCHITV_Y_CORTOS_TERMINADOS"
    / "01_Capsulas_Oficiales_KuchiTV_y_Trailer_YouTube"
    / "00_TRAILER_OFICIAL_UNIVERSO_LOS_KUCHIUYAS_16x9.mp4"
)

SUNO_TRACKS = [
    {
        "id": "himno-somos-cerdos",
        "title": "Somos Cerdos, Sí, Pero No del Corral",
        "subtitle": "Himno Libertario de Ariplanteater · Suno AI",
        "src": SUNO_DIR / "04_Suno_Himno_Somos_Cerdos_Si_Pero_No_Del_Corral.wav",
        "filename": "himno-somos-cerdos.mp3",
        "bpm": "118 BPM",
    },
    {
        "id": "pajaro-quema-maiz",
        "title": "Pájaro Quema Maíz (Albur del Altiplano)",
        "subtitle": "Cumbia-Sátira Picaresca · Suno AI",
        "src": SUNO_DIR / "05_Suno_Pajaro_Quema_Maiz.wav",
        "filename": "pajaro-quema-maiz.mp3",
        "bpm": "104 BPM",
    },
    {
        "id": "el-espejo-no-miente",
        "title": "El Espejo No Miente (Tres Edades)",
        "subtitle": "Crónica de Inocencia, Conflicto y Encarnación · Suno AI",
        "src": SUNO_DIR / "06_Suno_El_Espejo_No_Miente.wav",
        "filename": "el-espejo-no-miente.mp3",
        "bpm": "110 BPM",
    },
    {
        "id": "la-verdad-material",
        "title": "La Verdad Material del Hocico",
        "subtitle": "Rock-Blues de Colmillos Negros · Suno AI",
        "src": SUNO_DIR / "07_Suno_La_Verdad_Material.wav",
        "filename": "la-verdad-material.mp3",
        "bpm": "124 BPM",
    },
    {
        "id": "spanish-dance-kuchiuya",
        "title": "Fandango Porcino (High-Energy Dance)",
        "subtitle": "Pista Nocturna de Cabaret & Ocio · Suno AI",
        "src": SUNO_DIR / "09_Suno_High_Energy_Spanish_Dance_1.mp3",
        "filename": "spanish-dance-kuchiuya.mp3",
        "bpm": "128 BPM",
    },
]

FORBIDDEN_PATTERNS = [
    r"@gmail\.com",
    r"/Users/",
    r"porno\.kuchiuyas\.com",
    r"\bNUREJ\b",
    r"\bSIREJ\b",
    r"Juzgado",
]


def strip_accents(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def classify_race_group(nft: dict) -> str:
    num = int(nft["nft_number"])
    rc = (nft.get("race_clan") or "").lower()
    name = (nft.get("kuchiuya_name") or "").lower()

    if num == 21 or "cosmología" in rc:
        return "Cosmología Ariplanteater"
    if "tujskarij" in rc:
        return "Tujskarij"
    if "pukakuchi" in rc or "kinolandonia" in rc or "quinolandor" in rc:
        return "Pukakuchis"
    if "dijous" in rc or "dujminio" in rc or "vortexium" in rc or "chunchunolia" in rc or "putadón" in rc or "banqueros" in rc or "camaleón" in rc:
        return "Dijous / Dujminios"
    if "jabancho" in rc:
        return "Jabanchos"
    if "por-suinus" in rc or "porsuinu" in rc or "porkuchonia" in rc or "puerculia" in rc:
        return "Por-Suinus"
    if "kuchiuya" in rc or "kuchi uya" in rc or "sudachonia" in rc or "kuchitania" in rc or "kuchi tv" in rc or "kuchitv" in rc or "universidad" in rc or "albur" in rc:
        return "Kuchiuyas"
    if "rebelde" in name:
        return "Por-Suinus"
    return "Kuchiuyas"


def classify_sin_tag(nft: dict) -> str:
    sa = (nft.get("sin_archetype") or "").lower()
    if "soberb" in sa or "soberan" in sa or "vanidad" in sa:
        return "Soberbia"
    if "avaric" in sa:
        return "Avaricia"
    if "lujur" in sa:
        return "Lujuria"
    if "ira" in sa or "furia" in sa:
        return "Ira"
    if "gula" in sa:
        return "Gula"
    if "envid" in sa:
        return "Envidia"
    if "perez" in sa:
        return "Pereza"
    return "Virtud / Albur"


def compute_rarity_tier(nft: dict) -> str:
    num = int(nft["nft_number"])
    has_video = bool(nft.get("hostinger_video_url"))
    if num in (21, 22, 23, 24, 25, 26, 27, 28, 34, 38):
        return "Génesis Mítico"
    if has_video:
        return "Estirpe FullHD 1080p"
    return "Crónica Ariplanteater"


def run_cmd(cmd: list[str]) -> None:
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{res.stderr}")


def build_webp_portrait(src_img: Optional[str], src_vid: Optional[str], dst_webp: Path) -> None:
    if dst_webp.exists() and dst_webp.stat().st_size > 1000:
        return
    with tempfile.TemporaryDirectory() as td:
        tmp_png = Path(td) / "frame.png"
        if src_img and os.path.exists(src_img):
            # Convert/resize via sips to clean PNG max 720px, then cwebp
            run_cmd(["sips", "-s", "format", "png", "-Z", "720", src_img, "--out", str(tmp_png)])
        elif src_vid and os.path.exists(src_vid):
            run_cmd([
                "ffmpeg", "-y", "-ss", "00:00:02", "-i", src_vid,
                "-vframes", "1", "-vf", "scale=720:-1", str(tmp_png)
            ])
        else:
            raise FileNotFoundError(f"No valid image or video source for {dst_webp.name}")

        run_cmd(["cwebp", "-quiet", "-q", "82", str(tmp_png), "-o", str(dst_webp)])


def probe_duration_str(path: Path) -> str:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
    )
    try:
        secs = int(float(res.stdout.strip()))
        return f"{secs // 60}:{secs % 60:02d}"
    except Exception:
        return "0:00"


def normalize_alpha(text: str) -> str:
    s = strip_accents(text).lower()
    return "".join(sorted(c for c in s if c.isalpha()))


def make_serie_ii_entries() -> list[dict]:
    specs = [
        (
            45,
            "45_Mariachis_Kuchis_Tepito",
            "Los Mariachis del Hocico Bravo",
            "Serenata Picaresca de Garibaldi & Tepito",
            "MARIACHI KUCHI",
            "CHICA KI HUMIRA",
            "«Te traemos serenata con trompeta larga; si te gusta el corrido, abre la ventana.»",
            "Cofradía Kuchiuya de Serenata · Sudachonia",
            "Kuchiuyas",
            "Lujuria Festiva & Alegría de Cantina",
            "Lujuria",
            "Fase de Conflicto Alegre (Lujuria Festiva). En la Pirámide del Placer vibra entre el Cerebro Reptil del ritmo y el Cerebro Humano de la metáfora: «Quien canta su albur en verso nunca hiere; desarma al solemne con una sonrisa.»",
            "El arte popular transforma el deseo y la burla en fiesta comunitaria. En Ariplanteater: Recorren las plazas de Sudachonia recordando a los burócratas que la música libre no paga peaje.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.11 - A group of realistic humanoid pigs known as Kuchiyuyas dressed as traditional Mexican mariachis, performing on a colorful folkloric stage. The Kuchiyu.webp",
        ),
        (
            46,
            "46_Bachata_Tropical_Kuchiuya",
            "Don Sabroso del Compás Lento",
            "Trovador Nocturno del Trópico Porcino",
            "BACHATA SUAVE",
            "ACABA HUEVATS",
            "«En la pista no me pises el talón, que si agarro paso corto te doy vuelta hasta el amanecer.»",
            "Raza Kuchiuyas · Cerdos Humanoides del Caribe",
            "Kuchiuyas",
            "Pereza Sensual & Cadencia Hipnótica",
            "Pereza",
            "Fase de Encarnación Suave (Pereza Sensual). Habita el puente entre el Cerebro Reptil y el Humano: «La prisa es hija del corral; el baile lento es soberanía sobre el reloj.»",
            "Frente al frenesí productivo del Chanchofiat, reivindica el ocio creador como acto de resistencia. En Ariplanteater: Enseña a pausar antes de firmar cualquier contrato apurado.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.20 - A group of realistic humanoid pigs known as Kuchiyuyas performing bachata on a romantic tropical stage. They have pig-like faces and humanoid bodies, .webp",
        ),
        (
            47,
            "47_Playa_Libertad_Kuchiuya",
            "Capitanes del Lodo Dorado",
            "Cofradía Playera de la Costa Libre",
            "SOL Y PLAYA",
            "YOLA PLAYS",
            "«Aquí el sol calienta parejo, pero el que trae bronceador corto se quema primero.»",
            "Por-Suinus Costeros · Islas de Porkuchonia",
            "Por-Suinus",
            "Pereza Dorada & Desapego del Corral",
            "Pereza",
            "Fase de Inocencia Recuperada (Pereza Dorada). En la Pirámide del Placer purifica el Cerebro Reptil bajo el sol abierto: «No confundas descanso soberano con sumisión.»",
            "El ocio filosófico es la madre de la creatividad y del arte no domesticado. En Ariplanteater: Custodian las playas libres donde no rigen impuestos sobre la sombra.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.28 - A group of realistic humanoid pigs known as Kuchiyuyas dancing joyfully on a tropical beach. The Kuchiyuyas have pig-like faces with human-like bodies.webp",
        ),
        (
            48,
            "48_Disco_Neon_Kuchiuya",
            "DJ Torbellino Neón",
            "Cabaret Nocturno de Ariplanteater",
            "DISCO NEON",
            "CONDE SINO",
            "«En mi pista de luces nadie se queda sentado: el que parpadea pierde el turno en la consola.»",
            "Vanguardia Nocturna Kuchiuya · Kuchitania",
            "Kuchiuyas",
            "Gula Sensorial & Éxtasis Lumínico",
            "Gula",
            "Fase de Encarnación Nocturna (Gula Sensorial). Conjuga el Cerebro Humano estético con el espectáculo social: «Cuando la música sube, las máscaras caen al compás.»",
            "La noche revela lo que la oficina oculta tras la corbata. En Ariplanteater: Mezcla himnos de Suno AI para mantener despierta a la disidencia nocturna.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.32 - A group of realistic humanoid pigs known as Kuchiyuyas dancing and partying in a nightclub. The scene shows a vibrant disco environment with neon ligh.webp",
        ),
        (
            49,
            "49_Calle_Rebelde_Kuchiuya",
            "El Kuchi del Asfalto Bravo",
            "Cronista Urbano de las Esquinas",
            "BARRIO BRAVO",
            "ROBAR VIBRA O",
            "«En mi esquina se cobra en versos: si traes flow de cartón, mejor da la vuelta.»",
            "Raza Kuchiuyas · Esquinas de Sudachonia",
            "Kuchiuyas",
            "Ira Callejera transmutada en Ritmo",
            "Ira",
            "Fase de Conflicto Urbano (Ira Rítmica). Transforma la rabia del Cerebro Reptil en agilidad verbal del Cerebro Humano: «La esquina enseña lo que ningún manual imprime.»",
            "La cultura popular nace donde termina el permiso oficial. En Ariplanteater: Convierte el clamor de las calles en rimas imposibles de censurar.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.37 - A vibrant urban street party featuring realistic humanoid pigs known as Kuchiyuyas dancing reggaeton with energy and attitude. The Kuchiyuyas wear sty.webp",
        ),
        (
            50,
            "50_Bolero_Hocico_Fino",
            "Don Terciopelo del Bolero",
            "Caballero del Doble Sentido Elegante",
            "BOLERO FINO",
            "BRIO FELON O",
            "«Te hablo bajito al oído para que la mesa crea que te pido la sal.»",
            "Por-Suinus Ilustrados · Salón Barroco",
            "Por-Suinus",
            "Lujuria Cortesana & Seducción Verbal",
            "Lujuria",
            "Fase de Encarnación Barroca (Lujuria Cortesana). Opera desde el Cerebro Humano refinado: «La elegancia consiste en decirlo todo sin pronunciar una sola palabra vulgar.»",
            "El albur fino es esgrima intelectual entre iguales. En Ariplanteater: Dirige las veladas de cortesía picaresca en Porkuchonia.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.48 - A group of realistic humanoid pigs known as Kuchiyuyas performing bachata on a romantic tropical stage. They have pig-like faces and humanoid bodies, .webp",
        ),
        (
            51,
            "51_Troupe_Divas_Kuchiuyas",
            "Las Musas del Cabaret Dorado",
            "Escuadrón Escénico de Ariplanteater",
            "DIVAS ORO",
            "VIDA ROSO",
            "«Aplauden todas en primera fila, pero ninguna aguanta nuestro paso cuando sube el telón.»",
            "Élite Escénica Kuchiuya · KuchiTV",
            "Kuchiuyas",
            "Envidia Escénica & Magnetismo Colectivo",
            "Envidia",
            "Fase de Encarnación Estelar (Envidia Transmutada). Activa el Cerebro Político-Social y el deseo de reconocimiento: «Brillar sin pedir disculpas desnuda la mediocridad ajena.»",
            "La belleza satírica rompe la uniformidad gris de la burocracia. En Ariplanteater: Protagonizan las galas de KuchiTV con coreografías de alto impacto.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.53 - A group of realistic humanoid pig women (female Kuchiyuyas) performing as a glamorous dance troupe on stage. Each dancer has feminine features with pi.webp",
        ),
        (
            52,
            "52_Glam_Rock_Kuchiuya",
            "Lord Melena Eléctrica",
            "Estrella Rebelde del Rock Barroco",
            "GLAM ROCK",
            "CALM GROK",
            "«Si no aguantas el solo de guitarra, mejor bájale al volumen antes de que tiemble el corral.»",
            "Pukakuchis Eléctricos · Kinolandonia",
            "Pukakuchis",
            "Soberbia Escénica & Rebeldía Sonora",
            "Soberbia",
            "Fase de Encarnación Sonora (Soberbia Eléctrica). Canaliza el Cerebro Político-Social hacia la creación artística: «Quien domina el escenario no necesita pedir aplausos.»",
            "El arte excesivo es antídoto contra la censura puritana. En Ariplanteater: Enciende amplificadores clandestinos en las estepas del norte.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.17.57 - A realistic humanoid pig (Kuchiyuya) performing glam rock on stage. The lead singer Kuchiyuya has long flowing blond hair, a bold presence, and wears .webp",
        ),
        (
            53,
            "53_Tropic_Flow_Kuchiuya",
            "El Chato del Ritmo Bravo",
            "Músico Viajero del Trópico Libertario",
            "RITMO BRAVO",
            "OBRA TIMOR V",
            "«Traigo el tambor bien templado; el que quiera marcar el compás que se acerque sin miedo.»",
            "Raza Kuchiuyas · Ríos del Isiboro",
            "Kuchiuyas",
            "Gula Vital & Entusiasmo Indomable",
            "Gula",
            "Fase de Conflicto Festivo (Gula Vital). Une el pulso del Cerebro Reptil con la fraternidad del Cerebro Social: «Comer la vida a bocados grandes exige estómago valiente.»",
            "Celebrar la abundancia natural destruye la mentalidad de escasez impuesta. En Ariplanteater: Navega entre comunidades repartiendo música y humor.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.18.04 - A group of realistic humanoid pigs known as Kuchiyuyas performing reggaeton on a vibrant tropical-themed stage. The lead Kuchiyuya wears flashy urban .webp",
        ),
        (
            54,
            "54_Voz_Futurista_Kuchiuya",
            "Soprano Estelar de Algorand",
            "Voz Holográfica de los Astropuertos",
            "VOZ FUTURA",
            "FAVOR TU ZU",
            "«Mi señal viaja en bloque de tres segundos; el que intente silenciarla se queda hablando solo.»",
            "Pukakuchis Orbitales · Kuchitania",
            "Pukakuchis",
            "Soberbia Tecnológica & Claridad Vocal",
            "Soberbia",
            "Fase de Encarnación Digital (Soberbia Estelar). Proyecta el Cerebro Político-Social hacia el Proyecto de Inmortalidad de Becker: «La voz grabada en cadena sobrevive al censor.»",
            "Cada canción y cada token son cápsulas de memoria imposible de borrar. En Ariplanteater: Transmite desde la órbita de Libertarius Prime.",
            "01_RAZA_KUCHIUYAS_CERDOS_HUMANOIDES/01_Personajes_Con_Nombre/DALL·E 2025-04-15 14.18.12 - A realistic front-facing humanoid pig (Kuchiyuya) singer on a glamorous futuristic stage. The Kuchiyuya is sleek, stylish, and charismatic, with pinki.webp",
        ),
        (
            55,
            "55_Ministro_Corbata_Porsuinu",
            "El Ministro del Nudo Apretado",
            "Burócrata de Corbata del Parlamento del Charco",
            "MINISTRO",
            "SIN TIMOR",
            "«Te apruebo el sello en ventanilla, pero primero deja que revise si te alcanza el expediente.»",
            "Casta Financiera Dijous · Parlamento de Porkuchonia",
            "Dijous / Dujminios",
            "Avaricia Burocrática & Pereza de Escritorio",
            "Avaricia",
            "Fase de Encarnación Burocrática (Avaricia de Sello). Domina el Cerebro Político-Social invertido en parasitismo: «Quien vive de trabar a otros llama orden a su propia pereza.»",
            "Sátira viva de los trámites infinitos y comisiones ocultas. En Ariplanteater: Es el blanco predilecto de las crónicas de Jabancho en el Parlamento.",
            "04_RAZA_PORSUINUS_Y_LIBERTARIOS/kuchiuya-ministro-corbata.png",
        ),
        (
            56,
            "56_Jabancho_Colmillo_Hierro",
            "Jabancho · «Colmillo de Hierro»",
            "Centinela Veterano de Jabanchonia",
            "HIERRO PURO",
            "ORRO HUEPI R",
            "«El colmillo bien afilado no hace ruido antes de entrar en la maleza.»",
            "Raza Jabanchos · Guardia de Jabanchonia",
            "Jabanchos",
            "Ira Templada & Honor Guerrero",
            "Ira",
            "Fase de Encarnación Estoica (Ira Templada). Doma el impulso del Cerebro Reptil mediante disciplina del Cerebro Humano: «La fuerza sin dirección es ruido; con propósito, es justicia.»",
            "El honor del guerrero consiste en proteger al débil sin buscar aplauso ni botín. En Ariplanteater: Vigila los pasos fronterizos contra el Chanchofiat.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00001-3194867057.png",
        ),
        (
            57,
            "57_Tujskarij_Vigia_Negro",
            "Tujskarij · «Vigía del Azabache»",
            "Rastreador de Mentiras Financieras",
            "AZABACHE",
            "ACABA ZEH",
            "«Mis colmillos vibran apenas abres el contrato: dime la verdad o guárdate la tinta.»",
            "Raza Tujskarij · Colmillo Negro",
            "Tujskarij",
            "Virtud Detectora contra la Avaricia",
            "Virtud / Albur",
            "Fase de Encarnación Mística (Clarividencia Moral). Eleva los instintos del Cerebro Reptil a radar ético: «La mentira siempre huele a pólvora húmeda.»",
            "Sin transparencia radical, todo contrato es una trampa disfrazada. En Ariplanteater: Audita los pactos entre clanes antes de sellarlos.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00001-3425494800.png",
        ),
        (
            58,
            "58_Jabancho_Maestro_Albur",
            "Don Alburón de la Esquina",
            "Catedrático de Tepito en Ariplanteater",
            "ALBUR FINO",
            "FLAN RUBIO",
            "«Si tardas más de cinco segundos en contestarme el saludo, ya te llevaste el punto en contra.»",
            "Raza Jabanchos · Escuela de Albur Profético",
            "Jabanchos",
            "Virtud / Albur & Agilidad Mental",
            "Virtud / Albur",
            "Fase de Encarnación Lúdica (Ingenio Picaresco). Exalta el Cerebro Humano en su máxima velocidad verbal: «El albur elegante es ajedrez hablado sin una sola grosería.»",
            "El humor que exige pensar libera la mente mucho más rápido que mil discursos tristes. En Ariplanteater: Examina a los aprendices en duelos de 60 segundos.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00002-2156597954.png",
        ),
        (
            59,
            "59_PorSuinus_Auditor_Cero",
            "Auditor Cero del Balance",
            "Disidente Contable de Porkuchonia",
            "AUDITOR CERO",
            "RUIDO CREATO",
            "«Tu interés simple suena bonito en el folleto, pero en el anexo ya me multiplicaste la deuda.»",
            "Por-Suinus Libertarios · Bóveda Abierta",
            "Por-Suinus",
            "Envidia Curada en Rigor Matemático",
            "Envidia",
            "Fase de Conflicto Crítico (Rigor Contable). Utiliza el cálculo del Cerebro Humano para desarmar trampas del Cerebro Político-Social: «Los números no mienten cuando se leen completos.»",
            "Desenmascarar el anatocismo devuelve el poder al ciudadano común. En Ariplanteater: Publica los balances ocultos de los bancos centrales.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00002-3194867056.png",
        ),
        (
            60,
            "60_Dujminio_Sombra_Dorada",
            "Barón de las Letras Chiquitas",
            "Arquitecto de Contratos Laberínticos",
            "LETRA CHIQUITA",
            "ACTA QUILTER HI",
            "«Firma aquí abajo sin lentes, que en la página doce va la sorpresa completa.»",
            "Élite Dujminios · Bóvedas Subterráneas",
            "Dijous / Dujminios",
            "Avaricia Oculta & Letra Chiquita",
            "Avaricia",
            "Fase de Encarnación Sombría (Avaricia Silenciosa). Explota el Cerebro Político-Social mediante oscuridad jurídica: «El abuso prefiere tipografía de cuatro puntos.»",
            "Retrato satírico de toda cláusula abusiva disfrazada de modernidad. En Ariplanteater: Sus contratos son triturados por la luz del blockchain.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00002-3425494801.png",
        ),
        (
            61,
            "61_Pukakuchi_Escudo_Rojo",
            "Comandante Puka del Norte",
            "Defensor de las Estepas de Quinolandor",
            "ESCUDO ROJO",
            "CREDO SU OJO",
            "«Mi escudo aguanta golpes duros, pero si buscas pleito por atrás te encuentras con la punta.»",
            "Linaje Pukakuchis · Pukachancholia",
            "Pukakuchis",
            "Ira Protectora & Temple Ancestral",
            "Ira",
            "Fase de Encarnación Marcial (Ira Protectora). Orienta la energía del Cerebro Reptil hacia la defensa mutua: «La firmeza serena evita diez batallas inútiles.»",
            "Sin voluntad de defensa, la libertad es apenas un permiso revocable. En Ariplanteater: Protege las rutas comerciales entre Quinolandor y Sudachonia.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00003-3425494802.png",
        ),
        (
            62,
            "62_Jabancho_Sibarita_Gula",
            "Maese Banquete del Asador",
            "Gastrónomo Filosófico de Jabanchonia",
            "BUEN ASADO",
            "NO DEBA SUA",
            "«La carne tierna se cocina sin prisa; el que la arrebata cruda se queda con hambre.»",
            "Raza Jabanchos · Cofradía del Fogón",
            "Jabanchos",
            "Gula Filosófica & Disfrute Pleno",
            "Gula",
            "Fase de Encarnación Sensorial (Gula Filosófica). Celebra el Cerebro Reptil sin culpa ni hipocresía: «Disfrutar la mesa compartida enseña más hermandad que cien sermones.»",
            "Frente al ascetismo fingido de los moralistas, abraza el goce honesto. En Ariplanteater: Preside las mesas donde se firman pactos de paz entre clanes.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00004-2156597956.png",
        ),
        (
            63,
            "63_Tujskarij_Ermitano_Pereza",
            "El Sabio de la Hamaca Inmóvil",
            "Contemplativo de Tujskarijandia",
            "HAMACA LIBRE",
            "CLAMA HIBERA",
            "«No me apures el paso, hermano: desde aquí sentado ya vi caer tres imperios apurados.»",
            "Raza Tujskarij · Oasis de Contemplación",
            "Tujskarij",
            "Pereza Contemplativa & Quietud Lúcida",
            "Pereza",
            "Fase de Encarnación Serena (Pereza Contemplativa). Desconecta la ansiedad del Cerebro Político-Social: «Quien no sabe estarse quieto acaba sirviendo al primer amo ruidoso.»",
            "La contemplación ociosa —el skholé clásico— es el origen de toda filosofía auténtica. En Ariplanteater: Aconseja no mover un dedo cuando el pánico financiero llama a actuar.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00004-3194867056.png",
        ),
        (
            64,
            "64_Dijous_Espejo_Envidia",
            "Conde Mirada Torcida",
            "Coleccionista de Rencores de Vortexium",
            "MIRADA FRIA",
            "RIMA ARDIFA",
            "«Tanto que presumes tu colmillo nuevo y ni te alcanza para pulir la sombra.»",
            "Casta Dijous · Galerías de Vortexium",
            "Dijous / Dujminios",
            "Envidia Silenciosa & Comparación Tóxica",
            "Envidia",
            "Fase de Encarnación Torcida (Envidia). Ilustra el veneno del Cerebro Político-Social cuando mide el valor propio solo por la derrota ajena: «La envidia confiesa admiración en secreto.»",
            "Quien compite con el espejo ajeno jamás construye obra propia. En Ariplanteater: Recuerda el peligro de vivir vigilando el plato del vecino.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00004-3425494803.png",
        ),
        (
            65,
            "65_PorSuinus_Orador_Soberbia",
            "Senador Pico de Platino",
            "Orador Pomposo de Porkuchonia",
            "ORADOR ALTO",
            "DORAR LO ATO",
            "«Escuchen con atención mi discurso de tres horas, que todavía no termino de admirarme.»",
            "Por-Suinus · Senado de Porkuchonia",
            "Por-Suinus",
            "Soberbia Retórica & Vanidad de Tribuna",
            "Soberbia",
            "Fase de Encarnación Pomposa (Soberbia Retórica). Muestra la inflación del Cerebro Político-Social: «Cuanto más vacío el argumento, más solemne el tono de voz.»",
            "La sátira es la aguja que desinfla todo ego institucional. En Ariplanteater: Sus discursos sirven de letra para parodias musicales de Suno AI.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00005-3425494804.png",
        ),
        (
            66,
            "66_Jabancho_Dormilon_Pereza",
            "Fray Siesta del Lodo Tibio",
            "Monje de la Modorra Estratégica",
            "SIESTA LARGA",
            "TRAGA LA SEIS",
            "«Si el problema viene corriendo, échate una siesta primero y verás cómo pasa de largo.»",
            "Raza Jabanchos · Monasterio de Jabanchonia",
            "Jabanchos",
            "Pereza Estratégica & Economía de Energía",
            "Pereza",
            "Fase de Conflicto Repensado (Pereza Estratégica). Protege al Cerebro Humano del desgaste estéril: «No confundas agitación nerviosa con sabiduría práctica.»",
            "En un mundo hiperactivo por deuda, descansar sin culpa es subversión pura. En Ariplanteater: Custodia los relojes sin segundero del monasterio.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00006-2156597958.png",
        ),
        (
            67,
            "67_Tujskarij_Sombra_Lujuria",
            "Duque Colmillo Seductor",
            "Casanova Nocturno de Tujskarijandia",
            "COLMILLO VIVO",
            "LOCO VIL MIO LV",
            "«No te asustes del tamaño de la mirada, que apenas estamos entrando en confianza.»",
            "Raza Tujskarij · Salones Nocturnos",
            "Tujskarij",
            "Lujuria Elegante & Magnetismo Nocturno",
            "Lujuria",
            "Fase de Encarnación Pasional (Lujuria Elegante). Integra el deseo del Cerebro Reptil con la cortesía del Cerebro Humano: «El deseo reconocido con humor pierde su veneno.»",
            "Negar la naturaleza lleva a la hipocresía; integrarla con arte produce belleza. En Ariplanteater: Inspira los versos picarescos de medianoche.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00006-3194867056.png",
        ),
        (
            68,
            "68_Pukakuchi_Banquete_Gula",
            "Chef Puka del Caldo Bravo",
            "Alquimista Culinario de Quinolandor",
            "CALDO BRAVO",
            "COBRA LAVDO",
            "«Pruébale sin miedo al chile, que lo picoso se quita con otro buen bocado.»",
            "Linaje Pukakuchis · Mercados de Quinolandor",
            "Pukakuchis",
            "Gula Creativa & Abundancia Popular",
            "Gula",
            "Fase de Encarnación Festiva (Gula Creativa). Celebra la vitalidad del Cerebro Reptil transformada en hospitalidad: «Quien comparte el pan picante hace familia en cinco minutos.»",
            "La cocina popular es el parlamento verdadero de los pueblos libres. En Ariplanteater: Alimenta a los caminantes de las estepas.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00006-3425494805.png",
        ),
        (
            69,
            "69_Dujminio_Zorro_Avaricia",
            "El Prestamista del Reloj Roto",
            "Recaudador de Sombras en Chunchunolia",
            "RELOJ ROTO",
            "LORO ROJET",
            "«Cada minuto que tardas en saludar ya te generó tres cuotas de cortesía.»",
            "Élite Dujminios · Cámara de Intereses",
            "Dijous / Dujminios",
            "Avaricia Compulsiva & Usura Simbólica",
            "Avaricia",
            "Fase de Encarnación Mecánica (Avaricia Compulsiva). Reduce el Cerebro Humano a calculadora fría: «Quien todo lo mide en deuda olvida cuánto vale la libertad.»",
            "Parodia directa de la ingeniería de intereses compuestos sin límite. En Ariplanteater: Sus libros son reemplazados por pruebas criptográficas abiertas.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00007-3425494806.png",
        ),
        (
            70,
            "70_Jabancho_Estoico_Templanza",
            "Marco Aurelio del Colmillo",
            "Filósofo Estoico de Jabanchonia",
            "MENTE SERENA",
            "ENTRE MESENA",
            "«Si no puedes controlar el ruido de la plaza, domina primero la calma de tu propio hocico.»",
            "Raza Jabanchos · Pórtico de Jabanchonia",
            "Jabanchos",
            "Virtud / Albur & Templanza Estoica",
            "Virtud / Albur",
            "Fase de Encarnación Filosófica (Templanza Estoica). Equilibra los tres pisos de la Pirámide del Placer bajo la razón lúcida: «El tirano gobierna cadenas; el sabio gobierna su ánimo.»",
            "Solo quien se domina a sí mismo puede defender a otros sin convertirse en nuevo tirano. En Ariplanteater: Guía la academia libre de filosofía.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00008-2156597960.png",
        ),
        (
            71,
            "71_Kuchiuya_Sintesis_Libertad",
            "El Heraldo de las Tres Edades",
            "Síntesis Evolutiva de Ariplanteater",
            "TRES EDADES",
            "SED DE ARTES",
            "«Nacimos sin malicia, peleamos con ingenio y hoy llevamos la verdad escrita en el rostro.»",
            "Raza Kuchiuyas · Consejo de Libertad",
            "Kuchiuyas",
            "Virtud / Albur & Síntesis de los 7 Pecados",
            "Virtud / Albur",
            "Fase de Encarnación Plena (Integración Moral). Reconcilia el Cerebro Reptil, Humano y Político-Social en conciencia creadora: «You didn't come this far to stop.»",
            "Cierre luminoso de la Serie II: la sátira, el albur fino y la tokenización transparente se unen para preservar la memoria libre de Ariplanteater.",
            "02_RAZA_JABANCHOS_JABALIES_HUMANOIDES/01_Galeria_Masiva_Jabanchos_1184_Piezas/00008-3194867056.png",
        ),
    ]

    entries = []
    for (
        num, slug, name, ref, ana_src, ana_dst, albur, race_clan, race_group,
        sin_archetype, sin_tag, psych, phil, rel_img
    ) in specs:
        assert normalize_alpha(ana_src) == normalize_alpha(ana_dst), (
            f"Anagram mismatch on #{num:03d}: {ana_src} vs {ana_dst}"
        )
        img_path = str(VAULT_ROOT / rel_img)
        if not os.path.exists(img_path):
            raise FileNotFoundError(f"Missing Serie II image: {img_path}")
        entries.append({
            "nft_number": num,
            "num_str": f"{num:03d}",
            "nft_id": f"KUCHIUYA-NFT-{num:03d}",
            "slug": slug,
            "kuchiuya_name": name,
            "historical_or_canon_ref": ref,
            "anagram_source": ana_src,
            "exact_anagram": ana_dst,
            "anagram_verified_math": True,
            "letter_count": len(normalize_alpha(ana_src)),
            "albur": albur,
            "race_clan": race_clan,
            "race_group": race_group,
            "sin_archetype": sin_archetype,
            "sin_tag": sin_tag,
            "psychology": psych,
            "philosophy": phil,
            "rarity_tier": "Serie II · Producción 2026",
            "primary_image": img_path,
            "primary_video": None,
            "primary_audio": None,
            "hostinger_video_url": None,
        })
    return entries


def main() -> None:
    for d in [DATA_DIR, ARC3_DIR, MEDIA_NFTS_DIR, MEDIA_AUDIO_DIR, MEDIA_VOICES_DIR, MEDIA_VIDEOS_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)

    raw_nfts = raw["nfts_personajes"] + make_serie_ii_entries()
    clean_nfts = []

    print(f"Processing {len(raw_nfts)} NFTs from Ariplanteater vault...")
    for item in raw_nfts:
        nft_id = item["nft_id"]
        num_str = item["num_str"]
        webp_name = f"{nft_id}.webp"
        dst_webp = MEDIA_NFTS_DIR / webp_name

        build_webp_portrait(item.get("primary_image"), item.get("primary_video"), dst_webp)

        # Voice MP3 for characters 000..020 and any lightweight <= 400KB mp3
        voice_url = None
        pa = item.get("primary_audio")
        if pa and os.path.exists(pa) and pa.lower().endswith(".mp3") and os.path.getsize(pa) < 400_000:
            v_name = f"{nft_id}.mp3"
            dst_voice = MEDIA_VOICES_DIR / v_name
            if not dst_voice.exists():
                shutil.copy2(pa, dst_voice)
            voice_url = f"/media/voices/{v_name}"

        # Clean video_url pointing to our own domain /media/videos/<file>.mp4 (copied server-side in Hostinger)
        video_url = None
        hv = item.get("hostinger_video_url") or ""
        if hv:
            v_base = os.path.basename(hv)
            video_url = f"/media/videos/{v_base}"

        race_group = item.get("race_group") or classify_race_group(item)
        sin_tag = item.get("sin_tag") or classify_sin_tag(item)
        rarity = item.get("rarity_tier") or compute_rarity_tier(item)

        clean_item = {
            "nft_number": item["nft_number"],
            "num_str": num_str,
            "nft_id": nft_id,
            "slug": item["slug"],
            "kuchiuya_name": item["kuchiuya_name"],
            "historical_or_canon_ref": item["historical_or_canon_ref"],
            "anagram_source": item["anagram_source"],
            "exact_anagram": item["exact_anagram"],
            "anagram_verified_math": bool(item.get("anagram_verified_math", True)),
            "letter_count": int(item.get("letter_count", 0)),
            "albur": item["albur"],
            "race_clan": item["race_clan"],
            "race_group": race_group,
            "sin_archetype": item["sin_archetype"],
            "sin_tag": sin_tag,
            "psychology": item["psychology"],
            "philosophy": item["philosophy"],
            "rarity_tier": rarity,
            "image_url": f"/media/nfts/{webp_name}",
            "video_url": video_url,
            "voice_url": voice_url,
            "arc3_url": f"/api/arc3.php?id={nft_id}",
        }
        clean_nfts.append(clean_item)

        # Individual Algorand ARC-3 JSON
        arc3_payload = {
            "name": f"{item['kuchiuya_name']} ({nft_id})",
            "description": (
                f"{item['albur']} — Personaje de la Saga Los Kuchiuyas & Ariplanteater. "
                f"{item['psychology']} {item['philosophy']}"
            ),
            "image": f"https://kuchiuyas.com/media/nfts/{webp_name}",
            "image_mimetype": "image/webp",
            "external_url": f"https://kuchiuyas.com/#nft-{nft_id}",
            "animation_url": f"https://kuchiuyas.com{video_url}" if video_url else None,
            "properties": {
                "standard": "ARC-3",
                "blockchain": "Algorand",
                "collection": "Los Kuchiuyas · Saga Ariplanteater",
                "nft_id": nft_id,
                "nft_number": item["nft_number"],
                "race_group": race_group,
                "race_clan": item["race_clan"],
                "sin_archetype": item["sin_archetype"],
                "sin_tag": sin_tag,
                "anagram_source": item["anagram_source"],
                "exact_anagram": item["exact_anagram"],
                "anagram_verified_math": bool(item.get("anagram_verified_math", True)),
                "albur_mexicano": item["albur"],
                "psychology": item["psychology"],
                "philosophy": item["philosophy"],
                "rarity_tier": rarity,
            },
        }
        if arc3_payload["animation_url"] is None:
            del arc3_payload["animation_url"]

        with open(ARC3_DIR / f"{nft_id}.json", "w", encoding="utf-8") as af:
            json.dump(arc3_payload, af, ensure_ascii=False, indent=2)

    with open(DATA_DIR / "nfts.json", "w", encoding="utf-8") as f:
        json.dump(clean_nfts, f, ensure_ascii=False, indent=2)

    # Transcode Suno tracks
    print("Transcoding Suno AI tracks to 128k MP3...")
    clean_tracks = []
    for tr in SUNO_TRACKS:
        dst_mp3 = MEDIA_AUDIO_DIR / tr["filename"]
        if not dst_mp3.exists():
            run_cmd([
                "ffmpeg", "-y", "-i", str(tr["src"]),
                "-vn", "-ar", "44100", "-ac", "2", "-b:a", "128k", str(dst_mp3)
            ])
        clean_tracks.append({
            "id": tr["id"],
            "title": tr["title"],
            "subtitle": tr["subtitle"],
            "bpm": tr["bpm"],
            "duration": probe_duration_str(dst_mp3),
            "audio_url": f"/media/audio/{tr['filename']}",
        })

    with open(DATA_DIR / "tracks.json", "w", encoding="utf-8") as f:
        json.dump(clean_tracks, f, ensure_ascii=False, indent=2)

    # Transcode official trailer to web-optimized 720p MP4 (<12 MB)
    trailer_dst = MEDIA_VIDEOS_DIR / "trailer-oficial-los-kuchiuyas.mp4"
    if TRAILER_SRC.exists() and not trailer_dst.exists():
        print("Optimizing official trailer for web streaming...")
        run_cmd([
            "ffmpeg", "-y", "-i", str(TRAILER_SRC),
            "-vf", "scale=1280:-2",
            "-c:v", "libx264", "-crf", "27", "-preset", "fast",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(trailer_dst)
        ])

    # Privacy & Firewall Audit on generated JSONs
    print("Running privacy firewall audit on generated data...")
    violations = []
    for p in list(DATA_DIR.rglob("*.json")):
        txt = p.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, txt, re.IGNORECASE):
                violations.append((str(p), pat))
    if violations:
        raise RuntimeError(f"Privacy firewall violation detected: {violations}")

    total_img_mb = sum(f.stat().st_size for f in MEDIA_NFTS_DIR.glob("*.webp")) / 1024 / 1024
    total_aud_mb = sum(f.stat().st_size for f in MEDIA_AUDIO_DIR.glob("*.mp3")) / 1024 / 1024
    total_voi_mb = sum(f.stat().st_size for f in MEDIA_VOICES_DIR.glob("*.mp3")) / 1024 / 1024
    trailer_mb = trailer_dst.stat().st_size / 1024 / 1024 if trailer_dst.exists() else 0
    print(
        f"Build complete! {len(clean_nfts)} NFTs | WebP={total_img_mb:.2f} MB | Suno={total_aud_mb:.2f} MB | "
        f"Voices={total_voi_mb:.2f} MB | Trailer={trailer_mb:.2f} MB | Firewall=CLEAN"
    )


if __name__ == "__main__":
    main()
