#set page(paper: "a4", margin: (x: 2.0cm, top: 2.0cm, bottom: 1.8cm),
  numbering: "1", footer: context [
    #set text(size: 8pt, fill: rgb("#9aa3b0"))
    #h(1fr) Photoconductive-decay lifetime analysis · #counter(page).display()
  ])
#set text(font: "Libertinus Serif", size: 10.5pt, lang: "es")
#set par(justify: true, leading: 0.66em, spacing: 0.95em)
#set heading(numbering: "1.1")
#show heading: set text(font: "Inter 18pt", fill: rgb("#1d2433"))
#show heading.where(level: 1): it => block(above: 1.25em, below: 0.7em,
  text(size: 12.5pt, weight: "bold")[#counter(heading).display() #h(0.4em) #it.body])
#show heading.where(level: 2): set text(size: 10.8pt, weight: "semibold")
#show link: set text(fill: rgb("#1b6ca8"))
#show cite: set text(fill: rgb("#1b6ca8"))

// ---------- title block ----------
#block(width: 100%)[
  #text(font: "Inter 18pt", size: 20pt, weight: "bold", fill: rgb("#1d2433"),
    hyphenate: false)[
    Tiempo de vida de los portadores de carga en silicio]
  #v(-0.3em)
  #text(font: "Inter 18pt", size: 12.5pt, fill: rgb("#5b6472"))[
    Medición por decaimiento fotoconductivo y su dependencia con la temperatura
    y el nivel de inyección]
  #v(0.6em)
  #text(size: 9.5pt, fill: rgb("#5b6472"))[
    Análisis de 49 fotografías de osciloscopio · celda solar de silicio ·
    datos del 2026-05-26 · informe del 2026-06-02]
]
#line(length: 100%, stroke: 0.6pt + rgb("#c9cfd8"))
#v(0.2em)

// ---------- abstract ----------
#block(fill: rgb("#f4f6f8"), inset: 11pt, radius: 4pt, width: 100%)[
  #text(font: "Inter 18pt", size: 9.5pt, weight: "semibold", fill: rgb("#1d2433"))[Resumen]
  #v(0.2em)
  #text(size: 9.6pt)[
  Se midió el tiempo de vida de los portadores minoritarios $tau$ en una celda
  solar de silicio mediante la técnica de #emph[decaimiento fotoconductivo], usando
  un láser modulado por un chopper mecánico (ventilador, $approx 70$ Hz). El único
  registro disponible eran 49 fotografías de la pantalla de un osciloscopio Tektronix
  TDS 2024 y de un nanovoltímetro Keithley 2182A; toda la información cuantitativa se
  recuperó de las imágenes mediante visión por computadora (rectificación de
  perspectiva, calibración por la retícula y extracción de la traza). Se obtiene
  $tau approx 245$–$384 mu"s"$ (mediana $319 mu"s"$) en el rango $223$–$247$ K. El
  flanco de bajada no es una exponencial pura sino que presenta un #emph[hombro]
  redondeado de $162 plus.minus 9 mu"s"$, constante en todo el rango de temperatura:
  se identifica como el apagado óptico finito del chopper, no como parte de la
  recombinación. Además, $tau$ correla mucho más con el nivel de inyección
  ($r = 0.91$) que con la temperatura ($r = 0.60$), lo que indica que la
  dependencia $tau(T)$ está dominada/confundida por un cambio de inyección a mitad
  de la sesión.]
]

= Introducción

El tiempo de vida de los portadores minoritarios, $tau$, es el intervalo medio entre
la generación y la recombinación de un portador en exceso, y es uno de los parámetros
que mejor refleja la calidad electrónica y la densidad de defectos de un
semiconductor @shockley1952 @hall1952. En estado estacionario, la recombinación
asistida por trampas (Shockley–Read–Hall, SRH) a través de un nivel profundo $E_t$
controla $tau$ y depende tanto de la temperatura como del nivel de inyección
@shockley1952 @macdonald2003.

