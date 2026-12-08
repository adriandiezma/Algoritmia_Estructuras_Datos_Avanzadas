"""
Tests para el Apartado II (Optimización de rutas en una cuadrícula) de la Práctica 3.

Uso (en la misma carpeta que p3.py):
    python test_apartado2.py
    python -m unittest test_apartado2 -v

Este fichero NO se entrega; es solo para comprobar tu propio p3.py.

Cómo funciona: los resultados se contrastan con oráculos independientes escritos aquí
(enumeración de TODAS las rutas, programación dinámica con fila rodante) y las rutas se validan
por propiedades (empieza en (0,0), acaba en (N-1,M-1), solo derecha/abajo, coste = óptimo).
El enunciado no fija cómo desempatar en II.C, así que NO se exige una ruta concreta salvo
cuando el óptimo es único.
"""

import copy
import itertools
import random
import time
import unittest
from unittest import mock

import p3
from p3 import min_path_recursive, min_path_dp, get_optimal_path


# -----------------------------------------------------------------------------
# Oráculos y utilidades independientes (no reutilizan nada de p3.py)
# -----------------------------------------------------------------------------

def todas_las_rutas(grid):
    """Genera TODAS las rutas (0,0) -> (N-1,M-1) con movimientos derecha/abajo."""
    n, m = len(grid), len(grid[0])
    pasos = (n - 1) + (m - 1)
    for posiciones_abajo in itertools.combinations(range(pasos), n - 1):
        abajo = set(posiciones_abajo)
        i = j = 0
        ruta = [(0, 0)]
        for k in range(pasos):
            if k in abajo:
                i += 1
            else:
                j += 1
            ruta.append((i, j))
        yield ruta


def coste_de(grid, ruta):
    return sum(grid[i][j] for i, j in ruta)


def minimo_por_fuerza_bruta(grid):
    return min(coste_de(grid, ruta) for ruta in todas_las_rutas(grid))


def minimo_con_fila_rodante(grid):
    """Coste mínimo con otro enfoque (una sola fila en memoria); válido para cuadrículas grandes."""
    anterior = None
    for fila in grid:
        actual = []
        for j, valor in enumerate(fila):
            if anterior is None and j == 0:
                actual.append(valor)
            elif anterior is None:
                actual.append(actual[j - 1] + valor)
            elif j == 0:
                actual.append(anterior[0] + valor)
            else:
                actual.append(min(anterior[j], actual[j - 1]) + valor)
        anterior = actual
    return anterior[-1]


def cuadricula_aleatoria(rng, n, m, minimo=1, maximo=9):
    return [[rng.randint(minimo, maximo) for _ in range(m)] for _ in range(n)]


def cuadricula_con_camino_unico(rng, n, m):
    """Coste 1 sobre una ruta aleatoria y 100 en el resto: esa ruta es el ÚNICO óptimo."""
    pasos = ["abajo"] * (n - 1) + ["derecha"] * (m - 1)
    rng.shuffle(pasos)
    grid = [[100] * m for _ in range(n)]
    grid[0][0] = 1
    i = j = 0
    ruta = [(0, 0)]
    for paso in pasos:
        if paso == "abajo":
            i += 1
        else:
            j += 1
        grid[i][j] = 1
        ruta.append((i, j))
    return grid, ruta


def llamadas_esperadas(i, j):
    """Nº de llamadas de una recursión pura con los casos base que da el enunciado."""
    if i == 0 and j == 0:
        return 1
    if i == 0:
        return 1 + llamadas_esperadas(0, j - 1)
    if j == 0:
        return 1 + llamadas_esperadas(i - 1, 0)
    return 1 + llamadas_esperadas(i - 1, j) + llamadas_esperadas(i, j - 1)


