"""
Práctica 2: Algoritmos codiciosos.
Algoritmia y Estructuras de Datos Avanzadas.
Curso 2026-27.
"""

from typing import List, Tuple, Dict, Optional
import random

# =============================================================================
# I. Problema del cambio de monedas
# =============================================================================

def greedy_change(coins: List[int], amount: int) -> Tuple[List[int], int]:
    """
    Estrategia codiciosa para el problema del cambio de monedas.
    Selecciona en cada paso la moneda de mayor valor que no supere la cantidad restante.

    No asume que coins esté ordenada. Devuelve (selected, remainder): remainder == 0
    indica solución exacta. Si amount <= 0 no se selecciona ninguna moneda.

    Raises:
        ValueError: si alguna moneda no es positiva. El enunciado garantiza monedas
            enteras positivas; con una moneda <= 0 el resto no decrecería y el bucle
            no terminaría nunca.
    """
    if any(coin <= 0 for coin in coins):
        raise ValueError("Las monedas deben ser enteros positivos.")

    # Ordenar las monedas de mayor a menor valor
    sorted_coins = sorted(coins, reverse=True)

    selected = []
    remainder = amount

    for coin in sorted_coins:
        # Añadir la moneda mientras quepa en la cantidad restante
        while remainder >= coin:
            selected.append(coin)
            remainder -= coin

    return selected, remainder


def optimal_change(coins: List[int], amount: int) -> Optional[List[int]]:
    """
    Solución óptima mediante programación dinámica para el problema del cambio de monedas.
    Determina el menor número de monedas necesario para obtener la cantidad objetivo.

    Si hay varias combinaciones con el mínimo de monedas, devuelve la
    lexicográficamente mayor con las monedas ordenadas de mayor a menor.

    Casos borde:
        - amount == 0            -> [] (no hace falta ninguna moneda).
        - amount < 0             -> None (ninguna combinación de monedas positivas
                                    suma una cantidad negativa).
        - coins vacía, amount > 0 -> None.
        - No existe combinación exacta -> None.

    Raises:
        ValueError: si alguna moneda no es positiva (la tabla de DP se indexaría
            fuera de rango o la recurrencia no tendría sentido).
    """
    if any(coin <= 0 for coin in coins):
        raise ValueError("Las monedas deben ser enteros positivos.")
    if amount < 0:
        return None
    if amount == 0:
        return []
    if not coins:
        return None

    n = len(coins)
    # Ordenamos las monedas, para que en caso de empate se prioricen las monedas más grandes.
    sorted_coins = sorted(coins)

    # Matriz de estados, inicializada con infinitos
    D = [[float('inf')] * (amount + 1) for _ in range(n + 1)]

    # Casos base (columna del cero)
    for i in range(n + 1):
        D[i][0] = 0

    # Rellenar la matriz de programación dinámica
    for i in range(1, n + 1):
        c_i = sorted_coins[i - 1]  # Valor de la moneda en la fila i
        for a in range(1, amount + 1):
            if a < c_i:
                # No cabe la moneda: copiar solución de la fila superior
                D[i][a] = D[i - 1][a]
            else:
                # Mínimo entre no usar la moneda i y usar al menos una moneda i
                D[i][a] = min(D[i - 1][a], 1 + D[i][a - c_i])

    # Si la casilla final sigue siendo infinito, no es posible formar la cantidad
    if D[n][amount] == float('inf'):
        return None

    # Reconstrucción del resultado
    selected = []
    i = n
    a = amount

    while a > 0:
        c_i = sorted_coins[i - 1]
        # Comprobar si se eligió la Opción B (usar la moneda c_i)
        if a >= c_i and D[i][a] == 1 + D[i][a - c_i]:
            selected.append(c_i)
            a -= c_i  # Restar el valor pagado
        else:
            i -= 1    # No se usó esta moneda: subir a la fila superior

    return selected


