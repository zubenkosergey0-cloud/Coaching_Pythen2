import datetime
import json
import os
import tkinter as tk
from tkinter import messagebox, ttk

# Имя файла для хранения данных
DATA_FILE = "trainings.json"


class TrainingPlanner:

    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner")
        self.root.geometry("750x550")

        self.trainings = []
        self.load_data()

        self.create_widgets()
        self.update_table(self.trainings)

    def create_widgets(self):
        # --- Панель ввода данных ---
        input_frame = tk.LabelFrame(self.root, text=" Добавить тренировку ", padx=10, pady=10)
        input_frame.pack(fill="x", padx=15, pady=10)

        tk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_date = tk.Entry(input_frame, width=12)
        self.entry_date.grid(row=0, column=1, padx=5, pady=5)
        # Установим текущую дату как подсказку
        self.entry_date.insert(0, datetime.date.today().strftime("%d.%m.%Y"))

        tk.Label(input_frame, text="Тип тренировки:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.combo_type = ttk.Combobox(
            input_frame, values=["Бег", "Силовая", "Плавание", "Йога", "Велосипед"], width=12
        )
        self.combo_type.grid(row=0, column=3, padx=5, pady=5)
        self.combo_type.current(0)

        tk.Label(input_frame, text="Длительность (мин):").grid(row=0, column=4, sticky="w", padx=5, pady=5)
        self.entry_duration = tk.Entry(input_frame, width=8)
        self.entry_duration.grid(row=0, column=5, padx=5, pady=5)

        btn_add = tk.Button(
            input_frame, text="Добавить тренировку", command=self.add_training, bg="#4CAF50", fg="white"
        )
        btn_add.grid(row=0, column=6, padx=15, pady=5)

        # --- Панель фильтрации ---
        filter_frame = tk.LabelFrame(self.root, text=" Фильтрация ", padx=10, pady=10)
        filter_frame.pack(fill="x", padx=15, pady=5)

        tk.Label(filter_frame, text="По типу:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.entry_filter_type = tk.Entry(filter_frame, width=15)
        self.entry_filter_type.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(filter_frame, text="По дате (ДД.ММ.ГГГГ):").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.entry_filter_date = tk.Entry(filter_frame, width=15)
        self.entry_filter_date.grid(row=0, column=3, padx=5, pady=5)

        btn_filter = tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter)
        btn_filter.grid(row=0, column=4, padx=10, pady=5)

        btn_reset = tk.Button(filter_frame, text="Сбросить", command=self.reset_filter)
        btn_reset.grid(row=0, column=5, padx=5, pady=5)

        # --- Таблица для вывода данных ---
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=15, pady=10)

        columns = ("date", "type", "duration")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")

        self.tree.column("date", width=150, anchor="center")
        self.tree.column("type", width=250, anchor="w")
        self.tree.column("duration", width=150, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def add_training(self):
        date_str = self.entry_date.get().strip()
        type_str = self.combo_type.get().strip()
        duration_str = self.entry_duration.get().strip()

        # Валидация даты
        try:
            datetime.datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Неверный формат даты! Используйте ДД.ММ.ГГГГ")
            return

        # Валидация типа
        if not type_str:
            messagebox.showerror("Ошибка ввода", "Тип тренировки не может быть пустым!")
            return

        # Валидация длительности
        try:
            duration = int(duration_str)
            if duration <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Длительность должна быть положительным целым числом!")
            return

        # Добавление новой записи
        new_training = {"date": date_str, "type": type_str, "duration": duration}

        self.trainings.append(new_training)
        self.save_data()
        self.reset_filter()  # Показываем обновленный список целиком
        self.entry_duration.delete(0, tk.END)  # Очищаем поле ввода длительности

    def update_table(self, data_list):
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        # Заполнение таблицы данными
        for t in data_list:
            self.tree.insert("", "end", values=(t["date"], t["type"], f"{t['duration']} мин"))

    def apply_filter(self):
        filter_type = self.entry_filter_type.get().strip().lower()
        filter_date = self.entry_filter_date.get().strip()

        filtered_list = self.trainings

        if filter_type:
            filtered_list = [t for t in filtered_list if filter_type in t["type"].lower()]

        if filter_date:
            filtered_list = [t for t in filtered_list if filter_date == t["date"]]

        self.update_table(filtered_list)

    def reset_filter(self):
        self.entry_filter_type.delete(0, tk.END)
        self.entry_filter_date.delete(0, tk.END)
        self.update_table(self.trainings)

    def save_data(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.trainings, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка файла", f"Не удалось сохранить данные: {e}")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.trainings = json.load(f)
            except Exception:
                self.trainings = []
                messagebox.showwarning("Предупреждение", "Файл данных поврежден. Создан новый список.")


if __name__ == "__main__":
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()