def comprobar_ruta_valida(test, grid, ruta):
    n, m = len(grid), len(grid[0])
    test.assertIsInstance(ruta, list)
    test.assertEqual(len(ruta), n + m - 1, "la ruta debe tener N+M-1 celdas")
    test.assertEqual(ruta[0], (0, 0), "la ruta debe empezar en (0, 0)")
    test.assertEqual(ruta[-1], (n - 1, m - 1), "la ruta debe acabar en (N-1, M-1)")
    for celda in ruta:
        test.assertIsInstance(celda, tuple, "cada celda debe ser una tupla (i, j)")
        test.assertTrue(0 <= celda[0] < n and 0 <= celda[1] < m, f"celda fuera de la cuadrícula: {celda}")
    for (i0, j0), (i1, j1) in zip(ruta, ruta[1:]):
        test.assertIn((i1 - i0, j1 - j0), [(1, 0), (0, 1)], f"paso inválido {(i0, j0)} -> {(i1, j1)}")


EJEMPLO = [
    [1, 3, 1],
    [1, 5, 1],
    [4, 2, 1],
]
EJEMPLO_DP = [
    [1, 4, 5],
    [2, 7, 6],
    [6, 8, 7],
]
EJEMPLO_RUTA = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]  # único óptimo, coste 7


# =============================================================================
# II.A Recursividad ingenua
# =============================================================================

class TestMinPathRecursive(unittest.TestCase):

    def test_ejemplo(self):
        self.assertEqual(min_path_recursive(EJEMPLO, 2, 2), 7)

    def test_caso_base_origen(self):
        self.assertEqual(min_path_recursive([[7]], 0, 0), 7)
        self.assertEqual(min_path_recursive(EJEMPLO, 0, 0), 1)

    def test_primera_fila_solo_viene_de_la_izquierda(self):
        grid = [[1, 2, 3], [100, 100, 100]]
        self.assertEqual(min_path_recursive(grid, 0, 2), 6)

    def test_primera_columna_solo_viene_de_arriba(self):
        grid = [[1, 100], [2, 100], [3, 100]]
        self.assertEqual(min_path_recursive(grid, 2, 0), 6)

    def test_cada_celda_coincide_con_la_fuerza_bruta(self):
        # Coste de llegar a (i, j) = óptimo de la subcuadrícula [0..i] x [0..j] (con negativos incluidos)
        rng = random.Random(1)
        for _ in range(10):
            n, m = rng.randint(1, 5), rng.randint(1, 5)
            grid = cuadricula_aleatoria(rng, n, m, -3, 9)
            for i in range(n):
                for j in range(m):
                    sub = [fila[: j + 1] for fila in grid[: i + 1]]
                    with self.subTest(grid=grid, celda=(i, j)):
                        self.assertEqual(min_path_recursive(grid, i, j), minimo_por_fuerza_bruta(sub))

    def test_cuadriculas_rectangulares(self):
        rng = random.Random(2)
        for n, m in [(1, 6), (6, 1), (2, 5), (5, 2), (3, 7), (7, 3)]:
            grid = cuadricula_aleatoria(rng, n, m)
            with self.subTest(n=n, m=m):
                self.assertEqual(min_path_recursive(grid, n - 1, m - 1), minimo_por_fuerza_bruta(grid))

    def test_no_modifica_la_cuadricula(self):
        grid = cuadricula_aleatoria(random.Random(3), 4, 4)
        copia = copy.deepcopy(grid)
        min_path_recursive(grid, 3, 3)
        self.assertEqual(grid, copia)

    def test_es_recursion_pura_sin_memoizacion(self):
        # II.A pide recursión pura SIN memoización: el nº de llamadas debe ser el del árbol completo.
        grid = cuadricula_aleatoria(random.Random(4), 4, 5)
        with mock.patch("p3.min_path_recursive", autospec=True, side_effect=p3.min_path_recursive) as espia:
            resultado = p3.min_path_recursive(grid, 3, 4)
        self.assertEqual(resultado, minimo_por_fuerza_bruta(grid))
        self.assertEqual(
            espia.call_count, llamadas_esperadas(3, 4),
            "II.A pide recursión pura (cada llamada recursiva pasa por min_path_recursive) y sin "
            "memoización: el nº de llamadas no coincide con el del árbol de recursión completo",
        )


# =============================================================================
# II.B Programación dinámica
# =============================================================================

