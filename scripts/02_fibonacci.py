count = 10
numbers = [0, 1]
while len(numbers) < count:
    numbers.append(numbers[-1] + numbers[-2])

print(f"Первые {count} чисел Фибоначчи:")
print(", ".join(map(str, numbers[:count])))
