import platform

print("Информация о системе:")
print(f"ОС: {platform.system()} {platform.release()}")
print(f"Архитектура: {platform.machine()}")
print(f"Узел: {platform.node()}")
