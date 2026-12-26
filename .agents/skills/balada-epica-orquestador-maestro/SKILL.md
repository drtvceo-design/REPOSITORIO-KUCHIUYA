---
name: balada-epica-orquestador-maestro
description: Orquestador maestro que unifica los 6 skills modulares de una balada sinfonica Traditional Pop, Big Band y Anthemic Show Tune (chanson dramatica) en 4/4 a 72-76 BPM. Usar cuando el usuario pida componer el tema completo compas por compas, coordinar todas sus partes desde el inicio grave hasta la modulacion heroica o generar el prompt maestro de direccion musical.
---

Coordina de principio a fin la arquitectura completa (48 compases en Doble Ola, groove en 3 fases, armonia cromatica, intercambio modal, modulacion ascendente y lirica de victoria) integrando los skills especificos de cada seccion.

## Cuando Usar
- Al elaborar una balada sinfonica completa estilo Orchestral Pop Standard / Symphonic Big Band Ballad de corte epico-cinematografico.
- Al ensamblar en secuencia coherente los skills de apertura, walking ballad, primer estribillo, repliegue con riser, climax modulado y lirica de triunfo.
- Al redactar la direccion musical tecnica lista para motores de generacion de audio o partitura guia de arreglo orquestal.

## Secuencia Maestra de Orquestacion (48 Compases, 74 BPM, 4/4)
- Trazado Lirico Transversal (`balada-epica-lirica-triunfo`): Definir primero la letra completa con entradas en anacrusa, arco de derrotas convertidas en victorias, consonantes percusivas y vocales abiertas (A, O, E) en todas las cumbres melodicas.
- Fase 1 - Apertura y Estrofa I (`balada-epica-apertura-recitativo`, cc. 1-10):
  - Tonalidad de Re Mayor (D), dinamica p, pulso suspendido (colla voce) con guitarra limpia arpegiada y chelos graves sin bateria.
  - Armonia: Line cliche D -> Dmaj7 -> D7 -> B7 -> Em -> A7 -> D.
  - Voz: Crooning grave en pecho con saltos en abanico de 6ta mayor (A2 -> F#3) y 6ta menor (B2 -> G3).
- Fase 2 - Estrofa II (`balada-epica-estrofa-walking`, cc. 11-18):
  - Dinamica mp, activacion del Walking Ballad (contrabajo en negras, cross-stick en 2 y 4, hi-hat en swing lento laid-back).
  - Armonia: Dominante secundaria D7 -> G seguida de intercambio modal nostalgico Gm6 -> D/A -> A7 -> D.
  - Voz: Salto directo de octava (A2 -> A3) proyectando autoridad.
- Cresta de la Ola 1 - Primer Estribillo (`balada-epica-estribillo-ola1`, cc. 19-26):
  - Dinamica f, entrada de trombones, trompas y cuerdas altas.
  - Armonia: Transito por relativos menores D -> D7 -> G -> F#m7 -> Bm7 -> Em7 -> A7 -> D.
  - Voz: Primer belting dramatico (B3 -> D4 -> E4) con legato continuo.
- Valle de Tension y Rampa (`balada-epica-repliegue-riser`, cc. 27-34):
  - Caida subita a subito mp con cuerdas pulsantes en D -> Dmaj7 -> D7 -> B7.
  - Mitad de seccion (cc. 31-34): Orchestral riser con redoble de timbales, ascenso cromatico de metales y dominante pivote F#m7/B -> B7(b9) (o Bb7(b9) para +1 semitono).
- Ola 2 - Climax Heroico y Coda (`balada-epica-climax-coda`, cc. 35-48):
  - Modulacion directa +2 semitonos a Mi Mayor (E), dinamica ff, Marcha Triunfal con bateria abierta (snare rolls, platillos, timbales de concierto), brass punches de trompetas y trombones, y contramelodias de violines a contratiempo.
  - Voz y cierre: Belting al limite de baritenor (E4 -> F#4 -> G#4), cadencia rota de reafirmacion (C#m7 -> Am6 -> E/B -> B7 -> E) y allargando majestuoso final.

## Plantilla de Prompt Tecnico para Motores de Audio
Generar siempre un bloque compacto que especifique: 4/4 at 74 BPM (Andante maestoso), Symphonic Big Band Ballad / Anthemic Show Tune / French dramatic chanson, male dramatic baritone to heroic tenor (A2 to F#4/G#4), anacrusis & conversational rubato, line cliche (I-Imaj7-I7-V7/ii) + modal mixture (IV to iv6) + whole-tone upward modulation, y las 3 fases de groove en doble ola (clean guitar & low strings colla voce -> walking upright bass & cross-stick -> subito mp pulsing strings & timpani riser -> fortissimo symphonic big band tutti with allargando finale).

## Errores a Evitar
- No aplanar la curva dinamica dejando bateria pesada o metales brillantes desde el inicio.
- No desacoplar la letra de la armonia: el giro reflexivo-nostalgico debe coincidir siempre con el acorde iv6 y la sentencia maxima de victoria con la modulacion final.
