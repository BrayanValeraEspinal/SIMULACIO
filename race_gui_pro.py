import tkinter as tk
from tkinter import ttk
import threading
import random
import time
import psutil
import os

# ---------------------------------------------
# ALGORITMOS
# ---------------------------------------------
def bubble_sort(arr, progress_callback):
    n = len(arr)
    for i in range(n):
        time.sleep(0.0005)
        for j in range(0, n - i - 1):
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
        progress_callback(i / n * 100)
    progress_callback(100)

def insertion_sort(arr, progress_callback):
    for i in range(1, len(arr)):
        time.sleep(0.0002)
        key = arr[i]
        j = i - 1
        while j >= 0 and key < arr[j]:
            arr[j+1] = arr[j]
            j -= 1
        arr[j+1] = key
        progress_callback(i / len(arr) * 100)
    progress_callback(100)

def quicksort(arr, progress_callback):
    def qs(a, low, high, depth=1):
        if low < high:
            pi = partition(a, low, high)
            qs(a, low, pi - 1, depth + 1)
            qs(a, pi + 1, high, depth + 1)
        progress_callback(depth * 2)

    def partition(a, low, high):
        pivot = a[high]
        i = low - 1
        for j in range(low, high):
            if a[j] <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        a[i+1], a[high] = a[high], a[i+1]
        return i + 1

    qs(arr, 0, len(arr) - 1)
    progress_callback(100)

def sequential_search(arr, target, progress_callback):
    for i, v in enumerate(arr):
        time.sleep(0.0001)
        if v == target:
            progress_callback(100)
            return i
        progress_callback(i / len(arr) * 100)
    progress_callback(100)
    return -1

def binary_search(arr, target, progress_callback):
    low, high = 0, len(arr) - 1
    steps = 0
    while low <= high:
        time.sleep(0.0001)
        mid = (low + high) // 2
        steps += 1
        progress_callback(steps / arr.__len__().bit_length() * 100)
        if arr[mid] == target:
            progress_callback(100)
            return mid
        elif arr[mid] < target:
            low = mid + 1
        else:
            high = mid - 1
    progress_callback(100)
    return -1


# -----------------------------------------------------------
# FUNCIÓN PARA MEDIR MEMORIA USADA POR CADA ALGORITMO
# -----------------------------------------------------------
def medir_memoria_algoritmo(func, arr, *args):
    process = psutil.Process(os.getpid())
    mem_before = process.memory_info().rss

    start_time = time.time()
    func(arr, *args)
    end_time = time.time()

    mem_after = process.memory_info().rss
    memoria_usada = mem_after - mem_before

    return (end_time - start_time) * 1000, memoria_usada  # tiempo ms, memoria bytes