La técnica de #emph[decaimiento fotoconductivo] (photoconductive decay, PCD) mide
$tau$ de forma directa: un pulso de luz genera pares electrón–hueco que aumentan la
conductividad de la muestra; al cesar la iluminación, el exceso de portadores se
recombina y la fotoconductividad —y con ella el voltaje medido— decae como
$ v_o(t) = V_1 + Delta V exp(-t\/tau_p). $
El método se usa desde los años 50 y está normalizado @ire1961 @astmF28. Su hipótesis
central es que la excitación se retira de forma #emph[rápida] comparada con $tau$, de
modo que el decaimiento observado sea el de la recombinación y no el del apagado de la
fuente @ire1961. Como se verá, esa hipótesis es precisamente la que el montaje con
chopper mecánico no cumple del todo, y explica por qué la curva "no decae como
debería".

= Montaje experimental

Una celda solar de silicio se iluminó con un láser cuyo haz era interrumpido por un
ventilador (chopper mecánico) accionado por un generador de frecuencia, a una
frecuencia medida de $approx 70.4$ Hz (estable en todas las imágenes). El voltaje
proporcional a la fotoconductividad se observó en el canal 1 de un osciloscopio
Tektronix TDS 2024 (#text(fill: rgb("#5b6472"))[$250 mu"s"\/"div"$, $1.00$ V/div]), y
la temperatura de la muestra se leyó con un termopar en un nanovoltímetro Keithley
2182A. La muestra se enfrió y se dejó calentar lentamente, registrando una imagen del
par osciloscopio + termómetro cada $approx 25$ s durante $approx 20$ min.

= Extracción de datos a partir de las imágenes

No existían datos numéricos. Se construyó una tubería de visión por computadora
(Python + OpenCV) verificada visualmente sobre cada imagen:

#set enum(numbering: "1.")
+ #strong[Temperatura.] Se segmentó el #emph[display] VFD cian del Keithley y se leyó
  el valor de cada imagen. La secuencia resultante es monótona (pasos de
  $approx 0.49$ °C, sin reversiones), lo que valida la lectura.
+ #strong[Traza.] Se segmentó la pantalla azul del osciloscopio, se hallaron sus
  cuatro esquinas (envolvente convexa) y se #emph[rectificó la perspectiva] a una
  retícula canónica. La autocorrelación de la cuadrícula da $approx 62.5$ px/div
  ($= 25$ px/div nativos $times 2.5$), confirmando la base de tiempo de
  $250 mu"s"\/"div"$. La traza color crema se siguió columna a columna.
+ #strong[Ajuste.] Tomando $u = (V - V_1)\/Delta V$, se ajustó $ln u$ frente a $t$ en
  el cuerpo del decaimiento ($u in [0.10, 0.70]$), región inmune a la longitud de la
  meseta y al hombro del chopper. El $R^2$ típico es $0.98$–$0.99$.

#figure(
  image("../figures/decay_anatomy.png", width: 92%),
  caption: [Anatomía de una traza (idx 24, $-38.0$ °C). La meseta corresponde a la
    luz encendida ($V_1 + Delta V$); el #emph[hombro] sombreado es el apagado óptico
    finito del chopper; el cuerpo exponencial (rojo) da $tau$. La curva ideal con
    apagado instantáneo (línea discontinua) no presentaría hombro.],
) <fig:anatomy>

= Resultados

== Temperaturas y tiempos de vida

Las 49 imágenes cubren $-49.99$ °C a $-26.51$ °C ($223.2$–$246.6$ K), con
calentamiento monótono a $approx 1.19$ °C/min. El tiempo de vida extraído está en el
rango $245$–$384 mu"s"$ (mediana $319 mu"s"$), valores típicos de una celda de
silicio cristalino limitada por recombinación SRH.

== El decaimiento no es exponencial puro: el hombro del chopper

