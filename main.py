# /my_app/main.py

import tkinter as tk
from tkinter import simpledialog, messagebox
import ttkbootstrap as ttk

from config import ADMIN_PASSWORD, TESTS_FILE, STYLE
from test_manager import TestManager
from frames import * # імпортуємо всі наші екрани

class TestingApp(ttk.Window):
    # головний клас програми
    def __init__(self, *args, **kwargs):
        super().__init__(themename="flatly", *args, **kwargs) # flatly - непогана тема

        self.title("Система тестування")
        self.geometry("1024x768")
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda e: self.attributes("-fullscreen", False)) # вихід з повного екрану

        # налаштування стилів для всієї програми
        style = ttk.Style()
        style.configure('TCheckbutton', font=STYLE["fonts"]["button"])
        style.configure('TRadiobutton', font=STYLE["fonts"]["button"])
        style.configure('LargeToggle.TCheckbutton', padding=[0, 10, 0, 10]) # великі перемикачі

        self.test_manager = TestManager(TESTS_FILE)

        # головний контейнер
        main_container = ttk.Frame(self)
        main_container.pack(side="top", fill="both", expand=True)
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        # створюємо всі екрани і кладемо один на одного
        for F in (MainMenu, AdminMenu, TestConstructor, EditTestSelection, EditTest,
                    StudentStatisticsSelection, StudentStatisticsViewer, ExportTestSelection,
                    StudentMenu, TestTaking, ResultsScreen):
            page_name = F.__name__
            frame = F(parent=main_container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("MainMenu") # починаємо з головного меню

    def show_frame(self, page_name, **kwargs):
        # функція для перемикання екранів
        frame = self.frames[page_name]
        if hasattr(frame, 'on_show'):
            frame.on_show(**kwargs) # оновлюємо дані на екрані, якщо треба
        frame.tkraise()

    def prompt_admin_password(self):
        # перевірка паролю адміна
        user_input = simpledialog.askstring("Вхід для адміністратора", "Введіть пароль:", show='*')
        if user_input == ADMIN_PASSWORD:
            self.show_frame("AdminMenu")
        elif user_input is not None:
            messagebox.showerror("Помилка", "Неправильний пароль!")

# --- ЗАПУСК ---
if __name__ == "__main__":
    app = TestingApp()
    app.mainloop()