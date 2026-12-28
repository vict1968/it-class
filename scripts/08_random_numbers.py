import random

numbers = [random.randint(1, 100) for _ in range(5)]
print("Пять случайных чисел от 1 до 100:")
print(", ".join(map(str, numbers)))