def compare_change(coins: List[int], max_amount: int) -> Dict[str, List[int]]:
    """
    Evalúa todas las cantidades entre 1 y max_amount (ambas incluidas) y clasifica
    cada una en 'optimal', 'suboptimal', 'greedy_failed' o 'impossible'.

    Para conocer el número mínimo de monedas de todas las cantidades a la vez se
    rellena una única vez un vector de programación dinámica (O(n * max_amount)),
    en lugar de ejecutar optimal_change desde cero para cada cantidad.

    Si max_amount < 1 el rango 1..max_amount es vacío y se devuelve el diccionario
    con las cuatro listas vacías.

    Raises:
        ValueError: si alguna moneda no es positiva.
    """
    if any(coin <= 0 for coin in coins):
        raise ValueError("Las monedas deben ser enteros positivos.")

    result = {"optimal": [], "suboptimal": [], "greedy_failed": [], "impossible": []}
    if max_amount < 1:
        return result

    # min_coins[a] = menor número de monedas que suman a (unreachable si no se puede).
    # Con monedas >= 1 cualquier cantidad alcanzable usa como mucho a monedas,
    # por lo que max_amount + 1 nunca es un valor real.
    unreachable = max_amount + 1
    min_coins = [0] + [unreachable] * max_amount
    for a in range(1, max_amount + 1):
        for coin in coins:
            if coin <= a and min_coins[a - coin] + 1 < min_coins[a]:
                min_coins[a] = min_coins[a - coin] + 1

    for a in range(1, max_amount + 1):
        selected, remainder = greedy_change(coins, a)

        if min_coins[a] == unreachable:
            # Ninguna combinación exacta
            result["impossible"].append(a)
        elif remainder != 0:
            # Existe combinación exacta, pero greedy no la encuentra
            result["greedy_failed"].append(a)
        elif len(selected) > min_coins[a]:
            # Greedy exacto, pero con más monedas que el mínimo
            result["suboptimal"].append(a)
        else:
            # Greedy exacto y con el mínimo de monedas
            result["optimal"].append(a)

    return result


# =============================================================================
# II. Selección de actividades
# =============================================================================

def activity_selection(activities: List[Tuple[str, int, int]]) -> List[Tuple[str, int, int]]:
    """
    Selecciona el máximo número posible de actividades compatibles.
    Ordena por tiempo de finalización ascendente, y en caso de empate por inicio e identificador.
    Una actividad que empieza exactamente cuando termina otra es compatible con ella.
    """
    if not activities:
        return []

    # Ordenación por (end, start, identifier) creando una lista nueva
    sorted_activities = sorted(activities, key=lambda act: (act[2], act[1], act[0]))

    # Se incluye la primera actividad, y se guarda su finalización para empezar a comparar
    selected = [sorted_activities[0]]
    last_end = sorted_activities[0][2]

    # Se añade la tupla que empiece después de que acabe la última tarea incluida (o que empiece en el mismo instante)
    for act in sorted_activities[1:]:
        start = act[1]
        if start >= last_end:
            selected.append(act)
            last_end = act[2]

    # Se devuelve la lista óptima, sin modificar la lista original
    return selected


def generate_activities(n: int, seed: int = 42) -> List[Tuple[str, int, int]]:
    """
    Genera n actividades aleatorias reproducibles.
    start en [0, 10000], duration en [1, 100], end = start + duration.
    Se usa un generador propio (random.Random) para no alterar el estado global
    del módulo random.
    """
    rng = random.Random(seed)
    activities = []

    for i in range(n):
        start = rng.randint(0, 10000)
        duration = rng.randint(1, 100)
        activities.append(("A" + str(i), start, start + duration))

    return activities


# =============================================================================
# III. Planificación de tareas con fechas límite
# =============================================================================

def job_scheduling(jobs: List[Tuple[str, int, int]]) -> Tuple[List[Optional[Tuple[str, int, int]]], int]:
    """
    Planificación de tareas de duración unitaria con fecha límite (deadline).
    Devuelve la secuencia de tareas asignadas (con None para intervalos vacíos) y el beneficio total.
    """
    if not jobs:
        return ([], 0)

    # Determinar el máximo deadline para fijar la longitud de la lista resultante
    max_deadline = max(job[2] for job in jobs)
    schedule: List[Optional[Tuple[str, int, int]]] = [None] * max_deadline

    # Ordenar tareas:
    # 1. Beneficio decreciente (-job[1])
    # 2. Deadline ascendente (job[2])
    # 3. Identificador orden lexicográfico (job[0])
    sorted_jobs = sorted(jobs, key=lambda x: (-x[1], x[2], x[0]))

    total_profit = 0

    # Asignar cada tarea al último intervalo libre que no supere su deadline
    for job in sorted_jobs:
        _, profit, deadline = job

        # El intervalo 1 es el índice 0.
        # Iteramos hacia atrás desde el deadline hacia el primer intervalo.
        for slot in range(deadline - 1, -1, -1):
            if schedule[slot] is None:
                schedule[slot] = job
                total_profit += profit
                break

    return (schedule, total_profit)


def generate_jobs(n: int, seed: int = 42) -> List[Tuple[str, int, int]]:
    """
    Genera n tareas aleatorias con fecha límite reproducibles.
    profit en [1, 1000], deadline en [1, max(1, n // 10)].
    """
    rng = random.Random(seed)
    jobs = []

    max_deadline = max(1, n // 10)

    for i in range(n):
        identifier = f"J{i}"
        profit = rng.randint(1, 1000)
        deadline = rng.randint(1, max_deadline)
        jobs.append((identifier, profit, deadline))

    return jobs