# test_p2.py
from p2 import (greedy_change, optimal_change, compare_change, activity_selection,
                generate_activities, job_scheduling, generate_jobs)

# ---------------- greedy_change ----------------
assert greedy_change([50, 20, 10, 5, 2, 1], 87) == ([50, 20, 10, 5, 2], 0), "greedy_change: ejemplo 1"
assert greedy_change([4, 3, 1], 6) == ([4, 1, 1], 0), "greedy_change: ejemplo 2 (exacta pero no óptima)"
assert greedy_change([5, 3], 7) == ([5], 2), "greedy_change: ejemplo 3 (no alcanza la cantidad)"
assert greedy_change([1, 5, 2], 0) == ([], 0) and greedy_change([], 5) == ([], 5), "greedy_change: amount=0 y sin monedas"
assert greedy_change([1, 10, 5], 26) == ([10, 10, 5, 1], 0), "greedy_change: no debe asumir lista ordenada"

# ---------------- optimal_change ----------------
assert optimal_change([4, 3, 1], 6) == [3, 3], "optimal_change: ejemplo 1"
assert optimal_change([5, 3], 7) is None, "optimal_change: ejemplo 2 (imposible)"
assert optimal_change([4, 3, 1], 0) == [] and optimal_change([], 0) == [], "optimal_change: amount=0 devuelve []"
assert optimal_change([3, 1, 2], 4) == [3, 1], "optimal_change: empate [3,1] vs [2,2] -> lexicográficamente mayor"
assert optimal_change([], 5) is None and optimal_change([5, 3], -1) is None, "optimal_change: sin monedas / cantidad negativa"

# ---------------- compare_change ----------------
r = compare_change([4, 3, 1], 6)
assert set(r) == {"optimal", "suboptimal", "greedy_failed", "impossible"}, "compare_change: claves del diccionario"
assert r == {"optimal": [1, 2, 3, 4, 5], "suboptimal": [6], "greedy_failed": [], "impossible": []}, "compare_change: [4,3,1] hasta 6"
assert compare_change([5, 3], 12) == {"optimal": [3, 5, 8, 10], "suboptimal": [],
                                      "greedy_failed": [6, 9, 11, 12], "impossible": [1, 2, 4, 7]}, \
    "compare_change: sistema sin moneda 1 (greedy_failed e impossible)"
assert compare_change([4, 3, 1], 0) == {"optimal": [], "suboptimal": [], "greedy_failed": [], "impossible": []}, "compare_change: max_amount=0"

# ---------------- activity_selection ----------------
acts = [("A", 1, 4), ("B", 3, 5), ("C", 0, 6), ("D", 5, 7), ("E", 8, 9), ("F", 5, 9)]
copia = list(acts)
assert activity_selection(acts) == [("A", 1, 4), ("D", 5, 7), ("E", 8, 9)], "activity_selection: ejemplo 1"
assert acts == copia, "activity_selection: no debe modificar la lista recibida"
assert activity_selection([]) == [] and activity_selection([("A", 0, 1)]) == [("A", 0, 1)], "activity_selection: n=0 y n=1"
assert activity_selection([("A", 0, 2), ("B", 2, 4)]) == [("A", 0, 2), ("B", 2, 4)], "activity_selection: empezar justo al terminar es compatible"
assert activity_selection([("B", 0, 2), ("A", 0, 2)]) == [("A", 0, 2)] and activity_selection([("A", 3, 5), ("B", 1, 5)]) == [("B", 1, 5)], \
    "activity_selection: desempate por inicio y luego por identificador"

# ---------------- generate_activities ----------------
assert generate_activities(0) == [] and len(generate_activities(1)) == 1, "generate_activities: n=0 y n=1"
assert generate_activities(50, 7) == generate_activities(50, 7), "generate_activities: reproducible con la misma semilla"
assert generate_activities(50, 1) != generate_activities(50, 2), "generate_activities: semillas distintas, entradas distintas"
acts = generate_activities(300)
assert [a[0] for a in acts] == [f"A{i}" for i in range(300)], "generate_activities: identificadores A0..A(n-1)"
assert all(0 <= s <= 10000 and 1 <= e - s <= 100 for _, s, e in acts), "generate_activities: start en [0,10000], duration en [1,100]"

# ---------------- job_scheduling ----------------
jobs = [("A", 100, 2), ("B", 19, 1), ("C", 27, 2), ("D", 25, 1), ("E", 15, 3)]
assert job_scheduling(jobs) == ([("C", 27, 2), ("A", 100, 2), ("E", 15, 3)], 142), "job_scheduling: ejemplo 1"
assert job_scheduling([]) == ([], 0), "job_scheduling: lista vacía"
assert job_scheduling([("A", 5, 3)]) == ([None, None, ("A", 5, 3)], 5), "job_scheduling: huecos vacíos = None, longitud = max deadline"
assert job_scheduling([("B", 10, 1), ("A", 10, 1)]) == ([("A", 10, 1)], 10), "job_scheduling: desempate por identificador"
assert job_scheduling([("A", 5, 1), ("B", 9, 1)]) == ([("B", 9, 1)], 9), "job_scheduling: se descarta la de menor beneficio"

# ---------------- generate_jobs ----------------
assert generate_jobs(0) == [] and generate_jobs(5)[0][2] == 1, "generate_jobs: n=0 y deadline max(1, n//10)=1 si n<10"
assert generate_jobs(40, 3) == generate_jobs(40, 3), "generate_jobs: reproducible con la misma semilla"
for n, dmax in ((100, 10), (500, 50), (1000, 100)):
    js = generate_jobs(n)
    assert [j[0] for j in js] == [f"J{i}" for i in range(n)], f"generate_jobs(n={n}): identificadores J0..J(n-1)"
    assert all(1 <= p <= 1000 and 1 <= d <= dmax for _, p, d in js), f"generate_jobs(n={n}): profit en [1,1000], deadline en [1,{dmax}]"

print("Tests p2 superados.")