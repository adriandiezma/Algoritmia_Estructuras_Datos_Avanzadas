# test_p1.py
import os
os.environ.setdefault("MPLBACKEND", "Agg")  # sin ventanas al importar matplotlib
import random
import numpy as np
from p1 import (time_measure, find_duplicates, has_sum_pair, rle_encode_naive,
                rle_encode_optimized, dataprep_sum_pair_hit, dataprep_sum_pair_miss,
                dataprep_rle, init_cd, union, find, cd_2_dict, ccs)

random.seed(0)


def partition(d):
    """Dict de componentes -> lista ordenada de listas ordenadas (sin depender del representante)."""
    return sorted(sorted(v) for v in d.values())


# ---------------- time_measure (solo formato, parámetros pequeños) ----------------
calls = {"data": 0, "f": 0}


def _prep(n):
    calls["data"] += 1
    return list(range(n))


def _f(lst):
    calls["f"] += 1
    return sum(lst)


res = time_measure(_f, _prep, [10, 20], Nrep=5, Nstat=3)
assert isinstance(res, list) and len(res) == 2, "time_measure: debe devolver una lista de len(Nlist) elementos"
assert all(isinstance(r, tuple) and len(r) == 2 for r in res), "time_measure: cada elemento debe ser una tupla (media, varianza)"
assert all(m >= 0 and v >= 0 for m, v in res), "time_measure: media y varianza no pueden ser negativas"
assert calls["data"] == 2 * 3, "time_measure: dataprep debe llamarse Nstat veces por cada n"
assert calls["f"] == 2 * 3 * 5, "time_measure: f debe llamarse Nrep veces por cada dato generado"

# ---------------- find_duplicates ----------------
assert find_duplicates([4, 1, 2, 1, 3, 4, 1]) == [1, 4], "find_duplicates: ejemplo A del enunciado"
assert find_duplicates([10, 20, 10, 10, 30]) == [10], "find_duplicates: ejemplo B (sin repetir en la salida)"
assert find_duplicates([1, 2, 3]) == [] and find_duplicates([]) == [], "find_duplicates: sin duplicados / lista vacía"
assert find_duplicates([7]) == [], "find_duplicates: n=1"
assert find_duplicates([-1, 2, -1, 0, 0]) == [-1, 0], "find_duplicates: negativos y orden de primera repetición"

# ---------------- has_sum_pair ----------------
assert has_sum_pair(([1, 4, 7, 12, 3], 11)) is True, "has_sum_pair: ejemplo A (4 + 7)"
assert has_sum_pair(([5, 8, 3], 10)) is False, "has_sum_pair: ejemplo B (no vale 5 + 5 con el mismo índice)"
assert has_sum_pair(([], 5)) is False and has_sum_pair(([5], 10)) is False, "has_sum_pair: n=0 y n=1"
assert has_sum_pair(([5, 5], 10)) is True, "has_sum_pair: dos elementos iguales en posiciones distintas"
assert has_sum_pair(([-3, 8, 0], 5)) is True and has_sum_pair(([0, 1], 0)) is False, "has_sum_pair: negativos y ceros"

# ---------------- dataprep ----------------
for n in (2, 10, 100):
    for _ in range(10):
        lst, target = dataprep_sum_pair_hit(n)
        assert len(lst) == n and has_sum_pair((lst, target)), f"dataprep_sum_pair_hit(n={n}): debe existir un par"
for n in (1, 2, 10, 100):
    for _ in range(10):
        lst, target = dataprep_sum_pair_miss(n)
        assert len(lst) == n and not has_sum_pair((lst, target)), f"dataprep_sum_pair_miss(n={n}): no debe existir par"
for n in (0, 1, 2, 50):
    assert len(dataprep_rle(n)) == n, f"dataprep_rle: la longitud debe ser exactamente n={n}"