class TestMinPathDp(unittest.TestCase):

    def test_ejemplo(self):
        coste, dp = min_path_dp(EJEMPLO)
        self.assertEqual(coste, 7)
        self.assertEqual(dp, EJEMPLO_DP)

    def test_tipos_y_dimensiones(self):
        grid = cuadricula_aleatoria(random.Random(5), 3, 6)
        resultado = min_path_dp(grid)
        self.assertIsInstance(resultado, tuple)
        self.assertEqual(len(resultado), 2)
        coste, dp = resultado
        self.assertIsInstance(coste, int)
        self.assertEqual(len(dp), 3)
        self.assertTrue(all(len(fila) == 6 for fila in dp))
        self.assertEqual(dp[-1][-1], coste)
        self.assertEqual(dp[0][0], grid[0][0])

    def test_una_celda_una_fila_y_una_columna(self):
        self.assertEqual(min_path_dp([[5]]), (5, [[5]]))
        self.assertEqual(min_path_dp([[1, 2, 3, 4]]), (10, [[1, 3, 6, 10]]))
        self.assertEqual(min_path_dp([[1], [2], [3], [4]]), (10, [[1], [3], [6], [10]]))

    def test_bordes_son_sumas_acumuladas(self):
        grid = cuadricula_aleatoria(random.Random(6), 5, 6)
        _, dp = min_path_dp(grid)
        for j in range(6):
            self.assertEqual(dp[0][j], sum(grid[0][: j + 1]))
        for i in range(5):
            self.assertEqual(dp[i][0], sum(fila[0] for fila in grid[: i + 1]))

    def test_recurrencia_en_cada_celda(self):
        grid = cuadricula_aleatoria(random.Random(7), 6, 5, -3, 9)
        _, dp = min_path_dp(grid)
        for i in range(1, 6):
            for j in range(1, 5):
                self.assertEqual(dp[i][j], grid[i][j] + min(dp[i - 1][j], dp[i][j - 1]), f"celda {(i, j)}")

    def test_coste_coincide_con_la_fuerza_bruta(self):
        rng = random.Random(8)
        for _ in range(60):
            n, m = rng.randint(1, 6), rng.randint(1, 6)
            grid = cuadricula_aleatoria(rng, n, m, -3, 9)  # el enunciado dice que con negativos también es válido
            with self.subTest(grid=grid):
                self.assertEqual(min_path_dp(grid)[0], minimo_por_fuerza_bruta(grid))

    def test_ceros(self):
        self.assertEqual(min_path_dp([[0, 0], [0, 0]]), (0, [[0, 0], [0, 0]]))

    def test_coincide_con_la_recursiva_en_todas_las_celdas(self):
        rng = random.Random(9)
        for _ in range(10):
            n, m = rng.randint(1, 6), rng.randint(1, 6)
            grid = cuadricula_aleatoria(rng, n, m)
            _, dp = min_path_dp(grid)
            for i in range(n):
                for j in range(m):
                    self.assertEqual(dp[i][j], min_path_recursive(grid, i, j), f"celda {(i, j)}")

    def test_no_modifica_la_cuadricula_ni_comparte_filas_con_ella(self):
        grid = cuadricula_aleatoria(random.Random(10), 4, 4)
        copia = copy.deepcopy(grid)
        _, dp = min_path_dp(grid)
        self.assertEqual(grid, copia)
        self.assertIsNot(dp, grid)
        dp[0][0] += 1000
        self.assertEqual(grid, copia, "dp no debe compartir filas con grid")

    def test_15x15_es_instantaneo(self):
        # II.D: con 15x15 la recursiva colapsa y la DP debe ser inmediata
        grid = cuadricula_aleatoria(random.Random(11), 15, 15)
        t0 = time.perf_counter()
        coste, _ = min_path_dp(grid)
        self.assertLess(time.perf_counter() - t0, 0.5)
        self.assertEqual(coste, minimo_con_fila_rodante(grid))

    def test_cuadricula_grande_y_rectangular(self):
        grid = cuadricula_aleatoria(random.Random(12), 300, 200, -5, 20)
        coste, dp = min_path_dp(grid)
        self.assertEqual(coste, minimo_con_fila_rodante(grid))
        self.assertEqual((len(dp), len(dp[0])), (300, 200))


