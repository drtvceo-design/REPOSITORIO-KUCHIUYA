#!/usr/bin/env python3
"""Genera 34 voces humanas naturales con caracter narrativo via gemini-3.8-flash-tts + ffmpeg."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path("/Users/kuchimac/Desktop/kuchiuyas.com")
NFTS_JSON = ROOT / "public" / "data" / "nfts.json"
VOICES_DIR = ROOT / "public" / "media" / "voices"
AUDIT_MD = (
    ROOT
    / "09_ENTORNO_TRABAJO_KUCHIUYAS"
    / "02_INSTRUMENTOS_Y_PARTITURAS"
    / "AUDITORIA_VOCES_NATURALES_34_PERSONAJES.md"
)
GEMINI_API_BIN = Path("/Users/kuchimac/.local/bin/gemini-api")
MODELS = [
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
    "gemini-3.1-flash-tts-preview",
]

# Casting actoral de 34 personajes: (voice, style_prompt, monologue_es)
CASTING_SCRIPTS: dict[str, tuple[str, str, str]] = {
    "KUCHIUYA-NFT-000": (
        "Algieba",
        "Voz masculina humana natural, madura, irónica y acogedora de fraile pícaro y erudito; pausas orgánicas, sonrisa sutil y cadencia cálida de estudio",
        "Me llaman Fray Lorenzo de Porsuinus, aunque en los pergaminos secretos soy Zorro Fay Len. Entre cipreses y buen vino curé mi vieja gula para custodiar el códice de Ariplantéater. Ningún hábito esconde el olfato del alma: en Porkuchonia bendigo solo a los rebeldes que jamás venden su rostro.",
    ),
    "KUCHIUYA-NFT-001": (
        "Vindemiatrix",
        "Voz femenina humana real, sensual, magnética, serena e inteligente de reina cosmopolita; cadencia pausada con seguridad y encanto sutil",
        "Soy Kleópatra séptima, aunque en clave secreta me llaman La Pico Vierta. Dicen que encarno la lujuria imperial, pero un imperio cae primero ante la inteligencia seductora que ante diez mil lanzas. Desde los oasis dorados de Tujskarijandia, desarmo a cualquier banquero con una sola mirada.",
    ),
    "KUCHIUYA-NFT-002": (
        "Alnilam",
        "Voz masculina humana natural, enérgica, joven, regia y decidida de conquistador clásico; dicción firme con impulso épico sin exageración robótica",
        "Soy Alexandros, conocido en el códice como Gran Mojado Nela. Nunca esperé permiso para cruzar fronteras ni para cabalgar al frente cuando otros calculaban el miedo. En Ariplantéater la inmortalidad pertenece únicamente a quien abre camino donde nadie más se atreve a pisar.",
    ),
    "KUCHIUYA-NFT-003": (
        "Algenib",
        "Voz masculina humana real, grave, fría, ronca y calculadora de estratega invernal; pausas medidas y tono contenido de poder silencioso",
        "Soy Lord Putadom, Mi Viril Pantud en el mapa cifrado del norte. El poder real jamás grita ni amenaza dos veces: mueve sus llaves en silencio mientras el adversario discute en público. Cuando llega el invierno a las tuberías de Ariplantéater, todos entienden quién controla la energía.",
    ),
    "KUCHIUYA-NFT-004": (
        "Algieba",
        "Voz masculina humana natural, ampulosa pero encantadora, segura y teatral de magnate mediático; ritmo persuasivo y confiado",
        "Soy Don Jamún Trol, doctor en negocios de Puerculia del Norte. Levanto muros dorados, domino los titulares y hago que el espectáculo pague la cuenta antes del desayuno. En este teatro global, quien captura la atención termina redactando las reglas del mercado.",
    ),
    "KUCHIUYA-NFT-005": (
        "Achird",
        "Voz masculina humana natural, ágil, serena y enfocada de maestro marcial filosófico; respiración medida y calma peligrosa",
        "Soy Kuchi-Lee, Célebre U, nacido entre la disciplina carmesí de los Pukakuchis. Vacía tu furia ciega hasta volverte como el agua: mansa en apariencia, pero capaz de un golpe exacto de una pulgada. Ningún sistema rígido resiste a un espíritu libre y concentrado.",
    ),
    "KUCHIUYA-NFT-006": (
        "Charon",
        "Voz masculina humana real, profunda, cálida, paciente y luminosa de patriarca sabio; cadencia pausada con autoridad moral natural",
        "Soy Madiba, Manda el Sol Nen. Aguanté veintisiete inviernos de encierro sin que me quebraran el alma ni me robaran la sonrisa. La fuerza verdadera de un Jabancho se mide en el instante en que tiene todo para vengarse y decide construir libertad.",
    ),
    "KUCHIUYA-NFT-007": (
        "Alnilam",
        "Voz masculina humana natural, solemne, noble y telúrica de arquitecto andino; resonancia amplia y calma ancestral",
        "Soy Inka Kuchi, Cachuca Picante en los andenes de Sudachonia. Cada piedra que tallamos encaja milimétrica sin dejar rendija para la duda ni para la usura. El orden cósmico transforma el caos en obra eterna cuando sirve a la tierra libre y no al agiotista.",
    ),
    "KUCHIUYA-NFT-008": (
        "Achird",
        "Voz masculina humana natural, inquieta, brillante, algo irónica y visionaria de ingeniero futurista; ritmo vivo y conversacional",
        "Soy El Reo Venus Kme, Lumen Kso en el tablero de Kuchitania. Mientras los burócratas redactan reglamentos en papel mojado, yo prefiero estacionar cohetes verticales de regreso en la plataforma. La conciencia libre tiene que volverse multiplanetaria antes de que nadie pueda censurarla.",
    ),
    "KUCHIUYA-NFT-009": (
        "Vindemiatrix",
        "Voz femenina humana real, íntima, dulce, pícaramente melancólica y luminosa de diva clásica; suspiro sutil, sonrisa suave y calor humano",
        "Soy Marilyn, Mirón Real Mony tras los reflectores de Ariplantéater. Basta un suspiro y un vestido al viento para desnudar la hipocresía de quienes de día dictan moral severa y de noche suspiran en secreto. La belleza auténtica nunca pide disculpas.",
    ),
    "KUCHIUYA-NFT-010": (
        "Aoede",
        "Voz femenina humana natural, intensa, apasionada, valiente y artística de pintora latinoamericana; textura emotiva con orgullo intacto",
        "Soy Frida, La Rica Flor de Khando. Tomé cada herida, cada fractura y cada desengaño para pintarlos con fuego vivo y sin pedirle permiso a nadie. Convertir el dolor más hondo en arte irreverente es la única victoria que el destino jamás nos puede arrebatar.",
    ),
    "KUCHIUYA-NFT-011": (
        "Charon",
        "Voz masculina humana real, apasionada, vibrante y épica de libertador sudamericano en campaña; timbre barítono lleno de convicción",
        "Soy El Libertador, Víboras Molin en las montañas de Sudachonia. Crucé los páramos helados sabiendo que ningún continente nace libre mientras hipoteque su futuro a prestamistas de ultramar. Mientras quede un pueblo dispuesto a pensar por sí mismo, la espada de la libertad sigue despierta.",
    ),
    "KUCHIUYA-NFT-012": (
        "Alnilam",
        "Voz masculina humana natural, incisiva, altiva, rápida y táctica de comandante imperial; dicción precisa con tono de salón europeo",
        "Soy el General Albero Ponte Anon, conocido en los salones como Pablo Enano Apretón. Se rieron de mi estatura hasta que vieron cómo concentraba toda la audacia táctica en un solo punto. Cuando el viejo orden cree tener el monopolio, basta un movimiento exacto para hacerlo temblar.",
    ),
    "KUCHIUYA-NFT-013": (
        "Charon",
        "Voz masculina humana real, aristocrática, contundente y segura de estadista romano; tono barítono sobrio con ironía elegante",
        "Soy César, Suya Cola Jocerí en las crónicas del senado porcino. Las repúblicas cansadas siempre le temen al mérito audaz y se esconden detrás de trámites interminables. Pero la historia no recuerda al que pidió permiso: recuerda a quien cruzó el Rubicón.",
    ),
    "KUCHIUYA-NFT-014": (
        "Algieba",
        "Voz masculina humana natural, aventurera, astuta y ligeramente burlona de navegante renacentista; tono curioso y narrativo",
        "Soy el Almirante Con Bolas Tricol. Prometí llegar al oriente navegando al revés y terminé redibujando los mapas de diez continentes. Incluso un cálculo equivocado cambia la historia entera cuando sobra coraje para hacerse a la mar contra el abismo.",
    ),
    "KUCHIUYA-NFT-015": (
        "Aoede",
        "Voz femenina humana real, cristalina, elegante, serena y misteriosa de reina solar antigua; cadencia refinada y pausas suaves",
        "Soy Nefertiti, Tierna Fini Éter bajo la luz del Nilo en Tujskarijandia. Cuando la belleza se une con la claridad espiritual en el trono, hasta la piedra más dura conserva la memoria del nombre. La armonía verdadera sobrevive a mil dinastías de ruido.",
    ),
    "KUCHIUYA-NFT-016": (
        "Algenib",
        "Voz masculina humana real, telúrica, grave, serena e inquebrantable de jefe ancestral de las praderas; timbre terroso y pausado",
        "Soy el Gran Jefe Don Teto Rosa. Vi llegar el acero y el papel sellado prometiendo progreso mientras cercaban la tierra libre. La dignidad de un clan no se vende por monedas pintadas ni se rinde ante la comodidad del corral.",
    ),
    "KUCHIUYA-NFT-017": (
        "Kore",
        "Voz femenina humana natural, firme, templada, inteligente y decidida de estadista; voz clara con autoridad tranquila",
        "Soy la Dama de Hierro, Digan Hiri Nda en las cumbres de Ariplantéater. Gobernar en medio de tormentas exige pulso sereno cuando todos alrededor pierden la calma. Quien cede su criterio ante el aplauso fácil jamás resiste el peso de su propia historia.",
    ),
    "KUCHIUYA-NFT-018": (
        "Algenib",
        "Voz masculina humana real, encendida, apasionada, eléctrica e irreverente de economista libertario rebelde; energía alta pero humana",
        "Soy El León de Sudachonia, Mi Vieja Riel en clave libre. Escúchenme bien: toda emisión de Chanchofiat sin respaldo es un robo silencioso contra el fruto de tu trabajo. ¡Viva la libertad de crear, ahorrar e intercambiar sin burócratas metidos en tu bolsillo!",
    ),
    "KUCHIUYA-NFT-019": (
        "Alnilam",
        "Voz masculina humana natural, suave pero imperturbable, paciente y estratégica de timonel oriental; ritmo pausado y controlado",
        "Soy el Gran Timonel Ping Jin Xi desde las factorías de Kinolandonia. Mientras otros imperios gastan su pólvora en discursos ruidosos, nosotros tejemos rutas silenciosas, fábricas y redes de datos. El poder que sabe esperar siempre llega antes que la prisa.",
    ),
    "KUCHIUYA-NFT-020": (
        "Kore",
        "Voz femenina humana real, pulcra, aristocrática, irónica y absolutamente imperturbable de monarca veterana; dicción británica traducida a español elegante",
        "Soy Su Majestad Labia Sirene. Sin despeinarme un solo rulo vi desfilar quince ministros, veinte crisis financieras y demasiados egos pasajeros. El ritual imperturbable sobrevive a todas las tormentas porque proyecta eternidad donde todo lo demás cambia.",
    ),
    "KUCHIUYA-NFT-022": (
        "Achird",
        "Voz masculina humana natural, fraterna, despierta, pícara y orgullosa de cronista del pueblo Kuchiuya; tono cercano y cálido",
        "Somos el linaje mestizo de Los Kuchiuyas: Ay Su Kuchi en la huella inmutable. Nacemos minipigs adorables, sí, pero el tiempo delata cada decisión y nos esculpe el rostro. Somos cerdos libres, nunca del corral: con humor, anagrama y blockchain vencemos a la hipocresía.",
    ),
    "KUCHIUYA-NFT-023": (
        "Alnilam",
        "Voz masculina humana real, recia, marcial y filosófica de guerrero Jabancho de monte abierto; timbre firme con orgullo ancestral",
        "Represento a la casta indómita de Los Jabanchos: Bajan Chos en la Escuela de Albur Profético. Unimos la fuerza del monte con la agudeza del código libre, cambiando la espada oxidada por contratos transparentes. Ningún imperio somete a quien domina tanto el barro como la palabra.",
    ),
    "KUCHIUYA-NFT-024": (
        "Algenib",
        "Voz masculina humana real, mística, grave y penetrante de guardián ancestral de colmillos negros; resonancia profunda y solemne",
        "Somos los guardianes ancestrales Tujskarij, Tusk Jarij en la memoria del planeta. Nuestros colmillos negros de azabache vibran al instante frente a cualquier contrato engañoso o mentira disfrazada de cortesía. La verdad material jamás se negocia: late en la sangre y en el honor.",
    ),
    "KUCHIUYA-NFT-025": (
        "Algieba",
        "Voz masculina humana natural, pulida, calculadora y ligeramente cínica de tecnócrata financiero; ritmo nítido de sala de juntas",
        "Somos la casta Por-Suinus, Usurpo Sin cuando vestimos traje fino y sello húmedo. Si nuestro ingenio sirve al monopolio fabricamos Chanchofiat y deuda perpetua; pero cuando uno de los nuestros despierta a la ética, se vuelve rebelde libertario y rompe la bóveda desde adentro.",
    ),
    "KUCHIUYA-NFT-026": (
        "Algieba",
        "Voz masculina humana real, suave, cortés, susurrante y fría de banquero de salón; sonrisa contenida en la voz",
        "Somos la dinastía discreta de Los Dijous. Nunca buscamos la corona visible ni el aplauso de la plaza: preferimos financiar la deuda del rey en silencio tras cortinas de terciopelo. Quien firma nuestro pagaré con prisa descubre tarde quién manda realmente en el salón.",
    ),
    "KUCHIUYA-NFT-028": (
        "Achird",
        "Voz masculina humana natural, vigorosa, cálida y festiva de artesano guerrero carmesí; ritmo vital y cercano",
        "Somos la estirpe carmesí de Los Pukakuchis, Kuchi Pukas desde Quinolandor hasta las pampas altas. Nuestro trabajo constante mueve los engranajes reales del mundo, pero sabemos que la abundancia solo florece de verdad cuando se conquista con libertad espiritual y alegría compartida.",
    ),
    "KUCHIUYA-NFT-031": (
        "Algenib",
        "Voz masculina humana real, helada, aristocrática e implacable de zar bancario de mármol; distinta de Lord Putadom 003, tono de banquero antiguo y pausado",
        "Soy el Zar Bancario Don Adulto PR, guardián supremo de El Gran Banco del Colmillo. Te ofrezco té caliente sobre mi escritorio de mármol mientras la letra chiquita convierte tu esfuerzo en interés compuesto infinito. El monopolio estatal y el cártel bancario siempre duermen bajo el mismo techo.",
    ),
    "KUCHIUYA-NFT-033": (
        "Charon",
        "Voz masculina humana real, barroca, clínica, grave y trágica de patriarca médico anestesiólogo boliviano; pausa dramática cinematográfica de Chelo Vargo",
        "Soy el doctor Chelo Vargo, Logro Chave entre los suyos y Doctor Mortis cuando cae la noche en el Beni. Aprendí en Sucre y en el trópico que donde termina el juramento hipocrático empieza el instinto animal. Duermo el dolor ajeno al compás de La menor, mientras cargo en silencio el peso de mis ocho sombras.",
    ),
    "KUCHIUYA-NFT-034": (
        "Algieba",
        "Voz masculina humana natural, culta, irónica, amable y chuquisaqueña de cronista moral barroco; tono ilustrado de consultorio literario",
        "Pase usted sin miedo al consultorio literario: soy el doctor Aquiles Castro Vergara, Aquí les gravar cortesa en el códice de Sucre. No hace falta insultar a nadie para decir verdades grandes; tarde o temprano todo vicio que el discurso esconde termina esculpiendo el propio rostro Kuchiuya.",
    ),
    "KUCHIUYA-NFT-035": (
        "Alnilam",
        "Voz masculina humana real, marcial, galante, sonora y picaresca de militar ilustrado y declamador; porte teatral y chispa ingeniosa",
        "¡Atención y firme el paso desde San Tepicko el Chico! Soy el General Aquiles Baeza Parada, Aquí les zapear abada en anagrama exacto. Con uniforme de gala, sable limpio y verso barroco demuestro que el ingenio picaresco es la forma más elegante del deseo y de la libertad.",
    ),
    "KUCHIUYA-NFT-037": (
        "Charon",
        "Voz masculina humana real, profunda, ancestral y resonante de rey guerrero filósofo de Jabanchonia; autoridad serena de anciano sabio",
        "Soy Makongo King Tusk, Tusk Mango King OK en la memoria de Jabanchonia. Fundé la Escuela de Albur Profético porque el doble sentido ingenioso es la criptografía oral más antigua de los pueblos libres: permite decir toda la verdad ante el censor sin que logre atraparla.",
    ),
    "KUCHIUYA-NFT-038": (
        "Achird",
        "Voz masculina humana natural, enigmática, clara, tranquila y precisa de arquitecto criptográfico anónimo; tono sobrio y convincente",
        "Me llaman Satoshi Porkamoto, Amo Porto Kitos Has en la cadena abierta. Nadie necesita conocer mi rostro porque entregué el protocolo y desaparecí para que ninguna autoridad pudiera capturarlo. Cada bloque cada diez minutos y cada transacción libre son un voto silencioso contra la inflación.",
    ),
    "KUCHIUYA-NFT-053": (
        "Puck",
        "Voz masculina humana natural, leal, seca, fronteriza y cálida de baqueano del Beni y ritmo bravo; cadencia campechana sin exageración",
        "Soy Diego, El Chato del Ritmo Bravo entre las estancias de Guayaramerín y Mocoví. No gasto palabras de más cuando truena el Mamoré ni cuando el Patrón cabalga en la tormenta. Traigo el compás bien templado y la soga lista: quien quiera cruzar la pampa con lealtad, que se acerque sin miedo.",
    ),
}


def ffprobe_details(path: Path) -> dict:
    """Obtiene duracion, bitrate, frecuencia y canales mediante ffprobe."""
    out = subprocess.check_output(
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
        text=True,
    )
    info = json.loads(out)
    fmt = info.get("format", {})
    st = (info.get("streams") or [{}])[0]
    return {
        "duration": round(float(fmt.get("duration", 0.0)), 2),
        "bit_rate": int(fmt.get("bit_rate", 0)),
        "size": int(fmt.get("size", 0)),
        "sample_rate": int(st.get("sample_rate", 0)),
        "channels": int(st.get("channels", 0)),
    }


def synthesize_one(nft_id: str, spec: tuple[str, str, str]) -> dict:
    """Sintetiza 1 voz humana natural y la masteriza a MP3 estereo 44.1kHz limpio."""
    voice, style, text = spec
    out_mp3 = VOICES_DIR / f"{nft_id}.mp3"

    with tempfile.TemporaryDirectory(prefix=f"v_{nft_id}_") as tmp:
        tmp_dir = Path(tmp)
        txt_path = tmp_dir / f"{nft_id}.txt"
        wav_path = tmp_dir / f"{nft_id}.wav"
        txt_path.write_text(text.strip() + "\n", encoding="utf-8")

        model_used = None
        last_err = ""
        for model in MODELS:
            for _attempt in range(2):
                cmd = [
                    str(GEMINI_API_BIN),
                    "tts",
                    "-f",
                    str(txt_path),
                    "-m",
                    model,
                    "-v",
                    voice,
                    "--language",
                    "es-419",
                    "--style",
                    style,
                    "--out",
                    str(wav_path),
                ]
                try:
                    proc = subprocess.run(
                        cmd,
                        check=True,
                        timeout=90,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                        text=True,
                    )
                    if wav_path.is_file() and wav_path.stat().st_size > 2048:
                        model_used = model
                        break
                    last_err = (proc.stderr or proc.stdout or "empty wav").strip()
                except Exception as exc:
                    last_err = str(exc)
            if model_used:
                break

        if not model_used:
            raise RuntimeError(f"{nft_id} ({voice}) failed: {last_err}")

        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(wav_path),
                "-af",
                "highpass=f=65,loudnorm=I=-16:TP=-1.5:LRA=9",
                "-c:a",
                "libmp3lame",
                "-b:a",
                "128k",
                "-ar",
                "44100",
                "-ac",
                "2",
                str(out_mp3),
            ],
            check=True,
        )

    probe = ffprobe_details(out_mp3)
    sha12 = hashlib.sha256(out_mp3.read_bytes()).hexdigest()[:12]
    return {
        "nft_id": nft_id,
        "voice": voice,
        "model": model_used,
        "sha12": sha12,
        **probe,
    }


def update_nfts_json(generated_ids: set[str]) -> int:
    """Asegura voice_url en public/data/nfts.json para los personajes generados."""
    nfts = json.loads(NFTS_JSON.read_text(encoding="utf-8"))
    count = 0
    for item in nfts:
        nid = item.get("nft_id")
        if nid in generated_ids:
            item["voice_url"] = f"/media/voices/{nid}.mp3"
        if item.get("voice_url"):
            count += 1
    NFTS_JSON.write_text(json.dumps(nfts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return count


def write_audit_md(results: list[dict], total_with_voice: int) -> None:
    """Escribe reporte de auditoria de las 34 voces humanas en 09_ENTORNO_TRABAJO_KUCHIUYAS."""
    AUDIT_MD.parent.mkdir(parents=True, exist_ok=True)
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    sha_counts: dict[str, int] = {}
    for r in results:
        sha_counts[r["sha12"]] = sha_counts.get(r["sha12"], 0) + 1
    dups = sum(1 for c in sha_counts.values() if c > 1)

    lines = [
        "# 🎙️ AUDITORÍA DE 34 VOCES HUMANAS NATURALES DE PERSONAJES (`gemini-3.8-flash-tts`)",
        f"**Actualizado:** `{now_str}` · **Motor:** `gemini-3.8-flash-tts` (`es-419`, `128 kbps`, `44.1 kHz` estéreo, `-16 LUFS`)",
        f"**Total voces en `public/data/nfts.json`:** `{total_with_voice}` · **Duplicados SHA-256:** `{dups}`",
        "",
        "| NFT ID | Actor / Timbre Humano | Modelo | Duración | Bitrate | Frecuencia | SHA-256 (12) |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    for r in sorted(results, key=lambda x: x["nft_id"]):
        kbps = r["bit_rate"] // 1000
        lines.append(
            f"| `{r['nft_id']}` | `{r['voice']}` | `{r['model']}` | `{r['duration']:.2f} s` | `{kbps} kbps` | `{r['sample_rate']} Hz` | `{r['sha12']}` |"
        )
    AUDIT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generar 34 voces humanas naturales para personajes NFT")
    parser.add_argument("--workers", type=int, default=3, help="Hilos en paralelo (default 3)")
    parser.add_argument("--only", nargs="*", help="Subconjunto opcional de NFT IDs")
    args = parser.parse_args()

    if not GEMINI_API_BIN.is_file():
        print(f"ERROR: gemini-api not found at {GEMINI_API_BIN}", file=sys.stderr)
        return 1

    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    targets = list(CASTING_SCRIPTS.keys())
    if args.only:
        only_set = set(args.only)
        targets = [k for k in targets if k in only_set]

    print(f"Synthesizing {len(targets)} natural character voices with workers={args.workers}...")
    results = []
    errors = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {pool.submit(synthesize_one, nid, CASTING_SCRIPTS[nid]): nid for nid in targets}
        for fut in as_completed(futs):
            nid = futs[fut]
            try:
                res = fut.result()
                results.append(res)
                print(
                    f"  [OK] {nid} | voice={res['voice']} | {res['duration']:.2f}s | {res['bit_rate']//1000}kbps | sha={res['sha12']}"
                )
            except Exception as exc:
                errors.append((nid, str(exc)))
                print(f"  [ERR] {nid}: {exc}", file=sys.stderr)

    if errors:
        print(f"Completed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    total_with_voice = update_nfts_json({r["nft_id"] for r in results})
    write_audit_md(results, total_with_voice)
    print(f"SUCCESS: {len(results)}/34 natural voices built & nfts.json updated ({total_with_voice} total with voice_url).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
