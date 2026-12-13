"""
Tests para el Apartado III (Random Walk / Monte Carlo) de la Práctica 3.

Uso (en la misma carpeta que p3.py):
    python test_apartado3.py
    python -m unittest test_apartado3 -v

Este fichero NO se entrega; es solo para comprobar tu propio p3.py.

Tres tipos de test, de más a menos fiables:
  1. Deterministas con ángulos fijados: se sustituye random.uniform por ángulos conocidos para
     comprobar la geometría exacta (el enunciado exige random.uniform(0, 2 * math.pi) en III.A.1).
  2. Deterministas sin mocks: casos en los que el resultado es exacto aunque haya azar
     (p. ej. un radio mayor que el nº de pasos nunca se cruza).
  3. Estadísticos: semilla fija y tolerancias de varias desviaciones típicas, para que no
     fallen por mala suerte aunque cambies el orden de las llamadas a random.
"""

import math
import random
import unittest
from unittest import mock

import p3
from p3 import (
    simulate_single_walk,
    monte_carlo_diffusion_simulation,
    simulate_particle_with_barrier,
    calculate_escape_probability,
)

DOS_PI = 2 * math.pi


class Angulos:
    """Sustituye a random.uniform: devuelve ángulos prefijados y registra cada llamada."""

    def __init__(self, angulos):
        self.angulos = list(angulos)
        self.llamadas = []

    def __call__(self, a, b):
        self.llamadas.append((a, b))
        if len(self.llamadas) > len(self.angulos):
            raise AssertionError(
                f"se pidieron más de {len(self.angulos)} ángulos: la simulación no se detiene cuando debería"
            )
        return self.angulos[len(self.llamadas) - 1]


def con_angulos(angulos):
    falso = Angulos(angulos)
    return falso, mock.patch("p3.random.uniform", new=falso)


class ConSemilla(unittest.TestCase):
    """Base: semilla fija antes de cada test para que los tests estadísticos sean reproducibles."""

    def setUp(self):
        random.seed(20261208)


# =============================================================================
# III.A Una partícula
# =============================================================================

