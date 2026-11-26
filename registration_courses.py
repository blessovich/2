import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


class CourseRegistrationApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Регистрация на учебные курсы")
        self.root.geometry("1100x760")
        self.root.minsize(850, 620)
        self.root.configure(bg="#f3f6fb")

        self.students = []

        self.create_widgets()

    def create_widgets(self):
        title = tk.Label(
            self.root,
            text="Регистрация на учебные курсы",
            font=("Arial", 20, "bold"),
            bg="#f3f6fb",
            fg="#243b53"
        )
        title.pack(pady=12)

        main = tk.Frame(self.root, bg="#f3f6fb")
        main.pack(fill="both", expand=True, padx=15, pady=5)

        # Левая часть: форма регистрации
        form = ttk.LabelFrame(main, text="Данные студента", padding=12)
        form.pack(side="left", fill="y", padx=(0, 12))

        self.entries = {}
        fields = [
            ("Фамилия, имя и отчество", "fio"),
            ("Возраст", "age"),
            ("Номер телефона", "phone"),
            ("Электронная почта", "email"),
            ("Учебное заведение", "school"),
        ]

        for row, (label_text, key) in enumerate(fields):
            ttk.Label(form, text=label_text).grid(
                row=row, column=0, sticky="w", pady=6
            )
            entry = ttk.Entry(form, width=34)
            entry.grid(row=row, column=1, pady=6, padx=(10, 0))
            self.entries[key] = entry

        course_row = len(fields)
        ttk.Label(form, text="Учебный курс").grid(
            row=course_row, column=0, sticky="w", pady=6
        )
        self.course_var = tk.StringVar()
        self.course_box = ttk.Combobox(
            form,
            textvariable=self.course_var,
            state="readonly",
            width=31,
            values=[
                "Основы Python",
                "Разработка приложений в Tkinter",
                "Веб-разработка",
                "Работа с базами данных",
                "Компьютерная графика",
            ],
        )
        self.course_box.grid(row=course_row, column=1, pady=6, padx=(10, 0))

        mode_row = course_row + 1
        ttk.Label(form, text="Форма обучения").grid(
            row=mode_row, column=0, sticky="nw", pady=6
        )
        self.mode_var = tk.StringVar(value="")
        mode_frame = ttk.Frame(form)
        mode_frame.grid(row=mode_row, column=1, sticky="w", padx=(10, 0))
        for text in ("Очное обучение", "Дистанционное обучение", "Смешанный формат"):
            ttk.Radiobutton(
                mode_frame, text=text, value=text, variable=self.mode_var
            ).pack(anchor="w", pady=2)

        options_row = mode_row + 1
        ttk.Label(form, text="Дополнительные возможности").grid(
            row=options_row, column=0, sticky="nw", pady=6
        )
        options_frame = ttk.Frame(form)
        options_frame.grid(row=options_row, column=1, sticky="w", padx=(10, 0))
        self.certificate_var = tk.BooleanVar()
        self.video_var = tk.BooleanVar()
        self.practice_var = tk.BooleanVar()

        ttk.Checkbutton(
            options_frame, text="Получение сертификата",
            variable=self.certificate_var
        ).pack(anchor="w", pady=2)
        ttk.Checkbutton(
            options_frame, text="Доступ к видеозаписям",
            variable=self.video_var
        ).pack(anchor="w", pady=2)
        ttk.Checkbutton(
            options_frame, text="Дополнительные практические занятия",
            variable=self.practice_var
        ).pack(anchor="w", pady=2)

        buttons = ttk.Frame(form)
        buttons.grid(row=options_row + 1, column=0, columnspan=2, pady=14)
        ttk.Button(
            buttons, text="Зарегистрироваться", command=self.register_student
        ).pack(fill="x", pady=4)
        ttk.Button(
            buttons, text="Очистить форму", command=self.clear_form
        ).pack(fill="x", pady=4)

        # Правая часть: таблица и управление записями
        records = ttk.LabelFrame(main, text="Зарегистрированные студенты", padding=10)
        records.pack(side="left", fill="both", expand=True)

        search_frame = ttk.Frame(records)
        search_frame.pack(fill="x", pady=(0, 8))
        ttk.Label(search_frame, text="Поиск по Ф. И. О. или курсу:").pack(side="left")
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side="left", fill="x", expand=True, padx=8)
        self.search_var.trace_add("write", lambda *_: self.refresh_table())

        columns = ("fio", "age", "course", "mode", "phone")
        self.tree = ttk.Treeview(records, columns=columns, show="headings", height=18)
        headings = {
            "fio": "Ф. И. О.",
            "age": "Возраст",
            "course": "Курс",
            "mode": "Форма обучения",
            "phone": "Телефон",
        }
        widths = {"fio": 160, "age": 65, "course": 190, "mode": 150, "phone": 125}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], minwidth=55)

        scrollbar = ttk.Scrollbar(records, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        controls = ttk.Frame(records)
        controls.pack(fill="x", pady=10)
        ttk.Button(
            controls, text="Показать подробности", command=self.show_details
        ).pack(fill="x", pady=3)
        ttk.Button(
            controls, text="Удалить выбранную запись", command=self.delete_student
        ).pack(fill="x", pady=3)
        ttk.Button(
            controls, text="Сохранить в файл", command=self.save_to_file
        ).pack(fill="x", pady=3)
        ttk.Button(
            controls, text="Закрыть программу", command=self.close_app
        ).pack(fill="x", pady=3)

    def get_form_data(self):
        return {
            "fio": self.entries["fio"].get().strip(),
            "age": self.entries["age"].get().strip(),
            "phone": self.entries["phone"].get().strip(),
            "email": self.entries["email"].get().strip(),
            "school": self.entries["school"].get().strip(),
            "course": self.course_var.get().strip(),
            "mode": self.mode_var.get().strip(),
            "options": [
                name for name, variable in [
                    ("Получение сертификата", self.certificate_var),
                    ("Доступ к видеозаписям", self.video_var),
                    ("Дополнительные практические занятия", self.practice_var),
                ] if variable.get()
            ],
        }

    def validate_data(self, data):
        required = ["fio", "age", "phone", "email", "school"]
        if any(not data[field] for field in required):
            messagebox.showerror("Ошибка", "Заполните все обязательные поля.")
            return False

        try:
            age = int(data["age"])
        except ValueError:
            messagebox.showerror("Ошибка", "Возраст должен быть целым числом.")
            return False

        if not 14 <= age <= 80:
            messagebox.showerror("Ошибка", "Возраст должен быть от 14 до 80 лет.")
            return False

        email = data["email"]
        if "@" not in email or "." not in email:
            messagebox.showerror("Ошибка", "Введите корректную электронную почту.")
            return False

        phone = data["phone"]
        if not phone or any(char not in "0123456789+" for char in phone):
            messagebox.showerror(
                "Ошибка", "Телефон должен содержать только цифры и символ +."
            )
            return False

        if not data["course"]:
            messagebox.showerror("Ошибка", "Выберите учебный курс.")
            return False

        if not data["mode"]:
            messagebox.showerror("Ошибка", "Выберите форму обучения.")
            return False

        data["age"] = age
        return True

    def register_student(self):
        try:
            data = self.get_form_data()
            if not self.validate_data(data):
                return

            self.students.append(data)
            self.refresh_table()
            messagebox.showinfo(
                "Успешно",
                f"Студент {data['fio']} успешно зарегистрирован!"
            )
            self.clear_form()
        except Exception as error:
            messagebox.showerror("Ошибка", f"Не удалось выполнить регистрацию:\n{error}")

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        query = self.search_var.get().strip().lower()
        for index, student in enumerate(self.students):
            if query and query not in student["fio"].lower() and query not in student["course"].lower():
                continue
            self.tree.insert(
                "", "end", iid=str(index),
                values=(
                    student["fio"],
                    student["age"],
                    student["course"],
                    student["mode"],
                    student["phone"],
                )
            )

    def clear_form(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)
        self.course_var.set("")
        self.mode_var.set("")
        self.certificate_var.set(False)
        self.video_var.set(False)
        self.practice_var.set(False)

    def selected_student_index(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Сначала выберите запись в таблице.")
            return None
        return int(selected[0])

    def delete_student(self):
        index = self.selected_student_index()
        if index is None:
            return

        if messagebox.askyesno(
            "Подтверждение", "Вы действительно хотите удалить выбранную запись?"
        ):
            del self.students[index]
            self.refresh_table()

    def show_details(self):
        index = self.selected_student_index()
        if index is None:
            return

        student = self.students[index]
        options = ", ".join(student["options"]) if student["options"] else "Не выбраны"
        details = (
            f"Ф. И. О.: {student['fio']}\n"
            f"Возраст: {student['age']}\n"
            f"Телефон: {student['phone']}\n"
            f"Электронная почта: {student['email']}\n"
            f"Учебное заведение: {student['school']}\n"
            f"Курс: {student['course']}\n"
            f"Форма обучения: {student['mode']}\n"
            f"Дополнительные возможности: {options}"
        )
        messagebox.showinfo("Подробности регистрации", details)

    def save_to_file(self):
        if not self.students:
            messagebox.showwarning("Внимание", "Нет записей для сохранения.")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить список студентов",
            defaultextension=".csv",
            filetypes=[("CSV-файл", "*.csv"), ("Текстовый файл", "*.txt")]
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow([
                    "Ф. И. О.", "Возраст", "Телефон", "Электронная почта",
                    "Учебное заведение", "Курс", "Форма обучения",
                    "Дополнительные возможности"
                ])
                for student in self.students:
                    writer.writerow([
                        student["fio"],
                        student["age"],
                        student["phone"],
                        student["email"],
                        student["school"],
                        student["course"],
                        student["mode"],
                        ", ".join(student["options"]) if student["options"] else "Нет"
                    ])
            messagebox.showinfo("Сохранение", "Данные успешно сохранены в файл.")
        except (OSError, csv.Error) as error:
            messagebox.showerror("Ошибка сохранения", str(error))

    def close_app(self):
        if messagebox.askyesno("Выход", "Закрыть программу?"):
            self.root.destroy()


if __name__ == "__main__":
    try:
        window = tk.Tk()
        app = CourseRegistrationApp(window)
        window.mainloop()
    except Exception as error:
        messagebox.showerror("Ошибка запуска", str(error))