El flanco de bajada es #emph[sigmoidal]: la pendiente máxima no está al inicio del
flanco —como exigiría $exp(-t\/tau)$— sino hacia la mitad de la caída
(@fig:anatomy). La señal medida es la #emph[convolución] de la recombinación
exponencial real con el apagado óptico finito: el borde del aspa del ventilador cruza
el spot del láser en un tiempo no nulo, de modo que la iluminación baja como una
rampa en lugar de un escalón. Esta es exactamente la situación que la norma PCD
advierte que debe evitarse @ire1961.

La prueba es directa (@fig:controls, izquierda): el ancho del hombro es
$162 plus.minus 9 mu"s"$ y permanece #strong[constante en todo el rango de
temperatura]. Un chopper mecánico no puede depender de la temperatura de la muestra;
que ese ancho sea plano mientras $tau$ varía demuestra que el hombro es un artefacto
instrumental y no parte de la física de recombinación. El $tau$ real se recupera del
cuerpo/cola exponencial posterior al hombro.

#figure(
  image("../figures/controls.png", width: 100%),
  caption: [Controles. Izquierda: el hombro es constante ($162 plus.minus 9 mu"s"$),
    es decir, mecánico y no térmico. Centro: la amplitud de la fotoseñal
    ($prop$ inyección) da un salto en idx 15 (cambio de montaje). Derecha: calidad
    del ajuste exponencial ($R^2 > 0.95$ salvo casos aislados).],
) <fig:controls>

== El motor de $tau$ es la inyección, no la temperatura

El conjunto se separa en dos regímenes con un salto simultáneo de $tau$ #emph[y] de la
amplitud de la fotoseñal en idx 15 ($approx$ 11:51), señal de un cambio de
potencia/enfoque del láser a mitad de sesión (@fig:tau, @fig:controls centro):

#align(center)[#table(
  columns: 5, align: (left, center, center, center, center), stroke: none,
  inset: (x: 9pt, y: 4pt),
  table.hline(stroke: 0.7pt + rgb("#c9cfd8")),
  text(font: "Inter 18pt", weight: "semibold")[Régimen],
  text(font: "Inter 18pt", weight: "semibold")[Imágenes],
  text(font: "Inter 18pt", weight: "semibold")[$T$ media],
  text(font: "Inter 18pt", weight: "semibold")[Amplitud],
  text(font: "Inter 18pt", weight: "semibold")[$tau$],
  table.hline(stroke: 0.5pt + rgb("#e8ebef")),
  [A · baja inyección], [0–14], [227 K], [4.18 V], [$260 plus.minus 9 mu"s"$],
  [B · alta inyección], [15–48], [239 K], [4.35 V], [$335 plus.minus 18 mu"s"$],
  table.hline(stroke: 0.7pt + rgb("#c9cfd8")),
)]

El coeficiente de correlación de $tau$ con la amplitud (inyección) es $r = 0.91$,
frente a $r = 0.60$ con la temperatura. En el plano $tau$–amplitud (@fig:tau, derecha)
ambos regímenes caen sobre una misma tendencia creciente: $tau$ aumenta con el nivel
de inyección, comportamiento característico de la estadística SRH cuando las trampas
se saturan a alta inyección @macdonald2003 @rein2002.

#figure(
  image("../figures/tau_vs_T.png", width: 100%),
  caption: [Izquierda: $tau$ frente a temperatura, separado por régimen; en gris, el
    hombro constante del chopper. Derecha: $tau$ frente a la amplitud de la fotoseñal
    ($prop$ inyección); ambos regímenes siguen una única tendencia ($r = 0.91$).],
) <fig:tau>

La @fig:overlay confirma que la transición de $tau$ es #emph[continua] (las curvas
frías decaen más rápido que las cálidas de forma gradual), no un salto discreto: el
escalón en idx 15 proviene del cambio de inyección, superpuesto a una variación suave.

