"""Esqueleto del Examen de Prácticas (Grupos de Lunes G1261-G1262).
Asignatura: Algoritmia y Estructuras de Datos Avanzadas (AEDA).

Instrucciones:
- Renombra o entrega este fichero exactamente como `examen.py`.
- Módulo autocontenido: incluye aquí cualquier función auxiliar que necesites
  (por ejemplo, `simulate_single_walk`).
- No dejes instrucciones `print()` ni código de prueba que se ejecute al importar.
"""
from typing import Any
import math
import random



def find_frequent_elements(lst: list[int], min_occurrences: int = 2) -> list[int]:

    if min_occurrences < 0:
        return []
    elif min_occurrences == 0:
        return lst
    

    vistos = [[None for _ in range(len(lst))] for _ in range(min_occurrences)]
    resultado = []
    for i in lst:
        for j in range(min_occurrences):
            if j == min_occurrences - 1 and i not in resultado:
                resultado.append(i)
                vistos[j].append(i)
                break
            elif i not in vistos[j]:
                vistos[j].append(i)
                break


    return resultado


def assign_rooms(
    activities: list[tuple[str, int, int]]
) -> list[list[tuple[str, int, int]]]:
    
    if activities == []:
        return []
    

    result: list[list[tuple[str, int, int]]] = [[ 0 for _ in range(len(activities))] for _ in range(len(activities))]
    sorted_activities = sorted((start, end, identifier) for identifier, start, end in activities)
    
    result = {}
    result[0] = []
    start, end, identifier = sorted_activities[0]
    last_one = {}
    last_one[0] = identifier, start, end
    rooms = 1
    l = 1
    for start, end, identifier in sorted_activities:
       
        for i in range(rooms):
            start_actual, end_actual, identifier_actual = last_one[i]
            if end_actual <= start and (identifier, start, end) not in result:
                result[i].append((identifier, start, end))
                last_one[i] = (start, end, identifier)
                break
            elif i == rooms - 1 and (identifier, start, end) not in result:
                result[rooms] = []
                result[rooms].append((identifier, start, end))
                last_one[rooms] = (start, end, identifier)
                rooms += 1

    
    return result 


def simulate_single_walk(steps: int) -> tuple[float, float, float]:
    """
    Simula la trayectoria bidimensional de una sola partícula que parte desde el origen (0.0, 0.0) 
    y da un número determinado de pasos en direcciones aleatorias uniformes [0, 2*pi).

    :param steps: Número de pasos a simular.
    :return: Tupla con la posición final (x, y) y la distancia euclidiana final al origen.
    """
    if steps <= 0:
        return 0.0, 0.0, 0.0
    x = 0.0
    y = 0.0
    for _ in range(steps):
        theta = random.uniform(0, 2 * math.pi)
        x += math.cos(theta)
        y += math.sin(theta)
    distance = math.sqrt(x ** 2 + y ** 2)
    return x, y, distance


def monte_carlo_radius_exceedance(
    num_particles: int, num_steps: int, target_radius: float
) -> float:
    
    if num_particles <= 0:
        return 0.0
    
    result = 0
    
    for _ in range(num_particles):
        _,_, distance = simulate_single_walk(num_steps)
        if distance > target_radius:
            result += 1
        
    return result/num_particles
