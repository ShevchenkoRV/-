# /my_app/frames/student_menu.py
import ttkbootstrap as ttk
from tkinter import messagebox, Canvas
from .base_frame import BaseFrame
from config import STYLE
import tkfontawesome as fa


class StudentMenu(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        self.selected_test_name = ttk.StringVar()
        self.student_name = ttk.StringVar()

        self.start_icon = fa.icon_to_image("play-circle", fill="white", scale_to_height=20)
        self.back_icon = fa.icon_to_image("arrow-left", fill="white", scale_to_height=20)

        container = ttk.Frame(self)
        container.pack(expand=True, fill="both", padx=100, pady=20)

        ttk.Label(container, text="1. Оберіть тест:", font=STYLE["fonts"]["header"]).pack(anchor="w")

        # контейнер для списку з прокруткою
        list_container = ttk.Frame(container)
        list_container.pack(pady=10, fill="both", expand=True)
        list_container.rowconfigure(0, weight=1)
        list_container.columnconfigure(0, weight=1)

        canvas = Canvas(list_container, highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=canvas.yview, bootstyle="round")
        canvas.configure(yscrollcommand=scrollbar.set)

        self.scrollable_frame = ttk.Frame(canvas)

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        separator = ttk.Separator(container, orient="horizontal")
        separator.pack(fill='x', pady=20)

        ttk.Label(container, text="2. Введіть ваше ПІБ:", font=STYLE["fonts"]["header"]).pack(anchor="w", pady=(10, 5))

        self.student_name_entry = ttk.Entry(container, textvariable=self.student_name, font=STYLE["fonts"]["entry"],
                                            width=50)
        self.student_name_entry.pack(pady=5, ipady=5, anchor="w")

        self.start_button = ttk.Button(container, text=" Почати тестування", width=25, command=self.start_test,
                                       bootstyle="success", image=self.start_icon, compound="left")
        self.start_button.pack(pady=20, anchor="w", ipady=5)

        back_button = ttk.Button(self, text=" Назад", command=lambda: controller.show_frame("MainMenu"),
                                 bootstyle="secondary", image=self.back_icon, compound="left")
        back_button.pack(pady=20)

        self.student_name.trace_add("write", self.validate_input)

    def on_show(self, **kwargs):
        self.selected_test_name.set("")
        self.student_name.set("")

        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        all_tests = self.test_manager.load_tests()
        if not all_tests:
            ttk.Label(self.scrollable_frame, text="Немає доступних тестів!", font=STYLE["fonts"]["button"],
                      bootstyle="danger").pack(pady=10)
        else:
            for test_name in all_tests.keys():
                rb = ttk.Radiobutton(self.scrollable_frame, text=test_name, variable=self.selected_test_name,
                                     value=test_name, bootstyle="primary", command=self.validate_input)
                rb.pack(pady=5, fill="x", padx=10)

        self.validate_input()  # перевіряємо стан кнопки

    def validate_input(self, *args):
        test_selected = self.selected_test_name.get()
        name_entered = self.student_name.get().strip()

        if test_selected and name_entered:
            self.start_button.config(state="normal")
        else:
            self.start_button.config(state="disabled")

    def start_test(self):
        test_name = self.selected_test_name.get()
        student_name = self.student_name.get().strip()

        if not test_name or not student_name:
            messagebox.showwarning("Увага", "Будь ласка, оберіть тест та введіть ваше ім'я.")
            return

        self.controller.show_frame("TestTaking", test_name=test_name, student_name=student_name)