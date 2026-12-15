# test_p3.py
import math
import random
from p3 import (needleman_wunsch_matrix, needleman_wunsch_backtracking,
                smith_waterman_matrix, smith_waterman_backtracking,
                min_path_recursive, min_path_dp, get_optimal_path,
                simulate_single_walk, monte_carlo_diffusion_simulation,
                simulate_particle_with_barrier, calculate_escape_probability)

random.seed(12345)

# ---------------- needleman_wunsch_matrix (seq1 en columnas, seq2 en filas) ----------------
NW = [[0, -1, -2, -3, -4], [-1, 2, 1, 0, -1], [-2, 1, 1, 0, -1], [-3, 0, 3, 2, 1], [-4, -1, 2, 2, 4]]
assert needleman_wunsch_matrix("HEAL", "HIEL") == NW, "NW matrix: ejemplo del anexo (HEAL / HIEL)"
assert needleman_wunsch_matrix("", "") == [[0]], "NW matrix: ambas cadenas vacías"
assert needleman_wunsch_matrix("AB", "") == [[0, -1, -2]] and needleman_wunsch_matrix("", "AB") == [[0], [-1], [-2]], \
    "NW matrix: una cadena vacía (solo huecos)"
assert needleman_wunsch_matrix("A", "A") == [[0, -1], [-1, 2]], "NW matrix: n=1, match"
assert needleman_wunsch_matrix("A", "C", 3, -2, -4) == [[0, -4], [-4, -2]], "NW matrix: parámetros de puntuación personalizados"

# ---------------- needleman_wunsch_backtracking ----------------
assert needleman_wunsch_backtracking(NW, "HEAL", "HIEL") == ("H-EAL", "HIE-L", 4), "NW backtracking: ejemplo del anexo"
assert needleman_wunsch_backtracking([[0]], "", "") == ("", "", 0), "NW backtracking: cadenas vacías"
assert needleman_wunsch_backtracking(needleman_wunsch_matrix("AB", ""), "AB", "") == ("AB", "--", -2), "NW backtracking: seq2 vacía"
m = needleman_wunsch_matrix("A", "AA")
assert needleman_wunsch_backtracking(m, "A", "AA") == ("-A", "AA", 1), "NW backtracking: empate diagonal > arriba"
m = needleman_wunsch_matrix("AB", "BA")
assert needleman_wunsch_backtracking(m, "AB", "BA") == ("AB-", "-BA", 0), "NW backtracking: empate arriba > izquierda"

# ---------------- smith_waterman_matrix (misma orientación que el anexo: seq1=X arriba, seq2=Y a la izquierda) ----------------
SW = [[0, 0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 2, 1, 0, 0], [0, 0, 0, 0, 1, 4, 3, 2],
      [0, 0, 2, 1, 0, 3, 6, 5], [0, 0, 1, 1, 0, 2, 5, 5]]
assert smith_waterman_matrix("PAWHEAE", "HEAL") == SW, "SW matrix: ejemplo del anexo (PAWHEAE / HEAL)"
assert smith_waterman_matrix("", "") == [[0]] and smith_waterman_matrix("AB", "") == [[0, 0, 0]], "SW matrix: cadenas vacías"
assert all(v >= 0 for fila in smith_waterman_matrix("AAAA", "CCCC") for v in fila), "SW matrix: nunca hay valores negativos"
assert smith_waterman_matrix("A", "A") == [[0, 0], [0, 2]], "SW matrix: n=1, match"
assert smith_waterman_matrix("A", "C") == [[0, 0], [0, 0]], "SW matrix: n=1, mismatch se trunca a 0"

# ---------------- smith_waterman_backtracking ----------------
assert smith_waterman_backtracking(SW, "PAWHEAE", "HEAL") == ("HEA", "HEA", 6), "SW backtracking: ejemplo del anexo"
assert smith_waterman_backtracking([[0]], "", "") == ("", "", 0), "SW backtracking: cadenas vacías"
m = smith_waterman_matrix("AAA", "TTT")
assert smith_waterman_backtracking(m, "AAA", "TTT") == ("", "", 0), "SW backtracking: sin similitud, alineamiento vacío"
m = smith_waterman_matrix("ABZZZZCD", "ABCD")
assert smith_waterman_backtracking(m, "ABZZZZCD", "ABCD") == ("AB", "AB", 4), "SW backtracking: con varios máximos se elige el primero"
m = smith_waterman_matrix("abc", "ABC")
assert smith_waterman_backtracking(m, "abc", "ABC") == ("", "", 0), "SW: distingue mayúsculas de minúsculas"

# ---------------- min_path_recursive ----------------
G = [[1, 3, 1], [1, 5, 1], [4, 2, 1]]
assert min_path_recursive(G, 2, 2) == 7, "min_path_recursive: ruta mínima 1+3+1+1+1"
assert min_path_recursive(G, 0, 0) == 1, "min_path_recursive: caso base (0,0)"
assert min_path_recursive(G, 0, 2) == 5 and min_path_recursive(G, 2, 0) == 6, "min_path_recursive: primera fila y primera columna"
assert min_path_recursive([[5]], 0, 0) == 5, "min_path_recursive: cuadrícula 1x1"
assert min_path_recursive([[1, -5], [2, 3]], 1, 1) == -1, "min_path_recursive: costes negativos"

