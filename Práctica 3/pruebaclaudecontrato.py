"""
Comprobaciones del "contrato" de p3.py con el script de corrección automática
(recuadro "¡Atención!" del enunciado y sección IV "¿Qué tengo que entregar?"):

  - nombres de funciones y de parámetros EXACTOS, con sus valores por defecto,
  - el fichero contiene solo imports y las funciones pedidas (sin código de prueba ni bloques que se
    ejecuten al importar),
  - ningún print, solo se importan math y random, y no se fija la semilla dentro de las funciones.

Uso (en la misma carpeta que p3.py):
    python test_contrato.py

Este fichero NO se entrega; es solo para comprobar tu propio p3.py.
"""

import ast
import inspect
import subprocess
import sys
import unittest
from pathlib import Path

import p3

# nombre -> (parámetros en orden, valores por defecto)
FIRMAS = {
    "needleman_wunsch_matrix": (["seq1", "seq2", "match", "mismatch", "gap"], {"match": 2, "mismatch": -1, "gap": -1}),
    "needleman_wunsch_backtracking": (["matrix", "seq1", "seq2", "match", "mismatch", "gap"], {"match": 2, "mismatch": -1, "gap": -1}),
    "smith_waterman_matrix": (["seq1", "seq2", "match", "mismatch", "gap"], {"match": 2, "mismatch": -1, "gap": -1}),
    "smith_waterman_backtracking": (["matrix", "seq1", "seq2", "match", "mismatch", "gap"], {"match": 2, "mismatch": -1, "gap": -1}),
    "min_path_recursive": (["grid", "i", "j"], {}),
    "min_path_dp": (["grid"], {}),
    "get_optimal_path": (["grid"], {}),
    "simulate_single_walk": (["steps"], {}),
    "monte_carlo_diffusion_simulation": (["num_particles", "num_steps"], {}),
    "simulate_particle_with_barrier": (["steps", "max_radius"], {}),
    "calculate_escape_probability": (["num_particles", "num_steps", "max_radius"], {}),
}


class TestContrato(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.ruta = Path(p3.__file__).resolve()
        cls.arbol = ast.parse(cls.ruta.read_text(encoding="utf-8"))

    def test_funciones_con_nombres_y_parametros_exactos(self):
        for nombre, (parametros, por_defecto) in FIRMAS.items():
            with self.subTest(funcion=nombre):
                self.assertTrue(hasattr(p3, nombre), f"falta la función {nombre}")
                firma = inspect.signature(getattr(p3, nombre))
                self.assertEqual(list(firma.parameters), parametros)
                defectos = {k: v.default for k, v in firma.parameters.items() if v.default is not inspect.Parameter.empty}
                self.assertEqual(defectos, por_defecto)

    def test_solo_las_funciones_pedidas(self):
        definidas = {n.name for n in self.arbol.body if isinstance(n, ast.FunctionDef)}
        self.assertEqual(definidas - set(FIRMAS), set(), "funciones de más (el fichero debe tener solo las pedidas)")
        self.assertEqual(set(FIRMAS) - definidas, set(), "funciones que faltan")

    def test_sin_codigo_ejecutable_a_nivel_de_modulo(self):
        for nodo in self.arbol.body:
            es_docstring = (
                isinstance(nodo, ast.Expr)
                and isinstance(nodo.value, ast.Constant)
                and isinstance(nodo.value.value, str)
            )
            permitido = isinstance(nodo, (ast.Import, ast.ImportFrom, ast.FunctionDef)) or es_docstring
            self.assertTrue(permitido, f"línea {nodo.lineno}: instrucción a nivel de módulo que no es import ni función")

    def test_solo_importa_math_y_random(self):
        importados = set()
        for nodo in ast.walk(self.arbol):
            if isinstance(nodo, ast.Import):
                importados |= {a.name.split(".")[0] for a in nodo.names}
            elif isinstance(nodo, ast.ImportFrom):
                importados.add((nodo.module or "").split(".")[0])
        self.assertLessEqual(importados, {"math", "random"}, "III.A.1: solo se pueden usar los módulos random y math")

    def test_sin_print(self):
        for nodo in ast.walk(self.arbol):
            if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id == "print":
                self.fail(f"línea {nodo.lineno}: hay un print (las funciones no deben escribir nada en pantalla)")

    def test_no_fija_la_semilla(self):
        for nodo in ast.walk(self.arbol):
            if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Attribute) and nodo.func.attr == "seed":
                self.fail(f"línea {nodo.lineno}: III.A.1 prohíbe establecer o modificar la semilla")

    def test_importar_no_imprime_nada(self):
        proceso = subprocess.run(
            [sys.executable, "-c", "import p3"],
            cwd=self.ruta.parent, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        self.assertEqual(proceso.stdout, "", "al importar p3 no debe salir nada por pantalla")

    def test_las_funciones_no_escriben_en_pantalla(self):
        programa = (
            "import p3\n"
            "m = p3.needleman_wunsch_matrix('HEAL', 'HIEL'); p3.needleman_wunsch_backtracking(m, 'HEAL', 'HIEL')\n"
            "m = p3.smith_waterman_matrix('PAWHEAE', 'HEAL'); p3.smith_waterman_backtracking(m, 'PAWHEAE', 'HEAL')\n"
            "g = [[1, 3, 1], [1, 5, 1], [4, 2, 1]]\n"
            "p3.min_path_recursive(g, 2, 2); p3.min_path_dp(g); p3.get_optimal_path(g)\n"
            "p3.simulate_single_walk(5); p3.monte_carlo_diffusion_simulation(5, 5)\n"
            "p3.simulate_particle_with_barrier(5, 2.0); p3.calculate_escape_probability(5, 5, 2.0)\n"
        )
        proceso = subprocess.run(
            [sys.executable, "-c", programa],
            cwd=self.ruta.parent, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(proceso.returncode, 0, proceso.stderr)
        self.assertEqual(proceso.stdout, "", "las funciones no deben escribir nada en pantalla")


if __name__ == "__main__":
    unittest.main(verbosity=2)