# =============================================================================
# II.C Reconstrucción de la ruta óptima
# =============================================================================

class TestGetOptimalPath(unittest.TestCase):

    def test_ejemplo(self):
        coste, ruta = get_optimal_path(EJEMPLO)
        self.assertEqual(coste, 7)
        self.assertEqual(ruta, EJEMPLO_RUTA)

    def test_tipos_de_retorno(self):
        resultado = get_optimal_path(EJEMPLO)
        self.assertIsInstance(resultado, tuple)
        self.assertEqual(len(resultado), 2)
        self.assertIsInstance(resultado[0], int)
        self.assertIsInstance(resultado[1], list)

    def test_una_celda_una_fila_y_una_columna(self):
        self.assertEqual(get_optimal_path([[5]]), (5, [(0, 0)]))
        self.assertEqual(get_optimal_path([[1, 2, 3]]), (6, [(0, 0), (0, 1), (0, 2)]))
        self.assertEqual(get_optimal_path([[1], [2], [3]]), (6, [(0, 0), (1, 0), (2, 0)]))

    def test_rutas_validas_y_optimas_en_cuadriculas_aleatorias(self):
        rng = random.Random(13)
        for _ in range(60):
            n, m = rng.randint(1, 6), rng.randint(1, 6)
            grid = cuadricula_aleatoria(rng, n, m, -3, 9)
            with self.subTest(grid=grid):
                coste, ruta = get_optimal_path(grid)
                comprobar_ruta_valida(self, grid, ruta)
                self.assertEqual(coste, minimo_por_fuerza_bruta(grid))
                self.assertEqual(coste_de(grid, ruta), coste, "la ruta devuelta no cuesta lo que dice el coste")

    def test_ruta_exacta_cuando_el_optimo_es_unico(self):
        rng = random.Random(14)
        for _ in range(60):
            n, m = rng.randint(1, 8), rng.randint(1, 8)
            grid, esperada = cuadricula_con_camino_unico(rng, n, m)
            with self.subTest(grid=grid):
                coste, ruta = get_optimal_path(grid)
                self.assertEqual(ruta, esperada)
                self.assertEqual(coste, n + m - 1)

    def test_con_empates_devuelve_alguna_ruta_optima(self):
        # Aquí hay muchísimos óptimos; el enunciado no fija desempate, así que solo se valida la ruta.
        for grid in ([[1] * 5 for _ in range(5)], [[0] * 4 for _ in range(3)], [[2, 2], [2, 2]]):
            with self.subTest(grid=grid):
                coste, ruta = get_optimal_path(grid)
                comprobar_ruta_valida(self, grid, ruta)
                self.assertEqual(coste, minimo_por_fuerza_bruta(grid))
                self.assertEqual(coste_de(grid, ruta), coste)

    def test_coste_coincide_con_min_path_dp(self):
        grid = cuadricula_aleatoria(random.Random(15), 7, 9)
        self.assertEqual(get_optimal_path(grid)[0], min_path_dp(grid)[0])

    def test_invoca_a_min_path_dp(self):
        # El enunciado: "esta función debe invocar a la función min_path_dp(grid)"
        grid = copy.deepcopy(EJEMPLO)
        with mock.patch("p3.min_path_dp", autospec=True, side_effect=p3.min_path_dp) as espia:
            get_optimal_path(grid)
        espia.assert_called_once_with(grid)

    def test_no_modifica_la_cuadricula(self):
        grid = cuadricula_aleatoria(random.Random(16), 5, 5)
        copia = copy.deepcopy(grid)
        get_optimal_path(grid)
        self.assertEqual(grid, copia)

    def test_cuadricula_grande(self):
        grid = cuadricula_aleatoria(random.Random(17), 150, 120, -5, 20)
        coste, ruta = get_optimal_path(grid)
        comprobar_ruta_valida(self, grid, ruta)
        self.assertEqual(coste, minimo_con_fila_rodante(grid))
        self.assertEqual(coste_de(grid, ruta), coste)


if __name__ == "__main__":
    unittest.main(verbosity=2)