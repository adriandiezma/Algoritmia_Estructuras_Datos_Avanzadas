# Práctica 3: Programación Dinámica - Algoritmos Recursivos - Monte Carlo
# Algoritmia y Estructuras de Datos Avanzadas - Curso 2026-2027

import math
import random

# =============================================================================
# I. Alineamiento de Proteínas
# =============================================================================

# I.A Alineamiento Global: Needleman-Wunsch

def needleman_wunsch_matrix(seq1: str, seq2: str, match: int = 2, mismatch: int = -1, gap: int = -1) -> list[list[int]]:
    """
    Construye y devuelve la matriz completa de programación dinámica para el
    alineamiento global de dos secuencias mediante el algoritmo Needleman-Wunsch.

    La matriz resultante tiene dimensiones (len(seq2) + 1) x (len(seq1) + 1),
    donde seq1 se desarrolla a lo largo de las columnas y seq2 a lo largo de las filas.

    :param seq1: Primera secuencia a alinear (desarrollada en columnas).
    :param seq2: Segunda secuencia a alinear (desarrollada en filas).
    :param match: Puntuación acordada para una coincidencia de caracteres.
    :param mismatch: Penalización por diferencia de caracteres.
    :param gap: Penalización por introducción de hueco (gap).
    :return: Matriz de programación dinámica (lista de listas de enteros).
    """

    # Inicialización de la primera fila y la primera columna en la matriz 2D
    rows = len(seq2) + 1
    cols = len(seq1) + 1

    matrix = [[0] * cols for _ in range(rows)]
    for col in range(1, cols):
        matrix[0][col] = col * gap
    for row in range(1, rows):
        matrix[row][0] = row * gap

    # Rellenar la matriz (de izq a der y de arriba abajo) comparando 3 casillas cada vez
    for row in range(1, rows):
        for col in range(1, cols):
            # No se comprueban los índices de los strings, porque la matriz ya se construyó usando la longitud de las cadenas
            # Caso 1: Diagonal
            if seq1[col - 1] == seq2[row - 1]:
                max_val = matrix[row - 1][col - 1] + match
            else:
                max_val = matrix[row - 1][col - 1] + mismatch

            # Caso 2: Arriba
            aux = matrix[row - 1][col] + gap
            if max_val < aux:
                max_val = aux

            # Caso 3: Izquierda
            aux = matrix[row][col - 1] + gap
            if max_val < aux:
                max_val = aux

            # El mayor de los 3 escenarios se guarda en la matriz
            matrix[row][col] = max_val

    return matrix

def needleman_wunsch_backtracking(matrix: list[list[int]], seq1: str, seq2: str, match: int = 2, mismatch: int = -1, gap: int = -1) -> tuple[str, str, int]:
    """
    Reconstruye las secuencias alineadas globalmente y calcula el score total a partir
    de la matriz de programación dinámica de Needleman-Wunsch mediante backtracking.

    El backtracking comienza en la esquina inferior derecha (len(seq2), len(seq1)) y
    recorre la matriz hasta la esquina superior izquierda (0, 0).
    En la estructura de la matriz, seq1 se desarrolla en columnas y seq2 en filas.

    :param matrix: Matriz de programación dinámica previamente calculada.
    :param seq1: Primera secuencia original (desarrollada en columnas).
    :param seq2: Segunda secuencia original (desarrollada en filas).
    :param match: Puntuación acordada para una coincidencia.
    :param mismatch: Penalización por diferencia.
    :param gap: Penalización por hueco.
    :return: Tupla con (aligned_seq1, aligned_seq2, total_score).
    """
    col = len(seq1)
    row = len(seq2)

    str1 = ""
    str2 = ""
    total_score = matrix[row][col]

    while col > 0 and row > 0:
        obj = matrix[row - 1][col - 1]
        if seq1[col - 1] == seq2[row - 1]:
            diag_score = obj + match
        else:
            diag_score = obj + mismatch

        # Prioridad 1: Diagonal (match o mismatch)
        if diag_score == matrix[row][col]:
            str1 = seq1[col - 1] + str1
            str2 = seq2[row - 1] + str2
            row = row - 1
            col = col - 1

        # Prioridad 2: Arriba (consume letra de seq2, hueco en seq1)
        elif matrix[row - 1][col] + gap == matrix[row][col]:
            str1 = "-" + str1
            str2 = seq2[row - 1] + str2
            row = row - 1

        # Prioridad 3: Izquierda (consume letra de seq1, hueco en seq2)
        elif matrix[row][col - 1] + gap == matrix[row][col]:
            str1 = seq1[col - 1] + str1
            str2 = "-" + str2
            col = col - 1

    # Si llegamos a la columna 0 pero quedan filas, subimos hasta (0, 0)
    while row > 0:
        str1 = "-" + str1
        str2 = seq2[row - 1] + str2
        row = row - 1

    # Si llegamos a la fila 0 pero quedan columnas, vamos a la izquierda hasta (0, 0)
    while col > 0:
        str1 = seq1[col - 1] + str1
        str2 = "-" + str2
        col = col - 1

    return (str1, str2, total_score)

