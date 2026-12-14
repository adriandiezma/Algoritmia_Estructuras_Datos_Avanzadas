import random  # Puede usarse random.randint(n, m) para generar listas aleatorias de enteros en las funciones dataprep.
import time  # Para la función time_measure. Entender código dado.
import matplotlib.pyplot as plt  # Para imprimir gráficas. Entender código dado.
import numpy as np


# Funciones DATAPREP
def dataprep_sum_pair_hit(n):
    """Genera un caso donde SÍ existe un par que suma target.
    Devuelve una tupla (lista, target)
    """
    data_list = []
    target = random.randint(2, 2 * 10 * n)

    for _ in range(n - 1):
        value = random.randint(1, 10 * n)
        data_list.append(value)
    sum_number = target - value
    data_list.append(sum_number)

    random.shuffle(data_list)

    return (data_list, target)


def dataprep_sum_pair_miss(n):
    """Genera un caso donde NO existe ningún par (Caso peor).
    Devuelve una tupla (lista, target)
    """
    if n <= 0:
        return ([], 0)

    data_list = []
    target = random.randint(2, 20 * n)
    vistos = set()

    for _ in range(n):
        while True:
            value = random.randint(1, 10 * n)
            search = target - value

            if search not in vistos:
                vistos.add(value)
                data_list.append(value)
                break

    return (data_list, target)


def dataprep_rle(n):
    """Genera una lista con rachas repetidas de dimensión n.
    Devuelve una lista.
    """
    data_list = []

    while len(data_list) < n:
        val = random.randint(1, 100)

        # Elegimos cuántas veces repetir el valor.
        racha = random.randint(2, 5)

        # Añadimos "racha" veces el elemento "val" al final de la lista.
        for _ in range(racha):
            data_list.append(val)

    # Recortamos la lista a tamaño n por si nos pasamos de elementos.
    return data_list[:n]


# I.A.1 Medición de tiempos de ejecución
def time_measure(f, dataprep, Nlist, Nrep=1000, Nstat=100):
    """Mide la media y varianza del tiempo de ejecución de la función f
    para cada tamaño n presente en Nlist.
    """
    res = []
    for n in Nlist:
        partial = []
        for _ in range(Nstat):
            data = dataprep(n)
            t1 = time.perf_counter()
            for _ in range(Nrep):
                f(data)
            t2 = time.perf_counter()
            t_elem = (t2 - t1) / float(Nrep)
            partial.append(t_elem)

        mean_val = sum(partial) / float(Nstat)
        var_val = sum((x - mean_val) ** 2 for x in partial) / float(Nstat)
        res.append((mean_val, var_val))
    return res


# I.A.2 Búsqueda de duplicados manteniendo orden de aparición
def find_duplicates(lst):
    """Devuelve los elementos que aparecen más de una vez en lst,
    preservando el orden de su primera repetición y sin duplicados.
    """
    vistos = set()
    duplicados_set = set()
    duplicados = []

    for ele in lst:
        if ele in vistos:
            if ele not in duplicados_set:
                duplicados_set.add(ele)
                duplicados.append(ele)
        else:
            vistos.add(ele)

    return duplicados


# I.A.3 Búsqueda de par que suma target con complejidad O(n)
def has_sum_pair(par):
    """Dada una tupla (lst, target), devuelve True si existen dos elementos
    distintos en lst que sumen target; de lo contrario devuelve False.
    """
    lst, target = par

    vistos = set()

    # Queremos ver si existe un elemento "search" en el set que sumado con "elem" dé "target"
    for elem in lst:
        search = target - elem
        if search in vistos:
            return True
        vistos.add(elem)

    return False


# I.B.1 RLE Naive / Ingenuo
def rle_encode_naive(lst):
    """Codificación RLE utilizando operador + concatenador de listas."""
    if not lst:
        return []

    lst_final = []
    count = 1
    aux = lst[0]

    for i in range(1, len(lst)):
        elem = lst[i]
        if elem == aux:
            count += 1
        else:
            lst_final = lst_final + [(aux, count)]
            count = 1
            aux = elem

    lst_final = lst_final + [(aux, count)]

    return lst_final


# I.B.2 RLE Optimized / Óptimo
def rle_encode_optimized(lst):
    """Codificación RLE optimizada usando append in-place."""
    if not lst:
        return []

    lst_final = []
    aux = lst[0]
    count = 1

    for i in range(1, len(lst)):
        elem = lst[i]
        if elem == aux:
            count += 1
        else:
            lst_final.append((aux, count))
            aux = elem
            count = 1

    lst_final.append((aux, count))

    return lst_final


