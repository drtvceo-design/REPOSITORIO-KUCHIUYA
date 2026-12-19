#!/usr/bin/env python3
"""Generador y verificador matematico ($0 API) del Codice de 100 Personajes Historicos en Version Kuchiuya."""
from __future__ import annotations

import json
import unicodedata
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = REPO_ROOT / "public" / "data" / "kuchiuyas_100_historicos.json"
OUT_MD = REPO_ROOT / "09_ENTORNO_TRABAJO_KUCHIUYAS" / "01_NOTAS_Y_DIARIO" / "01_CODICE_100_PERSONAJES_HISTORICOS_KUCHIUYAS.md"


def norm(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    asc = "".join(c for c in nfkd if not unicodedata.combining(c))
    return "".join(c.upper() for c in asc if c.isalpha())


# Tuplas: (id, historico, epoca_estirpe_humana, raza_kuchiuya, continente, origen_anagrama, anagrama_kuchiuya, alias_doble_sentido, albur_mexicano)
RAW_100 = [
    (1, "Cleopatra VII", "Egipto Ptolemaico · Estirpe Mediterránea-Nilótica", "Tujskarij", "Tujskarijandia", "CLEOPATRA VII", "LA PICO VIERTA", "Kleópatra «La Pico Vierta»", "«La soberana del Nilo que te abre la pirámide dorada y te domestica la cobra imperial sin tocar espada.»"),
    (2, "Alejandro Magno", "Macedonia Helénica · Estirpe Mediterránea", "Dijous / Dujminios", "Porkuchonia", "ALEJANDRO MAGNO", "GRAN MOJADO NELA", "Alexandros «Gran Mojado Nela»", "«El conquistador que entra hasta el fondo de Persia con la lanza bien templada y sin pedir permiso en la puerta.»"),
    (3, "Cayo Julio César", "Roma Clásica · Estirpe Latina", "Por-Suinus", "Porkuchonia", "CAYO JULIO CESAR", "SUYA COLA JOCERI", "César «Suya Cola Jocerí»", "«El cónsul que cruza el Rubicón con toda la columna adentro y después suspira: vine, vi y me vine.»"),
    (4, "Reina Nefertiti", "Amarna Egipcia · Estirpe Nilótica", "Tujskarij", "Tujskarijandia", "REINA NEFERTITI", "TIERNA FINI ETER", "Nefertiti «Tierna Fini Éter»", "«La de cuello largo y corona alta que apenas asoma el sol te levanta el obelisco en media plaza.»"),
    (5, "Marco Aurelio", "Roma Imperial · Estirpe Greco-Latina", "Jabanchos", "Jabanchonia", "MARCO AURELIO", "LOCO MIRA UREA", "Marco «El Estoico del Hocico Firme»", "«El emperador sereno que aguanta toda la embestida en el pórtico sin que se le arrugue el pergamino.»"),
    (6, "Sócrates de Atenas", "Grecia Clásica · Estirpe Helénica", "Por-Suinus", "Porkuchonia", "SOCRATES ATENAS", "SACASTE RATONES", "Sócrates «Sacaste Ratones»", "«Solo sé que no sé nada, pero en cuanto te hago dos preguntas te saco hasta lo que traes escondido en la toga.»"),
    (7, "Platón de Atenas", "Academia Griega · Estirpe Helénica", "Por-Suinus", "Porkuchonia", "PLATON DE ATENAS", "PALETA DON SANTE", "Platón «Paleta Don Sante»", "«Te invita al fondo de su caverna oscura para que veas qué bonito se proyecta la sombra del garrote.»"),
    (8, "Aristóteles", "Estagira · Estirpe Helénica", "Por-Suinus", "Kuchitania", "ARISTOTELES", "SOLTAR TIESE", "Aristóteles «Soltar Tiese»", "«El maestro del justo medio: ni muy adentro que queme el santo, ni tan afuera que no caliente el zaguán.»"),
    (9, "Aníbal Barca", "Cartago · Estirpe Nor-Africana Fenicia", "Jabanchos", "Jabanchonia", "ANIBAL BARCA", "CABRA BAILAN", "Aníbal «El de la Trompa Alpina»", "«El general que te mete treinta elefantes con trompa larga por el paso angosto de la montaña nevada.»"),
    (10, "Espartaco", "Tracia Rebelde · Estirpe Balcánica", "Jabanchos", "Porkuchonia", "ESPARTACO", "TOCA PERAS", "Espartaco «Toca Peras»", "«El gladiador que rompe la cadena del corral y te revuelve la arena con el hierro bien caliente.»"),
    (11, "Atila el Huno", "Estepas Euroasiáticas · Estirpe Turco-Mongola", "Jabanchos", "Chunchunolia", "ATILA EL HUNO", "HILA TU LEONA", "Atila «Hila Tu Leona»", "«Donde pisa su caballo ya no crece el pasto, pero donde clava la estaca tiembla toda la muralla.»"),
    (12, "Gengis Kan", "Imperio Mongol · Estirpe Asiática Esteparia", "Pukakuchis", "Chunchunolia", "GENGIS KAN", "KING GANES", "Chankancho «King Ganes»", "«El jinete de la estepa que galopa día y noche y deja semilla repartida en diez continentes.»"),
    (13, "Sun Tzu", "China Clásica · Estirpe Han Oriental", "Pukakuchis", "Kinolandonia", "MAESTRO SUN TZU", "TU MAZO ENTRUSS", "Sun Tzu «Tu Mazo Entruss»", "«El estratega fino que gana la batalla antes de desenvainar, entrando suavecito por la retaguardia.»"),
    (14, "Confucio", "Lu Clásico · Estirpe Han Oriental", "Pukakuchis", "Kinolandonia", "CONFUCIO SABIO", "BUSCO FINA OCIO", "Maestro «Busco Fina Ocio»", "«Paciencia milenaria, hermano: primero saluda con reverencia y luego acomoda el bambú en su estuche.»"),
    (15, "Qin Shi Huang", "Dinastía Qin · Estirpe Han Imperial", "Pukakuchis", "Kinolandonia", "QIN SHI HUANG", "NI GUIA SHHN Q", "Emperador «Terracota Brava»", "«Se mandó a hacer ocho mil muñecos bien parados en fila para que nadie le madrugue el mausoleo.»"),
    (16, "Miyamoto Musashi", "Japón Edo · Estirpe Nipona", "Pukakuchis", "Kinolandonia", "MIYAMOTO MUSASHI", "MIMO SUYA HAMITOS", "Musashi «Doble Sable Fino»", "«El ronin que empuña la larga con la derecha y la corta con la izquierda sin fallar un solo tajo.»"),
    (17, "Rey Leónidas", "Esparta · Estirpe Doria Helénica", "Jabanchos", "Porkuchonia", "REY LEONIDAS", "LEY RINDES OA", "Leónidas «El de las Termópilas Angostas»", "«Con trescientos compadres bien apretados en el desfiladero te aguanta toda la embestida hasta el anochecer.»"),
    (18, "Homero el Poeta", "Jonia · Estirpe Egea", "Kuchiuyas", "Porkuchonia", "HOMERO EL POETA", "TE PELO AHOREMO", "Homero «Te Pelo Ahoremo»", "«El bardo ciego que no te ve la cara, pero al tanteo te canta veinte cantos del caballo con sorpresa adentro.»"),
    (19, "Pitágoras", "Samos · Estirpe Jónica", "Por-Suinus", "Kuchitania", "PITAGORAS", "TRAGA PISO", "Pitágoras «El de la Hipotenusa Larga»", "«Te mide los dos catetos con escuadra y te demuestra que la diagonal siempre entra más profunda.»"),
    (20, "Arquímedes", "Siracusa · Estirpe Greco-Siciliana", "Por-Suinus", "Kuchitania", "ARQUIMEDES", "QUEMA REDIS", "Arquímedes «Dame un Punto de Apoyo»", "«Apenas se mete desnudo a la tina sube el nivel del agua y grita ¡Eureka! porque halló la palanca entera.»"),
    (21, "Inca Pachacútec", "Cusco Imperial · Estirpe Quechua Andina", "Kuchiuyas", "Sudachonia", "INCA PACHACUTEC", "CACHUCA PICANTE", "Inka Kuchi «Cachuca Picante»", "«El Hijo del Sol que te encaja la piedra milimétrica sin que entre ni un alfiler en la ranura.»"),
    (22, "Túpac Katari", "Ayo Ayo Altiplano · Estirpe Aymara Andina", "Jabanchos", "Sudachonia", "TUPAC KATARI", "PICA TU KARTA", "Katari «Pica Tu Karta»", "«Podrán cortar el lazo hoy, pero mañana vuelve multiplicado en millones de colmillos alrededor de La Hoya.»"),
    (23, "Bartolina Sisa", "Sica Sica · Estirpe Aymara Andina", "Kuchiuyas", "Sudachonia", "BARTOLINA SISA", "BRASA LISTA OIN", "Bartolina «Brasa Lista Oin»", "«La comandanta de honda templada que desde la cumbre te baja el sombrero al primer hondazo.»"),
    (24, "Juana Azurduy", "Chuquisaca · Estirpe Mestiza Charcas", "Jabanchos", "Sudachonia", "JUANA AZURDUY", "AYUDA UN JUZAR", "Mariscala «Ayuda Un Juzar»", "«La amazona de Sucre que a puro sable arrebata el estandarte en el cerro y deja mudos a los coroneles.»"),
    (25, "Simón Bolívar", "Caracas / Andes · Estirpe Criolla Mestiza", "Kuchiuyas", "Sudachonia", "SIMON BOLIVAR", "VIBORAS MOLIN", "El Libertador «Víboras Molin»", "«El jinete incansable que cruza el páramo helado y desenvaina el acero justo donde más calienta el trópico.»"),
    (26, "Antonio José de Sucre", "Cumaná / Chuquisaca · Estirpe Ilustrada Andina", "Por-Suinus", "Sudachonia", "ANTONIO JOSE DE SUCRE", "CONSEJO DURO EN TIESA", "Gran Mariscal «Consejo Duro en Tiesa»", "«Con guante blanco en Ayacucho te firma la capitulación y te deja derechita la república desde la campana.»"),
    (27, "José de San Martín", "Yapeyú / Andes · Estirpe Rioplatense", "Jabanchos", "Sudachonia", "JOSE DE SAN MARTIN", "DEJAS MONTE NARIS", "El Santo «Dejas Monte Naris»", "«Cruza la cordillera calladito con sus granaderos y te cae por el flanco cuando todavía estás durmiendo.»"),
    (28, "Moctezuma Xocoyotzin", "Tenochtitlán · Estirpe Nahua Mexica", "Tujskarij", "Chanchundia", "MOCTEZUMA REY", "TU MAZO CREMEY", "Tlatoani «Tu Mazo Cremey»", "«Te recibe con cacao espumoso y plumas de quetzal, pero cuidado con la venganza de la laguna brava.»"),
    (29, "Cuauhtémoc", "Tenochtitlán · Estirpe Nahua Águila", "Jabanchos", "Chanchundia", "CUAUHTEMOC", "MUCHO CATE U", "Águila «Mucho Cate U»", "«Aunque le pongan brasas en las botas no suelta la llave del oro:¿acaso estoy yo en un lecho de rosas?»"),
    (30, "Toro Sentado", "Praderas Lakota · Estirpe Nativa Norteamericana", "Tujskarij", "Puerculia del Norte", "TORO SENTADO", "DON TETO ROSA", "Gran Jefe «Don Teto Rosa»", "«Parece quieto fumando pipa en la pradera, pero si rompes el tratado te entierra el hacha hasta el cabo.»"),
    (31, "Cristóbal Colón", "Génova / Mar Océano · Estirpe Ligur Mediterránea", "Kuchiuyas", "Porkuchonia", "CRISTOBAL COLON", "CON BOLAS TRICOL", "Almirante «Con Bolas Tricol»", "«Prometió llegar por atrás a las especias y terminó clavando el palo mayor en playa recién estrenada.»"),
    (32, "Hernán Cortés", "Extremadura · Estirpe Ibérica Castellana", "Por-Suinus", "Porkuchonia", "HERNAN CORTES", "ENTRAR NOCHES", "Capitán «Entrar Noches»", "«Quema sus propias barcas en la orilla para que a ningún marinero le tiemble la pierna a media subida.»"),
    (33, "Francisco Pizarro", "Trujillo · Estirpe Ibérica", "Dijous / Dujminios", "Porkuchonia", "FRANCISCO PIZARRO", "CAPARRO FRIZ CINOS", "Marqués «Trazo en la Arena»", "«Pasa la raya con la espada en la isla del Gallo y pide un cuarto lleno hasta el techo antes de soltar prenda.»"),
    (34, "Leonardo da Vinci", "Florencia · Estirpe Toscana Renacentista", "Por-Suinus", "Porkuchonia", "LEONARDO DA VINCI", "DIVINO ANCLA ODRE", "Maese «Divino Ancla Odre»", "«Te dibuja el helicóptero al revés en el espejo y le deja una sonrisita pícara a la Gioconda que nadie descifra.»"),
    (35, "Miguel Ángel Buonarroti", "Florencia · Estirpe Toscana", "Jabanchos", "Porkuchonia", "MIGUEL ANGEL", "EL GULA GEMIN", "Escultor «El Gula Gemin»", "«Agarra el bloque de mármol crudo a puro cincel y le quita todo lo que sobra hasta dejar el David al aire fresco.»"),
    (36, "Nicolás Maquiavelo", "Florencia · Estirpe Italiana", "Dijous / Dujminios", "Porkuchonia", "NICOLAS MAQUIAVELO", "AQUI CLAVAS MOLE ION", "Canciller «Aquí Clavas Mole Ion»", "«Mejor que te tengan respeto a que te agarren confianza: acaricia con terciopelo y guarda el puñal bajo la capa.»"),
    (37, "Galileo Galilei", "Pisa · Estirpe Italiana", "Por-Suinus", "Kuchitania", "GALILEO GALILEI", "EL GALLO AGIL IEI", "Astrónomo «El Gallo Ágil»", "«Por más que el tribunal le pida dejarlo quieto, al salir del juzgado murmura bajito: y sin embargo se mueve.»"),
    (38, "William Shakespeare", "Stratford · Estirpe Anglosajona", "Kuchiuyas", "Porkuchonia", "SHAKESPEARE", "PEE HARAS KES", "Bardo «Ser o Meter»", "«Con pluma de ganso te arma tragedia en el balcón y comedia de enredos apenas se apagan las velas del teatro.»"),
    (39, "Miguel de Cervantes", "Alcalá · Estirpe Castellana", "Kuchiuyas", "Porkuchonia", "MIGUEL DE CERVANTES", "RECLAME TU VIGES DEN", "Manco «Reclame Tu Viges Den»", "«Con una sola mano buena arremete lanza en ristre contra los molinos gigantes de la burocracia.»"),
    (40, "Juana de Arco", "Orleans · Estirpe Franco-Gala", "Jabanchos", "Porkuchonia", "JUANA DE ARCO", "DEJA UNA ROCA", "Doncella «Deja Una Roca»", "«En armadura de plata levanta el estandarte al frente y pone a correr a todo el regimiento inglés.»"),
    (41, "Isabel I de Inglaterra", "Londres Tudor · Estirpe Británica Pelirroja", "Por-Suinus", "Porkuchonia", "REINA ISABEL TUDOR", "BURLAR TIESA DON EI", "Gloriana «Burlar Tiesa Don»", "«Promete mano a media corte europea y al final se queda solita con toda la flota y la llave del cofre.»"),
    (42, "Isaac Newton", "Cambridge · Estirpe Británica", "Por-Suinus", "Kuchitania", "ISAAC NEWTON", "TOCA SIN WANE", "Sir «Manzana Caída»", "«Basta que le caiga la fruta madura en la frente para calcular con qué fuerza se atraen dos cuerpos en lo oscuro.»"),
    (43, "Wolfgang Amadeus Mozart", "Salzburgo / Viena · Estirpe Germano-Austriaca", "Kuchiuyas", "Porkuchonia", "AMADEUS MOZART", "TU MAZO MADRE AS", "Amadeus «Tu Mazo Madre As»", "«Se ríe a carcajadas en el clavecín y te clava treinta y dos notas por compás sin despeinarse la peluca.»"),
    (44, "Ludwig van Beethoven", "Bonn / Viena · Estirpe Germánica", "Jabanchos", "Porkuchonia", "BEETHOVEN GENIO", "VENGO BIEN HOT EE", "Maestro «Vengo Bien Hot»", "«Aunque no escuche el timbre de la puerta, siente toda la vibración del piano desde las patas del taburete.»"),
    (45, "Johann Sebastian Bach", "Eisenach · Estirpe Germánica", "Por-Suinus", "Kuchitania", "SEBASTIAN BACH", "BASA CHISTE BAN", "Kantor «Fuga de Veinte Hijos»", "«De día toca el órgano grande de tubos en la catedral y de noche compone contrapunto para poblar media Sajonia.»"),
    (46, "Voltaire", "París Ilustrado · Estirpe Francesa", "Kuchiuyas", "Porkuchonia", "FRANCOIS VOLTAIRE", "FAVOR CALINTI SOR E", "Pluma «Favor Calinti Sor»", "«Con una sola sonrisa afilada en el salón de café desinfla tres pelucas reales antes del postre.»"),
    (47, "George Washington", "Virginia · Estirpe Anglo-Americana", "Por-Suinus", "Puerculia del Norte", "GEORGE WASHINGTON", "GANO SHOW TIGRE GEN", "General «Gano Show Tigre»", "«No dice ni una mentira sobre quién taló el cerezo porque trae el hacha limpia en la mano.»"),
    (48, "Benjamin Franklin", "Filadelfia · Estirpe Anglo-Americana", "Kuchiuyas", "Puerculia del Norte", "BENJAMIN FRANKLIN", "FINJAN BRINKE ALMN", "Doctor «Pararrayos Caliente»", "«Saca a volar la cometa con llave en plena tormenta y domestica el chispazo eléctrico en botella.»"),
    (49, "Catalina la Grande", "San Petersburgo · Estirpe Germano-Eslava", "Por-Suinus", "Chunchunolia", "CATALINA GRANDE", "TRAGA CANELA DIN", "Zarina «Traga Canela Din»", "«Agranda las fronteras de invierno y colecciona palacios de ámbar mientras los generales hacen fila en la antesala.»"),
    (50, "Napoleón Bonaparte", "Córcega / París · Estirpe Corso-Mediterránea", "Dijous / Dujminios", "Porkuchonia", "NAPOLEON BONAPARTE", "PABLO ENANO APRETON", "Gral. «Pablo Enano Apretón»", "«Dicen que era bajito de estatura, pero cuando acomodaba la gran artillería dejaba temblando a media Europa.»"),
    (51, "Abraham Lincoln", "Kentucky · Estirpe Norteamericana", "Jabanchos", "Puerculia del Norte", "ABRAHAM LINCOLN", "BLANCA HORMIL AN", "Honesto «Sombrero de Copa Alta»", "«Alto como pino de cabaña: de un solo hachazo parte el tronco viejo y libera a toda la cuadrilla.»"),
    (52, "Karl Marx", "Tréveris / Londres · Estirpe Renana", "Pukakuchis", "Porkuchonia", "CARLOS MARX", "CLARO MAR XS", "Barbas «Plusvalía Ajena»", "«Escribe tres tomos gruesos sobre el capital mientras le pide fiado para la renta a su compadre Federico.»"),
    (53, "Charles Darwin", "Shrewsbury · Estirpe Británica", "Por-Suinus", "Kuchitania", "CHARLES DARWIN", "CHAL ARDE SWIRN", "Naturalista «Pico del Pinzón»", "«En las islas aprendió que no sobrevive el más bravo del chiquero, sino el que mejor adapta el hocico.»"),
    (54, "Sigmund Freud", "Viena · Estirpe Centroeuropea", "Por-Suinus", "Porkuchonia", "SIGMUND FREUD", "FUI MUGRE DNDS", "Doctor «Diván y Puro Largo»", "«A veces un habano es solo un habano, doctor, pero recuéstese en el diván y cuénteme qué soñó anoche.»"),
    (55, "Friedrich Nietzsche", "Röcken · Estirpe Germánica", "Jabanchos", "Porkuchonia", "NIETZSCHE", "CHISTE ZEN", "Bigote «Martillo Filosófico»", "«Si miras mucho rato al fondo del abismo, el abismo te guiña el ojo y te invita otra ronda.»"),
    (56, "Fiódor Dostoyevski", "Moscú / San Petersburgo · Estirpe Eslava", "Jabanchos", "Chunchunolia", "DOSTOYEVSKI", "VOY DESK TISO", "Cronista «Hermanos del Subsuelo»", "«Se juega hasta el abrigo en la ruleta de medianoche y al alba te escribe la anatomía entera de la culpa.»"),
    (57, "León Tolstói", "Yásnaia Poliana · Estirpe Eslava", "Jabanchos", "Chunchunolia", "LEON TOLSTOI", "SOLITO LENTO", "Conde «Guerra y Hamaca»", "«Se viste de campesino sencillo y te redacta mil quinientas páginas antes de que hierva el samovar.»"),
    (58, "Nikola Tesla", "Smiljan / Nueva York · Estirpe Serbo-Eslava", "Por-Suinus", "Kuchitania", "NIKOLA TESLA", "KILO SALTA EN", "Mago «Bobina sin Cable»", "«Te prende los focos a distancia sin enchufar clavija mientras los banqueros le esconden el medidor.»"),
    (59, "Thomas Alva Edison", "Ohio / Menlo Park · Estirpe Norteamericana", "Dijous / Dujminios", "Puerculia del Norte", "THOMAS EDISON", "METO HONDAS SI", "Patentes «Meto Hondas Sí»", "« Uno por ciento de inspiración y noventa y nueve de registrar primero el invento del vecino en ventanilla.»"),
    (60, "Marie Curie", "Varsovia / París · Estirpe Polaco-Francesa", "Por-Suinus", "Kuchitania", "MARIE CURIE", "MIRE CAER UI", "Madame «Brillo en lo Oscuro»", "«Con dos premios en la bolsa brilla solita en el laboratorio sin ocupar ni vela ni farol.»"),
    (61, "Albert Einstein", "Ulm / Princeton · Estirpe Centroeuropea", "Por-Suinus", "Kuchitania", "ALBERT EINSTEIN", "BIEN LENTA TRIES", "Profesor «Lengua Afuera Relativa»", "«Todo depende del marco, compadre: un minuto sentado en clavo caliente parece hora, y una hora en buena cama vuela.»"),
    (62, "Carl Gustav Jung", "Suiza · Estirpe Helvética", "Por-Suinus", "Porkuchonia", "CARL GUSTAV JUNG", "GURG JUNTAS CLAV", "Doctor «Gurg Juntas Clav»", "«Lo que niegas en público te persigue en sueños hasta que saludas de frente a tu propio jabalí interior.»"),
    (63, "Mahatma Gandhi", "Porbandar · Estirpe Indo-Guyaratí", "Pukakuchis", "Kinolandonia", "MAHATMA GANDHI", "AMIGA MANDA HTH", "Bapu «Rueca y Sal Pura»", "«Sin levantar un solo palo y caminando en sandalias hasta la playa dejó sin sal a todo el virreinato.»"),
    (64, "Winston Churchill", "Blenheim / Londres · Estirpe Británica", "Por-Suinus", "Porkuchonia", "CHURCHILL", "CHILL RUCH", "Bulldog «Puro, Sangre y Sudor»", "«Con la V en los dedos y el vaso de whisky a las nueve de la mañana no se rinde ni en las playas.»"),
    (65, "Charles de Gaulle", "Lille / París · Estirpe Francesa", "Por-Suinus", "Porkuchonia", "CHARLES DE GAULLE", "CHALE GULA DEL RES", "General «Nariz Alta de Francia»", "«¿Cómo quieres gobernar tranquilo un país que tiene doscientos cuarenta y seis quesos distintos en la mesa?»"),
    (66, "Emiliano Zapata", "Anenecuilco Morelos · Estirpe Mestiza Mexicana", "Jabanchos", "Chanchundia", "EMILIANO ZAPATA", "LANZA PATEA MIOI", "Caudillo «Bigote del Sur»", "«La tierra es de quien la trabaja con buen arado, y el que quiera cercar el ejido se topa con la carabina.»"),
    (67, "Pancho Villa", "Durango / Chihuahua · Estirpe Norteña Mexicana", "Jabanchos", "Chanchundia", "PANCHO VILLA", "PILLO CHAVAN", "Centauro «Pillo Chaván»", "«Entra galopando de madrugada, se casa tres veces por el camino y cruza la frontera antes del café.»"),
    (68, "Frida Kahlo Calderón", "Coyoacán CDMX · Estirpe Mestiza Mexicana", "Kuchiuyas", "Chanchundia", "FRIDA KAHLO CALDERON", "LA RICA FLOR DE KHANDO", "Frida «La Rica Flor de Khando»", "«La pintora brava de Coyoacán que te retrata la sandía abierta Viva la Vida a puro pincel y mezcal.»"),
    (69, "Diego Rivera", "Guanajuato / CDMX · Estirpe Mestiza Mexicana", "Kuchiuyas", "Chanchundia", "DIEGO RIVERA", "DAR VIGOR EEI", "Sapo «Mural de Andamio Ancho»", "«Sube al andamio con brocha gorda y les pinta el hocico completo a los millonarios en su propio vestíbulo.»"),
    (70, "Pablo Picasso", "Málaga / París · Estirpe Andaluza Mediterránea", "Kuchiuyas", "Porkuchonia", "PABLO PICASSO", "POCA BOLSA PIS", "Minotauro «Dos Ojos de Perfil»", "«Te desarma la figura en cuatro trazos cubistas y te acomoda la trompa donde menos la esperabas.»"),
    (71, "Salvador Dalí", "Figueras · Estirpe Catalana Mediterránea", "Kuchiuyas", "Porkuchonia", "SALVADOR DALI", "DARLA SALIVO D", "Divino «Bigote en Antena»", "«Mientras a los apurados se les derrite el reloj blando en la rama, sus antenas marcan las diez y diez bien tiesas.»"),
    (72, "Charlie Chaplin", "Londres / Hollywood · Estirpe Anglo-Romaní", "Kuchiuyas", "Puerculia del Norte", "CHARLIE CHAPLIN", "CHILE PLANCHARI", "Charlot «Bastón de Bambú»", "«Sin pronunciar ni media sílaba da vuelta la esquina con el bastoncito y deja sentado al gendarme.»"),
    (73, "Marilyn Monroe", "Los Ángeles · Estirpe Norteamericana", "Por-Suinus", "Puerculia del Norte", "MARILYN MONROE", "MIRON REAL MONY", "Marilyn «Mirón Real Mony»", "«La diva del vestido blanco que con un suspiro sobre la rejilla del metro te sube la presión hasta el balcón.»"),
    (74, "Elvis Presley", "Tupelo / Memphis · Estirpe Sureña Americana", "Kuchiuyas", "Puerculia del Norte", "ELVIS PRESLEY", "EL REY PELVISS", "El Rey «El Rey Pelviss»", "«Apenas sacude la cadera en gamuza azul las cámaras solo lo enfocan de la cintura para arriba por precaución.»"),
    (75, "Bruce Lee", "San Francisco / Hong Kong · Estirpe Cantonesa", "Pukakuchis", "Kinolandonia", "BRUCE LEE", "CELEBRE U", "Kuchi-Lee «Célebre U»", "«Parece agua mansa en la tetera, pero a una pulgada de distancia te acomoda el golpe y te apaga el farol.»"),
    (76, "Muhammad Ali", "Louisville · Estirpe Afroamericana", "Jabanchos", "Puerculia del Norte", "MUHAMMAD ALI", "MI ALMA HUMAD", "Campeón «Mariposa que Pica»", "«Flota ligerito por las cuerdas y cuando suelta el gancho con verso rimado te manda a contar estrellas.»"),
    (77, "Pelé Edson Arantes", "Três Corações · Estirpe Afro-Brasileña", "Kuchiuyas", "Sudachonia", "EDSON ARANTES", "ENTRAS DON ASE", "O Rei «Entras Don Ase»", "«Te hace un sombrero en el área chica y la clava en el ángulo mil veces sin despeinarse la sonrisa.»"),
    (78, "Diego Armando Maradona", "Villa Fiorito · Estirpe Criolla Rioplatense", "Kuchiuyas", "Sudachonia", "DIEGO MARADONA", "DOMA GRANO IDEA", "El Diez «Mano de Oro Barroca»", "«Arranca desde media cancha dejando ingleses desparramados y si sube mucho el centro mete la pezuña de Dios.»"),
    (79, "Freddie Mercury", "Zanzíbar / Londres · Estirpe Parsi-Británica", "Kuchiuyas", "Porkuchonia", "FREDDIE MERCURY", "REY FRIDU CREMED", "Majestad «Medio Pedestal»", "«Con chaqueta amarilla y medio pie de micrófono levanta a cien mil gargantas en un solo ¡Eo!»"),
    (80, "Michael Jackson", "Gary Indiana · Estirpe Afroamericana", "Kuchiuyas", "Puerculia del Norte", "MICHAEL JACKSON", "CHOCA MIL JAKE NS", "Rey Pop «Paso Hacia Atrás»", "«Camina para adelante pero desliza la suela para atrás tan fino que desafía hasta la gravedad del escenario.»"),
    (81, "Bob Marley", "Nine Mile Kingston · Estirpe Afro-Caribeña", "Kuchiuyas", "Chanchundia", "ROBERTO MARLEY", "BROTA REY MELOR", "Tuff Gong «Humo y Calma»", "«Con guitarra al hombro y trenzas largas apaga la bronca de dos bandos cantando que todo va a estar bien.»"),
    (82, "Celia Cruz", "La Habana · Estirpe Afro-Cubana Caribeña", "Kuchiuyas", "Chanchundia", "CELIA CRUZ", "LUZ CAER CI", "Guarachera «¡Azúcar Pura!»", "«Apenas entra al salón con tacón dorado y grita ¡Azúcar! hasta el más tieso mueve el lomo al son del timbal.»"),
    (83, "Cantinflas Mario Moreno", "Santa María la Redonda CDMX · Estirpe Mestiza Mexicana", "Kuchiuyas", "Chanchundia", "MARIO MORENO", "MIRO EN AMORO", "El Mimo «Ahí Está el Detalle»", "«Con el pantalón a media cadera te habla veinte minutos seguidos sin decir nada y te gana el juicio completo.»"),
    (84, "Gabriel García Márquez", "Aracataca · Estirpe Caribeña Colombiana", "Kuchiuyas", "Sudachonia", "GARCIA MARQUEZ", "MARCA GUIA REZQ", "Gabo «Mariposas Amarillas»", "«Funda Macondo entre lluvia y hielo para demostrar que cien años de soledad se curan con buena memoria.»"),
    (85, "Jorge Luis Borges", "Buenos Aires · Estirpe Rioplatense", "Por-Suinus", "Sudachonia", "JORGE LUIS BORGES", "GIRO BRUJOS GELES", "Bibliotecario «Laberinto de Espejos»", "«En una moneda chiquita del sótano te esconde el universo entero con tigres, dagas y biblioteca infinita.»"),
    (86, "Ernest Hemingway", "Oak Park / La Habana · Estirpe Norteamericana", "Jabanchos", "Puerculia del Norte", "HEMINGWAY", "HAY GIM NEW", "Papa «Mojito y Pez Espada»", "«Pelea tres días en mar abierto con el pez gigante y al volver al muelle pide otro daiquirí doble sin azúcar.»"),
    (87, "Nelson Mandela", "Mvezo · Estirpe Xhosa Sudafricana", "Jabanchos", "Jabanchonia", "NELSON MANDELA", "MANDA EL SOL NEN", "Madiba «Manda el Sol Nen»", "«Aguantó veintisiete inviernos tras la reja sin amargarse la sangre y salió entero a presidir la mesa.»"),
    (88, "Indira Gandhi", "Allahabad · Estirpe Indo-Cachemir", "Pukakuchis", "Kinolandonia", "INDIRA GANDHI", "DIGAN HIRI NDA", "Matriarca «Digan Hiri Nda»", "«Con el mechón de plata y sari sencillo aprieta el timón de seiscientos millones sin parpadear.»"),
    (89, "Reina Isabel II", "Londres Windsor · Estirpe Británica", "Por-Suinus", "Porkuchonia", "REINA ISABEL", "LABIA SIRENE", "Majestad «Labia Sirene»", "«Con cartera negra al brazo y sombrero pastel vio pasar quince primeros ministros sin soltar ni un suspiro.»"),
    (90, "Margaret Thatcher", "Grantham / Londres · Estirpe Británica", "Por-Suinus", "Porkuchonia", "THATCHER DAMA", "MARCHA TAD THE", "Dama «Esta Señora No Da Vuelta»", "«Cuando golpea el bolso sobre la mesa del gabinete hasta los ministros más bravos esconden la corbata.»"),
    (91, "John F. Kennedy", "Brookline / Washington · Estirpe Irlandesa-Americana", "Por-Suinus", "Puerculia del Norte", "JOHN KENNEDY", "HOY NEN DJ KEN", "JFK «Vamos a la Luna»", "«Con sonrisa de revista promete poner el cohete en la Luna antes de que termine la década.»"),
    (92, "Martin Luther King", "Atlanta · Estirpe Afroamericana", "Jabanchos", "Puerculia del Norte", "MARTIN LUTHER", "NUTRIR TAL HEM", "Reverendo «Tengo un Sueño»", "«Sin disparar una bala hace retumbar la campana desde la escalinata hasta que caen los letreros del corral.»"),
    (93, "Che Guevara Ernesto", "Rosario / Sierra · Estirpe Rioplatense", "Pukakuchis", "Sudachonia", "ERNESTO GUEVARA", "TRUENA VEGA EROS", "Boina «Truena Vega Eros»", "«Predica contra el mercado desde el monte y termina estampado en millones de camisetas vendidas en dólar.»"),
    (94, "Steve Jobs", "Cupertino · Estirpe Sirio-Norteamericana", "Por-Suinus", "Kuchitania", "STEVEN PAUL JOBS", "JOVEN SUBE PALTS", "Gurú «Cuello Negro y Manzana Mordida»", "«Le quita todos los botones al teléfono y te convence de hacer fila tres noches para pagarle la manzana mordida.»"),
    (95, "Satoshi Nakamoto", "Ciberespacio Global · Estirpe Criptográfica Anónima", "Kuchiuyas", "Kuchitania", "SATOSHI PORKAMOTO", "AMO PORTO KITOS HAS", "Profeta «Amo Porto Kitos Has»", "«Nadie le ha visto la cara completa, pero cada diez minutos te clava un bloque inmutable hasta el fondo de la cadena.»"),
    (96, "Elon Reeve Musk", "Pretoria / Texas · Estirpe Sudafricana-Americana", "Kuchiuyas", "Kuchitania", "ELON REEVE MUSK", "EL REO VENUS KME", "Ingeniero «El Reo Venus Kme»", "«El desvelado espacial que te estaciona el cohete vertical de reversa justo en los brazos de la torre.»"),
    (97, "Donald John Trump", "Queens Nueva York · Estirpe Germano-Escocesa Americana", "Por-Suinus", "Puerculia del Norte", "DONALD JOHN TRUMP", "DON JAMUN TROL PHD", "Magnate «Don Jamún Trol PhD»", "«El del copete dorado que promete levantar un muro altísimo y jurar en horario estelar que el vecino paga la mezcla.»"),
    (98, "Vladimir Putin", "Leningrado · Estirpe Eslava Rusa", "Dijous / Dujminios", "Chunchunolia", "VLADIMIR PUTIN", "MI VIRIL PANTUD", "Lord Putadom «Mi Viril Pantud»", "«Te invita té caliente en mesa de seis metros y en pleno enero te cierra la válvula del ducto.»"),
    (99, "Xi Jinping", "Pekín · Estirpe Han Oriental", "Pukakuchis", "Kinolandonia", "XI JINPING", "PING JIN XI", "Gran Timonel «Ping Jin Xi»", "«Con sonrisa tranquila te clona la fábrica entera en tres turnos y te manda el contenedor con envío gratis.»"),
    (100, "Javier Gerardo Milei", "Buenos Aires · Estirpe Ítalo-Rioplatense", "Por-Suinus", "Sudachonia", "JAVIER GERARDO MILEI", "MI VIEJA REGIDORA LER", "El León «Mi Vieja Regidora Ler»", "«¡Viva la libertad! Prende la motosierra eléctrica en La menor y te recorta el chiquero estatal hasta los cimientos.»"),
]


def build_codex() -> list[dict]:
    assert len(RAW_100) == 100, f"Expected 100 items, got {len(RAW_100)}"
    records = []
    for idx, hist, lineage, race, cont, src, ana, alias, albur in RAW_100:
        n_src, n_ana = norm(src), norm(ana)
        if Counter(n_src) != Counter(n_ana):
            diff1 = Counter(n_src) - Counter(n_ana)
            diff2 = Counter(n_ana) - Counter(n_src)
            raise ValueError(f"Item #{idx} ({hist}) anagram mismatch: {src} vs {ana} | +{diff1} / -{diff2}")
        prompt_35mm = (
            f"35mm anamorphic live-action portrait (@flow-kuchiuyas-studio) of anthropomorphic Kuchiuya {alias} "
            f"(analog of {hist}, {lineage}): upright human body, realistic human skin texture and pores matching "
            f"their human ethnic lineage, expressive human eyes, human hair, seamlessly fused with a realistic "
            f"porcine snout and backlit porcine ears, five-fingered human hands, period attire of {cont}, "
            f"Baroque gold (#F2B84B) rim light and deep obsidian (#0B080D) chiaroscuro, zero text."
        )
        records.append({
            "rank": idx,
            "code": f"KUCHIUYA-HIST-{idx:03d}",
            "historical_figure": hist,
            "human_lineage_era": lineage,
            "kuchiuya_race": race,
            "continent_ariplanteater": cont,
            "anagram_source": src,
            "exact_anagram": ana,
            "letter_count": len(n_src),
            "anagram_verified_math": True,
            "kuchiuya_double_meaning_name": alias,
            "mexican_albur": albur,
            "visual_canon": "Piel humana + ojos humanos + estirpe racial humana + hocico y orejas de cerdo (35mm @flow-kuchiuyas-studio)",
            "flow_prompt_35mm": prompt_35mm,
        })
    return records


def write_outputs(records: list[dict]) -> None:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    rows = "\n".join(
        f"| `{r['rank']:03d}` | **{r['historical_figure']}** ({r['human_lineage_era']}) | `{r['kuchiuya_race']}` · *{r['continent_ariplanteater']}* | `{r['anagram_source']}` -> **`{r['exact_anagram']}`** (`{r['letter_count']}` letras) | **{r['kuchiuya_double_meaning_name']}** | {r['mexican_albur']} |"
        for r in records
    )
    md = f"""# 🏛️ CÓDICE MAESTRO DE LOS 100 PERSONAJES HISTÓRICOS EN VERSIÓN KUCHIUYA (`100/100` ANAGRAMAS EXACTOS)
**Estilo Gráfico Unificado:** `@flow-kuchiuyas-studio` — Cerdos humanoides antropomórficos realistas (`35mm`) con **piel humana, ojos humanos, cabello humano y estirpes raciales humanas** fusionados orgánicamente con **hocico y orejas de cerdo**.  
**Verificación Matemática:** `100 / 100` anagramas exactos letra por letra (`$0.00` API) + Albur Mexicano fino no explícito (Principio No-Ofensivo de Ariplantéater).

| # | Figura Histórica & Estirpe Racial Humana | Raza & Continente Ariplantéater | Anagrama Matemático Verificado | Nombre Kuchiuya (Doble Sentido) | Albur Mexicano Fino / Picaresca |
| :---: | :--- | :--- | :--- | :--- | :--- |
{rows}
"""
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"OK: {len(records)} personajes verificados matematicamente -> {OUT_JSON.name} & {OUT_MD.name}")


if __name__ == "__main__":
    recs = build_codex()
    write_outputs(recs)
