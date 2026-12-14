"""
Genera TODAS las figuras de memoria.tex a partir de p2.py.
(No forma parte de la entrega: en Moodle solo se suben p2.py y memoria.pdf.)

Uso, desde la carpeta donde estén p2.py y memoria.tex:
    python generar_figuras.py

Criterios:
  * Cada medición temporal se repite REPS = 10 veces sobre las MISMAS entradas
    (el enunciado pide al menos diez) y se representa el tiempo medio.
  * Los tiempos se expresan en µs / ms para evitar el "1e-5" que matplotlib
    coloca en el margen del eje y que a veces sale recortado.
  * savefig(bbox_inches="tight") evita títulos y etiquetas recortados.
"""

import time

import matplotlib
matplotlib.use("Agg")  # sin ventana: solo guardar ficheros
import matplotlib.pyplot as plt

import p2

REPS = 10                         # repeticiones por medición (enunciado: >= 10)
SEED = 42                         # misma semilla que la usada en la memoria
SIZES = (100, 500, 1000, 5000)
SYSTEMS = (
    [200, 100, 50, 20, 10, 5, 2, 1],
    [10, 5, 2, 1],
    [25, 10, 4, 1],
    [4, 3, 1],
)
AMOUNTS = list(range(10, 501, 10))


def mean_time(func, *args, inner=1):
    """Tiempo medio (s) de una llamada: REPS repeticiones de `inner` llamadas seguidas."""
    samples = []
    for _ in range(REPS):
        start = time.perf_counter()
        for _ in range(inner):
            func(*args)
        samples.append((time.perf_counter() - start) / inner)
    return sum(samples) / len(samples)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(name, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("  guardada", name)


def figuras_cambio():
    print("I. Cambio de monedas")
    for idx, coins in enumerate(SYSTEMS, start=1):
        # Clasificación 1..500 (tabla de la memoria)
        res = p2.compare_change(coins, 500)
        print("  ", coins, {k: len(v) for k, v in res.items()})

        greedy_us = [mean_time(p2.greedy_change, coins, a, inner=200) * 1e6 for a in AMOUNTS]
        optimal_us = [mean_time(p2.optimal_change, coins, a, inner=10) * 1e6 for a in AMOUNTS]

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(AMOUNTS, greedy_us, "o-", color="blue", markersize=3, label="Greedy (codicioso)")
        ax.plot(AMOUNTS, optimal_us, "s-", color="red", markersize=3, label="Optimal (dinámica)")
        ax.set_title(f"Tiempos de ejecución: greedy vs dinámica\nSistema: {coins}")
        ax.set_xlabel("Cantidad objetivo (amount)")
        ax.set_ylabel("Tiempo medio por llamada (µs)")
        ax.grid(True, alpha=0.3)
        ax.legend()
        save(fig, f"comparativa_tiempos_sistema_{idx}.png")


def figuras_actividades():
    print("II. Selección de actividades")
    times_ms, selected, pct = [], [], []
    for n in SIZES:
        acts = p2.generate_activities(n, SEED)
        times_ms.append(mean_time(p2.activity_selection, acts) * 1e3)
        k = len(p2.activity_selection(acts))
        selected.append(k)
        pct.append(100.0 * k / n)
        print(f"   n={n:5d}  seleccionadas={k:4d} ({100.0 * k / n:5.2f} %)  t={times_ms[-1]:.3f} ms")

    for name, ys, color, ylabel, title in (
        ("grafica_tiempo.png", times_ms, "purple", "Tiempo medio de ejecución (ms)", "Tamaño de entrada vs tiempo de ejecución"),
        ("grafica_cantidad.png", selected, "blue", "Actividades seleccionadas", "Tamaño de entrada vs actividades seleccionadas"),
        ("grafica_porcentaje.png", pct, "green", "Porcentaje seleccionado (%)", "Tamaño de entrada vs porcentaje seleccionado"),
    ):
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(SIZES, ys, "o-", color=color)
        ax.set_title(title)
        ax.set_xlabel("Tamaño de entrada (número de actividades)")
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.3)
        save(fig, name)


def figuras_tareas():
    print("III. Planificación de tareas")
    times_ms, profits, pct = [], [], []
    for n in SIZES:
        jobs = p2.generate_jobs(n, SEED)
        times_ms.append(mean_time(p2.job_scheduling, jobs) * 1e3)
        schedule, profit = p2.job_scheduling(jobs)
        k = sum(1 for slot in schedule if slot is not None)
        profits.append(profit)
        pct.append(100.0 * k / n)
        print(f"   n={n:5d}  asignadas={k:4d} ({100.0 * k / n:5.2f} %)  beneficio={profit}  t={times_ms[-1]:.3f} ms")

    for name, ys, color, ylabel, title in (
        ("grafica_1_tiempo.png", times_ms, "blue", "Tiempo medio de ejecución (ms)", "Número de tareas vs tiempo de ejecución"),
        ("grafica_2_beneficio.png", profits, "green", "Beneficio total", "Número de tareas vs beneficio total"),
        ("grafica_3_porcentaje.png", pct, "red", "Tareas seleccionadas (%)", "Número de tareas vs porcentaje seleccionado"),
    ):
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(SIZES, ys, "o-", color=color)
        if name == "grafica_3_porcentaje.png":
            ax.set_ylim(0, 100)
        ax.set_title(title)
        ax.set_xlabel("Número de tareas (n)")
        ax.set_ylabel(ylabel)
        ax.grid(True, alpha=0.3)
        save(fig, name)


if __name__ == "__main__":
    figuras_cambio()
    figuras_actividades()
    figuras_tareas()
