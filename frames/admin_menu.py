# /my_app/frames/admin_menu.py
import ttkbootstrap as ttk
from tkinter import filedialog, messagebox
import json
from .base_frame import BaseFrame
from config import STYLE
import tkfontawesome as fa


class AdminMenu(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        # іконки для кнопок
        self.create_icon = fa.icon_to_image("plus-circle", fill="white", scale_to_height=30)
        self.edit_icon = fa.icon_to_image("pencil-alt", fill="white", scale_to_height=30)
        self.stats_icon = fa.icon_to_image("chart-bar", fill="white", scale_to_height=30)
        self.import_icon = fa.icon_to_image("file-import", fill="white", scale_to_height=30)
        self.export_icon = fa.icon_to_image("file-export", fill="white", scale_to_height=30)
        self.back_icon = fa.icon_to_image("arrow-left", fill="white", scale_to_height=20)

        container = ttk.Frame(self)
        container.pack(expand=True, fill="both", padx=50, pady=20)
        container.columnconfigure((0, 1, 2), weight=1)

        # Заголовок
        title = ttk.Label(container, text="Панель адміністратора", font=STYLE["fonts"]["title"])
        title.grid(row=0, column=0, columnspan=3, pady=STYLE["padding"]["large"])

        # кнопки-плитки
        create_btn = ttk.Button(container, text="Створити тест", image=self.create_icon, compound="top",
                                bootstyle="success", command=lambda: controller.show_frame("TestConstructor"))
        create_btn.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        edit_btn = ttk.Button(container, text="Редагувати тест", image=self.edit_icon, compound="top",
                              bootstyle="primary", command=lambda: controller.show_frame("EditTestSelection"))
        edit_btn.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)

        stats_btn = ttk.Button(container, text="Статистика", image=self.stats_icon, compound="top", bootstyle="info",
                               command=lambda: controller.show_frame("StudentStatisticsSelection"))
        stats_btn.grid(row=1, column=2, sticky="nsew", padx=10, pady=10)

        import_btn = ttk.Button(container, text="Імпорт тесту", image=self.import_icon, compound="top",
                                bootstyle="warning", command=self.import_test)
        import_btn.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)

        export_btn = ttk.Button(container, text="Експорт тесту", image=self.export_icon, compound="top",
                                bootstyle="warning", command=lambda: controller.show_frame("ExportTestSelection"))
        export_btn.grid(row=2, column=1, sticky="nsew", padx=10, pady=10)

        # кнопка Назад
        back_button = ttk.Button(self, text=" Назад", image=self.back_icon, compound="left", bootstyle="secondary",
                                 command=lambda: controller.show_frame("MainMenu"))
        back_button.pack(side="bottom", pady=20, padx=50, anchor="w")

    def import_test(self):
        file_path = filedialog.askopenfilename(title="Оберіть файл для імпорту", filetypes=[("JSON файли", "*.json")])
        if not file_path: return
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict) or "test_name" not in data or "questions" not in data:
                raise ValueError("Неправильний формат файлу.")
            test_name, questions = data["test_name"], data["questions"]
            if test_name in self.test_manager.tests and not messagebox.askyesno("Увага",
                                                                                f"Тест '{test_name}' вже існує. Перезаписати?"):
                return
            self.test_manager.tests[test_name] = questions
            if self.test_manager.save_tests():
                messagebox.showinfo("Успіх", f"Тест '{test_name}' успішно імпортовано!")
        except Exception as e:
            messagebox.showerror("Помилка імпорту", f"Не вдалося імпортувати тест.\nДеталі: {e}")