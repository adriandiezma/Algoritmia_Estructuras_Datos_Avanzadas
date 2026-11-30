import math
import random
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

lista = needleman_wunsch_matrix("CAT", "CT")
print(lista)