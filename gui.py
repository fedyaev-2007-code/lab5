import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import csv
import time
import external_sort 

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Внешняя сортировка метеоданных")
        self.root.geometry("1100x700")

        header = tk.Frame(root)
        header.pack(pady=10)

        tk.Button(header, text="Сгенерировать данные", command=self.gen).grid(row=0, column=0, padx=10)
        
        tk.Label(header, text="Сортировать по:").grid(row=0, column=1)
        self.col_choice = ttk.Combobox(header, values=["ID датчика", "Время", "Температура", "Влажность", "Давление", "Скорость ветра"], state="readonly")
        self.col_choice.current(1)
        self.col_choice.grid(row=0, column=2, padx=5)

        tk.Button(header, text="Сортировка Python", command=self.run_py).grid(row=0, column=3, padx=5)
        tk.Button(header, text="Сортировка C++", command=self.run_cpp).grid(row=0, column=4, padx=5)

        cols = ("id", "время", "темп", "влаж", "давл", "ветер")
        self.tree = ttk.Treeview(root, columns=cols, show="headings")
        self.tree.heading("id", text="ID датчика")
        self.tree.heading("время", text="Время (TS)")
        self.tree.heading("темп", text="Температура")
        self.tree.heading("влаж", text="Влажность")
        self.tree.heading("давл", text="Давление")
        self.tree.heading("ветер", text="Скорость ветра")
        
        for c in cols:
            self.tree.column(c, width=150, anchor="center")
        
        vsb = ttk.Scrollbar(root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)
        vsb.pack(side='right', fill='y')

        self.time_label = tk.Label(root, text="Время выполнения: ожидает запуска", font=("Arial", 10))
        self.time_label.pack(pady=5)

        self.status = tk.Label(root, text="Статус: Ожидание", fg="blue", font=("Arial", 10, "bold"))
        self.status.pack(pady=5)

    def gen(self):
        self.status.config(text="Статус: Генерация...")
        self.root.update()
        import generator
        generator.generate_data(1.1)
        self.status.config(text="Статус: Файлы готовы")

    def load_table(self, filename):
        for i in self.tree.get_children(): self.tree.delete(i)
        with open(filename, 'r') as f:
            reader = csv.reader(f)
            next(reader)
            for i, row in enumerate(reader):
                if i >= 1000: break
                self.tree.insert("", "end", values=row)

    def run_py(self):
        idx = self.col_choice.current()
        self.status.config(text="Статус: Python сортирует...")
        self.root.update()
        s_t, m_t = external_sort.external_sort_csv("data.csv", "sorted_python.txt", idx)
        self.load_table("sorted_python.txt")
        self.time_label.config(text=f"Python | Разбиение: {s_t:.2f} сек | Слияние: {m_t:.2f} сек")
        self.status.config(text="Статус: Python завершил")

    def run_cpp(self):
        idx = self.col_choice.current()
        if not os.path.exists("sort.exe"):
            messagebox.showerror("Ошибка", "Скомпилируйте sort.exe командой: g++ external_sort.cpp -o sort.exe")
            return
        self.status.config(text="Статус: C++ сортирует...")
        self.root.update()
        res = subprocess.run(["sort.exe", str(idx)], capture_output=True, text=True)
        t_data = res.stdout.strip().split('\n')
        self.load_table("sorted_cpp.txt")
        self.time_label.config(text=f"C++ | Разбиение: {float(t_data[0]):.2f} сек | Слияние: {float(t_data[1]):.2f} сек")
        self.status.config(text="Статус: C++ завершил")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()