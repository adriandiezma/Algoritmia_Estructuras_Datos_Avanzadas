"""
Tests para el Apartado I (Alineamiento de Proteínas) de la Práctica 3.

Uso:
    python test_apartado1.py

Este fichero NO se entrega; es solo para comprobar tu propio p3.py.
Debe estar en la misma carpeta que p3.py.
"""

import random
import unittest

from p3 import (
    needleman_wunsch_matrix,
    needleman_wunsch_backtracking,
    smith_waterman_matrix,
    smith_waterman_backtracking,
)


def score_alignment(aligned1: str, aligned2: str, match: int, mismatch: int, gap: int) -> int:
    """Recalcula la puntuación de un alineamiento ya construido, columna a columna."""
    score = 0
    for a, b in zip(aligned1, aligned2):
        if a == "-" or b == "-":
            score += gap
        elif a == b:
            score += match
        else:
            score += mismatch
    return score


def is_contiguous_substring(sub: str, original: str) -> bool:
    """Comprueba que `sub` aparece como bloque contiguo dentro de `original`."""
    return sub == "" or sub in original


# =============================================================================
# I.A Needleman-Wunsch (alineamiento global)
# =============================================================================

class TestNeedlemanWunsch(unittest.TestCase):

    def test_ejemplo_anexo(self):
        # Secuencia X (columnas) = HEAL, Secuencia Y (filas) = HIEL (enunciado, pág. 9-11)
        matrix = needleman_wunsch_matrix("HEAL", "HIEL")
        esperado = [
            [0, -1, -2, -3, -4],
            [-1, 2, 1, 0, -1],
            [-2, 1, 1, 0, -1],
            [-3, 0, 3, 2, 1],
            [-4, -1, 2, 2, 4],
        ]
        self.assertEqual(matrix, esperado)

        a1, a2, score = needleman_wunsch_backtracking(matrix, "HEAL", "HIEL")
        self.assertEqual(score, 4)
        self.assertEqual(a1, "H-EAL")
        self.assertEqual(a2, "HIE-L")

    def test_bordes_inicializados_con_gap_acumulado(self):
        matrix = needleman_wunsch_matrix("ABC", "DE", gap=-1)
        # Primera fila: 0, -1, -2, -3 ; primera columna: 0, -1, -2
        self.assertEqual(matrix[0], [0, -1, -2, -3])
        self.assertEqual([fila[0] for fila in matrix], [0, -1, -2])

    def test_secuencias_vacias(self):
        matrix = needleman_wunsch_matrix("", "")
        self.assertEqual(matrix, [[0]])
        a1, a2, score = needleman_wunsch_backtracking(matrix, "", "")
        self.assertEqual((a1, a2, score), ("", "", 0))

    def test_una_secuencia_vacia(self):
        # Si seq2 es vacía, el único camino posible es todo gaps en columna
        matrix = needleman_wunsch_matrix("ABC", "")
        a1, a2, score = needleman_wunsch_backtracking(matrix, "ABC", "")
        self.assertEqual(a1, "ABC")
        self.assertEqual(a2, "---")
        self.assertEqual(score, 3 * -1)

    def test_invariantes_con_secuencias_aleatorias(self):
        # Comprobaciones genéricas (no dependen de una matriz "a mano"):
        # 1) el score del backtracking coincide con la celda final de la matriz
        # 2) recalcular el score columna a columna da el mismo resultado
        # 3) quitando los huecos se recupera exactamente seq1 y seq2 originales
        random.seed(42)
        alfabeto = "AB"
        match, mismatch, gap = 2, -1, -1
        for _ in range(30):
            seq1 = "".join(random.choice(alfabeto) for _ in range(random.randint(0, 6)))
            seq2 = "".join(random.choice(alfabeto) for _ in range(random.randint(0, 6)))
            with self.subTest(seq1=seq1, seq2=seq2):
                matrix = needleman_wunsch_matrix(seq1, seq2, match, mismatch, gap)
                a1, a2, score = needleman_wunsch_backtracking(matrix, seq1, seq2, match, mismatch, gap)

                self.assertEqual(score, matrix[len(seq2)][len(seq1)])
                self.assertEqual(score_alignment(a1, a2, match, mismatch, gap), score)
                self.assertEqual(a1.replace("-", ""), seq1)
                self.assertEqual(a2.replace("-", ""), seq2)
                self.assertEqual(len(a1), len(a2))


