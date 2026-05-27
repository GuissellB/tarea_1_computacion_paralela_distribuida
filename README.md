# Tarea 1: Juego de la Vida de Conway

**Curso:** Computación Paralela y Distribuida  
**Estudiante:** Guissell Betancur  
**Profesor:** Johansell Villalobos Cubillo  

---

## Descripción

Implementación del Juego de la Vida de Conway en Python usando programación orientada a objetos. El programa simula la evolución de un autómata celular en una rejilla bidimensional, visualiza patrones clásicos y mide el rendimiento empírico de la implementación.

---

## Requisitos

Instalar las dependencias con:

```bash
pip install -r requirements.txt
```

Las bibliotecas necesarias son:

- `numpy` — operaciones vectorizadas sobre el tablero
- `matplotlib` — visualización y animaciones

---

## Cómo ejecutar la simulación

El archivo principal es `GameOfLife.py`. Ejecutarlo corre todo en secuencia: las animaciones de los patrones y luego el benchmark.

```bash
python GameOfLife.py
```

Al ejecutarse, el programa:

1. Genera y muestra la animación del **Blinker** (oscilador de 3 celdas, grilla 32×32)
2. Genera y muestra la animación del **Toad** (oscilador de 6 celdas, grilla 32×32)
3. Genera y muestra la animación del **Glider** (nave espacial, grilla 128×128)
4. Ejecuta el benchmark de rendimiento con grillas de 32×32 hasta 1024×1024
5. Guarda la gráfica de rendimiento como `benchmark.png`
6. Guarda los tiempos medidos como `benchmark_resultados.txt`

> **Nota:** cada animación abre una ventana de matplotlib. Cerrarla continúa con la siguiente.

---

## Cómo generar las visualizaciones

Las animaciones se generan automáticamente al correr `GameOfLife.py` y se guardan como archivos GIF en el mismo directorio:

| Archivo | Patrón | Grilla | Generaciones |
|---|---|---|---|
| `blinker.gif` | Blinker — oscilador periodo 2 | 32×32 | 10 |
| `toad.gif` | Toad — oscilador periodo 2 | 32×32 | 10 |
| `glider.gif` | Glider — nave espacial diagonal | 128×128 | 100 |

### Blinker — oscilador de periodo 2

![Blinker](blinker.gif)

### Toad — oscilador de periodo 2

![Toad](toad.gif)

### Glider — nave espacial diagonal

![Glider](glider.gif)

Para crear una simulación personalizada desde código:

```python
from GameOfLife import GameOfLife, animar
import numpy as np

# Estado inicial aleatorio
juego = GameOfLife(rows=64, cols=64)
animar(juego, generaciones=50, intervalo=200, titulo="Aleatorio")

# Estado inicial manual
tablero = np.zeros((10, 10), dtype=np.uint8)
tablero[5, 4] = tablero[5, 5] = tablero[5, 6] = 1  # blinker manual
juego = GameOfLife(rows=10, cols=10, initial_state=tablero)
animar(juego, generaciones=10, intervalo=500, titulo="Manual")
```

---

## Cómo reproducir los experimentos de rendimiento

El benchmark se ejecuta automáticamente al correr `GameOfLife.py`. Para reproducirlo de forma aislada, se puede llamar directamente desde Python:

```python
from GameOfLife import GameOfLife, benchmark, graficar

tamanos = [32, 64, 128, 256, 512, 1024]
resultados = benchmark(tamanos, iteraciones=10)
graficar(resultados)
```

El parámetro `iteraciones` controla cuántas veces se corre `step()` por tamaño para promediar el tiempo. Aumentarlo da medidas más estables:

```python
resultados = benchmark(tamanos, iteraciones=50)  # más estable, más lento
```

Los resultados se guardan en `benchmark_resultados.txt` y la gráfica en `benchmark.png`.

---

## Resultados de rendimiento

### Tiempos medidos

| Grilla | Celdas | Tiempo promedio por iteración |
|---|---|---|
| 32×32 | 1,024 | ~0.0003 s |
| 64×64 | 4,096 | ~0.0004 s |
| 128×128 | 16,384 | ~0.0004 s |
| 256×256 | 65,536 | ~0.0022 s |
| 512×512 | 262,144 | ~0.005 s |
| 1024×1024 | 1,048,576 | ~0.025 s |

> Los tiempos varían entre ejecuciones por efectos del sistema operativo, caché del CPU y el garbage collector de Python. Los valores aproximados reflejan el rango típico observado.

### Gráfica de rendimiento

![Benchmark](benchmark.png)

La gráfica contiene dos subgráficas:

- **Escala normal:** muestra que el tiempo medido crece mucho más lento que O(n) y O(n log n)
- **Escala log-log:** permite comparar visualmente la pendiente de la curva medida contra las curvas teóricas O(n), O(n log n) y O(n²)

---

## Discusión de resultados

### ¿Cómo escala la implementación con respecto a la memoria?

El tablero se almacena como una matriz NumPy de tipo `uint8`, donde cada celda ocupa **1 byte**. En cada generación se crea un segundo tablero temporal para no modificar el original mientras se evalúan las reglas. Por lo tanto la memoria usada es siempre el doble del tamaño del tablero:

| Grilla | Memoria aproximada |
|---|---|
| 32×32 | 2 KB |
| 256×256 | 128 KB |
| 1024×1024 | 2 MB |

La memoria escala de forma **lineal O(n)** con el número de celdas, lo cual es óptimo ya que no es posible almacenar el tablero usando menos espacio que el tablero mismo.

### ¿Qué limitaciones o cuellos de botella se observan?

1. **Tiempo de procesamiento:** aunque el código es muy eficiente gracias a `np.roll`, en grillas de 1024×1024 cada generación tarda aproximadamente 0.025 segundos. Para animar en tiempo real esto permite unas 40 generaciones por segundo, lo cual es aceptable pero podría mejorar.

2. **Memoria RAM:** para grillas muy grandes como 4096×4096 la memoria necesaria sería 32 MB, lo cual es manejable. Sin embargo grillas de 16384×16384 necesitarían 512 MB, lo cual podría ser un problema en computadoras con poca RAM.

3. **Borde toroidal:** el uso de `np.roll` implementa un borde toroidal: las celdas del borde tienen como vecinos las celdas del lado opuesto. Esto puede generar comportamientos inesperados en patrones que se acercan a los bordes.

### Conclusión general

La implementación con `np.roll` de NumPy demostró ser consistentemente mejor que O(n) en la práctica. Al aumentar las celdas 1,024 veces (de 32×32 a 1024×1024), el tiempo creció aproximadamente entre 60 y 90 veces dependiendo de la ejecución, en lugar de las 1,024 veces que predice O(n). Esto se debe a que NumPy ejecuta las operaciones vectorizadas usando instrucciones SIMD del procesador, las cuales procesan múltiples celdas en paralelo a nivel de hardware. Además, la variación entre ejecuciones es natural: los tiempos en grillas pequeñas (~0.0003 s) son tan cortos que pequeñas interrupciones del sistema operativo o cambios en la caché del CPU afectan significativamente el ratio calculado.