# I.B Alineamiento Local: Smith-Waterman

def smith_waterman_matrix(seq1: str, seq2: str, match: int = 2, mismatch: int = -1, gap: int = -1) -> list[list[int]]:
    """
    Construye y devuelve la matriz de programación dinámica para el alineamiento
    local de dos secuencias mediante el algoritmo Smith-Waterman.

    Aplica inicialización a ceros en los bordes (primera fila y primera columna)
    y truncamiento a cero en cada celda para evitar valores negativos.
    La matriz tiene dimensiones (len(seq2) + 1) x (len(seq1) + 1), donde seq1 se
    desarrolla a lo largo de las columnas y seq2 a lo largo de las filas.

    :param seq1: Primera secuencia a alinear (desarrollada en columnas).
    :param seq2: Segunda secuencia a alinear (desarrollada en filas).
    :param match: Puntuación por coincidencia.
    :param mismatch: Penalización por diferencia.
    :param gap: Penalización por hueco.
    :return: Matriz de programación dinámica local (lista de listas de enteros).
    """
    # Inicialización: bordes a 0 (ya lo están al crear la matriz con ceros)
    rows = len(seq2) + 1
    cols = len(seq1) + 1

    matrix = [[0] * cols for _ in range(rows)]

    # Rellenar la matriz, igual que en Needleman-Wunsch pero truncando a 0
    for row in range(1, rows):
        for col in range(1, cols):
            # Caso 1: Diagonal
            if seq1[col - 1] == seq2[row - 1]:
                max_val = matrix[row - 1][col - 1] + match
            else:
                max_val = matrix[row - 1][col - 1] + mismatch

            # Caso 2: Arriba
            aux = matrix[row - 1][col] + gap
            if max_val < aux:
                max_val = aux

            # Caso 3: Izquierda
            aux = matrix[row][col - 1] + gap
            if max_val < aux:
                max_val = aux

            # Caso 4: Truncamiento a cero (no se permiten valores negativos)
            if max_val < 0:
                max_val = 0

            matrix[row][col] = max_val

    return matrix

