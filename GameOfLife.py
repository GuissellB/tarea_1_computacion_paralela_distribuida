import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import time

class GameOfLife:
    def __init__(self, rows, cols, initial_state=None):
        """
        Esto se ejecuta cuando creamos el juego.
        rows = cuántas filas tiene el tablero
        cols = cuántas columnas tiene el tablero
        initial_state = el tablero inicial (opcional, si no se da, se crea aleatorio)
        """
        self.rows = rows   #guardamos las filas
        self.cols = cols   #guardamos las columnas
        self.generation = 0  #empezamos en la generación 0

        # TABLERO
        if initial_state is not None:
            #Si nos dieron un tablero lo usamos
            self.grid = np.array(initial_state, dtype=np.uint8)
        else:
            #Si no creamos uno aleatorio: 0 = muerta, 1 = viva
            self.grid = np.random.choice([0, 1], size=(rows, cols), p=[0.7, 0.3])

    def get_state(self):
        """
        Devuelve una copia del tablero actual.
        Usamos .copy() para que no modificar el tablero original por accidente
        """
        return self.grid.copy()
    
    def step(self):
        "Avanza una generación aplicando las 4 reglas de Conway"
        # Paso 1: contar vecinos desplazando con np.roll en diferentes direcciones (Se hace así y no con fors anidados por performance)
        # Al sumar los 8 desplazamientos obtenemos cuántos vecinos vivos tiene cada celda, todo de una vez
        vecinos = (
            np.roll(self.grid,  1, axis=0) +   # vecino de arriba
            np.roll(self.grid, -1, axis=0) +   # vecino de abajo
            np.roll(self.grid,  1, axis=1) +   # vecino izquierda
            np.roll(self.grid, -1, axis=1) +   # vecino derecha
            np.roll(np.roll(self.grid,  1, axis=0),  1, axis=1) +  # arriba-izquierda
            np.roll(np.roll(self.grid,  1, axis=0), -1, axis=1) +  # arriba-derecha
            np.roll(np.roll(self.grid, -1, axis=0),  1, axis=1) +  # abajo-izquierda
            np.roll(np.roll(self.grid, -1, axis=0), -1, axis=1)    # abajo-derecha
        )
        # Paso 2: aplicar las 4 reglas
        # Empezamos con un tablero vacío (todo muerto)
        nuevo_grid = np.zeros((self.rows, self.cols), dtype=np.uint8)
        # Regla 3 Supervivencia: celda viva con 2 o 3 vecinos, sigue viva
        nuevo_grid[(self.grid == 1) & ((vecinos == 2) | (vecinos == 3))] = 1
        # Regla 4 Reproducción: celda muerta con exactamente 3 vecinos, nace
        nuevo_grid[(self.grid == 0) & (vecinos == 3)] = 1
        # Las reglas 1 y 2 superpoblación y soledad ya están cubiertas: si una celda viva no cumple la regla 3, queda en 0, o sea muere
        # Paso 3: reemplazar el tablero y subir la generación ──
        self.grid = nuevo_grid
        self.generation += 1

    def run(self, steps):
        """
        Ejecuta varias generaciones seguidas.
        steps = cuántas generaciones queremos avanzar.
        Es simplemente llamar step() varias veces.
        """
        for i in range(steps):
            self.step()  # una llamada = una generación completa

# Patrones
def hacer_blinker(rows, cols):
    """3 celdas en fila en el centro — oscilador periodo 2"""
    grid = np.zeros((rows, cols), dtype=np.uint8)
    mid = rows // 2
    grid[mid, mid-1] = 1
    grid[mid, mid]   = 1
    grid[mid, mid+1] = 1
    return grid
 
def hacer_glider(rows, cols):
    """5 celdas en forma de L — se mueve diagonalmente"""
    grid = np.zeros((rows, cols), dtype=np.uint8)
    grid[1, 2] = 1
    grid[2, 3] = 1
    grid[3, 1] = 1
    grid[3, 2] = 1
    grid[3, 3] = 1
    return grid
 
