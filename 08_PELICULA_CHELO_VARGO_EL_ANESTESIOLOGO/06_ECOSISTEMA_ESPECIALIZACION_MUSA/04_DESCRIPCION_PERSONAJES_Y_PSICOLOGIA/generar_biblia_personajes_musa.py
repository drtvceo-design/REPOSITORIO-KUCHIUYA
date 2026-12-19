#!/usr/bin/env python3
"""Generador y Validador Matematico ($0 API) de los 28 Personajes Canonicos de MUSA (Mesa 4 · 6 Capas)."""
from __future__ import annotations

import json
import unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

MESA4_DIR = Path(__file__).resolve().parent
REPO_ROOT = MESA4_DIR.parents[2]
MATRIZ_MD = MESA4_DIR / "00_MATRIZ_NEUROPSICOLOGICA_PERSONAJES.md"
BIBLIA_MD = MESA4_DIR / "01_BIBLIA_MAESTRA_PERSONAJES_6_CAPAS_EL_ANESTESIOLOGO.md"
CATALOGO_JSON = MESA4_DIR / "01_personajes_canonicos_musa.json"


def norm(s: str) -> str:
    out: list[str] = []
    for ch in s.upper():
        if ch == "Ñ":
            out.append("Ñ")
        else:
            d = unicodedata.normalize("NFD", ch)
            base = "".join(c for c in d if unicodedata.category(c) != "Mn")
            if base.isalpha():
                out.append(base)
    return "".join(out)