def smith_waterman_backtracking(matrix: list[list[int]], seq1: str, seq2: str, match: int = 2, mismatch: int = -1, gap: int = -1) -> tuple[str, str, int]:
    """
    Reconstruye el alineamiento local óptimo y su puntuación a partir de la matriz
    de Smith-Waterman mediante backtracking.

    Localiza el valor máximo global en la matriz y realiza el backtracking hasta
    alcanzar una celda con valor 0. En la matriz, seq1 se desarrolla en columnas
    y seq2 en filas.

    :param matrix: Matriz de programación dinámica local previamente calculada.
    :param seq1: Primera secuencia original (desarrollada en columnas).
    :param seq2: Segunda secuencia original (desarrollada en filas).
    :param match: Puntuación por coincidencia.
    :param mismatch: Penalización por diferencia.
    :param gap: Penalización por hueco.
    :return: Tupla con (sub_seq1, sub_seq2, max_score).
    """
    rows = len(matrix)
    cols = len(matrix[0])

    # Localizar el primer máximo absoluto recorriendo la matriz por filas
    # (de arriba a abajo, de izquierda a derecha), igual que se construyó
    max_row = 0
    max_col = 0
    max_score = matrix[0][0]
    for row in range(rows):
        for col in range(cols):
            if matrix[row][col] > max_score:
                max_score = matrix[row][col]
                max_row = row
                max_col = col

    row = max_row
    col = max_col

    str1 = ""
    str2 = ""

    # Backtracking: se detiene al llegar a una celda con valor 0 (o al borde)
    while row > 0 and col > 0 and matrix[row][col] != 0:
        obj = matrix[row - 1][col - 1]
        if seq1[col - 1] == seq2[row - 1]:
            diag_score = obj + match
        else:
            diag_score = obj + mismatch

        # Prioridad 1: Diagonal (match o mismatch)
        if diag_score == matrix[row][col]:
            str1 = seq1[col - 1] + str1
            str2 = seq2[row - 1] + str2
            row = row - 1
            col = col - 1

        # Prioridad 2: Arriba (consume letra de seq2, hueco en seq1)
        elif matrix[row - 1][col] + gap == matrix[row][col]:
            str1 = "-" + str1
            str2 = seq2[row - 1] + str2
            row = row - 1

        # Prioridad 3: Izquierda (consume letra de seq1, hueco en seq2)
        elif matrix[row][col - 1] + gap == matrix[row][col]:
            str1 = seq1[col - 1] + str1
            str2 = "-" + str2
            col = col - 1

    return (str1, str2, max_score)

# =============================================================================
# II. Optimización de Rutas en una Cuadrícula
# =============================================================================

# II.A Recursividad Ingenua (Enfoque de Fuerza Bruta)

def min_path_recursive(grid: list[list[int]], i: int, j: int) -> int:
    """
    Calcula el coste mínimo para alcanzar la celda (i, j) desde el origen (0, 0)
    utilizando una estrategia recursiva pura (fuerza bruta sin memoización).

    :param grid: Matriz rectangular de costes numéricos enteros.
    :param i: Índice de la fila de la celda destino.
    :param j: Índice de la columna de la celda destino.
    :return: Coste acumulado mínimo para llegar a la celda (i, j).
    """
    if i == 0 and j == 0:
        return grid[0][0]
    if i == 0:
        return grid[0][j] + min_path_recursive(grid, 0, j - 1)
    if j == 0:
        return grid[i][0] + min_path_recursive(grid, i - 1, 0)

    return grid[i][j] + min(
        min_path_recursive(grid, i - 1, j),
        min_path_recursive(grid, i, j - 1)
    )


# II.B Programación Dinámica (Enfoque Bottom-Up)

def min_path_dp(grid: list[list[int]]) -> tuple[int, list[list[int]]]:
    """
    Calcula el coste mínimo para ir desde la celda (0, 0) hasta (N-1, M-1)
    mediante programación dinámica ascendente (bottom-up).

    :param grid: Matriz de costes de dimensiones N x M.
    :return: Tupla con el coste mínimo global (int) y la matriz dp de costes acumulados.
    """
    rows = len(grid)
    cols = len(grid[0])

    dp = [[0] * cols for _ in range(rows)]
    dp[0][0] = grid[0][0]

    # Inicialización de la primera fila (solo se puede llegar desde la izquierda)
    for col in range(1, cols):
        dp[0][col] = dp[0][col - 1] + grid[0][col]

    # Inicialización de la primera columna (solo se puede llegar desde arriba)
    for row in range(1, rows):
        dp[row][0] = dp[row - 1][0] + grid[row][0]

    # Rellenado ascendente del resto de la matriz
    for row in range(1, rows):
        for col in range(1, cols):
            dp[row][col] = grid[row][col] + min(dp[row - 1][col], dp[row][col - 1])

    return (dp[rows - 1][cols - 1], dp)


# II.C Reconstrucción de la Ruta Óptima

