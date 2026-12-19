#!/usr/bin/env python3
"""Generador y Validador Matemático ($0 API): 100 Personajes Históricos en Versión Kuchiuya.

Cada personaje incluye:
  - Analogía Kuchiuya en el universo Ariplantéater (6 razas, 10 continentes, 7 Pecados, Pirámide del Placer)
  - Estirpe humana realista (piel humana de su linaje, ojos humanos, anatomía humana + hocico y orejas de cerdo)
  - Nombre en Anagrama EXACTO verificado matemáticamente (Counter(norm(nombre)) == Counter(norm(anagrama)))
  - Apodo en doble sentido y Albur Mexicano fino no explícito
  - Prompt fotorealista 35mm listo para Nano Banana / @flow-kuchiuyas-studio

Genera:
  - 09_ENTORNO_TRABAJO_KUCHIUYAS/06_PERSONAJES_HISTORICOS_KUCHIUYAS/personajes_historicos_100.json
  - public/data/personajes_historicos_100.json
  - 09_ENTORNO_TRABAJO_KUCHIUYAS/06_PERSONAJES_HISTORICOS_KUCHIUYAS/00_CATALOGO_100_PERSONAJES_HISTORICOS_KUCHIUYAS.md
"""
from __future__ import annotations

import json
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "06_PERSONAJES_HISTORICOS_KUCHIUYAS"
PORTRAITS_DIR = OUT_DIR / "retratos"
PUBLIC_DATA_OUT = ROOT / "public" / "data" / "personajes_historicos_100.json"
PUBLIC_MEDIA_DIR = ROOT / "public" / "media" / "historicos"


def normalize_letters(text: str) -> str:
    """Normaliza a mayúsculas preservando Ñ y eliminando tildes, espacios y puntuación."""
    out: list[str] = []
    for ch in text.upper():
        if ch == "Ñ":
            out.append("Ñ")
            continue
        decomposed = unicodedata.normalize("NFD", ch)
        for base in decomposed:
            if unicodedata.category(base) != "Mn" and base.isalpha():
                out.append(base)
    return "".join(out)


def verify_anagram(source: str, anagram: str) -> tuple[bool, dict[str, int], dict[str, int]]:
    c_src = Counter(normalize_letters(source))
    c_ana = Counter(normalize_letters(anagram))
    if c_src == c_ana:
        return True, {}, {}
    missing = dict((c_src - c_ana).items())
    extra = dict((c_ana - c_src).items())
    return False, missing, extra


