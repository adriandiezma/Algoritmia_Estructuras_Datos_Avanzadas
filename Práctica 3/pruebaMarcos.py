import math
import random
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

lista = needleman_wunsch_matrix("HEAL", "HIEL")
print(lista)
print(needleman_wunsch_backtracking(lista, "HEAL", "HIEL"))