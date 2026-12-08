import random
from p3 import min_path_recursive, min_path_dp, get_optimal_path


def verify_path_validity(grid: list[list[int]], expected_cost: int, path: list[tuple[int, int]]) -> None:
    rows, cols = len(grid), len(grid[0])
    assert path[0] == (0, 0), f"El camino debe empezar en (0, 0), empieza en {path[0]}"
    assert path[-1] == (rows - 1, cols - 1), f"El camino debe terminar en {(rows - 1, cols - 1)}, termina en {path[-1]}"

    accumulated_cost = grid[0][0]
    for k in range(1, len(path)):
        prev_r, prev_c = path[k - 1]
        curr_r, curr_c = path[k]
        dr, dc = curr_r - prev_r, curr_c - prev_c
        assert (dr, dc) in ((1, 0), (0, 1)), f"Movimiento inválido de {path[k - 1]} a {path[k]}"
        accumulated_cost += grid[curr_r][curr_c]

    assert accumulated_cost == expected_cost, (
        f"La suma de costes del camino ({accumulated_cost}) no coincide con el coste devuelto ({expected_cost})"
    )


def run_tests() -> None:
    # 1. Cuadrícula estándar 3x3
    grid_3x3 = [
        [1, 3, 1],
        [1, 5, 1],
        [4, 2, 1],
    ]
    rec_cost = min_path_recursive(grid_3x3, 2, 2)
    dp_cost, dp_matrix = min_path_dp(grid_3x3)
    path_cost, path = get_optimal_path(grid_3x3)

    assert rec_cost == dp_cost == path_cost == 7
    assert path == [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2)]
    verify_path_validity(grid_3x3, path_cost, path)
    print(f"[OK] Cuadrícula 3x3 -> Coste: {path_cost} | Ruta: {path}")

    # 2. Cuadrícula rectangular no cuadrada (2x4)
    grid_2x4 = [
        [5, 1, 2, 6],
        [9, 3, 1, 1],
    ]
    rec_cost = min_path_recursive(grid_2x4, 1, 3)
    dp_cost, _ = min_path_dp(grid_2x4)
    path_cost, path = get_optimal_path(grid_2x4)

    assert rec_cost == dp_cost == path_cost == 10
    assert path == [(0, 0), (0, 1), (0, 2), (1, 2), (1, 3)]
    verify_path_validity(grid_2x4, path_cost, path)
    print(f"[OK] Cuadrícula 2x4 -> Coste: {path_cost} | Ruta: {path}")

    # 3. Casos borde: 1x1, 1xN y Nx1
    grid_1x1 = [[42]]
    assert min_path_recursive(grid_1x1, 0, 0) == 42
    assert min_path_dp(grid_1x1)[0] == 42
    cost_1x1, path_1x1 = get_optimal_path(grid_1x1)
    assert cost_1x1 == 42 and path_1x1 == [(0, 0)]
    verify_path_validity(grid_1x1, cost_1x1, path_1x1)

    grid_1x3 = [[2, 3, 4]]
    cost_1x3, path_1x3 = get_optimal_path(grid_1x3)
    assert min_path_recursive(grid_1x3, 0, 2) == cost_1x3 == 9
    assert path_1x3 == [(0, 0), (0, 1), (0, 2)]
    verify_path_validity(grid_1x3, cost_1x3, path_1x3)

    grid_3x1 = [[2], [3], [4]]
    cost_3x1, path_3x1 = get_optimal_path(grid_3x1)
    assert min_path_recursive(grid_3x1, 2, 0) == cost_3x1 == 9
    assert path_3x1 == [(0, 0), (1, 0), (2, 0)]
    verify_path_validity(grid_3x1, cost_3x1, path_3x1)
    print("[OK] Casos borde (1x1, 1xN, Nx1)")

    # 4. Cuadrícula con valores negativos
    grid_neg = [
        [-2, -3, 3],
        [-5, -10, 1],
        [10, 30, -5],
    ]
    rec_cost = min_path_recursive(grid_neg, 2, 2)
    dp_cost, _ = min_path_dp(grid_neg)
    path_cost, path = get_optimal_path(grid_neg)

    assert rec_cost == dp_cost == path_cost == -21
    verify_path_validity(grid_neg, path_cost, path)
    print(f"[OK] Cuadrícula con negativos -> Coste: {path_cost} | Ruta: {path}")

    # 5. Pruebas aleatorias cruzando fuerza bruta, DP y reconstrucción de ruta
    random.seed(42)
    for test_idx in range(20):
        n = random.randint(1, 8)
        m = random.randint(1, 8)
        rand_grid = [[random.randint(-10, 20) for _ in range(m)] for _ in range(n)]

        c_rec = min_path_recursive(rand_grid, n - 1, m - 1)
        c_dp, _ = min_path_dp(rand_grid)
        c_path, opt_path = get_optimal_path(rand_grid)

        assert c_rec == c_dp == c_path, f"Fallo en test aleatorio {test_idx}: {c_rec} != {c_dp} != {c_path}"
        verify_path_validity(rand_grid, c_path, opt_path)

    print("[OK] 20 pruebas aleatorias superadas correctamente.")


if __name__ == "__main__":
    run_tests()