class TestSimulateSingleWalk(ConSemilla):

    def test_cero_pasos_devuelve_ceros_y_no_gasta_azar(self):
        falso, parche = con_angulos([])
        with parche:
            resultado = simulate_single_walk(0)
        self.assertEqual(resultado, (0.0, 0.0, 0.0))
        self.assertTrue(all(isinstance(v, float) for v in resultado), "deben ser float: (0.0, 0.0, 0.0)")
        self.assertEqual(falso.llamadas, [])

    def test_tipos_de_retorno(self):
        for pasos in (1, 5, 50):
            with self.subTest(pasos=pasos):
                resultado = simulate_single_walk(pasos)
                self.assertIsInstance(resultado, tuple)
                self.assertEqual(len(resultado), 3)
                self.assertTrue(all(isinstance(v, float) for v in resultado))

    def test_usa_random_uniform_0_2pi_una_vez_por_paso(self):
        # III.A.1: "theta = random.uniform(0, 2 * math.pi)" en cada paso
        falso, parche = con_angulos([0.0] * 5)
        with parche:
            simulate_single_walk(5)
        self.assertEqual(
            falso.llamadas, [(0, DOS_PI)] * 5,
            "el enunciado exige generar el ángulo con random.uniform(0, 2 * math.pi), una vez por paso",
        )

    def test_angulo_cero_avanza_por_el_eje_x(self):
        _, parche = con_angulos([0.0] * 7)
        with parche:
            x, y, d = simulate_single_walk(7)
        self.assertEqual((x, y, d), (7.0, 0.0, 7.0))

    def test_angulo_90_grados_avanza_por_el_eje_y(self):
        _, parche = con_angulos([math.pi / 2] * 4)
        with parche:
            x, y, d = simulate_single_walk(4)
        self.assertAlmostEqual(x, 0.0, places=9)
        self.assertAlmostEqual(y, 4.0, places=9)
        self.assertAlmostEqual(d, 4.0, places=9)

    def test_x_es_coseno_e_y_es_seno(self):
        _, parche = con_angulos([math.pi / 3])
        with parche:
            x, y, d = simulate_single_walk(1)
        self.assertAlmostEqual(x, 0.5, places=9)
        self.assertAlmostEqual(y, math.sqrt(3) / 2, places=9)
        self.assertAlmostEqual(d, 1.0, places=9)

    def test_pasos_se_acumulan(self):
        _, parche = con_angulos([0.0, math.pi / 2, 0.0])
        with parche:
            x, y, d = simulate_single_walk(3)
        self.assertAlmostEqual(x, 2.0, places=9)
        self.assertAlmostEqual(y, 1.0, places=9)
        self.assertAlmostEqual(d, math.sqrt(5), places=9)

    def test_vuelta_al_origen(self):
        _, parche = con_angulos([0.0, math.pi / 2, math.pi, 3 * math.pi / 2])
        with parche:
            x, y, d = simulate_single_walk(4)
        self.assertAlmostEqual(x, 0.0, places=9)
        self.assertAlmostEqual(y, 0.0, places=9)
        self.assertAlmostEqual(d, 0.0, places=9)

    def test_distancia_es_la_euclidiana_y_no_supera_los_pasos(self):
        for pasos in (1, 2, 3, 10, 100):
            with self.subTest(pasos=pasos):
                x, y, d = simulate_single_walk(pasos)
                self.assertAlmostEqual(d, math.hypot(x, y), places=9)
                self.assertLessEqual(d, pasos + 1e-9)

    def test_un_paso_mide_uno(self):
        for _ in range(200):
            _, _, d = simulate_single_walk(1)
            self.assertAlmostEqual(d, 1.0, places=9)

    def test_las_direcciones_cubren_todo_el_circulo(self):
        n = 2000
        cuadrantes = {}
        for _ in range(n):
            x, y, _ = simulate_single_walk(1)
            clave = (x >= 0, y >= 0)
            cuadrantes[clave] = cuadrantes.get(clave, 0) + 1
        self.assertEqual(len(cuadrantes), 4, f"solo se visitan estos cuadrantes: {sorted(cuadrantes)}")
        for clave, cuenta in cuadrantes.items():
            self.assertTrue(0.20 <= cuenta / n <= 0.30, f"cuadrante {clave}: {cuenta / n:.3f} (esperado ~0.25)")

    def test_estadistica_posicion_media_cero_e_isotropia(self):
        # Para N pasos unitarios y direcciones uniformes: E[x] = E[y] = 0 y E[x²] = E[y²] = N/2
        n_particulas, pasos = 3000, 20
        xs, ys = [], []
        for _ in range(n_particulas):
            x, y, _ = simulate_single_walk(pasos)
            xs.append(x)
            ys.append(y)
        self.assertAlmostEqual(sum(xs) / n_particulas, 0.0, delta=0.35)
        self.assertAlmostEqual(sum(ys) / n_particulas, 0.0, delta=0.35)
        self.assertAlmostEqual(sum(x * x for x in xs) / n_particulas, pasos / 2, delta=1.5)
        self.assertAlmostEqual(sum(y * y for y in ys) / n_particulas, pasos / 2, delta=1.5)

    def test_reproducible_con_semilla_y_no_fija_la_semilla(self):
        random.seed(99)
        a = simulate_single_walk(25)
        random.seed(99)
        b = simulate_single_walk(25)
        self.assertEqual(a, b, "con la misma semilla externa debe salir lo mismo")

        random.seed(99)
        c = simulate_single_walk(25)
        d = simulate_single_walk(25)
        self.assertNotEqual(c, d, "dos llamadas seguidas no deben repetirse (¿fijas la semilla dentro de la función?)")


# =============================================================================
# III.B Monte Carlo y ley de difusión
# =============================================================================