# Función auxiliar para generar una gráfica de una serie de datos.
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
    plt.figure(figsize=figsize)

    plt.plot(x, y, style, color=color, label=label)

    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)

    if grid:
        plt.grid(True, linestyle="--", alpha=0.6)

    if label:
        plt.legend(loc="best")

    plt.tight_layout()

    if filename:
        plt.savefig(filename, format=filename.split(".")[-1], dpi=1200)

    plt.show()


# II: CONJUNTOS DISJUNTOS


# II.A.1
def init_cd(n: int) -> np.ndarray:
    """Genera un array de n enteros con todas sus posiciones inicializadas a -1."""
    return np.full(n, -1, dtype=int)


# II.A.2
def union(rep_1: int, rep_2: int, p_cd: np.ndarray) -> int:
    """Devuelve el representante del conjunto obtenido como la unión por rangos de los representados
    por los índices rep_1, rep_2 en el conjunto disjunto almacenado en el array p_cd.
    """
    rep_1 = find(rep_1, p_cd)
    rep_2 = find(rep_2, p_cd)

    if rep_1 != rep_2:
        if p_cd[rep_1] <= p_cd[rep_2]:  # En caso de empate (==), rep_1 pasa a ser el padre
            if p_cd[rep_1] == p_cd[rep_2]:
                p_cd[rep_1] -= 1
            p_cd[rep_2] = rep_1
            return int(rep_1)
        else:
            p_cd[rep_1] = rep_2
            return int(rep_2)

    return int(rep_1)


# II.A.3
def find(ind: int, p_cd: np.ndarray) -> int:
    """Devuelve el representante del índice ind en el conjunto disjunto almacenado en p_cd realizando compresión de caminos."""
    root = ind
    while p_cd[root] >= 0:
        root = p_cd[root]

    while p_cd[ind] >= 0:
        parent = p_cd[ind]
        p_cd[ind] = root
        ind = parent

    return int(root)


# II.A.4
def cd_2_dict(p_cd: np.ndarray) -> dict:
    """Devuelve un diccionario cuyas claves son los representantes de los subconjuntos del CD
    y donde el valor de la clave u del dict es una lista con los miembros del subconjunto representado por u.
    """
    res = {}
    n = len(p_cd)

    for i in range(n):
        rep = find(i, p_cd)
        if rep in res:
            res[rep].append(i)
        else:
            res[rep] = [i]

    return res


# II.B.1
def ccs(n: int, l: list) -> dict:
    """Recibe un grafo no dirigido y devuelve sus componentes conexas."""
    p_cd = init_cd(n)

    for u, v in l:
        rep_u = find(u, p_cd)
        rep_v = find(v, p_cd)
        if rep_u != rep_v:
            union(rep_u, rep_v, p_cd)

    return cd_2_dict(p_cd)

"""
La función ccs(n, l) calcula las componentes conexas de un grafo no dirigido de n vértices (numerados de 0 a n - 1)
y lista de aristas l utilizando la estructura de Conjunto Disjunto (CD). Funcionamiento paso a paso: 
p_cd = init_cd(n): Inicializa el array del conjunto disjunto con n posiciones a -1. Al comienzo, al no haber procesado ninguna arista,
cada vértice forma su propia componente conexa aislada. for u, v in l: : Recorre cada arista de la lista l, desempaquetando los dos nodos extremos u y v
que une dicha rama.rep_u = find(u, p_cd) y rep_v = find(v, p_cd): Busca el representante (raíz) de la componente conexa a la que pertenece cada extremo en ese momento,
aplicando compresión de caminos.if rep_u != rep_v: / union(rep_u, rep_v, p_cd): Comprueba si ambos nodos están en subconjuntos distintos.
Si tienen distinto representante, la arista (u, v) los conecta, por lo que fusiona ambas componentes mediante unión por rangos.
Si rep_u == rep_v, ya existía un camino entre ellos (la arista solo cierra un ciclo) y no hace falta unir nada. return cd_2_dict(p_cd): Tras procesar todas las ramas,
traduce el array p_cd a un diccionario donde cada clave es el representante de una componente conexa y su valor es la lista con todos los vértices que pertenecen a ella. 

Ejemplo de ejecución: Dado un grafo con n = 5 vértices (0, 1, 2, 3, 4) y aristas l = [(0, 1), (1, 2), (3, 4)]:
1. Inicio: p_cd = [-1, -1, -1, -1, -1] (5 componentes individuales). 
2. Arista (0, 1): rep_u = 0, rep_v = 1 -> los une bajo la raíz 0 ({0, 1}).
3. Arista (1, 2): rep_u = 0 (find(1)), rep_v = 2 -> une 2 al conjunto de 0 ({0, 1, 2}).
4. Arista (3, 4): rep_u = 3, rep_v = 4 -> los une bajo la raíz 3 ({3, 4}).
5. Salida final (cd_2_dict): {0: [0, 1, 2], 3: [3, 4]} (las 2 componentes conexas del grafo)."""
