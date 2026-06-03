# Tiempo de vida de portadores de carga — análisis de fotoconductividad

Análisis de **49 fotografías** de la pantalla de un osciloscopio (Tektronix TDS 2024)
y de un nanovoltímetro Keithley 2182A, tomadas durante un experimento de
**decaimiento fotoconductivo** (*photoconductive decay*) sobre una **celda solar de
silicio**, para medir el **tiempo de vida de los portadores minoritarios** `τₚ` en
función de la temperatura.

No había datos numéricos: toda la información se **extrajo de las imágenes** mediante
visión por computadora.

## El experimento (según los audios y la diapositiva de referencia)

Un láser ilumina la celda; un **ventilador (chopper mecánico)** conectado a un
generador interrumpe el haz a ~**70 Hz**. Cada pulso de luz genera pares
electrón–hueco que bajan la resistencia de la celda y suben el voltaje de salida
`vₒ = V₁ + ΔV`. Cuando el chopper bloquea la luz, los portadores se recombinan y la
señal decae:

```
vₒ(t) = V₁ + ΔV · exp(−t / τₚ)
```

El **flanco de bajada** de cada traza es ese decaimiento; su constante de tiempo es el
tiempo de vida del portador. El osciloscopio estaba en **250 µs/div**, **1.00 V/div**,
con la celda enfriada y calentándose lentamente (de −50 °C a −26.5 °C).

---

## Resultados principales

| Magnitud | Valor |
|---|---|
| Temperaturas (Keithley) | **−49.99 °C → −26.51 °C** (223.2 → 246.6 K), calentamiento monótono a ~1.19 °C/min |
| Calibración temporal | 250 µs/div ⇒ **~4.0 µs/px** (validada por autocorrelación de la retícula) |
| Tiempo de vida `τ` (cuerpo exponencial) | **245 – 384 µs**, mediana **319 µs** |
| "Hombro" del chopper | **162 ± 9 µs**, *independiente de la temperatura* |
| Correlación `τ` vs temperatura | r = 0.60 |
| Correlación `τ` vs **nivel de inyección** (amplitud) | **r = 0.91** |

### 1. Por qué la gráfica "no decae como debería" ✅ (tu pregunta)

El decaimiento medido **no es una exponencial pura**: tiene un **hombro redondeado**
arriba (forma sigmoidal). La pendiente máxima no está al inicio del flanco —como exige
`exp(−t/τ)`— sino **a la mitad** de la caída.

**Causa:** la luz **no se apaga instantáneamente**. El borde del aspa del ventilador
cruza el spot del láser en un tiempo finito, así que la iluminación baja como una rampa.
La señal medida es la **convolución** del decaimiento exponencial real con ese apagado
óptico finito. → ver `figures/decay_anatomy.png`.

**Prueba contundente:** el ancho del hombro es **162 ± 9 µs en TODAS las imágenes**, de
−50 °C a −26 °C (`figures/controls.png`). Un chopper mecánico **no puede depender de la
temperatura de la muestra**; que ese ancho sea constante mientras `τ` cambia demuestra
que el hombro es un **artefacto instrumental** (la "sensibilidad de los aparatos" que
intuías) y no parte de la física de recombinación. El `τ` real se recupera del
**cuerpo/cola exponencial** posterior al hombro.

### 2. El verdadero motor de τ aquí es el nivel de inyección, no la temperatura ⚠️

`τ` correlaciona mucho más con la **amplitud de la fotoseñal** (∝ densidad de
portadores inyectados) que con la temperatura: **r = 0.91 vs 0.60**
(`figures/tau_vs_T.png`). El conjunto se separa en dos regímenes con un **salto en
idx 15 (~11:51)** donde la amplitud *y* `τ` suben a la vez — señal de un **cambio de
montaje/potencia del láser** a media sesión:

| Régimen | Imágenes | T media | Amplitud | τ |
|---|---|---|---|---|
| A (baja inyección) | 0–14 | 227 K | 4.18 V | **260 ± 9 µs** |
| B (alta inyección) | 15–48 | 239 K | 4.35 V | **335 ± 18 µs** |

En silicio el tiempo de vida SRH **depende del nivel de inyección** (más inyección ⇒
trampas saturadas ⇒ τ mayor). Como la inyección cambió durante la corrida y co-varía
con la temperatura, **la dependencia τ(T) no se puede aislar limpiamente con estos
datos**. Por eso un único ajuste de Arrhenius es pobre (Eₐ ≈ −54 meV, R² = 0.41) y **no
es interpretable**.

**Recomendación experimental:** para una curva τ(T) limpia hay que (a) **mantener la
inyección constante** (potencia/enfoque del láser fijos y monitoreados), y (b) usar un
chopper más rápido (rueda con más aspas, o AOM) para que el apagado óptico ≪ τ y el
hombro desaparezca.

---

## Informe

`report/report.pdf` — informe completo en Typst (con figuras y bibliografía citada).
Fuente: `report/report.typ` + `report/refs.bib`. Recompilar:

```bash
typst compile --root . report/report.typ report/report.pdf
```

## Figuras

- `figures/decay_anatomy.png` — anatomía de una traza: meseta, hombro del chopper, cuerpo exponencial.
- `figures/tau_vs_T.png` — τ vs T (dos regímenes) y τ vs inyección (r = 0.91).
- `figures/controls.png` — hombro constante (162 µs), amplitud y R² vs T.
- `figures/overlay_decays.png` — las 49 decaídas normalizadas, coloreadas por T.
- `figures/fit_diag.png` — verificación de ajustes (lineal + semilog).
- `figures/verification/` — trazas extraídas (puntos rojos) superpuestas sobre la pantalla real.

## Datos

- `data/temperatures.csv` — índice, archivo, hora, T (°C) leída del Keithley.
- `data/lifetimes.csv` — τ, R², τ (NLS), ancho del hombro, amplitud, T, por imagen.
- `data/traces/NN.npz` — curva (t_us, volts) extraída de cada imagen.

## Pipeline (reproducible)

```bash
unzip "Tiempo de vida que salió bien.zip" -d /tmp/tiempo_vida   # imágenes a /tmp
uv run scripts/crop_keithley.py     # recorta el display del Keithley (lectura visual de T)
uv run scripts/extract_trace.py     # detecta pantalla -> rectifica -> calibra -> extrae traza
uv run scripts/fit_decay.py         # ajusta el cuerpo exponencial -> τ  (data/lifetimes.csv)
uv run scripts/analyze.py           # figuras de τ(T), inyección y controles
uv run scripts/overlay_decays.py    # overlay de las 49 decaídas
uv run scripts/fig_anatomy.py       # figura anotada del decaimiento
```

### Cómo se extrajeron los números de las fotos
1. **Temperatura:** se recorta el VFD cian del Keithley y se lee el valor (validado:
   secuencia perfectamente monótona, pasos de ~0.49 °C, 0 reversiones).
2. **Traza:** se segmenta la pantalla azul, se hallan sus 4 esquinas (envolvente convexa)
   y se **rectifica la perspectiva** a 800×600; la retícula da ~62.5 px/div
   (= 25 px/div nativos × 2.5), confirmando 250 µs/div. Se sigue la traza color crema
   columna a columna (con seguimiento por continuidad para la cola tenue).
3. **τ:** ajuste log-lineal de `ln[(V−V₁)/S]` en el cuerpo (u ∈ [0.10, 0.70]), inmune a
   la longitud de la meseta y al hombro del chopper. R² típico 0.98–0.99.

> Verificación visual de la extracción en `figures/verification/` (los puntos rojos caen
> exactamente sobre la traza del osciloscopio).