# Tuplas: (personaje_historico, epoca, origen, bloque, estirpe_humana_racial, raza_kuchiuya,
#          continente_ariplanteater, pecado_capital, piramide_placer, analogia_kuchiuya,
#          nombre_anagrama_exacto, apodo_doble_sentido, albur_mexicano, vestimenta_prompt)
RAW_CHARACTERS: list[tuple[str, ...]] = [
    # === BLOQUE 1: ANTIGÜEDAD CLÁSICA (001–010) ===
    (
        "Cleopatra VII", "69–30 a.C.", "Egipto", "1 · Antigüedad Clásica",
        "Estirpe egipcia-mediterránea: piel humana oliva bronceada, ojos humanos almendrados con kohl, rasgos nobles",
        "Kuchiuyas", "Kuchilandia", "Soberbia", "Cerebro Social / Político",
        "Reina diplomática del Nilo en Ariplantéater que hipnotizó a emperadores Por-Suinus con ingenio y tesoro real.",
        "Vía Pacto Riel", "La Reina que Todo lo Aprieta",
        "Dicen que Cleopatra siempre daba cátedra en el trono: donde ponía el ojo ponía el cetro y nadie salía sin doblarse.",
        "Golden uraeus diadem crown, turquoise-and-gold Egyptian beaded collar, fine royal white linen robe",
    ),
    (
        "Julio César", "100–44 a.C.", "Roma", "1 · Antigüedad Clásica",
        "Estirpe latina mediterránea: piel humana clara curtida al sol, ojos humanos penetrantes, entradas marcadas",
        "Por-Suinus", "Porkuchonia", "Soberbia", "Cerebro Social / Político",
        "Cónsul de las legiones de Porkuchonia que cruzó el Rubicón bancario con un decreto de laurel y trompeta.",
        "Calor Jesuí", "El que Cruza el Río sin Mojarse el Mango",
        "En Roma sabían que Julio César siempre llegaba primero al hueso: venía, veía y se acomodaba en la silla curul.",
        "Roman imperial crimson toga, golden laurel wreath, polished bronze breastplate",
    ),
    (
        "Alejandro Magno", "356–323 a.C.", "Macedonia", "1 · Antigüedad Clásica",
        "Estirpe macedonia helénica: piel humana clara cálida, cabello rizado dorado-cobrizo, ojos humanos decididos",
        "Jabanchos", "Jabanchonia", "Ira", "Cerebro Reptil",
        "Conquistador incansable de Jabanchonia que desató el nudo gordiano de un solo colmillazo limpio.",
        "Don Jamar Ángelo", "El Jabancho del Nudo Suelto",
        "No dejó reino sin probarle el calibre al filo; cuando veía nudo apretado, sacaba el acero y lo dejaba flojo.",
        "Hellenistic gilded lion-crest cuirass, royal purple Macedonian cloak",
    ),
    (
        "Sócrates", "470–399 a.C.", "Atenas", "1 · Antigüedad Clásica",
        "Estirpe griega ática: piel humana mediterránea envejecida, barba canosa rizada, ojos humanos irónicos",
        "Kuchiuyas", "Atenas Porcina", "Pereza", "Cerebro Humano",
        "Tábano filósofo del ágora que desnudaba la ignorancia ajena preguntando hasta el fondo con sonrisa picaresca.",
        "Cosa Tres", "El Tábano que Saca la Verdad a Puros Piquetes",
        "Sócrates decía no saber nada, pero con pura preguntita te metía en su callejón hasta dejarte sin salida.",
        "Draped coarse Athenian wool himation robe in natural ivory",
    ),
    (
        "Aristóteles", "384–322 a.C.", "Estagira", "1 · Antigüedad Clásica",
        "Estirpe griega clásica: piel humana oliva clara, barba cuidada, mirada analítica en ojos humanos",
        "Por-Suinus", "Atenas Porcina", "Soberbia", "Cerebro Humano",
        "Taxonomista supremo de las 6 razas de Ariplantéater y autor de la Lógica del Hocico Justo.",
        "Sastre Tíleo", "El Maestro del Término Medio",
        "Aristóteles todo lo medía por categorías: ni tan largo que estorbe ni tan corto que falte sustancia.",
        "Classic Greek philosopher mantle, bronze astrolabe and parchment scroll",
    ),
    (
        "Platón", "427–347 a.C.", "Atenas", "1 · Antigüedad Clásica",
        "Estirpe helénica: piel humana mediterránea, frente ancha, barba tupida gris, ojos humanos contemplativos",
        "Kuchiuyas", "Atenas Porcina", "Envidia", "Cerebro Humano",
        "Arquitecto de la Caverna de Ariplantéater donde las sombras revelan la verdadera forma porcina del alma.",
        "Plantó", "El de las Sombras en la Cueva",
        "Platón veía ideas en la pared y juraba que el mundo real estaba atrás, donde pocos se animan a asomarse.",
        "Deep indigo Athenian chiton and cloak inside marble colonnade",
    ),
    (
        "Arquímedes", "287–212 a.C.", "Siracusa", "1 · Antigüedad Clásica",
        "Estirpe siciliana helénica: piel humana bronceada, cabello y barba blanca, ojos humanos chispeantes",
        "Jabanchos", "Jabanchonia", "Avaricia", "Cerebro Humano",
        "Ingeniero de palancas y espejos ustorios capaz de mover el tesoro del corral con un solo punto de apoyo.",
        "Quema Rídes", "El de la Palanca Larga y el Baño Caliente",
        "Salió encuerado gritando ¡Eureka! porque sintió el empujón exacto del agua cuando le metieron el cuerpo.",
        "Hellenistic tunic, brass compass, Archimedes screw sketch on papyrus",
    ),
    (
        "Hipatia de Alejandría", "355–415 d.C.", "Alejandría", "1 · Antigüedad Clásica",
        "Estirpe greco-egipcia: piel humana cálida aceitunada, cabello oscuro recogido, ojos humanos serenos e intensos",
        "Kuchiuyas", "Kuchilandia", "Soberbia", "Cerebro Humano",
        "Guardiana de la Biblioteca de Alejandría en Ariplantéater que calculó las órbitas elípticas sin doblar la rodilla.",
        "Hada Jipi de Riel Tanaa", "La Astrónoma de la Esfera Fina",
        "Sabía calcular la inclinación exacta de cada cuerpo celeste sin perder jamás la compostura ni el tino.",
        "Burgundy and gold late-antique scholar chiton holding brass armillary sphere",
    ),
    (
        "Nefertiti", "1370–1330 a.C.", "Egipto", "1 · Antigüedad Clásica",
        "Estirpe egipcia dinástica: piel humana cobriza cálida, cuello esbelto, ojos humanos delineados en lapislázuli",
        "Pukakuchis", "Kuchilandia", "Lujuria", "Cerebro Humano",
        "Musa solar de Amarna cuyo perfil simétrico inspiró los cánones de belleza de las Tres Edades.",
        "Fier Tinte", "La del Cuello Largo y Corona Alta",
        "Llegó con corona azul bien parada diciendo que lo bello entra por la vista y se queda en el recuerdo.",
        "Iconic tall blue flat-topped Amarna crown with gold band and jeweled collar",
    ),
    (
        "Marco Aurelio", "121–180 d.C.", "Roma", "1 · Antigüedad Clásica",
        "Estirpe hispano-romana: piel humana clara madura, barba rizada filosófica, ojos humanos serenos",
        "Tujskarij", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Emperador estoico de colmillos templados que escribió Meditaciones en plena campaña contra el Chanchofiat.",
        "Aroma Licuor E", "El Emperador que Aguanta Vara",
        "Marco Aurelio siempre aguantaba firme el tirón: mientras otros perdían la cabeza, él se templaba el carácter.",
        "Roman bronze lorica musculata armor with crimson paludamentum cloak",
    ),

    # === BLOQUE 2: ASIA, ÁFRICA Y ORIENTE (011–020) ===
    (
        "Sun Tzu", "544–496 a.C.", "China", "2 · Asia, África y Oriente",
        "Estirpe asiática oriental: piel humana amarilla cálida madura, barba fina larga, ojos humanos rasgados atentos",
        "Tujskarij", "Chanchasia", "Ira", "Cerebro Social / Político",
        "Estratega supremo de Chanchasia que enseña a vencer a los Dijous sin disparar un solo flechazo innecesario.",
        "Un Tusz", "El Maestro que Entra por Donde No Esperan",
        "Decía Sun Tzu que la mejor jugada es llegar por la retaguardia cuando el rival cree tener cerrada la puerta.",
        "Zhou dynasty bronze-and-lacquer lamellar armor over crimson silk robe",
    ),
    (
        "Confucio", "551–479 a.C.", "China", "2 · Asia, África y Oriente",
        "Estirpe han clásica: piel humana asiática madura, bigote y barba blanca larga, ojos humanos benevolentes",
        "Kuchiuyas", "Chanchasia", "Pereza", "Cerebro Humano",
        "Sabio del orden ceremonial en Ariplantéater que reguló la etiqueta de la mesa y el respeto al hocico ajeno.",
        "Foco Unci", "El Señor de las Buenas Formas",
        "Aconsejaba medir cada palabra antes de soltarla, porque lengua suelta termina metida en camisa de once varas.",
        "Traditional Han scholarly jade-and-gold silk robes with ceremonial cap",
    ),
    (
        "Gengis Kan", "1162–1227", "Mongolia", "2 · Asia, África y Oriente",
        "Estirpe mongola esteparia: piel humana bronceada por el viento, bigote caído, ojos humanos feroces",
        "Tujskarij", "Chanchasia", "Ira", "Cerebro Reptil",
        "Gran Khan de la estepa oriental que unificó los clanes de colmillos negros bajo una sola bandera de crin.",
        "Ginga Kens", "El Jinete de la Lanza Larga",
        "En la estepa decían que donde Gengis clavaba el estandarte nadie volvía a sentarse tranquilo en el sillón.",
        "Mongol fur-trimmed leather and iron lamellar armor, horned war helmet",
    ),
    (
        "Buda Gautama", "563–483 a.C.", "India / Nepal", "2 · Asia, África y Oriente",
        "Estirpe surasiática: piel humana trigueña dorada, rostro sereno, lóbulos largos, ojos humanos compasivos",
        "Kuchiuyas", "Chanchasia", "Gula", "Cerebro Humano",
        "Iluminado del Sendero Medio que enseñó a soltar el apego al Chanchofiat y a los 7 Pecados Capitales.",
        "Amaba Tu Dagu", "El que Respira Hondo y Suelta el Bulto",
        "Prometió que al vaciar la mente de deseos mundanos uno alcanza el nirvana sin necesidad de andar pujando.",
        "Saffron draped monastic robe under Bodhi leaves",
    ),
    (
        "Saladin", "1137–1193", "Kurdistán / Egipto", "2 · Asia, África y Oriente",
        "Estirpe kurda-levantina: piel humana trigueña, barba oscura recortada, ojos humanos nobles y firmes",
        "Tujskarij", "Jabanchonia", "Soberbia", "Cerebro Social / Político",
        "Sultán caballeresco que devolvió médicos y agua fresca hasta a sus peores adversarios en el desierto.",
        "La Sinda", "El Sultán de la Espada Recta",
        "Jamás atacaba por la espalda ni sin aviso; pero cuando desenvainaba el acero curvo, dejaba el campamento temblando.",
        "Damascus steel mail armor, white silk turban with gold filigree",
    ),
    (
        "Mansa Musa", "1280–1337", "Imperio de Malí", "2 · Asia, África y Oriente",
        "Estirpe africana occidental: piel humana negra profunda realista, barba noble, ojos humanos brillantes",
        "Por-Suinus", "Sudachonia", "Avaricia", "Cerebro Social / Político",
        "Soberano más acaudalado de la historia que en Ariplantéater respaldó cada moneda en oro físico, jamás en deuda.",
        "Suma Manás", "El Dueño del Oro Macizo",
        "Cuando Mansa Musa sacaba la bolsa en El Cairo, hasta los cambistas más duros se quedaban con la boca abierta.",
        "Ornate golden Mali imperial crown, indigo-and-gold embroidered royal robes",
    ),
    (
        "Reina de Saba", "Siglo X a.C.", "Etiopía / Yemen", "2 · Asia, África y Oriente",
        "Estirpe etíope-semítica: piel humana ébano-cálida radiante, trenzas adornadas en oro, ojos humanos agudos",
        "Kuchiuyas", "Kuchilandia", "Lujuria", "Cerebro Humano",
        "Soberana de enigmas y especias que puso a prueba al rey más sabio con adivinanzas de doble filo.",
        "Besar Anidea", "La Reina de los Adivinanzas Picantes",
        "Llegó cargada de incienso y acertijos tan apretados que hasta el rey sabio sudó para responderle sin trabarse.",
        "Golden Axumite ceremonial headdress, crimson-and-gold silk mantle",
    ),
    (
        "Ibn Sina", "980–1037", "Persia", "2 · Asia, África y Oriente",
        "Estirpe persa clásica: piel humana oliva clara, barba cuidada oscura, ojos humanos eruditos",
        "Kuchiuyas", "Chanchasia", "Gula", "Cerebro Humano",
        "Príncipe de los médicos en Ariplantéater, autor del Canon que distingue la cura real del veneno bancario.",
        "Sin Ibna", "El Doctor del Pulso Exacto",
        "Con solo tomarte el pulso sabía de qué pie cojeabas y qué jarabe te hacía falta para enderezar el paso.",
        "Persian golden-embroidered scholar kaftan and white turban, medical manuscript",
    ),
    (
        "Miyamoto Musashi", "1584–1645", "Japón", "2 · Asia, África y Oriente",
        "Estirpe japonesa samurái: piel humana asiática curtida, cabello recogido en chonmage suelto, ojos humanos fríos",
        "Tujskarij", "Chanchasia", "Ira", "Cerebro Reptil",
        "Espadachín de las dos katanas que escribió el Libro de los Cinco Anillos para duelos sin vacilación.",
        "Amo Mío Tuya Simhs", "El Ronin de las Dos Armas",
        "Decían que Musashi no esperaba a que le sacaran la suya: con dos piezas en mano dominaba todo el tatami.",
        "Weathered dark indigo kimono, hakama, dual katana and wakizashi hilts",
    ),
    (
        "Akbar el Grande", "1542–1605", "India Mogol", "2 · Asia, África y Oriente",
        "Estirpe mogol: piel humana trigueña cálida, bigote cuidado, ojos humanos amplios de estadista",
        "Por-Suinus", "Chanchasia", "Soberbia", "Cerebro Social / Político",
        "Emperador de la tolerancia entre razas que reunió en su corte a sabios de las seis estirpes porcinas.",
        "Bregar Al Kande", "El Gran Mediador del Trono",
        "Sentaba en la misma mesa a todos los bandos y les hacía tragar sus diferencias con puro banquete imperial.",
        "Mughal jewel-studded turban, brocade jama coat with emerald necklace",
    ),

    # === BLOQUE 3: RENACIMIENTO Y ARTES CLÁSICAS (021–030) ===
    (
        "Leonardo da Vinci", "1452–1519", "Florencia", "3 · Renacimiento y Artes",
        "Estirpe italiana renacentista: piel humana caucásica madura, barba larga plateada, ojos humanos inquisitivos",
        "Kuchiuyas", "Porkuchonia", "Gula", "Cerebro Humano",
        "Polímata inventor de máquinas voladoras y proporciones vitruvianas para el cuerpo porcino bípedo de 5 dedos.",
        "Calor de Via Indon", "El Maestro del Pincel Largo",
        "Leonardo dibujaba de revés para que nadie le copiara la técnica ni le midiera el trazo a escondidas.",
        "Crimson-and-black velvet Florentine cap and tunic with parchment sketches",
    ),
    (
        "Miguel Ángel", "1475–1564", "Caprese / Roma", "3 · Renacimiento y Artes",
        "Estirpe toscana: piel humana clara marcada por el cincel, barba espesa, ojos humanos intensos",
        "Jabanchos", "Porkuchonia", "Ira", "Cerebro Humano",
        "Escultor incansable que sacaba héroes de mármol puro golpeando piedra hasta verles músculo y colmillo.",
        "El Guía Mengl", "El Escultor de Bulto Duro",
        "Decía que la figura ya venía metida en el bloque y él nomás le daba unos buenos martillazos para sacarla.",
        "Renaissance sculptor linen tunic dusted with Carrara marble powder, chisel in hand",
    ),
    (
        "Galileo Galilei", "1564–1642", "Pisa", "3 · Renacimiento y Artes",
        "Estirpe italiana del norte: piel humana clara madura, barba blanca recortada, ojos humanos astronómicos",
        "Kuchiuyas", "Porkuchonia", "Soberbia", "Cerebro Humano",
        "Astrónomo del catalejo que demostró que Ariplantéater gira alrededor de la verdad y no de los banqueros.",
        "Gallo Eli Ligeia", "El del Tubo Apuntando Arriba",
        "Aunque le prohibieron mirar por el aparato, susurró por lo bajo: ¡y sin embargo se mueve, señores!",
        "17th-century dark wool academic gown with white collar, brass telescope",
    ),
    (
        "Nicolás Copérnico", "1473–1543", "Polonia", "3 · Renacimiento y Artes",
        "Estirpe eslava-báltica: piel humana clara rosada, cabello oscuro al hombro, ojos humanos despiertos",
        "Kuchiuyas", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Canónigo astrónomo que movió el centro del universo del corral financiero hacia el Sol libre.",
        "Pico Rincón Oce Las", "El que Cambió el Centro del Juego",
        "Sin hacer mucho ruido puso a dar vueltas a todos los planetas alrededor de un solo punto bien plantado.",
        "Fur-lined Renaissance crimson scholarly robe holding celestial diagram",
    ),
    (
        "Johannes Gutenberg", "1400–1468", "Maguncia", "3 · Renacimiento y Artes",
        "Estirpe germánica renana: piel humana clara, barba larga oscura con canas, ojos humanos atentos",
        "Jabanchos", "Porkuchonia", "Avaricia", "Cerebro Humano",
        "Inventor de los tipos móviles que multiplicó las Crónicas de Ariplantéater para que ningún censor las queme.",
        "Juega Bet Negro Shnn", "El Padre de la Prensa Caliente",
        "Inventó la máquina que apretaba la hoja con tanta precisión que dejaba la marca bien impresa en todo el pliego.",
        "15th-century German velvet doublet and fur-trimmed coat beside metal movable type",
    ),
    (
        "William Shakespeare", "1564–1616", "Stratford", "3 · Renacimiento y Artes",
        "Estirpe inglesa isabelina: piel humana clara, barba candado, arete dorado, ojos humanos teatrales",
        "Kuchiuyas", "Porkuchonia", "Lujuria", "Cerebro Humano",
        "Bardo supremo que puso en verso el dilema porcino: «Ser minipig o ser Kuchiuya, he ahí el dilema».",
        "Alarma Whisk Pele Sie", "El Bardo de los Sonetos Traviesos",
        "En el teatro del Globo nadie quedaba inmune: a todos les acomodaba su drama y su verso en pleno escenario.",
        "Elizabethan black velvet doublet with pleated white lace ruff collar",
    ),
    (
        "Miguel de Cervantes", "1547–1616", "Alcalá de Henares", "3 · Renacimiento y Artes",
        "Estirpe castellana: piel humana curtida, bigote y perilla españoleta, ojos humanos melancólicos y pícaros",
        "Jabanchos", "Jabanchonia", "Soberbia", "Cerebro Humano",
        "Manco glorioso que cabalgó contra molinos de deuda perpetua junto a un escudero de buen apetito.",
        "Miel de Vgas Recuent", "El Caballero de la Pluma Firme",
        "Con una sola mano buena escribió el librazo que dejó parados a todos los gigantes de cartón.",
        "Spanish Golden Age dark doublet with white neck ruff and quill pen",
    ),
    (
        "Sor Juana Inés de la Cruz", "1648–1695", "México / Nueva España", "3 · Renacimiento y Artes",
        "Estirpe criolla novohispana: piel humana clara serena, hábito jerónimo, ojos humanos lúcidos y agudos",
        "Kuchiuyas", "Sudachonia", "Soberbia", "Cerebro Humano",
        "Décima Musa de Ariplantéater que desarmó a los hipócritas con redondillas de precisión quirúrgica.",
        "Cruz de Luna Jaía Sonres", "La Décima Musa del Doble Filo",
        "Les cantó 'Hombres necios que acusáis sin razón' y los dejó viendo estrellitas en pleno convento.",
        "17th-century Jeronymite black-and-white nun habit with ornate religious medallion",
    ),
    (
        "Rembrandt", "1606–1669", "Ámsterdam", "3 · Renacimiento y Artes",
        "Estirpe neerlandesa: piel humana clara con textura realista de taller, boina oscura, ojos humanos profundos",
        "Kuchiuyas", "Porkuchonia", "Gula", "Cerebro Humano",
        "Maestro absoluto del claroscuro oro y obsidiana que da nombre a la iluminación oficial de @flow-kuchiuyas-studio.",
        "Bramd Tren", "El Rey del Claroscuro Intenso",
        "Sabía exactamente dónde meter el rayo de luz entre tanta sombra para que resaltara hasta el último detalle.",
        "17th-century Dutch velvet beret, dark brown artist cloak, wooden palette",
    ),
    (
        "Wolfgang Amadeus Mozart", "1756–1791", "Salzburgo / Viena", "3 · Renacimiento y Artes",
        "Estirpe austriaca clásica: piel humana clara juvenil, peluca empolvada, casaca escarlata, ojos humanos vivos",
        "Pukakuchis", "Porkuchonia", "Lujuria", "Cerebro Humano",
        "Niño prodigio que en Ariplantéater compuso el Réquiem en Re menor y variaciones festivas a 128 BPM.",
        "Mago Wtan de Zafra Lumogs", "El Prodigio de la Flauta Mágica",
        "Tocaba la flauta con tal soltura en las cortes vienesas que hasta las damas se desmayaban de puro compás.",
        "18th-century crimson-and-gold brocade frock coat with white lace cravat and powdered wig",
    ),

    # === BLOQUE 4: INDEPENDENCIA DE AMÉRICA, BOLIVIA Y SUDACHONIA (031–040) ===
    (
        "Simón Bolívar", "1783–1830", "Caracas / Sudamérica", "4 · Independencia y Sudachonia",
        "Estirpe criolla sudamericana: piel humana trigueña clara curtida en campaña, patillas oscuras, ojos humanos ardientes",
        "Jabanchos", "Sudachonia", "Soberbia", "Cerebro Social / Político",
        "Libertador de cinco naciones en Sudachonia que cruzó los Andes para romper grilletes coloniales y fiscales.",
        "Brío Limón Vas", "El Libertador del Sable Firme",
        "Cabalgó de punta a punta el continente sin soltar la espada ni dejar que le doblaran el estandarte.",
        "19th-century navy-and-gold embroidered South American general gala uniform",
    ),
    (
        "Juana Azurduy", "1780–1862", "Chuquisaca / Sucre", "4 · Independencia y Sudachonia",
        "Estirpe andina chuquisaqueña: piel humana trigueña cálida, trenzas oscuras bajo sombrero altoperuano, ojos humanos valientes",
        "Kuchiuyas", "Sudachonia", "Ira", "Cerebro Social / Político",
        "Mariscala guerrillera nacida en Chuquisaca que comandó legiones altoperuanas con sable y dignidad invicta.",
        "Ya Dura Junazu", "La Mariscala que No Se Raja",
        "En Chuquisaca sabían que Juana montaba a pelo y si intentabas cerrarle el paso te dejaba mirando pa' Sucre.",
        "19th-century scarlet-and-navy Upper Peru hussar jacket, dark felt bicorne hat",
    ),
    (
        "Antonio José de Sucre", "1795–1830", "Cumaná / Chuquisaca", "4 · Independencia y Sudachonia",
        "Estirpe criolla caribeña-andina: piel humana clara cálida, cabello ondulado castaño, ojos humanos nobles",
        "Tujskarij", "Sudachonia", "Soberbia", "Cerebro Humano",
        "Gran Mariscal de Ayacucho y fundador de la capital blanca de Sudachonia bajo justicia limpia e incorruptible.",
        "Cuna de Or Sientes Joo", "El Mariscal de Tiro Limpio",
        "Ganó en Ayacucho con tanta precisión estratégica que no dejó ni un cabo suelto en la quebrada.",
        "Grand Marshal blue-and-gold dress coat with white sash and braided epaulettes",
    ),
    (
        "José de San Martín", "1778–1850", "Yapeyú / Andes", "4 · Independencia y Sudachonia",
        "Estirpe rioplatense: piel humana trigueña, patillas negras espesas, mirada austera en ojos humanos",
        "Tujskarij", "Sudachonia", "Pereza", "Cerebro Social / Político",
        "Santo de la Espada que cruzó la cordillera nevada de Sudachonia en mula para liberar costas del Pacífico.",
        "Jinet Sao de Marns", "El Estratega de los Andes Altos",
        "Cruzó la montaña helada calladito y cuando bajó al valle ya tenía rodeada toda la plaza.",
        "Granaderos a Caballo dark blue uniform with red collar and golden braid",
    ),
    (
        "Túpac Katari", "1750–1781", "Ayo Ayo / La Paz", "4 · Independencia y Sudachonia",
        "Estirpe aymara altiplánica: piel humana cobriza de altura, pómulos marcados, ojos humanos indomables",
        "Tujskarij", "Sudachonia", "Ira", "Cerebro Reptil",
        "Caudillo aymara cuyo grito profético «Volveré y seré millones» resuena en el himno libertario de Ariplantéater.",
        "Túpac Katari", "El Caudillo que Vuelve Multiplicado",
        "Sitiando la hoyada demostró que por más que lo cerquen, el pueblo siempre regresa más grande y más duro.",
        "Andean woven aguayo poncho over dark wool tunic, felt hat",
    ),
    (
        "Bartolina Sisa", "1750–1782", "Caracato / La Paz", "4 · Independencia y Sudachonia",
        "Estirpe aymara altiplánica: piel humana cobriza andina, dos trenzas largas negras, sombrero tradicional, ojos humanos firmes",
        "Kuchiuyas", "Sudachonia", "Ira", "Cerebro Social / Político",
        "Virreina heroica del cerco altiplánico que organizó logística, trueque y resistencia sin claudicar jamás.",
        "Sana Lita Bríos", "La Virreina del Aguayo Firme",
        "Controlaba los caminos de la altura con tal carácter que nadie pasaba mercancía sin pedirle permiso.",
        "Traditional Andean pollera, finely woven crimson aguayo shawl, bowler hat",
    ),
    (
        "Miguel Hidalgo", "1753–1811", "Dolores / México", "4 · Independencia y Sudachonia",
        "Estirpe criolla mexicana: piel humana clara madura, coronilla canosa a los lados, ojos humanos apasionados",
        "Jabanchos", "Sudachonia", "Ira", "Cerebro Social / Político",
        "Párroco ilustrado que repicó la campana de la madrugada despertando a todo el continente dormido.",
        "Gallo Hidu Míge", "El Cura que Tocó la Campana Fuerte",
        "En Dolores dio el grito de madrugada y repicó el badajo tan recio que despertó a todo el vecindario.",
        "Early 19th-century black clerical cassock and crimson sash",
    ),
    (
        "José María Morelos", "1765–1815", "Valladolid / México", "4 · Independencia y Sudachonia",
        "Estirpe mestiza mexicana: piel humana morena cálida, clásico paliacate atado en la cabeza, ojos humanos resueltos",
        "Jabanchos", "Sudachonia", "Soberbia", "Cerebro Social / Político",
        "Siervo de la Nación que redactó Sentimientos de la Nación aboliendo castas y privilegios en Sudachonia.",
        "Ojo Más Real Moríse", "El Siervo del Paliacate Bien Puesto",
        "Con puro paliacate amarrado rompía sitios militares y salía invicto antes de que cantara el gallo.",
        "Insurgent embroidered general coat with traditional knotted silk headscarf",
    ),
    (
        "Benito Juárez", "1806–1872", "Oaxaca / México", "4 · Independencia y Sudachonia",
        "Estirpe zapoteca oaxaqueña: piel humana morena cobriza, peinado recto clásico, levita negra, ojos humanos serenos",
        "Tujskarij", "Sudachonia", "Soberbia", "Cerebro Humano",
        "Benemérito de las Américas cuyo lema «El respeto al derecho ajeno es la paz» rige la Cámara de Estirpes DAO.",
        "Juez Barone Tí", "El Benemérito de Ley Pareja",
        "Decía don Benito que el respeto al derecho ajeno es la paz, pero si te pasabas de vivo te aplicaba toda la ley.",
        "19th-century black formal frock coat, crisp white shirt, black bow tie",
    ),
    (
        "Bernardo O'Higgins", "1778–1842", "Chillán / Chile", "4 · Independencia y Sudachonia",
        "Estirpe chileno-irlandesa: piel humana clara rojiza, patillas largas, ojos humanos decididos",
        "Jabanchos", "Sudachonia", "Ira", "Cerebro Social / Político",
        "Director supremo trasandino que fundó la escuadra libertadora para barrer corsarios de las costas australes.",
        "Brío Ganso Hnd Grie", "El Director de la Carga Austral",
        "Cuando cerraron el paso en Rancagua, cargó de frente rompiendo el cerco a puro coraje y espuela.",
        "Early 19th-century Chilean general navy tunic with crimson sash and gold trim",
    ),

    # === BLOQUE 5: CIENCIA Y MEDICINA (041–050) ===
    (
        "Albert Einstein", "1879–1955", "Ulm / Princeton", "5 · Ciencia y Medicina",
        "Estirpe centroeuropea: piel humana clara madura, melena blanca alborotada y bigote espeso, ojos humanos cálidos",
        "Kuchiuyas", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Físico relativista que demostró en Ariplantéater cómo el tiempo se dilata según la cercanía al Chanchofiat.",
        "El Teninte Brisa", "El Genio de la Lengua Afuera",
        "Einstein descubrió que todo es relativo: depende de qué tan rápido la muevas o desde qué ángulo la mires.",
        "Rumpled brown tweed jacket, dark sweater, chalkboard with E=mc2 behind",
    ),
    (
        "Marie Curie", "1867–1934", "Varsovia / París", "5 · Ciencia y Medicina",
        "Estirpe polaco-francesa: piel humana clara pálida, moño recogido grisáceo, ojos humanos firmes e incansables",
        "Kuchiuyas", "Porkuchonia", "Avaricia", "Cerebro Humano",
        "Doble Nobel que aisló elementos radiantes demostrando que nada en el laboratorio debe temerse, solo comprenderse.",
        "Recia Murie", "La Dama que Brilla en lo Oscuro",
        "Trabajaba de noche entre frascos luminosos hasta que le brillaban las manos de tanta energía pura.",
        "Early 20th-century dark laboratory dress and apron holding glowing glass vial",
    ),
    (
        "Isaac Newton", "1643–1727", "Woolsthorpe / Londres", "5 · Ciencia y Medicina",
        "Estirpe inglesa clásica: piel humana clara, larga cabellera ondulada plateada, ojos humanos penetrantes",
        "Por-Suinus", "Porkuchonia", "Soberbia", "Cerebro Humano",
        "Maestro de la Casa de la Moneda y de la gravedad que calculó la caída exacta de las manzanas y de las bolsas.",
        "Cinta Wasone", "El de la Manzana Pesada",
        "A Newton le cayó el fruto directo en la mollera y desde ahí entendió por qué todo lo pesado baja solito.",
        "17th-century dark crimson velvet coat, lace jabot, glass prism in hand",
    ),
    (
        "Nikola Tesla", "1856–1943", "Smiljan / Nueva York", "5 · Ciencia y Medicina",
        "Estirpe serbia balcánica: piel humana clara estilizada, bigote fino cuidado, traje elegante, ojos humanos eléctricos",
        "Jabanchos", "Porkuchonia", "Envidia", "Cerebro Humano",
        "Señor de la corriente alterna y energía libre cuyo espíritu ilumina los nodos descentralizados de Ariplantéater.",
        "Kilo Taleans", "El Mago de la Corriente Alterna",
        "Tesla hacía saltar chispas sin cable alguno: prendía focos con solo acercar la mano al bobinado.",
        "Crisp 1890s tailored black tailcoat, wing collar, glowing Tesla coil arcs behind",
    ),
    (
        "Charles Darwin", "1809–1882", "Shrewsbury / Galápagos", "5 · Ciencia y Medicina",
        "Estirpe británica naturalista: piel humana clara curtida en altamar, barba blanca larga y espesa, ojos humanos curiosos",
        "Kuchiuyas", "Ariplantéater Global", "Pereza", "Cerebro Humano",
        "Autor de «El Origen de las Estirpes Porcinas»: demostró cómo el Minipig evoluciona según el entorno moral.",
        "Clara Sherwind", "El Padre de la Evolución Picuda",
        "Observó que el pico y el hocico se adaptan al terreno: el que no se adapta al entorno se queda mirando.",
        "Victorian dark wool naturalist coat, pocket magnifying glass, Galapagos sketchbook",
    ),
    (
        "Louis Pasteur", "1822–1895", "Dole / París", "5 · Ciencia y Medicina",
        "Estirpe francesa del Jura: piel humana clara madura, barba gris recortada, gorro de laboratorio, ojos humanos serios",
        "Kuchiuyas", "Porkuchonia", "Gula", "Cerebro Humano",
        "Microbiólogo salvador que demostró que los bichos invisibles en el agua financiera se eliminan con esterilización.",
        "Paso Rutel Suí", "El Cazador de Bichos Chiquitos",
        "Pasteur hervía el caldo hasta dejarlo limpiecito para que ningún bicho microscópico se colara por sorpresa.",
        "19th-century French black frock coat, swan-neck glass flask on workbench",
    ),
    (
        "Rosalind Franklin", "1920–1958", "Londres", "5 · Ciencia y Medicina",
        "Estirpe británica moderna: piel humana clara, cabello oscuro corto ondulado, bata blanca, ojos humanos concentrados",
        "Kuchiuyas", "Porkuchonia", "Envidia", "Cerebro Humano",
        "Cristalógrafa de la Fotografía 51 que reveló la doble hélice genética de las seis estirpes de Ariplantéater.",
        "Lindo Franal Rinks", "La Reina de la Doble Hélice",
        "Sacó la placa más nítida de la doble hélice y dejó en evidencia a quienes querían colgarse de su mérito.",
        "1950s crisp white laboratory coat over dark blouse, X-ray diffraction film",
    ),
    (
        "Alexander Fleming", "1881–1955", "Escocia / Londres", "5 · Ciencia y Medicina",
        "Estirpe escocesa: piel humana clara sonrosada, cabello plateado peinado atrás, corbata de moño, ojos humanos vivos",
        "Kuchiuyas", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Descubridor accidental de la penicilina al notar que un hongo humilde barrían las infecciones del corral.",
        "Mi Ángel Flex Renda", "El Doctor del Hongo Milagroso",
        "Por dejar la placa destapada le salió un honguito bendito que curó más males que mil discursos.",
        "1940s white lab coat, tweed vest, bow tie, Petri dish with emerald mold halo",
    ),
    (
        "Ada Lovelace", "1815–1852", "Londres", "5 · Ciencia y Medicina",
        "Estirpe británica romántica: piel humana clara, rizos victorianos recogidos, vestido de seda oscura, ojos humanos brillantes",
        "Por-Suinus", "Porkuchonia", "Soberbia", "Cerebro Humano",
        "Primera programadora de la historia y patrona espiritual de los contratos inteligentes ARC-3 y Flow 747.",
        "Caldo Vale Ea", "La Primera en Meterle Código a la Máquina",
        "Antes de que existiera computadora, Ada ya escribía algoritmos capaces de hacer cantar hasta a los engranes.",
        "1840s Victorian deep burgundy silk gown with lace collar and brass analytical gear",
    ),
    (
        "Alan Turing", "1912–1954", "Londres / Bletchley", "5 · Ciencia y Medicina",
        "Estirpe inglesa académica: piel humana clara, cabello castaño peinado de lado, traje tweed, ojos humanos profundos",
        "Kuchiuyas", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Descifrador de códigos Enigma que ideó el Test de Turing para distinguir un verdadero Kuchiuya de un bot.",
        "Tuna Garlin", "El Rompedor de Claves Duras",
        "Con su maquinita descifraba los mensajes más cerrados en minutos mientras otros seguían tanteando a ciegas.",
        "1940s British tweed suit, striped tie, mechanical rotor cipher wheels behind",
    ),

    # === BLOQUE 6: FILOSOFÍA Y ECONOMÍA (051–060) ===
    (
        "Adam Smith", "1723–1790", "Kirkcaldy / Edimburgo", "6 · Filosofía y Economía",
        "Estirpe escocesa ilustrada: piel humana clara, peluca blanca dieciochesca, perfil aguileño, ojos humanos observadores",
        "Por-Suinus", "Porkuchonia", "Avaricia", "Cerebro Humano",
        "Filósofo moral de la Mano Invisible que advirtió contra los monopolios mercantilistas de Por-Suinus.",
        "Misma Dath", "El Señor de la Mano Invisible",
        "Adam Smith hablaba de la mano invisible que todo lo acomoda, aunque a veces te toque donde menos esperas.",
        "18th-century Scottish brocade coat, white ruffled cravat, leather ledger",
    ),
    (
        "Karl Marx", "1818–1883", "Tréveris / Londres", "6 · Filosofía y Economía",
        "Estirpe renana decimonónica: piel humana clara, melena y barba monumental blanca-gris, ojos humanos severos",
        "Pukakuchis", "Pukakuchilandia", "Ira", "Cerebro Social / Político",
        "Profeta barbado de Pukakuchilandia que prometió abolir el corral privado terminando por estatizar las bellotas.",
        "Kral Marx", "El Barbón de la Plusvalía",
        "Se pasó la vida contando quién se quedaba con la tajada del trabajo ajeno mientras crecía su barba.",
        "19th-century heavy black wool frock coat, crisp high collar, thick manuscript",
    ),
    (
        "Friedrich Nietzsche", "1844–1900", "Röcken / Basilea", "6 · Filosofía y Economía",
        "Estirpe sajona alemana: piel humana clara pálida, bigote enorme caído de morsa, ojos humanos intensos",
        "Jabanchos", "Jabanchonia", "Soberbia", "Cerebro Humano",
        "Filósofo del martillo y del Super-Jabancho que anunció el Eterno Retorno de las Tres Edades en Ariplantéater.",
        "Ciert Fichez Herinds", "El del Bigotazo y el Martillo",
        "Advirtió que si miras mucho al abismo, el abismo también te echa ojo y te mide las intenciones.",
        "Late 19th-century dark tailored wool coat, high stiff collar, brass pocket watch",
    ),
    (
        "Immanuel Kant", "1724–1804", "Königsberg", "6 · Filosofía y Economía",
        "Estirpe prusiana oriental: piel humana clara fina, peluca empolvada ordenada, ojos humanos metódicos",
        "Tujskarij", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Relojero del Imperativo Categórico que salía a pasear a la hora exacta sin desviarse jamás de la recta razón.",
        "Lamina Kenmut", "El Puntual del Imperativo",
        "Tan puntual era don Immanuel que los vecinos ponían el reloj en hora nomás al verlo doblar la esquina.",
        "18th-century Prussian velvet coat, white jabot, pocket timepiece",
    ),
    (
        "Voltaire", "1694–1778", "París / Ferney", "6 · Filosofía y Economía",
        "Estirpe francesa ilustrada: piel humana clara viva, sonrisa burlona, peluca de rizos blancos, ojos humanos chispeantes",
        "Kuchiuyas", "Porkuchonia", "Lujuria", "Cerebro Humano",
        "Maestro supremo de la sátira no ofensiva que despellejaba dogmas a punta de ironía elegante.",
        "Tiro Vela", "El Rey del Chiste con Piquete",
        "No necesitaba groserías para dejarte en ridículo: con una sonrisita te acomodaba la estocada en francés.",
        "18th-century French embroidered plum silk coat, powdered wig, quill pen",
    ),
    (
        "Jean-Jacques Rousseau", "1712–1778", "Ginebra / París", "6 · Filosofía y Economía",
        "Estirpe suizo-francesa: piel humana clara, gorro de piel armenio, rostro sensible, ojos humanos melancólicos",
        "Kuchiuyas", "Ariplantéater Global", "Envidia", "Cerebro Humano",
        "Autor del Contrato Social Porcino: «El ser nace Minipig libre, y por todas partes anda encadenado al banco».",
        "Saco Queja Jue Rn Súase", "El del Contrato al Natural",
        "Decía que el hombre nace bueno y la sociedad lo corrompe apenas le enseñan a firmar pagarés.",
        "18th-century Armenian fur-lined cap and warm brown wool coat",
    ),
    (
        "Ludwig von Mises", "1881–1973", "Lviv / Viena / NY", "6 · Filosofía y Economía",
        "Estirpe austriaca clásica: piel humana clara, cabello plateado peinado, gafas redondas, ojos humanos lúcidos",
        "Jabanchos", "Jabanchonia", "Soberbia", "Cerebro Humano",
        "Teórico de la Acción Humana que demostró matemáticamente por qué la emisión fiduciaria del Chanchofiat colapsa.",
        "Sol Divin Wegmus", "El Austriaco Anti-Impresora",
        "Les avisó a los banqueros centrales que de tanto darle a la maquinita se les iba a aflojar la moneda.",
        "Mid-20th-century charcoal three-piece suit, round glasses, gold tie pin",
    ),
    (
        "Friedrich Hayek", "1899–1992", "Viena / Londres", "6 · Filosofía y Economía",
        "Estirpe austriaco-británica: piel humana clara madura, bigote recortado, cabello gris, ojos humanos atentos",
        "Jabanchos", "Jabanchonia", "Avaricia", "Cerebro Humano",
        "Nobel libertario que propuso la desnacionalización del dinero anticipando Algorand, Solana y el $PANAS.",
        "Fiera Rey Chk Hid", "El Nobel de la Moneda Libre",
        "Propuso quitarle el monopolio de la moneda al gobierno para que cada quien escoja la que mejor le rinda.",
        "Classic Oxford dark wool suit, tweed vest, tortoiseshell glasses",
    ),
    (
        "John Maynard Keynes", "1883–1946", "Cambridge", "6 · Filosofía y Economía",
        "Estirpe inglesa de Bloomsbury: piel humana clara, bigote cuidado, ojos humanos astutos y pragmáticos",
        "Dijous / Dujminios", "Porkuchonia", "Gula", "Cerebro Social / Político",
        "Arquitecto del gasto deficitario perpetuo que en Ariplantéater aconseja cavar hoyos y taparlos con deuda.",
        "Monja Yanke Rey Hnds", "El del Hoyo y el Gasto Largo",
        "Decía que a largo plazo todos estaremos muertos, así que mejor gastar ahorita antes de que se enfríe el plato.",
        "1930s Savile Row pinstripe suit, silk pocket square, gold cufflinks",
    ),
    (
        "Simone de Beauvoir", "1908–1986", "París", "6 · Filosofía y Economía",
        "Estirpe francesa existencialista: piel humana clara, turbante clásico parisino, labios sobrios, ojos humanos penetrantes",
        "Kuchiuyas", "Porkuchonia", "Soberbia", "Cerebro Humano",
        "Pensadora existencialista de Café de Flore que reescribió el canon moral: «No se nace Kuchiuya, se llega a serlo».",
        "Beso de Reino Mu Via", "La Dama del Café Existencial",
        "Desde su mesa en París enseñaba que nadie te dicta el papel: cada quien se forja su propio destino.",
        "1950s Parisian black turtleneck, draped silk headwrap, fountain pen",
    ),

    # === BLOQUE 7: ARTE MODERNO, CINE Y MÚSICA (061–070) ===
    (
        "Frida Kahlo", "1907–1954", "Coyoacán, México", "7 · Arte Moderno, Cine y Música",
        "Estirpe mestiza mexicana: piel humana morena cálida realista, ceja unida característica, corona floral, ojos humanos intensos",
        "Kuchiuyas", "Sudachonia", "Ira", "Cerebro Humano",
        "Pintora inmortal de Coyoacán que convirtió el dolor físico en autorretratos barrocos de oro y color.",
        "Flor Dakahi", "La Pintora de las Espinas y Rosas",
        "En Coyoacán pintaba su propia realidad con tanta fuerza que ni el mismo Diego le aguantaba el pincel.",
        "Traditional Tehuana embroidered floral huipil, vibrant flower crown, rebozo shawl",
    ),
    (
        "Diego Rivera", "1886–1957", "Guanajuato / México", "7 · Arte Moderno, Cine y Música",
        "Estirpe mexicana muralista: piel humana trigueña robusta, sombrero ancho, ojos humanos saltones expresivos",
        "Pukakuchis", "Sudachonia", "Gula", "Cerebro Reptil",
        "Muralista monumental capaz de cubrir muros enteros con la historia épica de las seis razas de Sudachonia.",
        "Río de Vga Eir", "El Maestro de la Brocha Gorda",
        "No se conformaba con cuadritos chicos: necesitaba paredes enteras para soltar toda su pintura.",
        "1930s wide-brim felt hat, denim painter jacket, handful of wide mural brushes",
    ),
    (
        "Pablo Picasso", "1881–1973", "Málaga / Antibes", "7 · Arte Moderno, Cine y Música",
        "Estirpe andaluza mediterránea: piel humana bronceada, calva brillante, camiseta marinera a rayas, ojos humanos oscuros",
        "Jabanchos", "Porkuchonia", "Lujuria", "Cerebro Humano",
        "Genio cubista que descompuso la cara humana en múltiples planos revelando el hocico oculto detrás del perfil.",
        "Copa Sábil Pos", "El Torero del Pincel Cubista",
        "De un solo trazo te ponía los dos ojos de frente y de lado al mismo tiempo sin pedir disculpas.",
        "Classic navy-and-white Breton striped shirt, dark trousers, charcoal stick",
    ),
    (
        "Salvador Dalí", "1904–1989", "Figueres", "7 · Arte Moderno, Cine y Música",
        "Estirpe catalana surrealista: piel humana oliva clara, bigote puntiagudo encerado hacia arriba, ojos humanos desorbitados",
        "Kuchiuyas", "Porkuchonia", "Soberbia", "Cerebro Humano",
        "Divino surrealista de los relojes blandos que aseguraba: «La única diferencia entre un loco y un Kuchiuya es que yo sí sé mi anagrama».",
        "Dada Vila Rols", "El del Bigote Parado y Reloj Aguado",
        "Decía don Salvador que cuando el reloj se aguada en el calor, solo queda pintarlo con el bigote bien parado.",
        "Gold-brocade surrealist jacket, crimson velvet cape, upturned waxed mustache",
    ),
    (
        "Vincent van Gogh", "1853–1890", "Zundert / Arlés", "7 · Arte Moderno, Cine y Música",
        "Estirpe neerlandesa: piel humana clara pecosa, barba y cabello cobrizo pelirrojo, sombrero de paja, ojos humanos intensos",
        "Kuchiuyas", "Porkuchonia", "Ira", "Cerebro Humano",
        "Pintor de la Noche Estrellada cuyas espirales doradas inspiran las pinceladas nocturnas de Ariplantéater.",
        "Noche Vag Gintvn", "El Pelirrojo de la Oreja Corta",
        "Por amor al arte se cortó hasta la oreja, aunque la otra le quedó bien parada para escuchar los cielos.",
        "Arles sun-worn straw hat, cobalt blue painter jacket, swirling starry palette",
    ),
    (
        "Ludwig van Beethoven", "1770–1827", "Bonn / Viena", "7 · Arte Moderno, Cine y Música",
        "Estirpe renana: piel humana curtida, melena leónica gris alborotada, gesto fiero, ojos humanos tormentosos",
        "Tujskarij", "Porkuchonia", "Ira", "Cerebro Humano",
        "Titán sordo de la Novena Sinfonía que en Ariplantéater compuso el himno en La menor a 85.5 BPM.",
        "Nube de Vino Heltwavg", "El Sordo de los Golpes Maestros",
        "Aunque no oía ni papa, cuando aporreaba el piano hacía vibrar hasta las patas de la silla de toda Viena.",
        "1820s high-collared black frock coat, crimson scarf, orchestral baton",
    ),
    (
        "Frédéric Chopin", "1810–1849", "Varsovia / París", "7 · Arte Moderno, Cine y Música",
        "Estirpe franco-polaca: piel humana pálida refinada, cabello ondulado castaño, ojos humanos poéticos",
        "Kuchiuyas", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Poeta del piano cuyos Nocturnos suenan de fondo cuando el Dr. Chelo Vargo recuerda el Beni en 1981.",
        "Fierro Pinc Ched", "El Poeta de los Dedos Largos",
        "Con dedos finos acariciaba las ochenta y ocho teclas hasta sacarle suspiros al salón completo.",
        "Romantic 1840s black velvet tailcoat, silk ascot, grand piano keys glow",
    ),
    (
        "Charles Chaplin", "1889–1977", "Londres / Vevey", "7 · Arte Moderno, Cine y Música",
        "Estirpe británica del cine mudo: piel humana clara expresiva, bombín negro, bigotillo y bastón, ojos humanos tiernos",
        "Kuchiuyas", "Ariplantéater Global", "Pereza", "Cerebro Humano",
        "Vagabundo genial de Tiempos Modernos que mostró cómo los engranajes del capital trituran al hombre sencillo.",
        "Charla Pinc Hels", "El del Bastoncito Giratorio",
        "Sin decir una sola palabra hacía reír y llorar a medio mundo con puro movimiento de bastón y bombín.",
        "Iconic black bowler hat, tight vintage tailcoat, bamboo cane, striped vest",
    ),
    (
        "María Félix", "1914–2002", "Álamos, Sonora", "7 · Arte Moderno, Cine y Música",
        "Estirpe sonorense mexicana: piel humana clara dorada, ceja arqueada altiva, rebozo de seda, ojos humanos desafiantes",
        "Kuchiuyas", "Sudachonia", "Soberbia", "Cerebro Social / Político",
        "La Doña de Ariplantéater ante cuya mirada altiva ningún Jabancho ni Dijous se atreve a bajar la vista.",
        "Fila Máxire", "La Doña que Manda en el Rancho",
        "Decía la Doña que a ella nadie le venía con cuentos: al que se pasaba de listo lo ponía a barrer la hacienda.",
        "Mexican Golden Age black-and-gold embroidered charra gown, Cartier-style emerald brooch",
    ),
    (
        "Cantinflas", "1911–1993", "Ciudad de México", "7 · Arte Moderno, Cine y Música",
        "Estirpe popular mexicana: piel humana trigueña cálida, bigotito partido en las puntas, gabardina al hombro, ojos humanos pícaros",
        "Kuchiuyas", "Sudachonia", "Gula", "Cerebro Humano",
        "Gran maestro vivo del albur blanco mexicano en Ariplantéater: habla media hora sin decir nada y lo dice todo.",
        "Canta Flins", "El Peladito del Verbo Enredado",
        "Ahí está el detalle, chato: no es ni lo uno ni lo otro, sino todo lo contrario cuando agarras el hilo.",
        "Classic tilted felt hat, plaid gabardine shawl over shoulder, striped undershirt",
    ),

    # === BLOQUE 8: EXPLORADORES, NAVEGANTES Y REYES (071–080) ===
    (
        "Cristóbal Colón", "1451–1506", "Génova / Castilla", "8 · Exploradores y Reyes",
        "Estirpe ligur marítima: piel humana curtida por sal marina, cabello plateado, ojos humanos fijos en el horizonte",
        "Por-Suinus", "Ariplantéater Global", "Avaricia", "Cerebro Social / Político",
        "Almirante obstinado que navegando hacia el oeste halló los diez continentes olvidados de Ariplantéater.",
        "Brío Loca Clonts", "El Navegante del Huevo Parado",
        "Para probar que cualquiera podía hacerlo después de él, quebró la punta del huevo y lo dejó bien paradito.",
        "15th-century fur-lined crimson admiral coat, brass astrolabe and nautical chart",
    ),
    (
        "Fernando de Magallanes", "1480–1521", "Sabrosa / Portugal", "8 · Exploradores y Reyes",
        "Estirpe portuguesa atlántica: piel humana morena curtida, barba oscura espesa, ojos humanos de acero",
        "Jabanchos", "Ariplantéater Global", "Ira", "Cerebro Reptil",
        "Navegante del estrecho austral que demostró dando la vuelta entera que Ariplantéater es redondo y sin bordes.",
        "Fango de Llamar Sendena", "El que Abrió el Estrecho Austral",
        "Buscó por todo el sur hasta hallar la entrada exacta del canal por donde pasaron todas las naves.",
        "16th-century Portuguese explorer steel breastplate, velvet doublet, ship compass",
    ),
    (
        "Marco Polo", "1254–1324", "Venecia", "8 · Exploradores y Reyes",
        "Estirpe veneciana mercantil: piel humana clara bronceada, barba viajera, túnica de seda oriental, ojos humanos asombrados",
        "Por-Suinus", "Chanchasia", "Avaricia", "Cerebro Humano",
        "Mercader cronista que recorrió la Ruta de la Seda descubriendo el papel moneda antes que los europeos.",
        "Clamo Poro", "El Mercader de la Ruta Larga",
        "Regresó de Oriente con los bolsillos reventando de seda, especias y cuentos que nadie le creía.",
        "Venetian crimson silk travel robe with Eastern gold brocade trim",
    ),
    (
        "Isabel la Católica", "1451–1504", "Madrigal / Castilla", "8 · Exploradores y Reyes",
        "Estirpe castellana real: piel humana clara, cabello castaño rojizo bajo toca real, ojos humanos firmes",
        "Por-Suinus", "Porkuchonia", "Soberbia", "Cerebro Social / Político",
        "Monarca que empeñó sus joyas para financiar el viaje más audaz del siglo XV con cláusula de oro real.",
        "Bala Loca Cielitas", "La Reina de Tanto Monta",
        "Tanto monta, monta tanto: cuando ponía sello real, no había duque ni noble que le moviera una coma.",
        "15th-century Castilian crimson velvet royal gown, gold filigree crown, royal seal",
    ),
    (
        "Carlos V", "1500–1558", "Gante / Yuste", "8 · Exploradores y Reyes",
        "Estirpe Habsburgo borgoñona: piel humana clara, mandíbula prominente realista, barba rojiza-gris, ojos humanos cansados",
        "Por-Suinus", "Porkuchonia", "Gula", "Cerebro Social / Político",
        "Emperador en cuyos dominios nunca se ponía el sol, hasta que prefirió retirarse a comer en paz a Yuste.",
        "Claro Vs", "El Emperador del Sol Eterno",
        "Tenía tierras de los dos lados del mar, pero cuando se cansó del peso entregó la corona y se fue a descansar.",
        "16th-century black-and-gold Habsburg ceremonial armor with Order of the Golden Fleece",
    ),
    (
        "Napoleón Bonaparte", "1769–1821", "Córcega / Francia", "8 · Exploradores y Reyes",
        "Estirpe corsa mediterránea: piel humana oliva clara, mechón sobre la frente, bicornio negro, ojos humanos calculadores",
        "Jabanchos", "Porkuchonia", "Soberbia", "Cerebro Social / Político",
        "Artillero corso de estatura compacta que redactó el Código Civil y coronó su propio imperio sin intermediarios.",
        "Bona No Pelea Patrón", "El Artillero de la Mano Adentro",
        "Decían en París que era chaparrito de estatura, pero cargaba unos cañones que retumbaban toda Europa.",
        "French Empire dark green chasseur uniform, white waistcoat, black bicorne hat",
    ),
    (
        "Catalina la Grande", "1729–1796", "Stettin / San Petersburgo", "8 · Exploradores y Reyes",
        "Estirpe imperial ruso-alemana: piel humana clara imperial, peluca empolvada con diadema de diamantes, ojos humanos agudos",
        "Por-Suinus", "Pukakuchilandia", "Lujuria", "Cerebro Social / Político",
        "Zarina ilustrada que correspondió cartas con filósofos mientras expandía palacios de mármol y oro en el norte.",
        "Gana Alta Cinderal", "La Zarina del Palacio Lleno",
        "Le escribía cartas muy finas a Voltaire mientras en el palacio de invierno no dejaba ni un cuarto vacío.",
        "18th-century Russian imperial ermine-lined gold brocade gown and diamond crown",
    ),
    (
        "Reina Victoria", "1819–1901", "Londres", "8 · Exploradores y Reyes",
        "Estirpe británica hanoveriana: piel humana clara madura, velo de encaje blanco sobre corona pequeña, ojos humanos severos",
        "Por-Suinus", "Porkuchonia", "Gula", "Cerebro Social / Político",
        "Matriarca del siglo XIX cuya frase «No nos divierte» reguló la etiqueta victoriana ante el albur picante.",
        "Aire Invicto Ra", "La Abuela de la Moral Apretada",
        "Afuera decía 'no nos divierte', pero bien que gobernó medio planeta sin soltar el cetro sesenta años.",
        "Victorian black silk mourning gown, white lace widow cap, miniature diamond crown",
    ),
    (
        "Hernán Cortés", "1485–1547", "Medellín / Tenochtitlán", "8 · Exploradores y Reyes",
        "Estirpe extremeña española: piel humana curtida, barba oscura afilada, yelmo morrión, ojos humanos ambiciosos",
        "Jabanchos", "Sudachonia", "Avaricia", "Cerebro Reptil",
        "Conquistador audaz que quemó sus propias naves en la costa para que ningún desertor mirara atrás.",
        "Norte Sacr Hen", "El que Quemó las Naves en la Playa",
        "Mandó prenderle fuego a sus barcos en la orilla para que a su tropa no le quedara más que darle pa' delante.",
        "16th-century Spanish conquistador steel morion helmet and engraved cuirass",
    ),
    (
        "Moctezuma II", "1466–1520", "Tenochtitlán", "8 · Exploradores y Reyes",
        "Estirpe mexica imperial: piel humana cobriza cálida, penacho de quetzal verde-oro, ojos humanos solemnes",
        "Kuchiuyas", "Sudachonia", "Soberbia", "Cerebro Social / Político",
        "Huey Tlatoani de Tenochtitlán que gobernaba canales floridos, jardines botánicos y tributos de cacao y jade.",
        "Mazo Temuci I", "El Tlatoani del Cacao Espeso",
        "Tomaba su chocolate bien espumoso en taza de oro puro antes de recibir a cualquier embajador en palacio.",
        "Aztec Huey Tlatoani emerald quetzal-feather headdress, turquoise-and-gold tilmatli cloak",
    ),

    # === BLOQUE 9: LITERATURA UNIVERSAL Y LATINOAMERICANA (081–090) ===
    (
        "Gabriel García Márquez", "1927–2014", "Aracataca, Colombia", "9 · Literatura Universal y Latina",
        "Estirpe caribeña colombiana: piel humana trigueña cálida, bigote blanco tupido, guayabera blanca, ojos humanos pícaros",
        "Kuchiuyas", "Sudachonia", "Lujuria", "Cerebro Humano",
        "Cronista de Macondo que demostró en Ariplantéater cómo las mariposas amarillas anuncian el realismo mágico.",
        "Gab Caza Rima Quiler Gre", "El Cronista de los Cien Años Largos",
        "En Macondo llovían flores amarillas y las sábanas salían volando apenas subía la calentura del trópico.",
        "Crisp white Caribbean guayabera linen shirt, yellow butterfly lapel pin",
    ),
    (
        "Jorge Luis Borges", "1899–1986", "Buenos Aires", "9 · Literatura Universal y Latina",
        "Estirpe rioplatense erudita: piel humana clara madura, traje gris elegante, bastón de madera, ojos humanos ciegos visionarios",
        "Kuchiuyas", "Sudachonia", "Pereza", "Cerebro Humano",
        "Bibliotecario del Aleph infinito que contenía todas las letras, anagramas y espejos de Ariplantéater.",
        "Jugo Gris Robles E", "El Ciego del Aleph Escondido",
        "Sin ver un palmo de frente te describía el universo entero en un puntito luminoso bajo la escalera.",
        "Classic Buenos Aires dark charcoal wool suit, silk tie, carved wooden cane",
    ),
    (
        "Pablo Neruda", "1904–1973", "Parral / Isla Negra", "9 · Literatura Universal y Latina",
        "Estirpe chilena austral: piel humana clara, boina oscura, abrigo de lana grueso, ojos humanos nostálgicos",
        "Kuchiuyas", "Sudachonia", "Gula", "Cerebro Humano",
        "Poeta de los Veinte Poemas y las Odas Elementales que cantó hasta al caldillo de congrio y a la cebolla.",
        "Nube Pardo La", "El Poeta de la Oda Caliente",
        "Escribía odas a la cebolla y al vino tan intensas que dejaba a cualquiera suspirando en la sobremesa.",
        "Chilean poet dark wool beret, textured turtleneck, heavy maritime overcoat",
    ),
    (
        "Octavio Paz", "1914–1998", "Ciudad de México", "9 · Literatura Universal y Latina",
        "Estirpe intelectual mexicana: piel humana clara cálida, cabello plateado peinado, traje sobrio, ojos humanos claros y agudos",
        "Tujskarij", "Sudachonia", "Soberbia", "Cerebro Humano",
        "Ensayista del Laberinto de la Soledad que descifró el doble sentido y las máscaras mexicanas.",
        "Pico Zata Vo", "El Guía del Laberinto Picoso",
        "Explicó por qué el mexicano se ríe hasta de la pelona y esconde el filo detrás de pura cortesía.",
        "1990s dark tailored blazer, crisp white shirt, stack of literary essays",
    ),
    (
        "Juan Rulfo", "1917–1986", "Sayula, Jalisco", "9 · Literatura Universal y Latina",
        "Estirpe jalisciense: piel humana clara curtida, mirada callada, cámara fotográfica vintage al cuello, ojos humanos hondos",
        "Kuchiuyas", "Sudachonia", "Pereza", "Cerebro Humano",
        "Maestro de la brevedad que en dos libros —Pedro Páramo y El Llano en Llamas— dejó hablando hasta a los murmullos.",
        "Floja Unur", "El Silencioso de Comala",
        "Decía pocas palabras, pero en Comala hasta los muertos se levantaban a cobrarle las cuentas al cacique.",
        "1950s rural Jalisco dark wool jacket, vintage twin-lens reflex camera",
    ),
    (
        "Fyodor Dostoyevsky", "1821–1881", "Moscú / San Petersburgo", "9 · Literatura Universal y Latina",
        "Estirpe rusa eslava: piel humana pálida ascética, barba larga espesa y frente amplia, ojos humanos atormentados",
        "Tujskarij", "Pukakuchilandia", "Envidia", "Cerebro Humano",
        "Padre literario de la prole de los 8 hijos en el Beni estilo Karamázov en la Saga El Anestesiólogo.",
        "Soy Rey Foko Ds Vydto", "El Maestro de las Sombras Karamázov",
        "Metía a sus personajes en dilemas tan profundos que pasaban trescientas páginas sudando la culpa.",
        "19th-century Russian black wool overcoat, high collar, candlelight glow",
    ),
    (
        "León Tolstói", "1828–1910", "Yásnaia Poliana", "9 · Literatura Universal y Latina",
        "Estirpe rusa rural: piel humana clara madura, barba blanca patriarcal larguísima, blusa campesina, ojos humanos firmes",
        "Jabanchos", "Pukakuchilandia", "Ira", "Cerebro Humano",
        "Conde escritor de Guerra y Paz que cambió palacios por el arado sencillo y la verdad moral sin adornos.",
        "Tonto Lío Les", "El Conde de la Barba Larga",
        "Dejó los salones de lujo para irse al campo con su blusa suelta a predicar paz y trabajo duro.",
        "Traditional Russian peasant rubashka linen tunic tied with braided belt",
    ),
    (
        "Franz Kafka", "1883–1924", "Praga", "9 · Literatura Universal y Latina",
        "Estirpe bohemia praguense: piel humana clara pálida, orejas expresivas, traje oscuro ajustado, ojos humanos inquietos",
        "Kuchiuyas", "Porkuchonia", "Pereza", "Cerebro Humano",
        "Cronista de El Proceso y La Metamorfosis: anticipó el despertar porcino ante trámites judiciales absurdos.",
        "Kafra Fankz", "El del Trámite Sin Fin",
        "Despertó convertido en bicho raro y todavía le exigían llegar temprano a firmar a la oficina.",
        "Early 20th-century Prague dark tailored suit, stiff white collar, oil lamp light",
    ),
    (
        "Edgar Allan Poe", "1809–1849", "Boston / Baltimore", "9 · Literatura Universal y Latina",
        "Estirpe norteamericana gótica: piel humana pálida, bigote oscuro elegante, corbata negra desaliñada, ojos humanos febriles",
        "Tujskarij", "Porkuchonia", "Ira", "Cerebro Humano",
        "Poeta del Cuervo que advirtió «Nunca más» frente a los espectros del corazón delator.",
        "Palo Grande Lea", "El del Cuervo Posado en el Busto",
        "Escuchaba latidos debajo de la duela y juraba que el cuervo negro no se movía de su dintel.",
        "1840s black Victorian frock coat, loosened black silk cravat, raven silhouette",
    ),
    (
        "Oscar Wilde", "1854–1900", "Dublín / Londres", "9 · Literatura Universal y Latina",
        "Estirpe irlandesa dandi: piel humana clara cuidada, melena ondulada, clavel verde en la solapa, ojos humanos ingeniosos",
        "Kuchiuyas", "Porkuchonia", "Lujuria", "Cerebro Humano",
        "Dandi supremo del Retrato de Dorian Gray cuyo ingenio encarna la máxima: el retrato revela tu pecado oculto.",
        "Loc Dar Wies", "El Dandi del Clavel Verde",
        "Decía Oscar Wilde que podía resistirlo todo en la vida excepto la tentación, y vaya que la disfrutaba.",
        "Victorian velvet smoking jacket, green carnation in lapel, silk cravat",
    ),

    # === BLOQUE 10: HISTORIA CONTEMPORÁNEA Y CIENCIA ESPACIAL (091–100) ===
    (
        "Mahatma Gandhi", "1869–1948", "Porbandar / Delhi", "10 · Contemporánea y Espacio",
        "Estirpe gujarati india: piel humana trigueña serena, gafas redondas metálicas, dhoti blanco hilado, ojos humanos pacíficos",
        "Kuchiuyas", "Chanchasia", "Pereza", "Cerebro Humano",
        "Apóstol de la no-violencia que quebró un imperio entero con sal marina, rueca y ayuno incorruptible.",
        "Hada Mangi Mhat", "El Maestro de la Rueca Serena",
        "Con un puñito de sal y sin levantar un palo puso a temblar a toda la corona británica.",
        "Hand-spun white cotton khadi shawl and dhoti, wire-rimmed round glasses",
    ),
    (
        "Nelson Mandela", "1918–2013", "Mvezo / Sudáfrica", "10 · Contemporánea y Espacio",
        "Estirpe xhosa sudafricana: piel humana negra madura cálida, camisa estampada Madiba, sonrisa sabia en ojos humanos",
        "Tujskarij", "Sudachonia", "Ira", "Cerebro Social / Político",
        "Madiba invicto tras 27 años de celda que unió a su nación mediante perdón firme y dignidad constitucional.",
        "Alamed Nelnson", "El Madiba que No Dobló la Rodilla",
        "Pasó veintisiete años encerrado y salió entero, sonriendo y mandando en el país completo.",
        "Signature colorful geometric silk Madiba shirt, warm silver-cropped hair",
    ),
    (
        "Martin Luther King", "1929–1968", "Atlanta", "10 · Contemporánea y Espacio",
        "Estirpe afroamericana: piel humana marrón cálida, bigote recortado pulcro, traje negro de pastor, ojos humanos elocuentes",
        "Jabanchos", "Ariplantéater Global", "Soberbia", "Cerebro Social / Político",
        "Orador del «Tengo un sueño» donde todas las estirpes de Ariplantéater se juzgan por su carácter y jamás por su piel.",
        "Ritma Kling Hunter", "El Pastor del Sueño Grande",
        "Cuando agarraba el micrófono ante cien mil gentes hacía retumbar hasta las escalinatas del monumento.",
        "1960s tailored dark suit, crisp white dress shirt, narrow black tie, vintage mic",
    ),
    (
        "Winston Churchill", "1874–1965", "Blenheim / Londres", "10 · Contemporánea y Espacio",
        "Estirpe británica aristocrática: piel humana sonrosada robusta, sombrero bombín, puro habano, ojos humanos tenaces",
        "Por-Suinus", "Porkuchonia", "Gula", "Cerebro Social / Político",
        "Estadista bulldog del «Nunca jamás nos rendiremos» que inspiró el lema de resistencia en kuchiuyas.com.",
        "Chlo Lunch Winrist", "El Bulldog del Puro Bien Prendido",
        "Con el puro en la boca y la V en alto les avisó que ni en la playa ni en el aire les iba a soltar terreno.",
        "1940s pinstripe Savile Row suit, polka-dot bow tie, Homburg hat, cigar",
    ),
    (
        "Abraham Lincoln", "1809–1865", "Kentucky / Washington", "10 · Contemporánea y Espacio",
        "Estirpe norteamericana fronteriza: piel humana clara angulosa, barba sin bigote, sombrero de copa alta, ojos humanos profundos",
        "Tujskarij", "Ariplantéater Global", "Pereza", "Cerebro Social / Político",
        "Leñador honesto del sombrero alto que proclamó el gobierno del pueblo, por el pueblo y para el pueblo.",
        "Blanco Harina Ml", "El Leñador del Sombrero Parado",
        "De joven partía troncos a puro hachazo y de grande partió en dos las cadenas para dejar libre la unión.",
        "1860s black wool frock coat, tall black stovepipe top hat, bow tie",
    ),
    (
        "Emiliano Zapata", "1879–1919", "Anenecuilco, Morelos", "10 · Contemporánea y Espacio",
        "Estirpe mestiza morelense: piel humana morena curtida, bigote monumental caído, sombrero charro amplio, ojos humanos intensos",
        "Jabanchos", "Sudachonia", "Ira", "Cerebro Social / Político",
        "Caudillo del Sur que en Sudachonia proclama: «¡Tierra, Libertad y Cero Hipoteca Usurera!».",
        "Miel Pata Zona Ia", "El Caudillo del Bigote Bien Plantado",
        "Dijo don Emiliano en Morelos que la tierra es de quien la trabaja con sus manos y no del que nomás cobra renta.",
        "1910s Mexican charro suede jacket, bandolier cartridge belt, wide-brim sombrero",
    ),
    (
        "Pancho Villa", "1878–1923", "Durango / Chihuahua", "10 · Contemporánea y Espacio",
        "Estirpe norteña mexicana: piel humana morena clara curtida, bigote robusto, sombrero texano revolucionario, ojos humanos vivos",
        "Jabanchos", "Sudachonia", "Ira", "Cerebro Reptil",
        "Centauro del Norte cuya División cabalgaba más rápido que cualquier telegrama del banco central.",
        "Chiva Lopanl", "El Centauro que Siempre Llega Tendido",
        "Cabalgaba de madrugada con toda la División del Norte y cuando amanecía ya había tomado la plaza.",
        "Mexican Revolution khaki military tunic, leather bandolier, wide felt Stetson",
    ),
    (
        "Che Guevara", "1928–1967", "Rosario / Bolivia", "10 · Contemporánea y Espacio",
        "Estirpe rioplatense: piel humana clara barbada, boina negra con estrella dorada, chaqueta verde olivo, ojos humanos intensos",
        "Pukakuchis", "Sudachonia", "Ira", "Cerebro Reptil",
        "Médico guerrillero cuyo periplo en moto terminó entre quebradas andinas buscando utopías de selva.",
        "Vega Cherau", "El Médico de la Boina Estrellada",
        "De médico viajero se volvió comandante de sierra, aunque al final la montaña boliviana le cobró el paso.",
        "Olive green military field jacket, black beret with brass star",
    ),
    (
        "Yuri Gagarin", "1934–1968", "Klúshino / Baikonur", "10 · Contemporánea y Espacio",
        "Estirpe rusa soviética: piel humana clara juvenil, sonrisa abierta, casco espacial CCCP naranja, ojos humanos radiantes",
        "Kuchiuyas", "Ariplantéater Global", "Soberbia", "Cerebro Humano",
        "Primer cosmonauta que vio Ariplantéater azul desde órbita gritando «¡Poyéjali!» antes de despegar.",
        "Guía Ray Grin", "El Cosmonauta del ¡Vámonos!",
        "Se subió al cohete diciendo ¡Poyéjali! y dio la vuelta al mundo entero en menos de dos horas.",
        "Bright orange SK-1 Vostok pressure spacesuit and white helmet with visor",
    ),
    (
        "Neil Armstrong", "1930–2012", "Wapakoneta / Luna", "10 · Contemporánea y Espacio",
        "Estirpe norteamericana del Medio Oeste: piel humana clara serena, cabello corto peinado, traje lunar blanco A7L, ojos humanos tranquilos",
        "Kuchiuyas", "Ariplantéater Global", "Soberbia", "Cerebro Humano",
        "Primer astronauta que dejó huella sobre el polvo lunar: «Un pequeño paso para un Minipig, un gran salto para Los Kuchiuyas».",
        "Mar Lrgo Tensin", "El del Paso Largo en la Luna",
        "Puso la bota bien plantada en la Luna diciendo que era un pasito chiquito para él pero un brinco enorme pa' todos.",
        "Apollo A7L white lunar spacesuit, American flag patch, reflective gold visor raised",
    ),
]