class TestMonteCarloDiffusion(ConSemilla):

    def test_promedia_los_cuadrados_de_las_distancias(self):
        # Distancias 1, 2, 3, 4 -> media de cuadrados = (1+4+9+16)/4 = 7.5
        # (la media de distancias sería 2.5 y el cuadrado de la media 6.25)
        caminatas = [(1.0, 0.0, 1.0), (0.0, 2.0, 2.0), (3.0, 0.0, 3.0), (0.0, 4.0, 4.0)]
        with mock.patch("p3.simulate_single_walk", autospec=True, side_effect=caminatas) as espia:
            resultado = monte_carlo_diffusion_simulation(4, 9)
        self.assertAlmostEqual(resultado, 7.5)
        self.assertEqual(espia.call_count, 4, "debe simular una caminata (III.A.1) por partícula")
        espia.assert_has_calls([mock.call(9)] * 4)

    def test_cada_particula_ejecuta_la_caminata_de_III_A_1(self):
        with mock.patch("p3.simulate_single_walk", autospec=True, return_value=(3.0, 4.0, 5.0)) as espia:
            resultado = monte_carlo_diffusion_simulation(10, 7)
        self.assertAlmostEqual(resultado, 25.0)
        self.assertEqual(espia.call_count, 10)

    def test_tipo_y_signo(self):
        resultado = monte_carlo_diffusion_simulation(20, 10)
        self.assertIsInstance(resultado, float)
        self.assertGreaterEqual(resultado, 0.0)

    def test_un_paso_da_exactamente_uno(self):
        self.assertAlmostEqual(monte_carlo_diffusion_simulation(50, 1), 1.0, places=9)

    def test_cero_pasos_da_cero(self):
        self.assertEqual(monte_carlo_diffusion_simulation(30, 0), 0.0)

    def test_ley_de_difusion_R2_es_aproximadamente_N(self):
        # Los valores de la cuestión III.B.2 (M = 1000, N = 50, 100, 200, 500): R²/N ≈ 1.
        # Desviación típica de R²/N ≈ 1/sqrt(1000) ≈ 0.03; tolerancia 0.2 (más de 6 sigmas).
        for n in (50, 100, 200, 500):
            with self.subTest(pasos=n):
                r2 = monte_carlo_diffusion_simulation(1000, n)
                self.assertAlmostEqual(r2 / n, 1.0, delta=0.2)

    def test_R2_crece_linealmente_con_N(self):
        r2_100 = monte_carlo_diffusion_simulation(1500, 100)
        r2_400 = monte_carlo_diffusion_simulation(1500, 400)
        self.assertTrue(3.2 <= r2_400 / r2_100 <= 4.8, f"R²(400)/R²(100) = {r2_400 / r2_100:.2f} (esperado ~4)")

    def test_reproducible_con_semilla(self):
        random.seed(7)
        a = monte_carlo_diffusion_simulation(50, 20)
        random.seed(7)
        b = monte_carlo_diffusion_simulation(50, 20)
        self.assertEqual(a, b)


# =============================================================================
# III.C Barrera absorbente
# =============================================================================

class TestSimulateParticleWithBarrier(ConSemilla):

    def ejecutar(self, angulos, pasos, radio):
        """Ejecuta la función con ángulos fijados; se salta el test si tu código no usa random.uniform."""
        falso, parche = con_angulos(angulos)
        with parche:
            resultado = simulate_particle_with_barrier(pasos, radio)
        if not falso.llamadas:
            self.skipTest("simulate_particle_with_barrier no usa random.uniform: este test determinista no aplica")
        return resultado, falso

    def test_devuelve_bool(self):
        for pasos, radio in [(1, 0.5), (5, 100.0), (30, 3.0)]:
            with self.subTest(pasos=pasos, radio=radio):
                self.assertIsInstance(simulate_particle_with_barrier(pasos, radio), bool)

    def test_cero_pasos_no_escapa(self):
        self.assertIs(simulate_particle_with_barrier(0, 5.0), False)

    def test_cruza_en_el_paso_justo(self):
        # Ángulo 0: avanza 1 por paso sobre el eje x; tras k pasos está a distancia k.
        resultado, _ = self.ejecutar([0.0] * 2, 2, 2.5)
        self.assertIs(resultado, False, "tras 2 pasos está a distancia 2, que no supera 2.5")
        resultado, _ = self.ejecutar([0.0] * 3, 3, 2.5)
        self.assertIs(resultado, True, "tras 3 pasos está a distancia 3, que supera 2.5")

    def test_igualar_el_radio_no_es_superarlo(self):
        # El enunciado dice "supera un radio límite": distancia == radio no cuenta como cruzar.
        resultado, _ = self.ejecutar([0.0] * 3, 3, 3.0)
        self.assertIs(resultado, False)
        resultado, _ = self.ejecutar([0.0] * 4, 4, 3.0)
        self.assertIs(resultado, True)

    def test_retorna_true_inmediatamente(self):
        # Solo hay 3 ángulos disponibles: si sigue simulando tras cruzar, pedirá un 4.º y fallará.
        resultado, falso = self.ejecutar([0.0] * 3, 1000, 2.5)
        self.assertIs(resultado, True)
        self.assertEqual(len(falso.llamadas), 3)

    def test_evalua_en_cada_paso_y_no_solo_al_final(self):
        # Sale hasta x = 3 (supera 2.5) y vuelve al origen: debe contar como escape (III.C.3).
        angulos = [0.0, 0.0, 0.0, math.pi, math.pi, math.pi]
        resultado, _ = self.ejecutar(angulos, 6, 2.5)
        self.assertIs(resultado, True)

    def test_radio_mayor_que_los_pasos_nunca_escapa(self):
        # Con pasos de longitud 1, en 30 pasos nunca se llega a distancia 31.
        for _ in range(300):
            self.assertIs(simulate_particle_with_barrier(30, 31.0), False)

    def test_radio_menor_que_un_paso_siempre_escapa(self):
        for radio in (0.0, 0.5):
            for _ in range(200):
                self.assertIs(simulate_particle_with_barrier(1, radio), True)