def get_optimal_path(grid: list[list[int]]) -> tuple[int, list[tuple[int, int]]]:
    """
    Reconstruye la secuencia exacta de coordenadas (0, 0) ... (N-1, M-1) que forman
    el camino de coste mínimo en la cuadrícula.

    Invoca internamente a min_path_dp(grid) para generar la matriz de costes acumulados.

    :param grid: Matriz original de costes.
    :return: Tupla con el coste total mínimo y la lista de coordenadas (i, j) de la ruta.
    """
    min_cost, dp = min_path_dp(grid)

    row = len(grid) - 1
    col = len(grid[0]) - 1
    path = []

    while row > 0 and col > 0:
        path.append((row, col))
        if dp[row - 1][col] <= dp[row][col - 1]:
            row -= 1
        else:
            col -= 1

    while row > 0:
        path.append((row, 0))
        row -= 1

    while col > 0:
        path.append((0, col))
        col -= 1

    path.append((0, 0))
    path.reverse()

    return (min_cost, path)

# =============================================================================
# III. Simulación de Movimiento y Difusión mediante Caminata Aleatoria (Random Walk)
# =============================================================================

# III.A El comportamiento de una partícula individual

def simulate_single_walk(steps: int) -> tuple[float, float, float]:
    """
    Simula la trayectoria bidimensional de una sola partícula que parte desde el origen (0.0, 0.0) 
    y da un número determinado de pasos en direcciones aleatorias uniformes [0, 2*pi).

    :param steps: Número de pasos a simular.
    :return: Tupla con la posición final (x, y) y la distancia euclidiana final al origen.
    """
    if steps <= 0:
        return (0.0, 0.0, 0.0)

    x = 0.0
    y = 0.0

    for _ in range(steps):
        theta = random.uniform(0, 2 * math.pi)
        x += math.cos(theta)
        y += math.sin(theta)

    distance = math.sqrt(x**2 + y**2)
    return (x, y, distance)


# III.B El enfoque de Monte Carlo y la Ley de Difusión

def monte_carlo_diffusion_simulation(num_particles: int, num_steps: int) -> float:
    """
    Aplica el método de Monte Carlo simulando un conjunto masivo de partículas independientes 
    para calcular la Distancia Cuadrática Media (R^2).

    :param num_particles: Número total de partículas independientes a simular.
    :param num_steps: Número de pasos por caminata.
    :return: Valor de la Distancia Cuadrática Media (R^2).
    """
    if num_particles <= 0:
        return 0.0

    total_squared_distance = 0.0

    for _ in range(num_particles):
        _, _, distance = simulate_single_walk(num_steps)
        total_squared_distance += distance**2

    return total_squared_distance / num_particles


# III.C Confinamiento y barreras absorbentes

def simulate_particle_with_barrier(steps: int, max_radius: float) -> bool:
    """
    Simula la caminata paso a paso de una partícula evaluando en cada paso si supera 
    un radio límite (barrera absorbente).

    :param steps: Número máximo de pasos.
    :param max_radius: Radio límite de la barrera desde el origen.
    :return: True si la partícula cruza la barrera en algún paso, False en caso contrario.
    """
    x = 0.0
    y = 0.0

    for _ in range(steps):
        theta = random.uniform(0, 2 * math.pi)
        x += math.cos(theta)
        y += math.sin(theta)

        if math.sqrt(x**2 + y**2) > max_radius:
            return True

    return False


def calculate_escape_probability(num_particles: int, num_steps: int, max_radius: float) -> float:
    """
    Estima la probabilidad de escape de un conjunto de partículas en presencia 
    de una barrera absorbente mediante el método de Monte Carlo.

    :param num_particles: Número de partículas a simular.
    :param num_steps: Número máximo de pasos por partícula.
    :param max_radius: Radio de la barrera absorbente.
    :return: Probabilidad de escape expresada en el intervalo [0.0, 1.0].
    """
    if num_particles <= 0:
        return 0.0

    escaped_particles = 0

    for _ in range(num_particles):
        if simulate_particle_with_barrier(num_steps, max_radius):
            escaped_particles += 1

    return escaped_particles / num_particles