# ---------------------------------------------
# INTERFAZ MODERNA
# ---------------------------------------------
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Carrera de Algoritmos")
        self.root.geometry("1100x680")
        self.root.configure(bg="#E9ECF1")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 11), padding=5)
        style.configure("TProgressbar", thickness=14)

        style.configure(
            "green.Horizontal.TProgressbar",
            troughcolor="#E0E0E0",
            bordercolor="#E0E0E0",
            background="#4CAF50",
            lightcolor="#4CAF50",
            darkcolor="#4CAF50"
        )

        container = tk.Frame(root, bg="#FFFFFF", bd=2, relief="groove")
        container.place(relx=0.5, rely=0.02, anchor="n", width=1050, height=630)

        top = tk.Frame(container, bg="#FFFFFF")
        top.pack(pady=15)

        tk.Label(top, text="Tamaño del arreglo", font=("Segoe UI", 11), bg="#FFFFFF").grid(row=0, column=0, padx=5)
        self.size_entry = tk.Entry(top, width=10, font=("Segoe UI", 11))
        self.size_entry.insert(0, "5000")
        self.size_entry.grid(row=0, column=1)

        ttk.Button(top, text="Generar", command=self.generate_array).grid(row=0, column=2, padx=8)
        ttk.Button(top, text="Iniciar Carrera", command=self.start_race).grid(row=0, column=3, padx=8)
        ttk.Button(top, text="Limpiar", command=self.reset_ui).grid(row=0, column=4, padx=8)

        card = tk.LabelFrame(container, text="Progreso de Algoritmos", bg="#FFFFFF", font=("Segoe UI", 11, "bold"))
        card.pack(pady=10, fill="x", padx=20)

        self.algorithms = {
            "Bubble Sort": None,
            "Insertion Sort": None,
            "QuickSort": None,
            "Secuencial": None,
            "Binaria": None,
        }

        self.progressbars = {}
        self.time_labels = {}
        self.memory_labels = {}

        row = 0
        for name in self.algorithms:
            tk.Label(card, text=name, bg="#FFFFFF", font=("Segoe UI", 10)).grid(row=row, column=0, padx=5, pady=5)

            pb = ttk.Progressbar(card, length=330, style="green.Horizontal.TProgressbar")
            pb.grid(row=row, column=1, padx=10)
            self.progressbars[name] = pb

            lbl_time = tk.Label(card, text="0 ms", bg="#FFFFFF", font=("Segoe UI", 10))
            lbl_time.grid(row=row, column=2)
            self.time_labels[name] = lbl_time

            lbl_mem = tk.Label(card, text="0 MB", bg="#FFFFFF", font=("Segoe UI", 10))
            lbl_mem.grid(row=row, column=3, padx=15)
            self.memory_labels[name] = lbl_mem

            row += 1

        graph_card = tk.LabelFrame(container, text="Resultados en gráfico", bg="#FFFFFF",
                                   font=("Segoe UI", 11, "bold"))
        graph_card.pack(pady=10, fill="both", padx=20)

        self.graph_canvas = tk.Canvas(graph_card, width=900, height=240, bg="#FAFAFA", bd=1, relief="ridge")
        self.graph_canvas.pack(pady=10, fill="both", expand=True)

        self.array = []

    # --------------------------------------------------------
    def generate_array(self):
        size = int(self.size_entry.get())
        self.array = [random.randint(1, 9999) for _ in range(size)]
        self.reset_ui()

    # --------------------------------------------------------
    def start_race(self):
        if not self.array:
            return

        algorithms = [
            ("Bubble Sort", bubble_sort),
            ("Insertion Sort", insertion_sort),
            ("QuickSort", quicksort),
            ("Secuencial", sequential_search),
            ("Binaria", binary_search),
        ]

        target = self.array[len(self.array) // 2]

        for name, algo in algorithms:
            threading.Thread(target=self.run_algorithm, args=(name, algo, target)).start()

    # --------------------------------------------------------
    def run_algorithm(self, name, algorithm, target):
        arr_copy = self.array.copy()

        def update_prog(v):
            self.progressbars[name].after(0, lambda val=v: self.progressbars[name].config(value=val))

        if name in ["Secuencial", "Binaria"]:
            tiempo, memoria = medir_memoria_algoritmo(algorithm, arr_copy, target, update_prog)
        else:
            tiempo, memoria = medir_memoria_algoritmo(algorithm, arr_copy, update_prog)

        self.time_labels[name].config(text=f"{tiempo:.2f} ms")
        self.memory_labels[name].config(text=f"{memoria/1024/1024:.4f} MB")

        self.draw_graph()

    # --------------------------------------------------------
    def draw_graph(self):
        self.graph_canvas.delete("all")

        canvas_width = self.graph_canvas.winfo_width()

        times = {name: float(lbl.cget("text").replace(" ms", "")) for name, lbl in self.time_labels.items()}
        max_time = max(times.values()) if times else 1

        y = 25
        for name, t in times.items():
            bar_len = int((t / max_time) * (canvas_width - 200))

            self.graph_canvas.create_text(20, y, text=name, anchor="w", font=("Segoe UI", 10, "bold"))
            self.graph_canvas.create_rectangle(150, y - 10, 150 + bar_len, y + 10, fill="#4A90E2")
            self.graph_canvas.create_text(canvas_width - 10, y, text=f"{t} ms", anchor="e", font=("Segoe UI", 10))

            y += 38

    # --------------------------------------------------------
    def reset_ui(self):
        for pb in self.progressbars.values():
            pb["value"] = 0
        for lbl in self.time_labels.values():
            lbl.config(text="0 ms")
        for lbl in self.memory_labels.values():
            lbl.config(text="0 MB")
        self.graph_canvas.delete("all")


root = tk.Tk()
App(root)
root.mainloop()