# ---------------- min_path_dp ----------------
cost, dp = min_path_dp(G)
assert cost == 7 and dp == [[1, 4, 5], [2, 7, 6], [6, 8, 7]], "min_path_dp: coste y matriz dp del ejemplo"
assert min_path_dp([[5]]) == (5, [[5]]), "min_path_dp: 1x1"
assert min_path_dp([[1, 2, 3]]) == (6, [[1, 3, 6]]) and min_path_dp([[1], [2], [3]]) == (6, [[1], [3], [6]]), "min_path_dp: una fila / una columna"
assert min_path_dp([[1, -5], [2, 3]])[0] == -1, "min_path_dp: costes negativos"
for _ in range(5):
    g = [[random.randint(1, 9) for _ in range(5)] for _ in range(4)]
    assert min_path_dp(g)[0] == min_path_recursive(g, 3, 4), "min_path_dp: debe coincidir con la versión recursiva"

# ---------------- get_optimal_path ----------------
assert get_optimal_path(G) == (7, [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]), "get_optimal_path: ruta del ejemplo"
assert get_optimal_path([[5]]) == (5, [(0, 0)]), "get_optimal_path: 1x1"
assert get_optimal_path([[1, 2, 3]]) == (6, [(0, 0), (0, 1), (0, 2)]), "get_optimal_path: una fila"
assert get_optimal_path([[1], [2], [3]]) == (6, [(0, 0), (1, 0), (2, 0)]), "get_optimal_path: una columna"
for _ in range(5):
    g = [[random.randint(-3, 9) for _ in range(5)] for _ in range(4)]
    c, path = get_optimal_path(g)
    pasos_ok = all((b[0] - a[0], b[1] - a[1]) in ((1, 0), (0, 1)) for a, b in zip(path, path[1:]))
    assert path[0] == (0, 0) and path[-1] == (3, 4) and pasos_ok, "get_optimal_path: ruta válida (solo derecha/abajo)"
    assert sum(g[i][j] for i, j in path) == c == min_path_dp(g)[0], "get_optimal_path: el coste de la ruta es el mínimo"

# ---------------- simulate_single_walk ----------------
assert simulate_single_walk(0) == (0.0, 0.0, 0.0), "simulate_single_walk: steps=0"
x, y, d = simulate_single_walk(1)
assert all(isinstance(v, float) for v in (x, y, d)) and abs(d - 1.0) < 1e-9, "simulate_single_walk: un paso mide 1"
x, y, d = simulate_single_walk(50)
assert abs(d - math.hypot(x, y)) < 1e-9 and 0.0 <= d <= 50.0 + 1e-9, "simulate_single_walk: d = sqrt(x²+y²) y 0 <= d <= steps"
random.seed(7); a = simulate_single_walk(30)
random.seed(7); b = simulate_single_walk(30)
assert a == b, "simulate_single_walk: usa random sin reiniciar la semilla (reproducible desde fuera)"
assert simulate_single_walk(50) != simulate_single_walk(50), "simulate_single_walk: dos caminatas distintas (aleatorio)"

# ---------------- monte_carlo_diffusion_simulation ----------------
r = monte_carlo_diffusion_simulation(10, 1)
assert isinstance(r, float) and abs(r - 1.0) < 1e-9, "monte_carlo: con 1 paso <R²> = 1 exacto"
assert monte_carlo_diffusion_simulation(5, 0) == 0.0, "monte_carlo: 0 pasos -> <R²> = 0"
assert monte_carlo_diffusion_simulation(0, 10) == 0.0, "monte_carlo: 0 partículas -> 0.0 (sin dividir por cero)"
for N in (50, 200):
    ratio = monte_carlo_diffusion_simulation(1000, N) / N
    assert 0.8 < ratio < 1.2, f"monte_carlo: <R²>/N debería rondar 1 (N={N}), obtenido {ratio:.3f}"

# ---------------- simulate_particle_with_barrier ----------------
assert simulate_particle_with_barrier(0, 5.0) is False, "barrier: 0 pasos nunca escapa"
assert simulate_particle_with_barrier(1, 0.5) is True, "barrier: tras 1 paso (distancia 1) supera radio 0.5"
assert simulate_particle_with_barrier(10, 1000.0) is False, "barrier: radio inalcanzable en 10 pasos"
assert isinstance(simulate_particle_with_barrier(20, 5.0), bool), "barrier: devuelve bool"
for semilla in range(100):  # hay que comprobar en CADA paso, no solo al final
    random.seed(semilla)
    x = y = maxd = 0.0
    for _ in range(100):
        t = random.uniform(0, 2 * math.pi)
        x += math.cos(t); y += math.sin(t)
        maxd = max(maxd, math.hypot(x, y))
    if maxd - math.hypot(x, y) > 1e-3:
        R = (maxd + math.hypot(x, y)) / 2
        random.seed(semilla)
        assert simulate_particle_with_barrier(100, R) is True, "barrier: debe detectar el cruce a mitad de camino aunque acabe dentro"
        break
else:
    raise AssertionError("test mal planteado: ninguna semilla cruza y vuelve a entrar")

# ---------------- calculate_escape_probability ----------------
p = calculate_escape_probability(50, 20, 5.0)
assert isinstance(p, float) and 0.0 <= p <= 1.0, "escape_probability: debe estar en [0.0, 1.0]"
assert calculate_escape_probability(30, 10, 1000.0) == 0.0, "escape_probability: radio enorme -> 0.0"
assert calculate_escape_probability(30, 1, 0.5) == 1.0, "escape_probability: radio 0.5 y 1 paso -> 1.0"
assert calculate_escape_probability(0, 10, 5.0) == 0.0, "escape_probability: 0 partículas -> 0.0"
assert calculate_escape_probability(300, 500, 15) > calculate_escape_probability(300, 50, 15), \
    "escape_probability: más pasos permitidos -> mayor probabilidad de escape"

print("Tests p3 superados.")