#figure(
  image("../figures/overlay_decays.png", width: 100%),
  caption: [Las 49 decaídas normalizadas y alineadas en el inicio del hombro. En
    semilog el cuerpo exponencial es una recta; la pendiente (es decir $1\/tau$) varía
    de forma continua con la temperatura.],
) <fig:overlay>

= Discusión

El resultado físico central es doble. Primero, la forma "anómala" del decaimiento que
motivó este análisis tiene una causa instrumental clara: el chopper mecánico introduce
un apagado óptico finito de $approx 160 mu"s"$ que se convoluciona con la
recombinación y redondea la parte superior del flanco. Mientras ese tiempo de apagado
sea comparable a $tau$, la curva no será una exponencial simple; aun así, el $tau$
correcto se obtiene del cuerpo/cola, posterior al hombro.

Segundo, el experimento, tal como está registrado, #emph[no] permite aislar
limpiamente $tau(T)$, porque el nivel de inyección cambió durante la corrida y
co-varía con la temperatura. La dependencia con la inyección es esperable: en la
estadística SRH el tiempo de vida transita del régimen de baja a alta inyección y
crece al saturarse las trampas @shockley1952 @macdonald2003. La caracterización
adecuada de un defecto requiere variar temperatura #emph[e] inyección de forma
#emph[independiente y controlada] —la espectroscopía de tiempos de vida dependiente de
temperatura e inyección (TIDLS)— de la que se extraen la energía del nivel $E_t$ y el
cociente de secciones de captura @rein2002 @rein2003 @rein2005. Por la misma razón, un
único ajuste de Arrhenius sobre estos datos es pobre ($R^2 = 0.41$) y no es
interpretable como una energía de activación.

#block(fill: rgb("#fbf4ee"), inset: 10pt, radius: 4pt, width: 100%)[
  #text(font: "Inter 18pt", size: 9.5pt, weight: "semibold", fill: rgb("#b9651c"))[
    Recomendaciones para una curva $tau(T)$ limpia]
  #v(0.1em)
  #set list(spacing: 0.5em)
  #text(size: 9.6pt)[
  - Mantener la #strong[potencia y el enfoque del láser fijos] y monitoreados, para
    fijar el nivel de inyección a lo largo de todo el barrido de temperatura.
  - Usar un #strong[chopper más rápido] (rueda con más aspas, o un modulador
    acusto-óptico) de modo que el apagado óptico $<< tau$ y el hombro desaparezca.
  - Esperar el #strong[equilibrio térmico] en cada punto y registrar $tau$ a un nivel
    de inyección fijo, idealmente variando además la inyección para un análisis TIDLS.]
]

= Conclusiones

Se recuperó por completo, a partir únicamente de fotografías, un conjunto de
decaimiento fotoconductivo: temperaturas ($-50$ a $-26.5$ °C) y 49 trazas calibradas.
El tiempo de vida de los portadores minoritarios de la celda de silicio es
$tau approx 245$–$384 mu"s"$ (mediana $319 mu"s"$). La curva no decae como una
exponencial ideal porque el chopper mecánico tiene un apagado óptico finito de
$162 plus.minus 9 mu"s"$ (constante con $T$, luego instrumental). Finalmente, en estos
datos $tau$ está gobernado principalmente por el nivel de inyección ($r = 0.91$), que
cambió durante la sesión, por lo que la dependencia con la temperatura no puede
separarse sin controlar la inyección.

#v(0.5em)
#line(length: 100%, stroke: 0.6pt + rgb("#c9cfd8"))
#text(size: 8.5pt, fill: rgb("#9aa3b0"))[
  Datos, figuras y código de la tubería de extracción y ajuste: ver `README.md` y
  `scripts/` del repositorio. Verificación visual de la extracción de trazas en
  `figures/verification/`.]

#bibliography("refs.bib", style: "american-physics-society", title: "Referencias")
