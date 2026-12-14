import time  # Para medir tiempos de ejecución con alta precisión (perf_counter)
import math
import matplotlib.pyplot as plt  # Para generar y guardar las gráficas de rendimiento
import random  # Para generar listas aleatorias de enteros en las funciones dataprep

#DUDAS:
#1. por qué no se comprueba if Nlist is not list?
#2. Cuándo se comprueban los parámetros de las funciones (en la corrección del profesor no se comprueba casi nunca).
#3. Explicación de NumPy y cómo se usa en esta práctica. Qué diferencia tiene un array de np con una lista?






# =============================================================================
# I.A.1 Medición de tiempos de ejecución
# =============================================================================

def time_measure(f, dataprep, Nlist, Nrep=1000, Nstat=100):
    """Mide la media y varianza del tiempo de ejecución de la función f
    para cada tamaño n presente en Nlist.
    """
    res = []  # Lista final con las tuplas (media, varianza) para cada tamaño n

    for n in Nlist:
        partial = []  # Almacena los tiempos medios de cada muestra estadística

        # Repetimos el experimento Nstat veces con distintos datos de entrada
        for _ in range(Nstat):
            data = dataprep(n)  # Genera una instancia de datos de tamaño n

            t1 = time.perf_counter()  # Marca de tiempo inicial
            # Ejecutamos la función f Nrep veces para amortiguar el ruido del sistema
            for _ in range(Nrep):
                f(data)
            t2 = time.perf_counter()  # Marca de tiempo final

            # Tiempo promedio de una única ejecución de f
            t_elem = (t2 - t1) / float(Nrep)
            partial.append(t_elem)

        # Cálculo de la media y varianza poblacional sobre las Nstat muestras
        mean_val = sum(partial) / float(Nstat)
        var_val = sum((x - mean_val) ** 2 for x in partial) / float(Nstat)
        res.append((mean_val, var_val))

    return res


def dataprep_sum_pair_hit(n):
    """Genera un caso donde SÍ existe un par que suma target.
    Devuelve una tupla (lista, target).
    """
    


def dataprep_sum_pair_miss(n):
    """Genera un caso donde NO existe ningún par (Caso peor).
    Devuelve una tupla (lista, target).
    """
    pass


def dataprep_rle(n):
    """Genera una lista con rachas repetidas de dimensión n.
    Devuelve una lista.
    """
    pass


# =============================================================================
# I.A.2 Búsqueda de duplicados manteniendo orden de aparición
# =============================================================================

def find_duplicates(lst): #MAL
    """Devuelve los elementos que aparecen más de una vez en lst,
    preservando el orden de su primera repetición y sin duplicados.
    """

    lst_fin= []

    for i in lst:
        if lst.count(i) > 1 and i not in lst_fin:
            lst_fin.append(i)

    return lst_fin

# =============================================================================
# I.A.3 Búsqueda de par que suma target con complejidad O(n)
# =============================================================================

def has_sum_pair(par): #MAL
    """Dada una tupla (lst, target), devuelve True si existen dos elementos
    distintos en lst que sumen target; de lo contrario devuelve False.
    """
    lst = par[0]
    target = par[1]
    set(lst)
    max = len(lst) - 1

    for indice, val in enumerate(lst):
        if indice < max:
            for val2 in lst[indice + 1:]:
                if val + val2 == target:
                    return True
    return False  



# =============================================================================
# I.B.1 RLE Naive / Ingenuo
# =============================================================================

def rle_encode_naive(lst):
    """Codificación RLE utilizando operador + concatenador de listas."""
    pass


# =============================================================================
# I.B.2 RLE Optimized / Óptimo
# =============================================================================

def rle_encode_optimized(lst):
    """Codificación RLE optimizada usando append in-place."""
    pass


# =============================================================================
# Función auxiliar para generar una gráfica de una serie de datos
# =============================================================================

def plot_single_curve(
    x,
    y,
    title="Gráfica de Datos",
    xlabel="Eje X",
    ylabel="Eje Y",
    label=None,
    style="o-",
    color="b",
    grid=True,
    filename=None,
    figsize=(8, 5),
):
    """Genera y muestra/guarda una gráfica limpia para una única serie de datos."""
    plt.figure(figsize=figsize)  # Crea la figura con el tamaño indicado

    # Dibuja la curva con el estilo, color y etiqueta especificados
    plt.plot(x, y, style, color=color, label=label)

    # Personalización básica de ejes y título
    plt.title(title)    # Asigna el título del gráfico
    plt.xlabel(xlabel)  # Etiqueta del eje X
    plt.ylabel(ylabel)  # Etiqueta del eje Y

    # Activa la rejilla de fondo si se solicita
    if grid:
        plt.grid(True, linestyle="--", alpha=0.6)

    # Muestra la leyenda automáticamente en la mejor ubicación si hay etiqueta
    if label:
        plt.legend(loc="best")

    plt.tight_layout()  # Ajusta los márgenes para evitar solapamientos de texto

    # Guarda la gráfica en disco si se proporciona un nombre de archivo
    if filename:
        plt.savefig(filename, format=filename.split(".")[-1], dpi=300)

    plt.show()  # Renderiza y muestra la figura en pantalla