# =============================================================================
# I.B Smith-Waterman (alineamiento local)
# =============================================================================

class TestSmithWaterman(unittest.TestCase):

    def test_ejemplo_anexo(self):
        # Secuencia X (columnas) = PAWHEAE, Secuencia Y (filas) = HEAL (enunciado, pág. 12-14)
        matrix = smith_waterman_matrix("PAWHEAE", "HEAL")
        esperado = [
            [0, 0, 0, 0, 0, 0, 0, 0],
            [0, 0, 0, 0, 2, 1, 0, 0],
            [0, 0, 0, 0, 1, 4, 3, 2],
            [0, 0, 2, 1, 0, 3, 6, 5],
            [0, 0, 1, 1, 0, 2, 5, 5],
        ]
        self.assertEqual(matrix, esperado)

        sub1, sub2, score = smith_waterman_backtracking(matrix, "PAWHEAE", "HEAL")
        self.assertEqual(score, 6)
        self.assertEqual(sub1, "HEA")
        self.assertEqual(sub2, "HEA")

    def test_bordes_a_cero(self):
        matrix = smith_waterman_matrix("ABC", "DE")
        self.assertEqual(matrix[0], [0, 0, 0, 0])
        self.assertEqual([fila[0] for fila in matrix], [0, 0, 0])

    def test_sin_ninguna_coincidencia_matriz_todo_ceros(self):
        matrix = smith_waterman_matrix("XYZ", "ABC")
        for fila in matrix:
            self.assertTrue(all(v == 0 for v in fila))

        sub1, sub2, score = smith_waterman_backtracking(matrix, "XYZ", "ABC")
        self.assertEqual((sub1, sub2, score), ("", "", 0))

    def test_secuencias_vacias(self):
        matrix = smith_waterman_matrix("", "")
        self.assertEqual(matrix, [[0]])
        sub1, sub2, score = smith_waterman_backtracking(matrix, "", "")
        self.assertEqual((sub1, sub2, score), ("", "", 0))

    def test_ninguna_celda_negativa(self):
        random.seed(7)
        for _ in range(20):
            seq1 = "".join(random.choice("AB") for _ in range(random.randint(0, 6)))
            seq2 = "".join(random.choice("AB") for _ in range(random.randint(0, 6)))
            matrix = smith_waterman_matrix(seq1, seq2)
            with self.subTest(seq1=seq1, seq2=seq2):
                self.assertTrue(all(v >= 0 for fila in matrix for v in fila))

    def test_invariantes_con_secuencias_aleatorias(self):
        # Comprobaciones genéricas:
        # 1) el score coincide con el máximo absoluto de la matriz
        # 2) recalcular el score columna a columna da el mismo resultado
        # 3) quitando los huecos, cada subsecuencia es un trozo contiguo de la original
        random.seed(123)
        alfabeto = "AB"
        match, mismatch, gap = 2, -1, -1
        for _ in range(30):
            seq1 = "".join(random.choice(alfabeto) for _ in range(random.randint(0, 7)))
            seq2 = "".join(random.choice(alfabeto) for _ in range(random.randint(0, 7)))
            with self.subTest(seq1=seq1, seq2=seq2):
                matrix = smith_waterman_matrix(seq1, seq2, match, mismatch, gap)
                sub1, sub2, score = smith_waterman_backtracking(matrix, seq1, seq2, match, mismatch, gap)

                maximo_matriz = max(v for fila in matrix for v in fila)
                self.assertEqual(score, maximo_matriz)
                self.assertEqual(score_alignment(sub1, sub2, match, mismatch, gap), score)
                self.assertTrue(is_contiguous_substring(sub1.replace("-", ""), seq1))
                self.assertTrue(is_contiguous_substring(sub2.replace("-", ""), seq2))
                self.assertEqual(len(sub1), len(sub2))


if __name__ == "__main__":
    unittest.main(verbosity=2)