# ---------------- RLE ----------------
colours = ["R", "R", "R", "G", "G", "B", "R", "R", "R", "R"]
pixels = [0, 0, 0, 0, 0, 255, 255, 255, 0, 0]
for enc in (rle_encode_naive, rle_encode_optimized):
    name = enc.__name__
    assert enc(colours) == [("R", 3), ("G", 2), ("B", 1), ("R", 4)], f"{name}: ejemplo A (colores)"
    assert enc(pixels) == [(0, 5), (255, 3), (0, 2)], f"{name}: ejemplo B (píxeles)"
    assert enc(['A', 'A', 'A', 'B', 'B', 'C', 'A']) == [('A', 3), ('B', 2), ('C', 1), ('A', 1)], f"{name}: la racha que reaparece es una tupla nueva"
    assert enc([]) == [] and enc([9]) == [(9, 1)], f"{name}: lista vacía y n=1"
    assert enc([1, 2, 3]) == [(1, 1), (2, 1), (3, 1)], f"{name}: sin rachas"
data = dataprep_rle(200)
assert rle_encode_naive(data) == rle_encode_optimized(data), "RLE: naive y optimized deben dar el mismo resultado"

# ---------------- init_cd ----------------
a = init_cd(5)
assert isinstance(a, np.ndarray) and a.tolist() == [-1] * 5, "init_cd: array de n valores -1"
assert init_cd(0).shape == (0,) and init_cd(1).tolist() == [-1], "init_cd: n=0 y n=1"

# ---------------- find (compresión de caminos) ----------------
p = np.array([1, 2, 3, -1])
assert find(0, p) == 3, "find: debe devolver el representante de la cadena 0->1->2->3"
assert p[0] == 3 and p[1] == 3 and p[2] == 3, "find: debe comprimir el camino (todos apuntan a la raíz)"
assert find(3, p) == 3 and find(2, init_cd(3)) == 2, "find: una raíz es su propio representante"

# ---------------- union (por rangos) ----------------
a = init_cd(4)
r = union(0, 1, a)
assert r in (0, 1) and find(0, a) == find(1, a) == r, "union: devuelve el representante común de la unión"
assert union(r, 2, a) == r and find(2, a) == r, "union por rangos: el árbol más alto sigue siendo la raíz"
assert union(r, r, a) == r, "union: unir un representante consigo mismo no cambia nada"
assert find(3, a) == 3 and union(find(0, a), 3, a) == r, "union por rangos: con 3 vértices ya unidos la raíz se mantiene"

# ---------------- cd_2_dict ----------------
a = init_cd(5)
union(0, 1, a)
union(find(2, a), find(3, a), a)
d = cd_2_dict(a)
assert partition(d) == [[0, 1], [2, 3], [4]], "cd_2_dict: subconjuntos correctos"
assert all(k in v for k, v in d.items()), "cd_2_dict: cada lista debe incluir a su representante"
assert partition(cd_2_dict(init_cd(3))) == [[0], [1], [2]] and cd_2_dict(init_cd(0)) == {}, "cd_2_dict: CD vacío / todo singletons"

# ---------------- ccs ----------------
edges = [(0, 1), (0, 3), (1, 2), (1, 4), (3, 4), (4, 5), (4, 6), (5, 6)]
assert partition(ccs(7, edges)) == [list(range(7))], "ccs: el grafo del enunciado es conexo"
assert partition(ccs(5, [])) == [[0], [1], [2], [3], [4]], "ccs: 5 vértices sin ramas -> 5 componentes"
assert ccs(0, []) == {}, "ccs: n=0"
base = [(0, 1), (2, 3)]
assert partition(ccs(5, base + [(1, 0), (0, 1), (3, 2), (4, 4)])) == partition(ccs(5, base)) == [[0, 1], [2, 3], [4]], \
    "ccs: ramas repetidas, invertidas o bucles no cambian el resultado"
assert partition(ccs(6, [(0, 1), (2, 3), (4, 5), (1, 2)])) == [[0, 1, 2, 3], [4, 5]], "ccs: dos componentes"

print("Tests p1 superados.")