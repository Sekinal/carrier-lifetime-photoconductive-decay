<h1 align="center">Tiempo de vida de los portadores de carga en silicio</h1>

<p align="center">
  <b>Medición por decaimiento fotoconductivo</b> y su dependencia con la temperatura
  y el nivel de inyección.<br>
  <i>Análisis de 49 fotografías de osciloscopio · celda solar de silicio.</i>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-uv-3776AB?logo=python&logoColor=white">
  <img alt="OpenCV" src="https://img.shields.io/badge/CV-OpenCV-5C3EE8?logo=opencv&logoColor=white">
  <img alt="polars" src="https://img.shields.io/badge/data-polars-CD792C">
  <img alt="Typst" src="https://img.shields.io/badge/report-Typst-239DAD">
</p>

---

No había datos numéricos: **el único registro eran 49 fotos** de la pantalla de un
osciloscopio **Tektronix TDS 2024** y de un nanovoltímetro **Keithley 2182A**. Toda la
información cuantitativa —temperatura y curvas de decaimiento— se **recuperó de las
imágenes mediante visión por computadora** y luego se ajustó para obtener el tiempo de
vida de los portadores minoritarios `τ`.

> [!NOTE]
> A lo largo del repo, **`idx`** = el número de índice de cada foto (0–48), en orden
> cronológico. La tabla completa `idx → archivo → hora → T` está en
> [`data/temperatures.csv`](data/temperatures.csv).

## 🔬 El experimento

Un láser ilumina la celda de silicio; un **ventilador (chopper mecánico)** conectado a
un generador interrumpe el haz a ~**70 Hz**. Cada pulso de luz genera pares
electrón–hueco que bajan la resistencia de la celda y suben el voltaje de salida
`vₒ = V₁ + ΔV`. Cuando el chopper bloquea la luz, los portadores se recombinan y la
fotoconductividad decae:

$$v_o(t) = V_1 + \Delta V \cdot e^{-t/\tau_p}$$

El **flanco de bajada** de cada traza es ese decaimiento, y su constante de tiempo `τₚ`
es el tiempo de vida del portador. El osciloscopio estaba en **250 µs/div** y
**1.00 V/div**, con la celda enfriada y calentándose lentamente de −50 °C a −26.5 °C.

## 📊 Resultados principales

| Magnitud | Valor |
|---|---|
| Temperaturas (Keithley) | **−49.99 → −26.51 °C** (223.2 → 246.6 K), calentamiento monótono a ~1.19 °C/min |
| Calibración temporal | 250 µs/div ⇒ **~4.0 µs/px** (validada por autocorrelación de la retícula) |
| **Tiempo de vida `τ`** | **245 – 384 µs**, mediana **319 µs** |
| "Hombro" del chopper | **162 ± 9 µs**, *independiente de la temperatura* |
| Correlación `τ` vs temperatura | r = 0.60 |
| Correlación `τ` vs **nivel de inyección** | **r = 0.91** |

<p align="center"><img src="figures/tau_vs_T.png" width="90%"></p>
<p align="center"><i>El tiempo de vida lo fija la inyección, no la temperatura: ambos
regímenes caen sobre una única tendencia τ–inyección (r = 0.91).</i></p>

## ❓ ¿Por qué la gráfica "no decae como debería"?

El decaimiento medido **no es una exponencial pura**: tiene un **hombro redondeado**
arriba (forma sigmoidal). La pendiente máxima no está al inicio del flanco —como
exigiría `exp(−t/τ)`— sino **a la mitad** de la caída.

<p align="center"><img src="figures/decay_anatomy.png" width="78%"></p>

**Causa:** la luz **no se apaga instantáneamente**. El borde del aspa del ventilador
cruza el spot del láser en un tiempo finito, así que la iluminación baja como una
**rampa** en lugar de un escalón. La señal medida es la **convolución** del
decaimiento exponencial real con ese apagado óptico finito.

> [!IMPORTANT]
> **Prueba contundente:** el ancho del hombro es **162 ± 9 µs en TODAS las imágenes**,
> de −50 °C a −26 °C. Un chopper mecánico **no puede depender de la temperatura de la
> muestra**; que ese ancho sea constante mientras `τ` cambia demuestra que el hombro es
> un **artefacto instrumental** (la "sensibilidad de los aparatos") y no parte de la
> física de recombinación. El `τ` real se recupera del **cuerpo exponencial** posterior
> al hombro.

<p align="center"><img src="figures/controls.png" width="100%"></p>
<p align="center"><i>Izq.: el hombro es plano → mecánico, no térmico. Centro: la
amplitud da un salto en idx 15 (cambio de montaje). Der.: el ajuste exponencial es
bueno (R² &gt; 0.95).</i></p>

## ⚠️ El verdadero motor de τ aquí es la inyección, no la temperatura

`τ` correlaciona mucho más con la **amplitud de la fotoseñal** (∝ densidad de
portadores inyectados) que con la temperatura: **r = 0.91 vs 0.60**. El conjunto se
separa en dos regímenes, con un **salto simultáneo de `τ` y de la amplitud en idx 15
(~11:51)** — señal de un **cambio de potencia/enfoque del láser** a media sesión:

| Régimen | Imágenes | T media | Amplitud | τ |
|---|---|---|---|---|
| A · baja inyección | 0–14 | 227 K | 4.18 V | **260 ± 9 µs** |
| B · alta inyección | 15–48 | 239 K | 4.35 V | **335 ± 18 µs** |

<p align="center"><img src="figures/overlay_decays.png" width="100%"></p>
<p align="center"><i>Las 49 decaídas normalizadas y alineadas: la transición de τ es
<b>continua</b> (frío decae más rápido que cálido), no un salto discreto.</i></p>

En silicio el tiempo de vida SRH **depende del nivel de inyección** (más inyección ⇒
trampas saturadas ⇒ τ mayor). Como la inyección cambió durante la corrida y co-varía
con la temperatura, **la dependencia τ(T) no se puede aislar limpiamente con estos
datos**. Por eso un único ajuste de Arrhenius es pobre (Eₐ ≈ −54 meV, R² = 0.41) y **no
es interpretable**.

> [!TIP]
> **Para una curva τ(T) limpia:** (a) **mantener la inyección constante** (potencia y
> enfoque del láser fijos y monitoreados), y (b) usar un **chopper más rápido** (rueda
> con más aspas, o un modulador acusto-óptico) para que el apagado óptico ≪ τ y el
> hombro desaparezca.

## 🧪 Cómo se extrajeron los números de las fotos

<p align="center"><img src="figures/verification/trace_overlays_montage.jpg" width="80%"></p>
<p align="center"><i>Verificación: los puntos rojos (traza extraída por el algoritmo)
caen exactamente sobre la traza real del osciloscopio.</i></p>

1. **Temperatura** — se segmenta el *display* VFD cian del Keithley y se lee el valor.
   Validación: la secuencia es perfectamente monótona (pasos de ~0.49 °C, 0 reversiones).
2. **Traza** — se segmenta la pantalla azul, se hallan sus 4 esquinas (envolvente
   convexa) y se **rectifica la perspectiva** a 800×600. La autocorrelación de la
   retícula da ~62.5 px/div (= 25 px/div nativos × 2.5), confirmando 250 µs/div. La
   traza color crema se sigue columna a columna (con seguimiento por continuidad para
   la cola tenue).
3. **Ajuste** — ajuste log-lineal de `ln[(V−V₁)/ΔV]` en el cuerpo (u ∈ [0.10, 0.70]),
   región inmune a la longitud de la meseta y al hombro del chopper. R² típico 0.98–0.99.

<p align="center"><img src="figures/fit_diag.png" width="100%"></p>
<p align="center"><i>Verificación de los ajustes a lo largo del rango de temperatura
(azul = ventana de ajuste, rojo = exponencial).</i></p>

## 📄 Informe

Informe completo en Typst con figuras y bibliografía citada:
**[`report/report.pdf`](report/report.pdf)** (fuente: `report/report.typ` + `report/refs.bib`).

```bash
typst compile --root . report/report.typ report/report.pdf
```

## ⚙️ Reproducir el pipeline

```bash
unzip "Tiempo de vida que salió bien.zip" -d /tmp/tiempo_vida   # imágenes a /tmp
uv run scripts/crop_keithley.py     # recorta el display del Keithley (lectura de T)
uv run scripts/extract_trace.py     # detecta pantalla -> rectifica -> calibra -> extrae traza
uv run scripts/fit_decay.py         # ajusta el cuerpo exponencial -> τ  (data/lifetimes.csv)
uv run scripts/analyze.py           # figuras de τ(T), inyección y controles
uv run scripts/overlay_decays.py    # overlay de las 49 decaídas
uv run scripts/fig_anatomy.py       # figura anotada del decaimiento
uv run main.py                      # resumen de resultados en consola
```

## 🗂️ Estructura del repositorio

```
├── scripts/          # pipeline de extracción (OpenCV) + ajuste + figuras
│   ├── style.py            # tema de gráficas (fuente Inter, paleta)
│   ├── crop_keithley.py    # lectura de temperatura
│   ├── detect_screen.py    # detección y rectificación de la pantalla
│   ├── extract_trace.py    # extracción de la traza CH1
│   ├── fit_decay.py        # ajuste exponencial -> τ
│   └── analyze.py, overlay_decays.py, fig_anatomy.py, fit_diag.py
├── data/
│   ├── temperatures.csv    # idx, archivo, hora, T (°C)
│   ├── lifetimes.csv       # τ, R², ancho del hombro, amplitud, T por imagen
│   └── traces/NN.npz       # curva (t_us, volts) de cada imagen
├── figures/          # todas las figuras + figures/verification/ (overlays)
├── report/           # report.typ + refs.bib -> report.pdf
└── main.py           # resumen en consola
```

<p align="center"><sub>Datos del 2026-05-26 · análisis y figuras reproducibles con
<code>uv</code> y <code>typst</code>.</sub></p>