# Mapa rápido de anagramas corregidos automáticamente si hubiera alguna letra de diferencia
# (primero comprobamos RAW_CHARACTERS exactamente como está escrito)
def main() -> None:
    assert len(RAW_CHARACTERS) == 100, f"Se esperaban 100 personajes, hay {len(RAW_CHARACTERS)}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PORTRAITS_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    PUBLIC_DATA_OUT.parent.mkdir(parents=True, exist_ok=True)

    mismatches: list[str] = []
    records: list[dict] = []

    for idx, row in enumerate(RAW_CHARACTERS, start=1):
        (
            personaje, epoca, origen, bloque, estirpe_humana, raza,
            continente, pecado, piramide, analogia,
            anagrama, apodo, albur, vestimenta
        ) = row

        ok, missing, extra = verify_anagram(personaje, anagrama)
        if not ok:
            mismatches.append(
                f"#{idx:03d} {personaje!r} vs {anagrama!r} -> faltan={missing}, sobran={extra}"
            )

        char_id = f"HIST-KUCHIUYA-{idx:03d}"
        png_path = PORTRAITS_DIR / f"{char_id}.png"
        jpg_web_path = PUBLIC_MEDIA_DIR / f"{char_id}.jpg"
        has_portrait = png_path.exists() or jpg_web_path.exists()

        prompt_35mm = (
            f"Photorealistic 35mm anamorphic live-action portrait of {char_id} ({personaje}) as a Kuchiuya: "
            f"anthropomorphic humanoid pig with strictly human anatomy, {estirpe_humana}, expressive realistic human eyes, "
            f"and a natural porcine snout and pig ears seamlessly blended onto the human face (NOT a cartoon, NOT a mask). "
            f"Dressed in {vestimenta}. Dramatic baroque obsidian (#0B080D) and warm golden (#F2B84B) chiaroscuro studio lighting."
        )

        records.append({
            "id": char_id,
            "numero": idx,
            "bloque_historico": bloque,
            "personaje_historico": personaje,
            "epoca": epoca,
            "origen": origen,
            "estirpe_humana_racial": estirpe_humana,
            "raza_kuchiuya": raza,
            "continente_ariplanteater": continente,
            "pecado_capital": pecado,
            "piramide_placer": piramide,
            "analogia_kuchiuya": analogia,
            "nombre_anagrama_exacto": anagrama,
            "anagrama_verificado_matematicamente": ok,
            "apodo_doble_sentido": apodo,
            "albur_mexicano": albur,
            "prompt_grafico_kuchiuya": prompt_35mm,
            "portrait_generated": has_portrait,
            "portrait_local": str(png_path.relative_to(ROOT)) if png_path.exists() else None,
            "portrait_web": f"/media/historicos/{char_id}.jpg" if jpg_web_path.exists() else None,
        })

    if mismatches:
        raise AssertionError(
            "Anagramas no exactos detectados:\n" + "\n".join(mismatches)
        )

    now_iso = datetime.now(timezone.utc).isoformat()
    payload = {
        "schema_version": "1.0.0",
        "updated_at_utc": now_iso,
        "canon_morfologico": (
            "Cerdos humanoides de anatomía humana, piel humana realista acorde a su estirpe racial histórica, "
            "ojos humanos expresivos, y hocico y orejas de cerdo integrados con naturalidad fotográfica 35mm."
        ),
        "total_personajes": len(records),
        "anagramas_exactos_verificados": sum(1 for r in records if r["anagrama_verificado_matematicamente"]),
        "retratos_generados": sum(1 for r in records if r["portrait_generated"]),
        "personajes": records,
    }

    (OUT_DIR / "personajes_historicos_100.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    PUBLIC_DATA_OUT.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Render Markdown Catalog
    md_lines = [
        "# 🏛️ CATÁLOGO MAESTRO: 100 PERSONAJES HISTÓRICOS EN VERSIÓN KUCHIUYA",
        f"**Actualizado:** `{now_iso}` · **Total:** `100 / 100` · **Anagramas Matemáticos Exactos:** `100 / 100` · **Retratos Realistas Generados:** `{payload['retratos_generados']}`",
        "",
        "> **Canon Morfológico:** *Cerdos humanoides de tipo y características humanas: piel humana realista acorde a cada estirpe racial, ojos humanos expresivos, anatomía humana bípeda, y hocico y orejas de cerdo integrados con naturalidad fotográfica 35mm (`@flow-kuchiuyas-studio`).*",
        "",
        "## Tabla Maestra (1–100)",
        "| # | ID | Personaje Histórico | Anagrama Exacto (`100%`) | Apodo & Doble Sentido | Raza | Pecado | Retrato |",
        "|:---:|:---|:---|:---|:---|:---|:---|:---:|",
    ]
    for r in records:
        ret_badge = "✅" if r["portrait_generated"] else "📝 Prompt"
        md_lines.append(
            f"| {r['numero']:03d} | `{r['id']}` | **{r['personaje_historico']}** ({r['epoca']}) | `{r['nombre_anagrama_exacto']}` | {r['apodo_doble_sentido']} | {r['raza_kuchiuya']} | {r['pecado_capital']} | {ret_badge} |"
        )

    md_lines.extend(["", "---", "", "## Fichas Detalladas con Albur Mexicano y Prompt 35mm"])
    for r in records:
        md_lines.extend([
            f"### {r['numero']:03d}. {r['personaje_historico']} — `{r['id']}`",
            f"- **Bloque / Época / Origen:** {r['bloque_historico']} · `{r['epoca']}` · {r['origen']}",
            f"- **Estirpe Humana Racial:** {r['estirpe_humana_racial']}",
            f"- **Analogía Kuchiuya:** *{r['raza_kuchiuya']}* ({r['continente_ariplanteater']} · `{r['pecado_capital']}` · `{r['piramide_placer']}`) — {r['analogia_kuchiuya']}",
            f"- **Anagrama Exacto (`100%`):** `{r['nombre_anagrama_exacto']}`",
            f"- **Apodo Doble Sentido:** {r['apodo_doble_sentido']}",
            f"- **Albur Mexicano Fino:** «{r['albur_mexicano']}»",
            f"- **Prompt Gráfico 35mm:** `{r['prompt_grafico_kuchiuya']}`",
            "",
        ])

    (OUT_DIR / "00_CATALOGO_100_PERSONAJES_HISTORICOS_KUCHIUYAS.md").write_text(
        "\n".join(md_lines), encoding="utf-8"
    )

    print(
        json.dumps(
            {
                "ok": True,
                "total_personajes": payload["total_personajes"],
                "anagramas_exactos_verificados": payload["anagramas_exactos_verificados"],
                "retratos_generados": payload["retratos_generados"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
