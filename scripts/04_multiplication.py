print("Таблица умножения 5x5:")
for row in range(1, 6):
    print(" ".join(f"{row * col:3d}" for col in range(1, 6)))
