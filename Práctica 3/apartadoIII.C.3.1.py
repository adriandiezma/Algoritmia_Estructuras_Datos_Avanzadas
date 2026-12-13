from p3 import calculate_escape_probability

for pasos in (50, 200, 500):
    p = calculate_escape_probability(10000, pasos, 15)
    print(pasos, p)