class TestCalculateEscapeProbability(ConSemilla):

    def test_usa_simulate_particle_with_barrier(self):
        # III.C.2: "simule un conjunto de partículas utilizando la función anterior"
        with mock.patch("p3.simulate_particle_with_barrier", autospec=True,
                        side_effect=[True, False, True, True]) as espia:
            resultado = calculate_escape_probability(4, 10, 5.0)
        self.assertAlmostEqual(resultado, 0.75)
        self.assertEqual(espia.call_count, 4)
        espia.assert_has_calls([mock.call(10, 5.0)] * 4)

    def test_todas_o_ninguna(self):
        with mock.patch("p3.simulate_particle_with_barrier", autospec=True, return_value=True):
            self.assertEqual(calculate_escape_probability(8, 10, 5.0), 1.0)
        with mock.patch("p3.simulate_particle_with_barrier", autospec=True, return_value=False):
            self.assertEqual(calculate_escape_probability(8, 10, 5.0), 0.0)

    def test_extremos_exactos_sin_mocks(self):
        self.assertEqual(calculate_escape_probability(300, 30, 31.0), 0.0)
        self.assertEqual(calculate_escape_probability(300, 1, 0.5), 1.0)

    def test_tipo_rango_y_es_fraccion_de_las_particulas(self):
        n = 400
        p = calculate_escape_probability(n, 100, 10.0)
        self.assertIsInstance(p, float)
        self.assertTrue(0.0 <= p <= 1.0, "debe estar en [0.0, 1.0] (no en porcentaje)")
        self.assertAlmostEqual(p * n, round(p * n), places=6, msg="debe ser (escapadas / num_particles)")

    def test_mas_pasos_mas_escapes(self):
        # Cuestión III.C.3: R_max = 15 y 50, 200, 500 pasos (esperado aprox. 0.02, 0.55, 0.92)
        p50 = calculate_escape_probability(1000, 50, 15.0)
        p200 = calculate_escape_probability(1000, 200, 15.0)
        p500 = calculate_escape_probability(1000, 500, 15.0)
        self.assertLess(p50, p200)
        self.assertLess(p200, p500)
        self.assertLess(p50, 0.10)
        self.assertTrue(0.30 < p200 < 0.75, f"p(200 pasos) = {p200:.3f}")
        self.assertGreater(p500, 0.80)

    def test_mas_radio_menos_escapes(self):
        # 100 pasos: radio 5 -> casi todas escapan, radio 10 -> ~0.6, radio 20 -> casi ninguna
        p5 = calculate_escape_probability(1000, 100, 5.0)
        p10 = calculate_escape_probability(1000, 100, 10.0)
        p20 = calculate_escape_probability(1000, 100, 20.0)
        self.assertGreater(p5, p10)
        self.assertGreater(p10, p20)
        self.assertGreater(p5, 0.90)
        self.assertTrue(0.40 < p10 < 0.80, f"p(radio 10) = {p10:.3f}")
        self.assertLess(p20, 0.15)

    def test_reproducible_con_semilla(self):
        random.seed(3)
        a = calculate_escape_probability(100, 50, 8.0)
        random.seed(3)
        b = calculate_escape_probability(100, 50, 8.0)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main(verbosity=2)