def hacer_toad(rows, cols):
    """6 celdas en dos filas — oscilador periodo 2
    """
    grid = np.zeros((rows, cols), dtype=np.uint8)
    mid = rows // 2
    # fila de arriba: 3 celdas corridas a la derecha
    grid[mid,   mid]   = 1
    grid[mid,   mid+1] = 1
    grid[mid,   mid+2] = 1
    # fila de abajo: 3 celdas corridas a la izquierda
    grid[mid+1, mid-1] = 1
    grid[mid+1, mid]   = 1
    grid[mid+1, mid+1] = 1
    return grid

def animar(juego, generaciones=50, intervalo=300, titulo="Juego de la Vida", guardar_como=None):
    """
    Muestra una animación del juego.
    juego: la instancia de GameOfLife que queremos animar
    generaciones: cuantos pasos vamos a animar
    intervalo: milisegundos entre cada frame (300 = 0.3 segundos)
    titulo: título de la ventana
    guardar_como: nombre de archivo para guardar (ej: "blinker.gif"). Si es None, solo muestra.
    """
    # Paso 1: crear la ventana y la imagen inicial
    fig, ax = plt.subplots(figsize=(6, 6))  # ventana de 6x6 pulgadas
    ax.axis('on')  # mostramos los ejes para ver la cuadrícula
    # imshow muestra el tablero como imagen
    # cmap='binary' = blanco para 0 (muerta), negro para 1 (viva)
    img = ax.imshow(juego.get_state(), cmap='binary', interpolation='nearest')
    ax.set_title(f"{titulo} — Generación {juego.generation}")
    # líneas de cuadrícula entre cada celda
    ax.set_xticks(np.arange(-0.5, juego.cols, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, juego.rows, 1), minor=True)
    ax.grid(which='minor', color='gray', linewidth=0.5)
    # ocultamos los números de los ejes pero dejamos la cuadrícula
    ax.tick_params(which='both', bottom=False, left=False,
                   labelbottom=False, labelleft=False)
    # Paso 2: función que se llama en cada frame
    def actualizar(frame):
        juego.step()  # avanzamos una generación
        img.set_data(juego.get_state())  # actualizamos la imagen
        ax.set_title(f"{titulo} — Generación {juego.generation}")
        return [img]
    # Paso 3: crear la animación
    # FuncAnimation llama a "actualizar" en cada frame automáticamente
    ani = animation.FuncAnimation(
        fig,
        actualizar,
        frames=generaciones,
        interval=intervalo
    )

    # Paso 4: guardar si se pidió
    if guardar_como is not None:
        print(f"  Guardando {guardar_como}...")
        ani.save(guardar_como, writer='pillow', fps=1000 // intervalo)
        print(f"  Guardado: {guardar_como}")

    plt.tight_layout()
    plt.show()
    return ani

#Patrones
print("1) Mostrando Blinker — oscilador de 3 celdas...")
juego = GameOfLife(32, 32, initial_state=hacer_blinker(32, 32))
animar(juego, generaciones=10, intervalo=500, titulo="Blinker — oscilador", guardar_como="blinker.gif")

print("2) Mostrando Toad — oscilador de 6 celdas...")
juego = GameOfLife(32, 32, initial_state=hacer_toad(32, 32))
animar(juego, generaciones=10, intervalo=500, titulo="Toad — oscilador", guardar_como="toad.gif")

print("3) Mostrando Glider — nave espacial...")
juego = GameOfLife(128, 128, initial_state=hacer_glider(128, 128))
animar(juego, generaciones=100, intervalo=100, titulo="Glider — nave espacial", guardar_como="glider.gif")

#Bench mark
def benchmark(tamanos, iteraciones=10):
    """
    Mide el tiempo promedio por iteración para diferentes tamaños de grilla.
    
    tamanos    = lista de tamaños a probar (ej: [32, 64, 128, 256, 512, 1024])
    iteraciones = cuántas veces corremos step() para promediar el tiempo
    """
    resultados = {
        'tamanos': [], #[32, 64, 128...]
        'celdas': [],#[1024, 4096, 16384...] (tamano * tamano)
        'tiempos': [] #tiempo promedio por iteración en segundos
    }
 
    for n in tamanos:
        # creamos un juego aleatorio del tamaño n x n
        juego = GameOfLife(n, n)
        tiempos = []
 
        for _ in range(iteraciones):
            t0 = time.perf_counter()# guardamos el tiempo antes
            juego.step() # corremos una generación
            t1 = time.perf_counter() # guardamos el tiempo después
            tiempos.append(t1 - t0) # la diferencia es cuánto tardó
        # promediamos todos los tiempos medidos
        promedio = np.mean(tiempos)
        resultados['tamanos'].append(n)
        resultados['celdas'].append(n * n)
        resultados['tiempos'].append(promedio)
 
        print(f"Grilla {n:>5}x{n:<5} | Celdas: {n*n:>10,} | Tiempo promedio: {promedio:.6f} s")
 
    return resultados
 
 
def graficar(resultados):
    """
    Genera dos gráficas:
    1. Escala normal: tiempo vs celdas
    2. Escala log-log: para comparar con curvas teóricas
    """
    celdas  = np.array(resultados['celdas'])
    tiempos = np.array(resultados['tiempos'])

    # curvas teóricas normalizadas desde el primer punto
    t0 = tiempos[0]
    n0 = celdas[0]
    curva_lineal = t0 * (celdas / n0)
    curva_nlogn  = t0 * (celdas / n0) * (np.log2(celdas) / np.log2(n0))
    curva_cuad   = t0 * (celdas / n0)**2

    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle('Benchmark de rendimiento — Juego de la Vida', fontsize=14)

    # Gráfica 1: escala normal sin O(n²) porque es 500x más grande y aplasta todo
    ax = axes[0]
    ax.plot(celdas, tiempos,      'o-', color='steelblue', label='Medido',     linewidth=2)
    ax.plot(celdas, curva_lineal, '--', color='green',     label='O(n)',        alpha=0.7)
    ax.plot(celdas, curva_nlogn,  '--', color='orange',    label='O(n log n)', alpha=0.7)
    # O(n²) no se grafica aquí
    # se puede ver en la gráfica log-log
    ax.set_title('Escala normal')
    ax.set_xlabel('Número de celdas')
    ax.set_ylabel('Tiempo promedio por iteración (s)')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Gráfica 2: log-log — aquí sí se ven todas incluyendo O(n²)
    ax = axes[1]
    ax.loglog(celdas, tiempos,      'o-', color='steelblue', label='Medido',     linewidth=2)
    ax.loglog(celdas, curva_lineal, '--', color='green',     label='O(n)',        alpha=0.7)
    ax.loglog(celdas, curva_nlogn,  '--', color='orange',    label='O(n log n)', alpha=0.7)
    ax.loglog(celdas, curva_cuad,   '--', color='red',       label='O(n²)',       alpha=0.7)
    ax.set_title('Escala log-log')
    ax.set_xlabel('Número de celdas (escala log)')
    ax.set_ylabel('Tiempo (s) (escala log)')
    ax.legend()
    ax.grid(True, which='both', alpha=0.3)

    plt.tight_layout()
    plt.savefig('benchmark.png', dpi=150)
    plt.show()
    print("Gráfica guardada como benchmark.png") 
 
# Corremos el benchmark
print("\nEjecutando benchmark...")
tamanos = [32, 64, 128, 256, 512, 1024]
resultados = benchmark(tamanos, iteraciones=10)
graficar(resultados)

# Guardamos los resultados del benchmark en un archivo de texto
with open('benchmark_resultados.txt', 'w', encoding='utf-8') as f:
    f.write("Resultados del Benchmark — Juego de la Vida de Conway\n")
    f.write("=" * 55 + "\n\n")
    f.write(f"{'Grilla':<15} {'Celdas':>12}   {'Tiempo promedio':>18}\n")
    f.write("-" * 50 + "\n")
    for n, celdas, t in zip(resultados['tamanos'], resultados['celdas'], resultados['tiempos']):
        f.write(f"{str(n)+'x'+str(n):<15} {celdas:>12,}   {t:.6f} s\n")
    f.write("\nGráfica guardada como benchmark.png\n")
print("Resultados guardados en benchmark_resultados.txt")