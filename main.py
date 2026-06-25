import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# Файл для сохранения данных
DATA_FILE = "weather_data.json"

class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary (Дневник погоды)")
        
        # ИСПРАВЛЕНО: Корректный формат геометрии окна без лишних знаков "="
        self.root.geometry("850x500")
        
        self.records = self.load_data()
        self.create_widgets()
        self.refresh_table(self.records)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # Проверяем, что в файле действительно список, а не поврежденная структура
                    if isinstance(data, list):
                        return data
                    else:
                        raise ValueError("Неверная структура данных")
            except (json.JSONDecodeError, ValueError) as e:
                # ИСПРАВЛЕНО: Безопасная обработка поврежденного JSON
                messagebox.showwarning(
                    "Предупреждение", 
                    f"Файл данных поврежден ({e}). Будет создан новый пустой дневник."
                )
                return []
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить данные: {e}")
                return []
        return []

    def save_data(self):
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {e}")

    def create_widgets(self):
        # --- ЛЕВАЯ ПАНЕЛЬ: ВВОД ДАННЫХ ---
        input_frame = ttk.LabelFrame(self.root, text=" Добавление записи ", padding=10)
        input_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(input_frame, text="Дата (ДД.ММ.ГГГГ):").pack(anchor=tk.W, pady=2)
        self.date_entry = ttk.Entry(input_frame, width=20)
        self.date_entry.insert(0, datetime.now().strftime("%d.%m.%Y"))
        self.date_entry.pack(anchor=tk.W, pady=2)

        ttk.Label(input_frame, text="Температура (°C):").pack(anchor=tk.W, pady=2)
        self.temp_entry = ttk.Entry(input_frame, width=20)
        self.temp_entry.pack(anchor=tk.W, pady=2)

        ttk.Label(input_frame, text="Описание погоды:").pack(anchor=tk.W, pady=2)
        self.desc_entry = ttk.Entry(input_frame, width=20)
        self.desc_entry.pack(anchor=tk.W, pady=2)

        ttk.Label(input_frame, text="Осадки:").pack(anchor=tk.W, pady=2)
        self.precip_var = tk.StringVar(value="Нет")
        ttk.Radiobutton(input_frame, text="Да", variable=self.precip_var, value="Да").pack(anchor=tk.W)
        ttk.Radiobutton(input_frame, text="Нет", variable=self.precip_var, value="Нет").pack(anchor=tk.W)

        ttk.Button(input_frame, text="Добавить запись", command=self.add_record).pack(fill=tk.X, pady=15)

        # --- ПРАВАЯ ПАНЕЛЬ: ФИЛЬТРЫ И ТАБЛИЦА ---
        right_frame = ttk.Frame(self.root, padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Фильтры
        filter_frame = ttk.LabelFrame(right_frame, text=" Фильтрация ", padding=10)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_frame, text="Дата:").grid(row=0, column=0, padx=5, sticky=tk.W)
        self.filter_date_entry = ttk.Entry(filter_frame, width=12)
        self.filter_date_entry.grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Мин. темп (°C):").grid(row=0, column=2, padx=5, sticky=tk.W)
        self.filter_temp_entry = ttk.Entry(filter_frame, width=8)
        self.filter_temp_entry.grid(row=0, column=3, padx=5)

        ttk.Button(filter_frame, text="Применить", command=self.apply_filters).grid(row=0, column=4, padx=5)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filters).grid(row=0, column=5, padx=5)

        # Таблица
        columns = ("date", "temp", "desc", "precip")
        self.tree = ttk.Treeview(right_frame, columns=columns, show="headings")
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура (°C)")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("precip", text="Осадки")
        
        self.tree.column("date", width=100, anchor=tk.CENTER)
        self.tree.column("temp", width=120, anchor=tk.CENTER)
        self.tree.column("desc", width=250, anchor=tk.W)
        self.tree.column("precip", width=80, anchor=tk.CENTER)
        
        self.tree.pack(fill=tk.BOTH, expand=True)

    def validate_inputs(self, date_str, temp_str, desc_str):
        # 1. Проверка даты
        try:
            datetime.strptime(date_str, "%d.%m.%Y")
        except ValueError:
            return "Дата должна быть в формате ДД.ММ.ГГГГ (например, 25.06.2026)."

        # 2. Проверка температуры
        try:
            float(temp_str)
        except ValueError:
            return "Температура должна быть числом (например, 15 или -5.5)."

        # 3. Проверка описания
        if not desc_str.strip():
            return "Описание погоды не должно быть пустым."

        return None

    def add_record(self):
        date = self.date_entry.get()
        temp = self.temp_entry.get()
        desc = self.desc_entry.get()
        precip = self.precip_var.get()

        error_msg = self.validate_inputs(date, temp, desc)
        if error_msg:
            messagebox.showwarning("Ошибка валидации", error_msg)
            return

        new_record = {
            "date": date,
            "temp": float(temp),
            "desc": desc.strip(),
            "precip": precip
        }

        self.records.append(new_record)
        self.save_data()
        self.refresh_table(self.records)
        
        self.temp_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        messagebox.showinfo("Успех", "Запись успешно добавлена!")

    def refresh_table(self, data_list):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in data_list:
            self.tree.insert("", tk.END, values=(r["date"], f"{r['temp']} °C", r["desc"], r["precip"]))

    def apply_filters(self):
        f_date = self.filter_date_entry.get().strip()
        f_temp = self.filter_temp_entry.get().strip()

        filtered = self.records

        if f_date:
            filtered = [r for r in filtered if r["date"] == f_date]

        if f_temp:
            try:
                min_temp = float(f_temp)
                filtered = [r for r in filtered if r["temp"] >= min_temp]
            except ValueError:
                messagebox.showwarning("Ошибка фильтра", "Фильтр температуры должен быть числом.")
                return

        self.refresh_table(filtered)

    def reset_filters(self):
        self.filter_date_entry.delete(0, tk.END)
        self.filter_temp_entry.delete(0, tk.END)
        self.refresh_table(self.records)

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()