PERSONAJES = [
    # BLOQUE I: TRIADA MOTOR Y PROTAGONISTAS DE TRINIDAD / EL TENIENTE (1952-2020)
    {
        "id": "PERS-MUSA-001",
        "bloque": "I. Triada Motor y Nucleo de Trinidad / El Teniente",
        "nft_ref": "KUCHIUYA-NFT-033",
        "nombre": "Dr. Chelo Vargo Vergoglio («El Patron» / «Dr. Mortis»)",
        "anagram_source": "CHELO VARGO",
        "exact_anagram": "LOGRO CHAVE",
        "albur_fino": "Donde el Doctor ajusta la llave del gas, hasta el mas bravo se duerme sin chistar.",
        "raza": "Jabanchos (Casta Senorial de Sanchanchino)",
        "linaje_etnico": "Mediterraneo-andino de piel curtida gris-cemento, mirada dorada penetrante y colmillos inferiores con casquillo de oro",
        "eras": ["1953 (14-15 anos)", "1970 (35 anos)", "1981 (48 anos)", "2020 (87 anos)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Dominio y Proyecto de Inmortalidad)",
        "pecado_dominante": "Soberbia (Superbia)",
        "virtud_contrapuesta": "Precision Quirurgica y Temple estoico ante el asedio",
        "neuropsicologia": "Trauma fundacional en 1953 (Mi Roca Pradel) que fusiona propiedad con supervivencia corporal (Ernest Becker). Confunde anestesiar el dolor y controlar el tiempo con amar; desplaza la pulsion erotica hacia el hipercontrol territorial (Freud/Kinsey) y cita a Dante sabiendo que camina por su propia Selva Oscura.",
        "evolucion_3_edades": {
            "inocencia": "CHELO-1953: adolescente Jabancho de tweed andino, piel tersa, colmillos apenas asomando y carabina firme tras la balaustrada roja.",
            "conflicto": "CHELO-1970/1981: anestesiologo de bata impecable y patriarca de 110 kg en Trinidad, parpados pesados de calculo, casquillo de oro en el colmillo y Smith & Wesson .44.",
            "encarnacion": "CHELO-2020: patriarca de 87 anos con cerdas plateadas e indomables ojos dorados frente al monitor esmeralda de UCI, negandose a bajar la mirada."
        },
        "arco_dramatico": "Sobrevive al despojo de 1953 en Sucre, se consagra bajo el dogma del tiempo en San Pancho Javalie (1970), conquista El Teniente espantando su propio caballo alazan en 1981, engendra la prole de 8 hijos en el Beni y cae en 2020 dejando un imperio dividido.",
        "voz_y_musica": "Timbre grave y pausado (Charon, -16 LUFS); motivo de guitarra espanola nylon + contrabajo acustico en La menor a 85.5 BPM (Am - Fmaj7 - Dm9 - E7sus4).",
        "prompt_35mm": "35mm anamorphic live-action cinematic portrait, @flow-kuchiuyas-studio, upright bipedal humanoid wild-boar aristocrat surgeon (48 years old, 1981 Trinidad), realistic weathered human skin with Mediterranean-Andean complexion, piercing golden-hazel human eyes, expressive 5-finger hands holding a bronze stethoscope and black medical case, organic wild-boar snout with subtle gold-capped lower tusk and boar ears backlit by warm baroque gold (#F2B84B) against deep obsidian shadows (#0B080D), damp white linen safari suit, neo-noir chiaroscuro, zero quadrupeds, zero watermarks."
    },
    {
        "id": "PERS-MUSA-002",
        "bloque": "I. Triada Motor y Nucleo de Trinidad / El Teniente",
        "nft_ref": "KUCHIUYA-NFT-053",
        "nombre": "Diego «El Chato» / Joshe Cruz Diebruni",
        "anagram_source": "DIEGO CRUZ",
        "exact_anagram": "CRUZ DE GIO",
        "albur_fino": "En la oscuridad del Mamore, el que sabe enlazar de noche no pregunta de quien es el potrero.",
        "raza": "Kuchiuyas Mestizos (Casta Fronteriza Jabancho-Kuchiuya)",
        "linaje_etnico": "Mestizo amazonico de Guayaramerin, piel bronceada curtida por sol y rio, ojos oscuros de rastreador nocturno",
        "eras": ["1975 (Mocovi)", "1981 (34 anos)", "1996 (49 anos)", "2020 (73 anos)"],
        "piso_piramide": "Piso 1 y 2 · Cerebro Reptil-Humano (Supervivencia y Lealtad Pragmatica)",
        "pecado_dominante": "Ira instrumental / Avaricia fronteriza",
        "virtud_contrapuesta": "Lealtad inquebrantable de frontera y lectura tactica del monte",
        "neuropsicologia": "Reflejo condicionado de supervivencia (Pavlov) rescatado del delirio febril en Mocovi: externaliza el Super-Yo en la palabra del Patron, pero conserva un realismo seco que regula la hiperalerta de Chelo.",
        "evolucion_3_edades": {
            "inocencia": "Joven cuatrero bilingue en portunol cruzando ganado de noche por el rio Mamore.",
            "conflicto": "DIEGO-1981/1996: lugarteniente de sombrero de cuero mojado, cicatriz junto al hocico, fusil FAL y radio de onda corta en Mocovi.",
            "encarnacion": "DIEGO-2020: jinete anciano de 73 anos que escolta en silencio a las 8 sombras bajo la tormenta roja del Beni."
        },
        "arco_dramatico": "Rescatado por Chelo frente al penal de Mocovi en los anos 70, da la alerta de las 03:15 AM en Trinidad (1981), resiste hombro a hombro en El Teniente, cria en el monte al 5to hijo Ramiro y cierra la vigilia de 2020.",
        "voz_y_musica": "Timbre seco, rasposo y fronterizo (Puck, -16 LUFS); cello solista tenso y pulso grave amazonico en La menor a 85.5 BPM (Am - G - F - E7).",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid mestizo boar tracker (34 years old, 1981 Amazonian frontier), sun-weathered bronze human skin, sharp dark human eyes scanning the rain, 5-finger hands gripping a braided leather lasso, organic porcine snout with thin scar and damp boar ears under a worn leather hat, emerald dashboard glow (#2ED19E) and warm amber lantern (#F2B84B) over obsidian night (#0B080D)."
    },
    {
        "id": "PERS-MUSA-003",
        "bloque": "I. Triada Motor y Nucleo de Trinidad / El Teniente",
        "nft_ref": "KUCHIUYA-SERIE-II-FATIMA",
        "nombre": "Fatima Fulade Solided («La Sultana del Isiboro»)",
        "anagram_source": "FATIMA FULADE SOLIDED",
        "exact_anagram": "FEUDALISMO DE FATAL ID",
        "albur_fino": "La Sultana guarda las llaves del galpon, pero solo abre el cerrojo donde el pulso no viene helado.",
        "raza": "Por-Suinus / Tujskarij Levantina",
        "linaje_etnico": "Mediterraneo-levantino aristocrático, piel aceitunada luminosa, ojos negros almendrados y porte regio",
        "eras": ["1972 (16-18 anos, Sucre)", "1981-1996 (Senora de El Teniente)", "2020 (Viuda espectral)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano y Politico-Social (Alianza de Linajes y Deseo Rebelde)",
        "pecado_dominante": "Soberbia herida / Lujuria soberana",
        "virtud_contrapuesta": "Dignidad matriarcal y lucidez sin lagrimas ante la tragedia",
        "neuropsicologia": "Pacto de linajes entre Sucre y levante mercantil: encerrada en el calculo quirurgico de Chelo, cobra su autonomia afectiva en el santuario de la hacienda sin quebrar jamas la fachada dinastica.",
        "evolucion_3_edades": {
            "inocencia": "Joven desposada en claustro chuquisaqueno con velo de encaje crema y mirada magnetica.",
            "conflicto": "Sultana del Isiboro en los anos 80-90, gobernando peones y salones con abanico de carey y secretos inconfesables.",
            "encarnacion": "Anciana de belleza espectral y aristocratica en 2020 que recibe la muerte del Dr. Mortis sin derramar una sola lagrima."
        },
        "arco_dramatico": "Sella la alianza de Chelo con el clan Solided Cabab en los 70, reina en El Teniente, protagoniza la grieta intima con el capataz Ponte Negron y preside el silencio funebre de 2020.",
        "voz_y_musica": "Mezzosoprano serena y aristocratica (-16 LUFS); arpegios barrocos de guitarra nylon y cuerdas de camara en La menor (Am - Em/G - Fmaj7 - E7).",
        "prompt_35mm": "35mm anamorphic live-action cinematic portrait, @flow-kuchiuyas-studio, upright bipedal humanoid aristocratic woman of Levantine-Mediterranean lineage in 1981 tropical hacienda, luminous olive human skin, intense dark almond human eyes, graceful 5-finger hands holding a tortoiseshell fan, refined organic porcine snout and delicate ears with gold filigree earrings (#F2B84B), black silk and parchment lace dress (#0B080D, #F8F1E4), candlelit chiaroscuro."
    },
    {
        "id": "PERS-MUSA-004",
        "bloque": "I. Triada Motor y Nucleo de Trinidad / El Teniente",
        "nft_ref": "KUCHIUYA-NFT-009",
        "nombre": "Enf. Rosa Davalos Bustos («La Mascota Clinica»)",
        "anagram_source": "ROSA DAVALOS BUSTOS",
        "exact_anagram": "SABROSA, SALUD, VOTOS",
        "albur_fino": "Entre turnos de guardia y aire importado, pide aumento de item antes de soltar el suspiro.",
        "raza": "Kuchiuyas (Raza Landrace Clinica)",
        "linaje_etnico": "Mestiza beniana de Magdalena (Itenez), piel rosada suave, ojos vivaces y uniforme clinico impecable",
        "eras": ["1981 (24 anos, Trinidad)", "1996 (39 anos, Jefa de Sala)"],
        "piso_piramide": "Piso 1 y 2 · Cerebro Reptil-Humano (Eros, Hipergamia y Supervivencia Sindical)",
        "pecado_dominante": "Lujuria pragmática",
        "virtud_contrapuesta": "Firmeza clinica en guardia y custodia silenciosa de secretos de quirofano",
        "neuropsicologia": "Perfil Kinsey de hipergamia activa: bajo apariencia sumisa bajo el mosquitero, negocia seguridad e items hospitalarios, rompiendo la solemnidad tragica de Chelo con realismo picaresco estilo Paulovich.",
        "evolucion_3_edades": {
            "inocencia": "Recien llegada de Magdalena con toca blanca almidonada al Hospital del Puerco.",
            "conflicto": "Enfermera de guardia nocturna en 1981 atrapada entre su matrimonio modesto, el mosquitero de Chelo y la alerta de invasion.",
            "encarnacion": "Jefa de enfermeras curtida en 1996 cuya mirada ya no se intimida ante generales ni terratenientes."
        },
        "arco_dramatico": "Protagoniza el Cold Open de las 03:15 AM en Trinidad (ESC-01), atestigua la doble vida quirurgica de Chelo en el Hospital del Puerco y reaparece en 1996 asistiendo al joven Dr. Elmer Vargo.",
        "voz_y_musica": "Voz calida, susurrante y picaresca (-16 LUFS); ventilador de techo a 85.5 BPM sobre acordes suspendidos Am - Fmaj7 - Dm9 - E7sus4.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid nurse (24 years old, 1981 Trinidad hospital), soft fair-rosy human skin, expressive dark human eyes, 5-finger hands holding a vintage stainless steel surgical tray, organic Landrace porcine snout and soft drooping porcine ears beneath a crisp white nurse cap (#F8F1E4), humid green tile shadows and warm amber lamp (#F2B84B)."
    },

    # BLOQUE II: NUCLEO FUNDACIONAL DE SUCRE / SANCHANCHINO (1932-1975)
    {
        "id": "PERS-MUSA-005",
        "bloque": "II. Nucleo Fundacional de Sucre / Sanchanchino (1932-1975)",
        "nft_ref": "KUCHIUYA-NFT-056",
        "nombre": "Don Maclovio Fausto Vargo",
        "anagram_source": "MACLOVIO VARGO",
        "exact_anagram": "CLAMO, VIVO AGRO",
        "albur_fino": "Condecorado en el Chaco y firme en el zaguan: podran llevarse la cosecha, pero no el fierro del armero.",
        "raza": "Jabanchos (Vieja Guardia de Boqueron)",
        "linaje_etnico": "Criollo chuquisaqueno de semblante petreo, canas de acero y ojos grises fatigados por la guerra",
        "eras": ["1932-1935 (Guerra del Chaco)", "1953 (Asedio a Mi Roca Pradel)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Honor Senorial y Tradicion)",
        "pecado_dominante": "Soberbia patriarcal / Rigidez",
        "virtud_contrapuesta": "Coraje civico de viejo soldado",
        "neuropsicologia": "Cree todavia en la palabra escrita y en su rango de Benemerito; su segundo de duda ante el machete de 1953 obliga al nino Chelo a disparar por el padre, fijando el complejo edipico armado de toda la saga.",
        "evolucion_3_edades": {
            "inocencia": "Joven oficial Jabancho en las trincheras secas de Boqueron y Km 7 (1932).",
            "conflicto": "Patriarca rodeado en el porton terracota de Mi Roca Pradel (1953) repartiendo fusiles Mauser.",
            "encarnacion": "Memoria espectral en el reloj de bolsillo de oro que Chelo consulta antes de cada duelo."
        },
        "arco_dramatico": "Funda la armeria familiar tras el Chaco y protagoniza la defensa de Mi Roca Pradel en el Acto I (ESC-02), legando el reloj de bolsillo puente del Piloto.",
        "voz_y_musica": "Baritono solemne y cascado (-16 LUFS); campana de bronce y cuerdas graves en Am - Em/G - Fmaj7 - E7.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal elderly humanoid wild-boar patriarch (1953 Chuquisaca hacienda), weathered pale human skin, stern steel-gray human eyes, 5-finger hands holding a vintage German Mauser rifle and gold pocket watch, noble gray-bristled wild-boar snout and weathered tusks, colonial terracotta courtyard (#A8202A, #F2B84B, #0B080D)."
    },
    {
        "id": "PERS-MUSA-006",
        "bloque": "II. Nucleo Fundacional de Sucre / Sanchanchino (1932-1975)",
        "nft_ref": "KUCHIUYA-NFT-051",
        "nombre": "Tias Maclovia y Lucrecia Vargo",
        "anagram_source": "MACLOVIA Y LUCRECIA",
        "exact_anagram": "CLAMOR Y CUECA VIL, IA",
        "albur_fino": "Rezan el rosario en latin mientras cuentan hasta la ultima cucharilla de plata del cabildo.",
        "raza": "Jabanchos / Por-Suinus de Claustro",
        "linaje_etnico": "Damas chuquisaquenas de mantilla negra, piel porcelana y ojos inquisitivos",
        "eras": ["1952-1953 (Mi Roca Pradel)", "1970 (Claustros de Sanchanchino)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Etiqueta, Luto y Pureza de Apellido)",
        "pecado_dominante": "Soberbia / Avaricia devota",
        "virtud_contrapuesta": "Memoria genealogica implacable y temple bajo asedio",
        "neuropsicologia": "Guardianas del Super-Yo aristocrático de Chelo: le inculcan que la gramatica impecable y la frialdad en la mesa valen mas que cualquier emocion.",
        "evolucion_3_edades": {
            "inocencia": "Senoritas de salon colonial entre pianos y retratos al oleo.",
            "conflicto": "Custodias petreas de las escrituras selladas en lacre durante el asalto de 1953 (ESC-02).",
            "encarnacion": "Matriarcas vestidas de obsidiana que despiden a Chelo rumbo a la selva beniana."
        },
        "arco_dramatico": "Sostienen el orden interno de Mi Roca Pradel en 1953 y moldean el desprecio clinico de Chelo hacia la vulgaridad.",
        "voz_y_musica": "Voces cristalinas y severas a duo (-16 LUFS); clavecin seco y cuerda intima en La menor.",
        "prompt_35mm": "35mm anamorphic live-action dual portrait, @flow-kuchiuyas-studio, two upright bipedal humanoid aristocratic sisters in 1953 colonial Sucre, porcelain human skin, sharp dark human eyes, 5-finger hands holding wax-sealed parchment deeds and silver rosaries, refined wild-boar snouts and black lace mantillas (#0B080D, #F2B84B)."
    },
    {
        "id": "PERS-MUSA-007",
        "bloque": "II. Nucleo Fundacional de Sucre / Sanchanchino (1932-1975)",
        "nft_ref": "KUCHIUYA-SERIE-II-NEPOMUCENO",
        "nombre": "Nepomuceno Vargo («El Bastardo de Piedra»)",
        "anagram_source": "NEPOMUCENO VARGO",
        "exact_anagram": "VENGO CON PURO AME",
        "albur_fino": "No lleva el apellido en el vitral, pero es el primero en poner el hombro cuando truena la tranca.",
        "raza": "Jabanchos Mestizos",
        "linaje_etnico": "Mestizo chuquisaqueno de espalda ancha, nudillos curtidos y mirada leal pero resentida",
        "eras": ["1948-1953 (Mi Roca Pradel)"],
        "piso_piramide": "Piso 1 · Cerebro Reptil (Fuerza Fisica y Dominio del Monte)",
        "pecado_dominante": "Ira / Rencor de sangre",
        "virtud_contrapuesta": "Pedagogia del coraje fisico",
        "neuropsicologia": "Medio hermano mayor no reconocido en los salones: ensena al nino Chelo a sostener la mirada, domar potros y no retroceder ante la violencia fisica.",
        "evolucion_3_edades": {
            "inocencia": "Muchacho de establo observando desde la puerta la mesa principal.",
            "conflicto": "Joven robusto de 20 anos conteniendo el porton de madera en Mi Roca Pradel (1953).",
            "encarnacion": "Mito familiar cuyo nombre hereda el 5to hijo de Chelo en las pampas de Mocovi."
        },
        "arco_dramatico": "Forja la dureza corporal del joven Chelo antes de 1953 y combate en primera fila en la defensa de la casona roja.",
        "voz_y_musica": "Voz grave y aspera de campo (-16 LUFS); bombo leguero seco (60-140 Hz) a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal muscular humanoid wild-boar ranch hand (21 years old, 1953 Andean estate), sun-tanned human skin, intense brown human eyes, scarred 5-finger hands gripping a heavy iron gate bar, rugged boar snout and coarse dark bristles, dusty golden afternoon light (#F2B84B)."
    },
    {
        "id": "PERS-MUSA-008",
        "bloque": "II. Nucleo Fundacional de Sucre / Sanchanchino (1932-1975)",
        "nft_ref": "KUCHIUYA-NFT-070",
        "nombre": "Dr. Zacarias Blanco Elcano",
        "anagram_source": "ZACARIAS BLANCO ELCANO",
        "exact_anagram": "ALCAZAR BLANCO EN CAOS, I",
        "albur_fino": "El cirujano presume el corte, pero el que maneja la mascara decide si vuelves del sueno.",
        "raza": "Por-Suinus Ilustrados",
        "linaje_etnico": "Academico europeo-andino de sien plateada, espejuelos de oro y manos quirurgicas inmaculadas",
        "eras": ["1968-1972 (Facultad San Pancho Javalie)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Ciencia Fria y Soberania sobre la Conciencia)",
        "pecado_dominante": "Soberbia intelectual",
        "virtud_contrapuesta": "Maestria cientifica y temple absoluto en emergencia",
        "neuropsicologia": "Padre simbolico cientifico de Chelo: sustituye la teologia por la farmacologia del eter y consagra la doctrina rectora de la serie («dueno del tiempo y de la conciencia»).",
        "evolucion_3_edades": {
            "inocencia": "Becario joven fascinado por los primeros vapores de cloroformo.",
            "conflicto": "Catedratico imperturbable en el anfiteatro de piedra caliza mientras afuera arden panfletos (1970, ESC-03).",
            "encarnacion": "Leyenda medica cuya voz resuena en la mente de Chelo en cada quirofano hasta 2020."
        },
        "arco_dramatico": "Consagra a Chelo en San Pancho Javalie (ESC-03) entregandole la filosofia clinica que trasladara al Beni.",
        "voz_y_musica": "Baritono academico cristalino (-16 LUFS); pulso de fuelle clinico y armonicos de cuerda fria en La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal elderly humanoid porcine professor of anesthesiology (1970 limestone anatomical amphitheater), pale human skin, piercing gray human eyes behind thin gold spectacles, 5-finger hands calibrating a brass anesthesia valve, dignified Por-Suinus snout, bronze lamp chiaroscuro (#F2B84B, #0B080D)."
    },
    {
        "id": "PERS-MUSA-009",
        "bloque": "II. Nucleo Fundacional de Sucre / Sanchanchino (1932-1975)",
        "nft_ref": "KUCHIUYA-SERIE-II-HASSAM",
        "nombre": "Hassam Solided Cabab",
        "anagram_source": "HASSAM SOLIDED CABAB",
        "exact_anagram": "SABA, CABILDO DE SHAMS",
        "albur_fino": "Donde otros ven exilio en la selva, el buen mercader ya midio tres puertos y una aduana.",
        "raza": "Tujskarij / Por-Suinus Mercantil",
        "linaje_etnico": "Levantino-chuquisaqueno de barba cuidada, mirada calculadora y traje cruzado de casimir",
        "eras": ["1968-1975 (San Pancho Javalie y comercio interdepartamental)"],
        "piso_piramide": "Piso 2 · Cerebro Humano (Contrato, Red Mercantil y Alianza Dinastica)",
        "pecado_dominante": "Avaricia estrategica",
        "virtud_contrapuesta": "Palabra mercantil de honor y vision geopolitica",
        "neuropsicologia": "Uno de los contados pares que Chelo respeta en la universidad por su otredad soberana y calculo sin sentimentalismo; teje la alianza matrimonial con Fatima.",
        "evolucion_3_edades": {
            "inocencia": "Estudiante brillante que importa libros y sedas mientras sus colegas discuten consignas.",
            "conflicto": "Arquitecto del pacto familiar de los anos 70 que respalda la marcha de Chelo al Beni.",
            "encarnacion": "Patriarca comercial que conecta los almacenes del sur con las rutas fluviales de Sudachonia."
        },
        "arco_dramatico": "Integra el circulo selecto de Chelo en Sucre junto a los Gordillo Prieto y Llorrea Talbot, articulando su boda con Fatima.",
        "voz_y_musica": "Tenor grave pausado y cortes (-16 LUFS); laud/guitarra nylon en cadencia frigia sobre E7.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid Levantine-Andean gentleman (1970 colonial study), olive human skin, discerning dark human eyes, 5-finger hands holding a fountain pen over a leather ledger, sleek Tujskarij-Por-Suinus snout with short dark obsidian tusks, double-breasted charcoal suit with gold watch chain (#0B080D, #F2B84B)."
    },
    {
        "id": "PERS-MUSA-010",
        "bloque": "II. Nucleo Fundacional de Sucre / Sanchanchino (1932-1975)",
        "nft_ref": "KUCHIUYA-SERIE-II-MUNECOPONTE",
        "nombre": "Dr. Manuel «Muneco» Ponte",
        "anagram_source": "MANUEL PONTE",
        "exact_anagram": "MONTE EN LUPA",
        "albur_fino": "Mucha sonrisa de galeno fino en el club, pero en sala de urgencias le suda el bisturi.",
        "raza": "Por-Suinus de Salon",
        "linaje_etnico": "Criollo acicalado de cabello engominado, piel cuidada y sonrisa diplomatica tensa",
        "eras": ["1970-1988 (Colegios medicos y pasillos ministeriales)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Vanidad Gremial y Envidia Academica)",
        "pecado_dominante": "Envidia",
        "virtud_contrapuesta": "Diplomacia institucional",
        "neuropsicologia": "Encarna a los «Kuchiuyas con bata» que intentan destruir con intrigas burocraticas a quien no pueden igualar en quirofano.",
        "evolucion_3_edades": {
            "inocencia": "Alumno aplicado humillado por la frialdad anatomica de Chelo en San Pancho Javalie.",
            "conflicto": "Operador de comites medicos en los anos 80 buscando bloquear las licencias y tierras de Chelo.",
            "encarnacion": "Burocrata envejecido desplazado por la leyenda clinica del Dr. Mortis."
        },
        "arco_dramatico": "Contrapunto gremial que intenta hundir a Chelo mediante contactos politicos y fracasa frente a la red de poder del Patron.",
        "voz_y_musica": "Tenor engolado e ironico (-16 LUFS); cuerdas staccato tensas en La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid society physician (1980s medical club), manicured human skin, envious narrow human eyes, 5-finger hands adjusting a silk burgundy tie (#A8202A), pomaded hair and uptight Por-Suinus snout, smoky mahogany room (#0B080D, #F2B84B)."
    },

    # BLOQUE III: LA PROLE CANONICA — LOS 8 HIJOS DE CHELO VARGO EN EL BENI (HIJO-01 A HIJO-08)
    {
        "id": "HIJO-01",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-023",
        "nombre": "Fausto Maclovio Vargo (1er Hijo · El Primogenito Terrateniente)",
        "anagram_source": "FAUSTO MACLOVIO VARGO",
        "exact_anagram": "FAUSTO VIGOR, CLAVO AMO",
        "albur_fino": "Heredo el fierro caliente del viejo, pero descubre que marcar mil novillos pesa menos que el apellido.",
        "raza": "Jabanchos Herederos",
        "linaje_etnico": "Mestizo sucrense-beniano corpulento, piel curtida al sol de pampa y mirada severa identica al abuelo",
        "eras": ["1981 (infancia)", "1996 (administrador de estancias)", "2020 (1ra sombra en UCI)"],
        "piso_piramide": "Piso 1 y 3 · Cerebro Reptil-Social (Territorio, Primogenitura y Deber)",
        "pecado_dominante": "Soberbia territorial",
        "virtud_contrapuesta": "Responsabilidad ferrea sobre la tierra trabajada",
        "neuropsicologia": "Hereda la obsesion paterna por la tierra escriturada (estilo Dmitri Karamazov contenido por deber hacendado); vive bajo la presion de demostrar que no necesita el bisturi para ser el heredero legitimo.",
        "evolucion_3_edades": {
            "inocencia": "Nino en Trinidad oliendo el cuero y la polvora del regreso de El Teniente (1981).",
            "conflicto": "Joven patron de 1996 marcando ganado en los corrales mientras discute presupuestos con sus hermanos.",
            "encarnacion": "Hombre macizo de sien gris al frente de la formacion en V tras el cristal lluvioso de UCI (2020)."
        },
        "arco_dramatico": "Encabeza la faccion ganadera de la prole en la disputa sucesoria de la Temporada 1 frente a las sombras financieras Dijous.",
        "voz_y_musica": "Baritono seco y autoritario (-16 LUFS); corno frances grave y contrabajo a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal broad-shouldered humanoid wild-boar eldest son rancher (38 years old, Beni cattle estate), sunburned human skin, stern hazel human eyes, 5-finger hands holding a cattle branding iron Ledger, strong Jabancho snout and short tusks, beige linen shirt and leather vest (#F8F1E4, #F2B84B, #0B080D)."
    },
    {
        "id": "HIJO-02",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-056",
        "nombre": "Damian Aurelio Vargo (2do Hijo · El Estratega Financiero)",
        "anagram_source": "DAMIAN AURELIO VARGO",
        "exact_anagram": "ORO, GUARDIA EN MAL VIA",
        "albur_fino": "Convierte cada cabeza de ganado en asiento contable antes de que el ternero aprenda a mugir.",
        "raza": "Por-Suinus / Jabancho Financiero",
        "linaje_etnico": "Piel clara de oficina climatizada, ojos frios tras gafas sin marco y sastreria urbana impecable",
        "eras": ["1981 (ninez)", "1996 (enlace bancario)", "2020 (2da sombra en UCI)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Calculo Financiero y Tentacion del Aureldoor)",
        "pecado_dominante": "Avaricia fria",
        "virtud_contrapuesta": "Blindaje patrimonial y prevision economica",
        "neuropsicologia": "Disocia el afecto familiar en hojas de balance; es el unico hijo capaz de sentarse a negociar con los banqueros Dijous sin parpadear, arriesgando hipotecar el alma del clan.",
        "evolucion_3_edades": {
            "inocencia": "Nino contando cartuchos y monedas antiguas en el escritorio de caoba de Chelo.",
            "conflicto": "Ejecutivo joven en 1996 tendiendo puentes entre frigorificos del Beni y bancos de La Hoya.",
            "encarnacion": "Estratega gelido en 2020 con maletin cifrado frente al vidrio esmeralda de terapia intensiva."
        },
        "arco_dramatico": "Tensa la hermandad al proponer tokenizar y apalancar las tierras de El Teniente con capital externo.",
        "voz_y_musica": "Tenor frio y medido (-16 LUFS); armonicos de piano grave y pulso metronomico a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid boar financial strategist (36 years old), smooth pale human skin, calculating cold human eyes behind rimless glasses, 5-finger hands holding a black leather financial portfolio, sleek Por-Suinus-Jabancho snout, dark obsidian tailored suit with gold tie clip (#0B080D, #F2B84B)."
    },
    {
        "id": "HIJO-03",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-051",
        "nombre": "Lucrecia Fatima Vargo (3ra Hija · La Guardiana del Linaje)",
        "anagram_source": "LUCRECIA FATIMA VARGO",
        "exact_anagram": "CAUTIVA FLOR, MAGIA CRE",
        "albur_fino": "Heredo la sonrisa de seda de la Sultana y el bisturi verbal de las tias de Sucre.",
        "raza": "Jabanchos / Tujskarij Matriarcal",
        "linaje_etnico": "Facciones aristocraticas mediterraneo-andinas, piel marfil calida y ojos dorados identicos a Chelo",
        "eras": ["1981 (nina)", "1996 (custodia del archivo Vargo)", "2020 (3ra sombra en UCI)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Memoria Dinastica y Pacto de Sangre)",
        "pecado_dominante": "Soberbia dinastica",
        "virtud_contrapuesta": "Cohesion familiar y custodia incorruptible de la verdad del clan",
        "neuropsicologia": "Unica figura ante quien sus siete hermanos moderan la voz; interioriza el porte de Fatima y el rigor de Mi Roca Pradel para evitar que la prole se despedace en guerra abierta.",
        "evolucion_3_edades": {
            "inocencia": "Nina escuchando el clavecin y los relatos de Sucre en la galeria fresca de la mansion.",
            "conflicto": "Joven senora en 1996 arbitrando en silencio las primeras fracturas entre Fausto y Elmer.",
            "encarnacion": "Matriarca joven de abrigo negro y broche de oro en la vigilia lluviosa de 2020."
        },
        "arco_dramatico": "Custodia las escrituras originales de 1953 y el testamento sellado de Chelo tras el corte a negro del Piloto.",
        "voz_y_musica": "Contralto firme y magnetica (-16 LUFS); guitarra nylon barroca y cello noble en La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal regal humanoid boar woman (34 years old), warm ivory human skin, piercing golden-brown human eyes inherited from her father, 5-finger hands holding a wax-sealed family chronicle, refined aristocratic porcine snout and ears with gold brooch (#F2B84B), obsidian velvet coat (#0B080D)."
    },
    {
        "id": "HIJO-04",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-011 / NFT-043",
        "nombre": "Dr. Elmer Vargo (4to Hijo CANONICO · El Cirujano y Piloto de 1996)",
        "anagram_source": "ELMER VARGO",
        "exact_anagram": "VERLO MAGRE",
        "albur_fino": "Corta limpio en quirofano y aterriza en barro corto: donde el aterriza no sobra grasa ni falta pulso.",
        "raza": "Kuchiuyas / Jabanchos Herederos",
        "linaje_etnico": "Complexion atletica esbelta, piel triguena clara, ojos ambar de enfoque quirurgico extremo",
        "eras": ["1981 (nino)", "1996 (26 anos, cirujano y piloto en Mocovi)", "2020 (4ta sombra central en UCI)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Precision Quirurgica, Vertigo Aereo y Culpa Filial)",
        "pecado_dominante": "Ambicion de perfeccion / Soberbia clinica",
        "virtud_contrapuesta": "Vocacion salvadora real y dominio tecnico bajo presion",
        "neuropsicologia": "Hijo bisagra canonico de la saga (ESC-07): hereda las manos quirurgicas y el vuelo sobre la selva, debatiendose entre superar la sombra de «Dr. Mortis» salvando vidas o repetir su frialdad implacable.",
        "evolucion_3_edades": {
            "inocencia": "Nino mirando fascinado el maletin negro de eter y las avionetas sobre el Mamore.",
            "conflicto": "Cirujano y piloto de 26 anos en 1996 trazando una incision de Kocher perfecta antes de despegar en la pista roja de Mocovi.",
            "encarnacion": "Cirujano jefe en 2020 cuyo pulso solo tiembla medio milimetro cuando oye el ultimo latido de Chelo."
        },
        "arco_dramatico": "Protagoniza el destello proleptico de 1996 en el Acto IV del Piloto (ESC-07) y lidera el eje medico de toda la Temporada 1.",
        "voz_y_musica": "Baritono joven, nitido y contenido (-16 LUFS); motivo limpio de guitarra baritono electrica con reverb espacial sobre Am - F - C - G a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action cinematic portrait, @flow-kuchiuyas-studio, upright bipedal athletic humanoid boar surgeon and bush pilot (26 years old, 1996 Beni), realistic human skin, focused amber-hazel human eyes, sterile gloved 5-finger hands performing a precise surgical incision under a cialitic lamp with a white-and-gold Cessna visible on a red dirt airstrip outside, noble Jabancho-Kuchiuya snout, surgical emerald (#2ED19E) and warm gold rim light (#F2B84B)."
    },
    {
        "id": "HIJO-05",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-053",
        "nombre": "Ramiro Nepomuceno Vargo (5to Hijo · El Centauro de Mocovi)",
        "anagram_source": "RAMIRO NEPOMUCENO VARGO",
        "exact_anagram": "ROMERO, CAMPO, VIGA, RON UNE",
        "albur_fino": "Se crio mas con el lazo de Diego que con los libros del Doctor: si relincha el monte, el ya esta montado.",
        "raza": "Jabanchos Fronterizos",
        "linaje_etnico": "Moreno curtido de pampa humeda, hombros fibrosos, cicatriz de espuela y mirada indomita",
        "eras": ["1985 (crianza en Mocovi)", "1996 (jinete de avanzada)", "2020 (5ta sombra en UCI)"],
        "piso_piramide": "Piso 1 · Cerebro Reptil (Instinto Ecuestre, Monte y Defensa Directa)",
        "pecado_dominante": "Ira silvestre",
        "virtud_contrapuesta": "Coraje leal y hermandad con la gente del llano",
        "neuropsicologia": "Ahijado practico de Diego «El Chato» Cruz: rechaza los claustros urbanos y encarna la mitad salvaje y libre que Chelo amo del Beni.",
        "evolucion_3_edades": {
            "inocencia": "Muchacho descalzo domando potros cerriles bajo aguaceros del Isiboro.",
            "conflicto": "Escolta a caballo de la pista de Mocovi en 1996 mientras Elmer despega entre relampagos.",
            "encarnacion": "Centauro silencioso con poncho de agua oscuro junto a Diego Cruz en la vigilia de 2020."
        },
        "arco_dramatico": "Brazo operativo de campo de la familia cuando las fronteras de las estancias vuelven a incendiarse en los anos 2000.",
        "voz_y_musica": "Voz grave, corta y directa (-16 LUFS); taiko y bombo leguero seco con cello rasgado a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal rugged humanoid wild-boar horseman (31 years old, Mocovi plains), rain-wet bronze human skin, fierce dark human eyes, 5-finger hands holding wet leather reins, weathered boar snout and rain-slicked dark poncho (#0B080D) under red-amber storm lightning (#A8202A, #F2B84B)."
    },
    {
        "id": "HIJO-06",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-035",
        "nombre": "Rodrigo Fausto Vargo (6to Hijo · El Letrado del Tablero)",
        "anagram_source": "RODRIGO FAUSTO VARGO",
        "exact_anagram": "FORGADOR VAGO, SU RITO",
        "albur_fino": "Desde chico recitaba versos que alborotaban el corral; de grande te gana el pleito tres jugadas antes del jaque.",
        "raza": "Por-Suinus / Kuchiuya Ilustrado",
        "linaje_etnico": "Tez clara andina, mirada ironica de ajedrecista y porte impecable de club chuquisaqueno",
        "eras": ["1986 (lector precoz en el granero)", "1999 (jurista y ajedrecista)", "2020 (6ta sombra en UCI)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Retorica, Teoria de Juegos y Esgrima Simbolica)",
        "pecado_dominante": "Lujuria estetica / Soberbia dialectica",
        "virtud_contrapuesta": "Calculo estrategico bajo incertidumbre asimetrica",
        "neuropsicologia": "Conecta la anecdota literaria del pequeno Rodrigo lector de poesia en el granero con el estratega adulto de ajedrez y codigos que defiende el imperio en salones donde las escopetas ya no entran.",
        "evolucion_3_edades": {
            "inocencia": "Cerdito precoz leyendo poesia clasica en voz alta mientras sus hermanos dejan la pelota.",
            "conflicto": "Joven jurista y jugador de ajedrez en Sanchanchino midiendo cada movimiento de los nuevos ministerios.",
            "encarnacion": "Estratega sereno bajo la lluvia de 2020 sosteniendo un caballo de ajedrez de marfil en el bolsillo."
        },
        "arco_dramatico": "Defensor intelectual del patrimonio Vargo frente a las trampas regulatorias de La Hoya y Osmaro Melayev.",
        "voz_y_musica": "Baritono elocuente y seductor (-16 LUFS); contrapunto barroco de guitarra nylon y cuerda grave.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal dapper humanoid porcine strategist and chess master (30 years old), fair human skin, witty expressive dark human eyes, 5-finger hands moving a carved ivory knight over an obsidian chessboard, refined Kuchiuya-Por-Suinus snout, tailored tweed and gold cufflinks (#0B080D, #F2B84B)."
    },
    {
        "id": "HIJO-07",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-034",
        "nombre": "Camilo Aquiles Vargo (7mo Hijo · El Cronista Disidente)",
        "anagram_source": "CAMILO AQUILES VARGO",
        "exact_anagram": "AQUEL VIGOR, CLAMO ASI",
        "albur_fino": "Colgo la bata blanca para agarrar la pluma negra: el unico hijo que opera a la familia sin anestesia.",
        "raza": "Kuchiuyas Libertarios",
        "linaje_etnico": "Rostro afilado bohemio, ojeras de insomnio creativo, mirada compasiva y mordaz",
        "eras": ["1990 (adolescente lector)", "2008 (cronista en exilio interior)", "2020 (7ma sombra en UCI)"],
        "piso_piramide": "Piso 2 · Cerebro Humano (Arte, Verdad Literaria y Transmutacion Moral)",
        "pecado_dominante": "Melancolia / Pereza bohemia aparente (*Skhole*)",
        "virtud_contrapuesta": "Honestidad intelectual e integracion de la Sombra (Jung)",
        "neuropsicologia": "El Aliosha/Ivan literario del clan: discipulo intelectual del Dr. Aquiles Castro Vergara, transforma la historia sangrienta de su padre en manuscrito filosofico sobre el Espejo Moral.",
        "evolucion_3_edades": {
            "inocencia": "Adolescente anotando en cuadernos ocultos las historias de Diego Cruz en la cocina.",
            "conflicto": "Estudiante de medicina que abandona el anfiteatro para escribir las Cronicas de Sudachonia.",
            "encarnacion": "Cronista maduro en 2020 que comprende, sin justificarlo, el terror a la muerte que movio a Chelo."
        },
        "arco_dramatico": "Puente narrativo entre la tragedia familiar de El Anestesiologo y las cronicas publicadas en porno.kuchiuyas.com.",
        "voz_y_musica": "Tenor calido, reflexivo e ironico (Algieba, -16 LUFS); guitarra espanola solista intima a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal bohemian humanoid porcine writer (28 years old), olive human skin, soulful observant human eyes, ink-stained 5-finger hands holding a leather-bound manuscript and fountain pen, expressive Kuchiuya snout, dark turtleneck and worn coat in candlelit library (#0B080D, #F8F1E4, #F2B84B)."
    },
    {
        "id": "HIJO-08",
        "bloque": "III. La Prole Canonica: Los 8 Hijos de Chelo Vargo en el Beni",
        "nft_ref": "KUCHIUYA-NFT-071",
        "nombre": "Mateo Sebastian Vargo (8vo Hijo · El Benjamin de la Pandemia 2020)",
        "anagram_source": "MATEO SEBASTIAN VARGO",
        "exact_anagram": "BRAVO TESTIGO AMENA SA",
        "albur_fino": "Llego cuando el banquete ya levantaba los platos, pero le toco apagar la luz y guardar la llave criptografica.",
        "raza": "Kuchiuyas de la Era del Despertar",
        "linaje_etnico": "Joven mestizo digital de facciones limpias, mirada luminosa y barbijo clinico negro en la vigilia de 2020",
        "eras": ["2000 (nacimiento tardio)", "2020 (20 anos, vigilia en UCI Cristal)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Memoria Digital y Redencion Generacional)",
        "pecado_dominante": "Duda existencial",
        "virtud_contrapuesta": "Transparencia criptografica y ruptura de la cadena de venganza",
        "neuropsicologia": "Conoce a Chelo ya anciano y mitico; no carga el odio de 1953 ni la sangre de 1981, convirtiendose en el heredero que lleva el archivo del clan hacia la Era del Despertar descentralizado.",
        "evolucion_3_edades": {
            "inocencia": "Nino escuchando al viejo Chelo tocar guitarra espanola en el corredor lluvioso.",
            "conflicto": "Joven de 20 anos frente al vidrio de UCI en 2020 (ESC-08) viendo reflejadas las sombras de sus siete hermanos mayores.",
            "encarnacion": "Custodio joven que sella la memoria del linaje en bloques inmutables."
        },
        "arco_dramatico": "Cierra la imagen iconica de las 8 sombras en el cristal en el minuto 54:30 del Piloto y conecta la saga historica con el futuro de Ariplanteater.",
        "voz_y_musica": "Tenor juvenil claro y contenido (-16 LUFS); pulso esmeralda del monitor cardiaco fundido al ultimo acorde en La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal young humanoid porcine youngest son (20 years old, 2020 rainy ICU glass corridor), youthful human skin, clear reflective human eyes looking through rain-streaked glass, 5-finger hands resting near window condensation, noble young Kuchiuya snout, emerald monitor reflection (#2ED19E) and warm gold hallway light (#F2B84B) on obsidian coat (#0B080D)."
    },

    # BLOQUE IV: ANTAGONISTAS, SATIRA KUCHI TV Y PODERES EN LA SOMBRA (1953-2020)
    {
        "id": "PERS-MUSA-019",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-SERIE-II-MATIAZO",
        "nombre": "Matiazo «El Manco» Pacheco",
        "anagram_source": "MATIAZO PACHECO",
        "exact_anagram": "CAPATAZ ECHO MIO",
        "albur_fino": "Con una sola mano le bastaba para agitar el monte, hasta que sono el cerrojo desde la columna.",
        "raza": "Kuchiuyas / Pukakuchis de Quebrada",
        "linaje_etnico": "Gigante chuquisaqueno de pomulos como roca, piel cobriza curtida y munon derecho cicatrizado",
        "eras": ["1952-1953 (Asalto a Mi Roca Pradel)"],
        "piso_piramide": "Piso 1 · Cerebro Reptil (Furia Colectiva y Desquite Historico)",
        "pecado_dominante": "Ira volcanica",
        "virtud_contrapuesta": "Arrojo temerario sin miedo a la muerte",
        "neuropsicologia": "Fantasma primario en la memoria traumática de Chelo: encarna la fuerza desatada de 1953 que derriba el mundo infantil del protagonista.",
        "evolucion_3_edades": {
            "inocencia": "Minero y pescador joven en los rios bravos de Chuquisaca antes de la dinamita.",
            "conflicto": "Caudillo gigante agitando antorchas y pututus frente al porton de Mi Roca Pradel (1953).",
            "encarnacion": "Recuerdo indeleble que regresa como relampago mental cada vez que Chelo empuña un rifle."
        },
        "arco_dramatico": "Antagonista detonante del Acto I (ESC-02) cuyo choque con el nino Chelo inaugura la herida tragica de la serie.",
        "voz_y_musica": "Bajo tronante y aspero (-16 LUFS); bramido de pututus graves y percusion seca en La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal towering humanoid boar peasant leader (1953 Andean uprising), weathered copper-bronze human skin, blazing dark human eyes, left 5-finger hand raising a burning torch while right forearm shows a healed rugged stump wrapped in leather, fierce Pukakuchi-Kuchiuya snout, torchlit terracotta dust (#A8202A, #F2B84B, #0B080D)."
    },
    {
        "id": "PERS-MUSA-020",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-049 / NFT-042",
        "nombre": "Marcial Fabricano Torogil («El Falso Profeta»)",
        "anagram_source": "MARCIAL FABRICANO TOROGIL",
        "exact_anagram": "CLAMOR ARTIFICIAL, BARON GO",
        "albur_fino": "Predica descalzo para la foto del sindicato, pero guarda las botas finas debajo del poncho.",
        "raza": "Por-Suinus Disfrazado / Kuchiuya Demagogo",
        "linaje_etnico": "Piel clara de pueblo venida a menos en Baures/San Borja, cabello lacio oculto bajo sombrero de paja y mueca ensayada",
        "eras": ["1980-1982 (Invasion a Estancia El Teniente)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Ansiedad de Estatus y Heroismo Cosmico Falso)",
        "pecado_dominante": "Envidia (Invidia)",
        "virtud_contrapuesta": "Oratoria magnetica de barricada",
        "neuropsicologia": "Estudio de Ernest Becker y Jung: es la Sombra reprimida de Chelo. No quiere abolir al patron; quiere mudarse a su cama y usar a cien Kuchiuyas armados con el «Museo del Oxido» como escalera para pactar con el narco-ministerio.",
        "evolucion_3_edades": {
            "inocencia": "Joven provinciano rechazado en los clubes senoriales.",
            "conflicto": "Caudillo de 29 anos en 1981 frente a la tranquera de El Teniente que traga saliva cuando Chelo espanta su propio caballo alazan (ESC-06).",
            "encarnacion": "Operador politico reciclado en despachos de frontera tras retroceder en el claro del Isiboro."
        },
        "arco_dramatico": "Antagonista tactico central del Piloto de 55 minutos (ESC-01 y ESC-06).",
        "voz_y_musica": "Tenor estridente con impostacion tribunera (-16 LUFS); disonancia tensa de cuerdas y metales sordos sobre 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid porcine demagogue (29 years old, 1981 muddy jungle clearing), pale sweaty human skin, calculating envious human eyes beneath a frayed straw hat hiding slick hair, 5-finger hands gesturing theatrically over a rusty machete, sharp opportunistic Por-Suinus snout wearing a staged rustic poncho, misty dawn light (#F2B84B, #0B080D)."
    },
    {
        "id": "PERS-MUSA-021",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-SERIE-II-PONTENEGRON",
        "nombre": "Antonio Ponte Negron",
        "anagram_source": "ANTONIO PONTE NEGRON",
        "exact_anagram": "PONTON NEGRO EN TAINO",
        "albur_fino": "Cuidaba tan bien la tranquera del Patron que termino ensillando bajo el mismo techo.",
        "raza": "Jabanchos / Kuchiuyas de Monte",
        "linaje_etnico": "Mestizo beniano alto de piel oscura brillante, mirada silenciosa y camisa remangada de faena",
        "eras": ["1983-1990 (Estancia El Teniente)"],
        "piso_piramide": "Piso 1 · Cerebro Reptil (Deseo Espontaneo y Transgresion Silenciosa)",
        "pecado_dominante": "Lujuria temeraria",
        "virtud_contrapuesta": "Destreza fisica en el manejo del hato",
        "neuropsicologia": "Representa la grieta en la armadura narcisista de Chelo: alli donde el Doctor ofrece calculo gelido de quirofano, el capataz encarna el calor sin protocolo que hiere la soberbia del Patron.",
        "evolucion_3_edades": {
            "inocencia": "Domador joven contratado para amansar caballada en el Isiboro.",
            "conflicto": "Capataz de confianza en los anos 80 cruzando miradas prohibidas en la galeria de El Teniente.",
            "encarnacion": "Desaparicion silenciosa en la niebla del Beni cuando el Dr. Mortis cobra la afrenta sin alzar la voz."
        },
        "arco_dramatico": "Sub-trama de alta tension intima para los episodios medios de la Temporada 1.",
        "voz_y_musica": "Baritono calido de pocas palabras (-16 LUFS); cello grave en pizzicato nocturno.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal tall humanoid boar ranch foreman (32 years old, tropical verandah at dusk), dark sun-bronzed human skin, guarded intense human eyes, strong 5-finger hands holding a braided bridle, sculpted Jabancho snout, rolled-up linen sleeves in amber twilight (#F2B84B, #0B080D)."
    },
    {
        "id": "PERS-MUSA-022",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "SOLANA-SPL-NFT-011",
        "nombre": "Generalisimo Bivoras Molin",
        "anagram_source": "BIVORAS MOLIN",
        "exact_anagram": "VARON, LIMBO SI",
        "albur_fino": "Firma decretos de orden moral a mediodia y cobra peaje de pista clandestina a medianoche.",
        "raza": "Jabanchos / Por-Suinus de Cuartel",
        "linaje_etnico": "Militar corpulento de gafas oscuras ahumadas, uniforme verde olivo con charreteras doradas y mandibula rigida",
        "eras": ["1980-1982 (Sanatorio de la Pezuna Blindada y retenes de Sudachonia)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Autoritarismo de Facto y Renta de Frontera)",
        "pecado_dominante": "Soberbia / Avaricia armada",
        "virtud_contrapuesta": "Ninguna; vulnerabilidad total bajo la mascara de anestesia",
        "neuropsicologia": "Simboliza al Estado de facto que vende el pais mientras exige honores, pero tiembla desnudo en la camilla del Sanatorio de la Pezuna Blindada bajo el pulgar anestesico de Chelo (ESC-04).",
        "evolucion_3_edades": {
            "inocencia": "Cadete ambicioso aprendiendo que los golpes se negocian por telefono.",
            "conflicto": "Jerarca de lentes oscuros en 1981 cuyos emisarios codician las pistas del Isiboro.",
            "encarnacion": "General destronado reducido a recuerdo fantasmal en archivos desclasificados."
        },
        "arco_dramatico": "Presencia opresiva del contexto 1980-1982 en el Acto II y III y vinculo on-chain con el token historico Bivoras Molin en Solana.",
        "voz_y_musica": "Bajo marcial metalico (-16 LUFS); redoble militar sordo y metales graves en La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal heavy-set humanoid boar general in 1981 military clinic, olive human skin, tinted aviator sunglasses over cold human eyes, 5-finger hands gripping ceremonial gloves, stern Jabancho snout with gold braid epaulets (#F2B84B) under cold clinical fluorescent-emerald and obsidian shadows (#2ED19E, #0B080D)."
    },
    {
        "id": "PERS-MUSA-023",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-007 / NFT-030",
        "nombre": "Osmaro Melayev («El Sacerdote del Humo»)",
        "anagram_source": "OSMARO MELAYEV",
        "exact_anagram": "VELO MAS MAYOR E",
        "albur_fino": "Bendice a la multitud con humo de copal mientras firma en la trastienda con los banqueros del charco.",
        "raza": "Kuchiuyas / Pukakuchis de Tribuna",
        "linaje_etnico": "Caudillo místico de chamarra bordada con hilos dorados, piel cobriza y mirada hipnotica de plaza llena",
        "eras": ["2006-2019 (Acto V del Piloto y Temporada 1)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Liturgia de Masas y Alianza Secreta con el Capital)",
        "pecado_dominante": "Soberbia mesianica",
        "virtud_contrapuesta": "Intuicion simbolica para movilizar multitudes",
        "neuropsicologia": "Supera la torpeza armada de Marcial cambiando el machete por la liturgia retorica, mientras sella en secreto la paz financiera con los clanes Dijous.",
        "evolucion_3_edades": {
            "inocencia": "Trompetista y portavoz joven en marchas de camino polvoriento.",
            "conflicto": "Sacerdote politico en el cenit de los balcones de La Hoya (2006-2015).",
            "encarnacion": "Figura crepuscular atrapada en su propio mito cuando el espejo de 2020 pasa factura."
        },
        "arco_dramatico": "Cierra el arco politico moderno en el Epilogo del Piloto y antagoniza a los herederos Vargo en la Temporada 1.",
        "voz_y_musica": "Baritono pausado y ceremonial (-16 LUFS); vientos graves y tambor ritual sobre pedal de La menor.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal humanoid porcine mystical demagogue on a misty highland balcony, copper-toned human skin, charismatic calculating human eyes, 5-finger hands raised in ceremonial gesture, dark tailored jacket with baroque Andean gold embroidery (#F2B84B, #0B080D), incense smoke in chiaroscuro."
    },
    {
        "id": "PERS-MUSA-024",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-026 / NFT-044 / NFT-055",
        "nombre": "Childs Orth y el Consejo Dijous del Aureldoor (con Fucher Lipig y Delia Rosticaf)",
        "anagram_source": "CHILDS ORTH",
        "exact_anagram": "LORD HITS CH",
        "albur_fino": "Nunca pisan el barro del potrero, pero son duenos de la hipoteca del barro, del lazo y de las botas.",
        "raza": "Dijous / Dujminios (Arquitectos Financieros Minipig)",
        "linaje_etnico": "Silueta impecable de terciopelo negro en boveda climatizada, piel palida inmaculada y ojos antiguos sin parpadeo",
        "eras": ["Era del Dominio Porsuino -> 1981 (La Hoya) -> 2020 (Aureldoor Global)"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Deuda Perpetua, Chanchofiat y Censura 3.0)",
        "pecado_dominante": "Avaricia sistemica",
        "virtud_contrapuesta": "Disciplina matematica implacable",
        "neuropsicologia": "Frialdad sin ideologia: financian ayer a los generales, hoy a los terratenientes y manana a los sacerdotes de masas, viendo toda guerra como asiento contable.",
        "evolucion_3_edades": {
            "inocencia": "Apariencia perpetua de minipig pulcro e inofensivo en retratos bancarios.",
            "conflicto": "Abriendo en penumbra de velas la carpeta «VARGO» en La Hoya al final de 1981 (ESC-08).",
            "encarnacion": "Arquitectos del Metavergel enfrentados en 2027 a la rebeldia descentralizada del DAO del Hocico Unido."
        },
        "arco_dramatico": "Amenaza estructural silenciosa revelada en ESC-08 del Piloto y motor financiero de las intrigas con el 2do hijo Damian Vargo.",
        "voz_y_musica": "Susurro poliglota helado (-16 LUFS); armonicos graves de cristal y sub-bajo sutil a 85.5 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal immaculate minipig-featured humanoid banker in candlelit obsidian vault (#0B080D), porcelain human skin, ancient calculating pale human eyes, 5-finger hands with golden cufflinks (#F2B84B) opening a crimson leather dossier labeled VARGO (#A8202A), dark velvet tailoring, zero watermarks."
    },
    {
        "id": "PERS-MUSA-025",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-034",
        "nombre": "Dr. Aquiles Castro Vergara (Cronista Filosofico y Conductor Kuchi TV)",
        "anagram_source": "AQUILES CASTRO VERGARA",
        "exact_anagram": "AQUI LES GRAVAR CORTESA",
        "albur_fino": "Te diseca el alma con prosa de terciopelo y cuando aplaudes el discurso ya firmaste la confesion.",
        "raza": "Kuchiuyas Ilustrados",
        "linaje_etnico": "Intelectual chuquisaqueno de frente amplia, gafas de carey, piel triguena y sonrisa volteriana",
        "eras": ["2023-2027 (Autor del Manifiesto «Bolivia esta de moda» y Trio Kuchi TV)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Filosofia del Espejo Moral y Satira Ilustrada)",
        "pecado_dominante": "Virtud / Albur Fino (Soberbia domesticada por humor)",
        "virtud_contrapuesta": "Lucidez filosofica y pluma incorruptible",
        "neuropsicologia": "Autor dentro del universo del tratado ontologico sobre la metamorfosis Minipig -> Kuchiuya y conductor principal de analisis en Kuchi TV y porno.kuchiuyas.com.",
        "evolucion_3_edades": {
            "inocencia": "Joven ensayista fascinado por Dante y las cronicas de Paulovich.",
            "conflicto": "Autor del prologo fundacional de los 7 pecados encarnados.",
            "encarnacion": "Voz filosofica central del Trio Editorial Kuchi TV (55K+) en Enero 2027."
        },
        "arco_dramatico": "Conecta la ficcion historica de Sudachonia con la catedra satirica en vivo de Kuchi TV y el Consejo DAO.",
        "voz_y_musica": "Timbre culto, ironico y envolvente (Algieba, -16 LUFS); bolero barroco / metales elegantes a 108 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal scholarly humanoid porcine philosopher in baroque broadcast studio, warm olive human skin, witty human eyes behind tortoiseshell glasses, 5-finger hands holding a fountain pen and leather book, noble Kuchiuya snout, obsidian blazer with gold pocket square (#0B080D, #F2B84B)."
    },
    {
        "id": "PERS-MUSA-026",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-035",
        "nombre": "Gral. Aquiles Baeza Parada (Co-Conductor Kuchi TV y Primo de 1953)",
        "anagram_source": "AQUILES BAEZA PARADA",
        "exact_anagram": "AQUI LES ZAPEAR ABADA",
        "albur_fino": "Veterano de mil paradas: donde ve trinchera ajena, siempre pide revisar la retaguardia.",
        "raza": "Jabanchos Veteranos",
        "linaje_etnico": "Militar retirado de bigote entrecano, pecho ancho lleno de medallas barrocas y picardia cuartelera",
        "eras": ["1953 (joven primo en Mi Roca Pradel)", "2027 (Trio Editorial Kuchi TV)"],
        "piso_piramide": "Piso 1 y 3 · Cerebro Reptil-Social (Lujuria Galante y Tradicion Marcial Satirica)",
        "pecado_dominante": "Lujuria picaresca",
        "virtud_contrapuesta": "Memoria historica sin pelos en la lengua",
        "neuropsicologia": "En 1953 salva las escrituras selladas en lacre de Mi Roca Pradel; en la era contemporanea aporta el contrapunto marcial y galante en la mesa de Kuchi TV.",
        "evolucion_3_edades": {
            "inocencia": "Primo joven custodiando legajos familiares en Sucre (1953, ESC-02).",
            "conflicto": "Oficial de salon famoso por sus conquistas y anecdotas de frontera.",
            "encarnacion": "Co-conductor estelar de Kuchi TV junto a Aquiles Castro y Agapito Velez."
        },
        "arco_dramatico": "Eslabon vivo entre la defensa de Mi Roca Pradel en 1953 y el estudio televisivo de Kuchi TV.",
        "voz_y_musica": "Baritono resonante y jocoso (-16 LUFS); metales brillantes de fanfarria satirica a 116 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal charismatic veteran humanoid wild-boar general in satirical TV studio, weathered human skin, twinkling mischievous human eyes, 5-finger hands resting on an ornate cane, proud Jabancho snout and silver bristles, ceremonial dark jacket with baroque gold medals (#0B080D, #F2B84B)."
    },
    {
        "id": "PERS-MUSA-027",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-036",
        "nombre": "Dr. Agapito Velez Ovando (Lider del Despertar y Trio Kuchi TV)",
        "anagram_source": "AGAPITO VELEZ OVANDO",
        "exact_anagram": "VOTO PAGADO EN LA VEZ, I",
        "albur_fino": "Con el hocico despierto huele a tres cuadras cualquier sobre que venga con timbre prestado.",
        "raza": "Kuchiuyas del Despertar",
        "linaje_etnico": "Tribuno carismatico de saco impecable, cejas arqueadas expresivas y mirada aguda de periodista ciudadano",
        "eras": ["Era del Despertar (2025-2027 · Kuchi TV y DAO del Hocico Unido)"],
        "piso_piramide": "Piso 2 y 3 · Cerebro Humano-Social (Satira Ciudadana y Gobernanza DAO)",
        "pecado_dominante": "Virtud / Albur Fino (Detector de hipocresia publica)",
        "virtud_contrapuesta": "Transparencia civica y humor sin censura",
        "neuropsicologia": "El hocico como «tercer ojo» contra la hipocresia burocratica: lidera el despertar cultural del DAO del Hocico Unido y la conduccion agil de Reels 9:16 en Kuchi TV.",
        "evolucion_3_edades": {
            "inocencia": "Observador curioso de las contradicciones del mercado urbano.",
            "conflicto": "Fundador de la trinchera satirica contra la Censura 3.0 del Metavergel.",
            "encarnacion": "Anfitrion central de Kuchi TV (55K+ seguidores) y vocero de la Camara de Estirpes."
        },
        "arco_dramatico": "Conductor de las capsulas virales 9:16 de Enero 2027 y promotor de las propuestas KIP.",
        "voz_y_musica": "Tenor agil, mordaz y carismatico (-16 LUFS); bajo punzante y percusion latina festiva a 120 BPM.",
        "prompt_35mm": "35mm anamorphic live-action portrait, @flow-kuchiuyas-studio, upright bipedal charismatic humanoid porcine anchor at baroque broadcast desk, realistic human skin, sharp expressive human eyes with raised eyebrow, 5-finger hands holding parchment notes, noble rounded Kuchiuya snout, obsidian suit with emerald and gold studio accents (#0B080D, #2ED19E, #F2B84B)."
    },
    {
        "id": "PERS-MUSA-028",
        "bloque": "IV. Antagonistas, Satira Kuchi TV y Poderes en la Sombra",
        "nft_ref": "KUCHIUYA-NFT-018",
        "nombre": "Xelvir Gadon Mirra (Guino Post-Creditos de Sudachonia)",
        "anagram_source": "XELVIR GADON MIRRA",
        "exact_anagram": "GRAN LIDER, MARX VIO",
        "albur_fino": "Desempolva manuales viejos con traje nuevo, pero en Sudachonia el mercado libre le mueve la silla.",
        "raza": "Por-Suinus / Pukakuchis Ideologicos",
        "linaje_etnico": "Figura enigmatica de abrigo largo en penumbra urbana, gafas de montura gruesa y mirada doctrinaria",
        "eras": ["Escena Post-Creditos 2020 -> Puente a Temporada 1"],
        "piso_piramide": "Piso 3 · Cerebro Politico-Social (Dogma vs. Descentralizacion)",
        "pecado_dominante": "Soberbia doctrinaria",
        "virtud_contrapuesta": "Constancia dialectica",
        "neuropsicologia": "Aparicion post-creditos que anuncia que tras la muerte del viejo Jabancho la disputa ideologica por Sudachonia entra en una nueva mutacion digital.",
        "evolucion_3_edades": {
            "inocencia": "Teorico de cafe universitario subrayando tomos antiguos.",
            "conflicto": "Estratega en la sombra observando la caida de los viejos patriarcas en 2020.",
            "encarnacion": "Figura puente post-creditos hacia la pugna continental de la Temporada 1."
        },
        "arco_dramatico": "Cierra el guino post-creditos del Piloto abriendo el tablero continental de Sudachonia.",
        "voz_y_musica": "Baritono seco y enigmatico (-16 LUFS); acorde suspendido final E7sus4 en La menor.",
        "prompt_35mm": "35mm anamorphic live-action post-credits silhouette portrait, @flow-kuchiuyas-studio, upright bipedal enigmatic humanoid porcine ideologue in rain-slicked Neo-Sudachonia street at night, realistic human skin, intense human eyes behind thick dark frames, 5-finger hands holding a closed crimson ledger (#A8202A), Por-Suinus snout backlit by golden streetlamp mist (#F2B84B, #0B080D)."
    },
]


def main() -> None:
    # 1. Verificacion matematica estricta 100% de anagramas
    for p in PERSONAJES:
        s1 = norm(p["anagram_source"])
        s2 = norm(p["exact_anagram"])
        assert Counter(s1) == Counter(s2), (
            f"Anagrama invalido en {p['id']}: {p['anagram_source']} ({s1}) != {p['exact_anagram']} ({s2})"
        )
        p["letter_count"] = len(s1)
        p["anagram_verified_math"] = True

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M")

    # 2. Guardar JSON estructurado para agentes y conectores
    payload = {
        "updated_at": now_str,
        "director": "MUSA (agente-musa-creatividad-kuchiuya)",
        "style_handle": "@flow-kuchiuyas-studio",
        "harmonic_clock": "A minor / 85.5 BPM",
        "judicial_firewall": "ACTIVE_ZERO_MIX",
        "total_characters": len(PERSONAJES),
        "prole_beni_count": sum(1 for p in PERSONAJES if p["id"].startswith("HIJO-")),
        "anagrams_verified_math": len(PERSONAJES),
        "characters": PERSONAJES,
    }
    CATALOGO_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Actualizar 00_MATRIZ_NEUROPSICOLOGICA_PERSONAJES.md
    rows = []
    for p in PERSONAJES:
        eras_txt = ", ".join(f"`{e}`" for e in p["eras"])
        rows.append(
            f"| **{p['id']}** · {p['nombre']} (`{p['nft_ref']}`) | {p['raza']} | `{p['anagram_source']}` = **`{p['exact_anagram']}`** (`{p['letter_count']}`) | {eras_txt} | {p['piso_piramide']} · **{p['pecado_dominante']}** | {p['neuropsicologia']} |"
        )
    matriz_md = f"""# MESA 4 · DESCRIPCIÓN DE PERSONAJES Y PSICOLOGÍA — MATRIZ NEUROPSICOLÓGICA CONSOLIDADA (`28` PERSONAJES)
**Dirección Psicológica y Dramática:** **MUSA** (`agente-musa-creatividad-kuchiuya`) + Agentes Especialistas de Personajes  
**Última sincronización:** `{now_str}` · **Verificación Matemática de Anagramas:** `28/28 OK` (`$0` API · `ACTIVE_ZERO_MIX`)  
**Canon Estricto:** Personajes **100% Kuchiuyas / Ariplantéater** bajo estética `35mm` `@flow-kuchiuyas-studio` (bípedos humanoides erguidos con piel y ojos humanos realistas según su estirpe, manos de 5 dedos y hocico/orejas porcinas integrados orgánicamente; cero personas reales vivas).

## Matriz Maestra de los 28 Personajes Canónicos (4 Bloques Dramáticos + Los 8 Hijos del Beni)

| ID / Personaje / Referencia NFT | Estirpe Ariplantéater | Anagrama Matemático Exacto (`Letras`) | Pliegues Temporales | Pirámide del Placer & Pecado | Núcleo Neuropsicológico y Herida |
| :--- | :--- | :--- | :--- | :--- | :--- |
{chr(10).join(rows)}

## Archivos Vinculados en esta Mesa
- **Biblia Completa de 6 Capas + Prompts `35mm` + Firma Musical Flow Music:** [`01_BIBLIA_MAESTRA_PERSONAJES_6_CAPAS_EL_ANESTESIOLOGO.md`](./01_BIBLIA_MAESTRA_PERSONAJES_6_CAPAS_EL_ANESTESIOLOGO.md)
- **Catálogo JSON Verificado para Agentes y Conectores:** [`01_personajes_canonicos_musa.json`](./01_personajes_canonicos_musa.json)
"""
    MATRIZ_MD.write_text(matriz_md, encoding="utf-8")

    # 4. Generar 01_BIBLIA_MAESTRA_PERSONAJES_6_CAPAS_EL_ANESTESIOLOGO.md
    bloques: dict[str, list[dict]] = {}
    for p in PERSONAJES:
        bloques.setdefault(p["bloque"], []).append(p)

    secciones = []
    for titulo_bloque, lista in bloques.items():
        secciones.append(f"## {titulo_bloque}\n")
        for p in lista:
            ficha = f"""### `{p['id']}` · {p['nombre']}
- **Referencia On-Chain / Bóveda:** `{p['nft_ref']}`
- **Capa 1 · Morfología `35mm` (`@flow-kuchiuyas-studio`):** {p['linaje_etnico']}. Bípedo humanoide erguido con manos expresivas de 5 dedos, piel y ojos humanos realistas y hocico/orejas porcinas orgánicos:
  - *Edad I (Inocencia):* {p['evolucion_3_edades']['inocencia']}
  - *Edad II (Conflicto):* {p['evolucion_3_edades']['conflicto']}
  - *Edad III (Encarnación):* {p['evolucion_3_edades']['encarnacion']}
- **Capa 2 · Estirpe Antropológica:** {p['raza']} · **Eras Activas:** {", ".join(p["eras"])}.
- **Capa 3 · Anagrama Matemático (`{p['letter_count']}` letras, `VERIFICADO = True`) y Albur Fino:**
  - *Anagrama Exacto:* `{p['anagram_source']}` -> **`{p['exact_anagram']}`**
  - *Albur / Calambur No Explícito:* «{p['albur_fino']}»
- **Capa 4 · Neuropsicología, Pirámide del Placer y Pecado Capital:**
  - *Ubicación Cerebral:* {p['piso_piramide']}
  - *Pecado Dominante vs. Virtud:* **{p['pecado_dominante']}** <-> *{p['virtud_contrapuesta']}*
  - *Diagnóstico Profundo:* {p['neuropsicologia']}
- **Capa 5 · Arco Dramático en la Serie-Película y Crónicas:** {p['arco_dramatico']}
- **Capa 6 · Firma Sonora (`Google Flow Music` / `La menor · 85.5 BPM`) y Prompt `35mm` (`Google Flow ULTRA` `$0` API):**
  - *Voz y Motivo Musical:* {p['voz_y_musica']}
  - *Prompt Cinematográfico `35mm`:*
    ```text
    {p['prompt_35mm']}
    ```
"""
            secciones.append(ficha)

    biblia_md = f"""# 🎭 BIBLIA MAESTRA DE PERSONAJES EN 6 CAPAS · EL ANESTESIÓLOGO, LOS 8 HIJOS DEL BENI Y KUCHI TV
**Showrunner y Directora Psicológica:** **MUSA** (`agente-musa-creatividad-kuchiuya`)  
**Fecha de consolidación:** `{now_str}` · **Total Personajes Creados y Verificados:** `28` (`8/8` Hijos del Beni + Núcleo Trinidad/Sucre + Antagonistas + Trío Kuchi TV)  
**Verificación Matemática:** `28/28` anagramas exactos letra por letra (`Counter(origen) == Counter(anagrama)`)  
**Estilo Visual y Musical Conectado:** `@flow-kuchiuyas-studio` (`35mm` anamórfico oro/obsidiana) + **Google Flow Music** (`flow-music-mcp v1.5.0` · `La menor / 85.5 BPM`)  
**Cortafuegos Creativo:** `ACTIVE_ZERO_MIX` · `100%` ficción orgánica de *Ariplantéater* (`PLANETA TIERRA`) · `$0.00` gasto API automático.

{chr(10).join(secciones)}
"""
    BIBLIA_MD.write_text(biblia_md, encoding="utf-8")
    print(f"OK: {len(PERSONAJES)} personajes creados y verificados matematicamente (8 hijos del Beni incluidos).")


if __name__ == "__main__":
    main()
