# race.py
import threading
import time
import random
import tracemalloc
import csv
from dataclasses import dataclass, field
from typing import List, Callable, Any

# -----------------------
# Algoritmos (implementaciones)
# -----------------------

def bubble_sort(arr: List[int]) -> List[int]:
    a = arr[:]  # trabajar con copia local
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a

def quick_sort(arr: List[int]) -> List[int]:
    a = arr[:]
    def _qs(lst, low, high):
        if low < high:
            p = partition(lst, low, high)
            _qs(lst, low, p - 1)
            _qs(lst, p + 1, high)
    def partition(lst, low, high):
        pivot = lst[high]
        i = low - 1
        for j in range(low, high):
            if lst[j] <= pivot:
                i += 1
                lst[i], lst[j] = lst[j], lst[i]
        lst[i + 1], lst[high] = lst[high], lst[i + 1]
        return i + 1
    _qs(a, 0, len(a) - 1)
    return a

def insertion_sort(arr: List[int]) -> List[int]:
    a = arr[:]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a

def sequential_search(arr: List[int], target: int) -> int:
    for i, v in enumerate(arr):
        if v == target:
            return i
    return -1

def binary_search(arr: List[int], target: int) -> int:
    # Nota: binary_search asume arreglo ordenado. Aquí lo ordenamos primero
    a = sorted(arr)
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        elif a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

# -----------------------
# Runner / Infrastructure
# -----------------------

@dataclass
class Result:
    name: str
    elapsed_ms: float = 0.0
    found_index: Any = None
    success: bool = False
    extra: str = ""
    start_time: float = field(default=0.0)
    end_time: float = field(default=0.0)

class AlgorithmRunner(threading.Thread):
    def __init__(self, name: str, func: Callable, args: tuple = (), kwargs: dict = None):
        super().__init__()
        self.name = name
        self.func = func
        self.args = args
        self.kwargs = kwargs or {}
        self.result = Result(name=name)

    def run(self):
        # Medir tiempo de ejecución
        self.result.start_time = time.perf_counter()
        start = time.perf_counter()
        try:
            output = self.func(*self.args, **self.kwargs)
            self.result.success = True
            self.result.found_index = output if isinstance(output, int) else None
            # Para ordenamientos devolvemos el arreglo; guardamos longitud como extra
            if isinstance(output, list):
                self.result.extra = f"len={len(output)}"
        except Exception as e:
            self.result.success = False
            self.result.extra = f"ERROR: {e}"
        end = time.perf_counter()
        self.result.end_time = time.perf_counter()
        self.result.elapsed_ms = (end - start) * 1000.0

# -----------------------
# Programa principal
# -----------------------

def run_race(array_size=20000, algorithms=None, target=None, save_csv=True):
    # Generar arreglo base
    base = [random.randint(0, array_size*10) for _ in range(array_size)]
    if target is None:
        target = random.choice(base)  # un valor que sí existe, para búsquedas

    # Preparar lista de runners
    runners: List[AlgorithmRunner] = []

    # Cada algoritmo recibirá copia interna según su implementación.
    # Para búsqueda secuencial pasamos base y target.
    # Para búsquedas/ordenamientos que requieran arreglo ordenado internamente, la función lo hará si aplica.
    for name, func, is_search in algorithms:
        if is_search:
            r = AlgorithmRunner(name=name, func=func, args=(base, target))
        else:
            # funcion de ordenamiento: pasamos una copia
            r = AlgorithmRunner(name=name, func=func, args=(base,))
        runners.append(r)

    # Iniciar trazado de memoria para el proceso (global)
    tracemalloc.start()

    # Start all threads (la "carrera")
    for r in runners:
        r.start()

    # Esperar a que terminen
    for r in runners:
        r.join()

    # Obtener pico de memoria (en bytes)
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # Ordenar resultados por tiempo
    results = [r.result for r in runners]
    results.sort(key=lambda x: x.elapsed_ms)

    # Mostrar resultados
    print("="*60)
    print(f"ARREGLO BASE: tamaño={len(base)}  |  TARGET (para búsquedas)={target}")
    print("PODIUM (por tiempo de ejecución):")
    for i, res in enumerate(results, start=1):
        print(f"{i:02d}. {res.name:20s} — {res.elapsed_ms:9.3f} ms — success={res.success} — {res.extra}")
    print("="*60)
    print(f"Pico de memoria (tracemalloc): {peak / 1024:.2f} KiB")
    print(f"Memoria reportada actualmente: {current / 1024:.2f} KiB")
    print("="*60)

    # Guardar CSV si se desea
    if save_csv:
        fname = "results.csv"
        with open(fname, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["position", "algorithm", "elapsed_ms", "success", "extra"])
            for i, res in enumerate(results, start=1):
                writer.writerow([i, res.name, f"{res.elapsed_ms:.6f}", res.success, res.extra])
        print(f"Resultados guardados en: {fname}")

    return results, peak

if __name__ == "__main__":
    # Ajusta el tamaño del arreglo según tu máquina.
    ARRAY_SIZE = 5000   # <-- puedes bajar a 5000 si tu PC es lento
    # Definir (nombre, función, is_search)
    algorithms = [
        ("Bubble Sort", bubble_sort, False),
        ("Quick Sort", quick_sort, False),
        ("Insertion Sort", insertion_sort, False),
        ("Sequential Search", sequential_search, True),
        ("Binary Search (incluye sort)", binary_search, True)
    ]

    # Ejecutar la "carrera"
    results, peak = run_race(array_size=ARRAY_SIZE, algorithms=algorithms, target=None, save_csv=True)
