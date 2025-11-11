# /my_app/frames/test_taking.py
import ttkbootstrap as ttk
from tkinter import messagebox
from .base_frame import BaseFrame
from config import STYLE
import tkfontawesome as fa


class TestTaking(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.student_name, self.test_name = "", ""
        self.questions, self.user_answers, self.index = [], [], 0

        self.next_icon = fa.icon_to_image("arrow-right", fill="white", scale_to_height=20)
        self.back_icon = fa.icon_to_image("arrow-left", fill="white", scale_to_height=20)

        container = ttk.Frame(self)
        container.pack(expand=True, fill="both", padx=50, pady=20)
        container.columnconfigure(0, weight=1)

        # 1. Прогрес
        progress_frame = ttk.Frame(container)
        progress_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        progress_frame.columnconfigure(1, weight=1)

        self.progress_label = ttk.Label(progress_frame, text="Прогрес: 0/0", font=STYLE["fonts"]["default"])
        self.progress_label.grid(row=0, column=0, sticky="w")

        self.progressbar = ttk.Progressbar(progress_frame, bootstyle="success-striped")
        self.progressbar.grid(row=0, column=1, sticky="ew", padx=10)

        # 2. Питання
        self.question_label = ttk.Label(container, text="Текст питання...", font=STYLE["fonts"]["header"],
                                        wraplength=800, justify="center")
        self.question_label.grid(row=1, column=0, sticky="ew", pady=(20, 30))

        # 3. Варіанти
        options_frame = ttk.Frame(container)
        options_frame.grid(row=2, column=0)

        self.var_list = [ttk.IntVar(value=0) for _ in range(4)]
        self.checkboxes = []
        for i in range(4):
            # тут юзаєм стиль, що задали в main.py
            cb = ttk.Checkbutton(
                options_frame,
                text=f"Варіант {i + 1}",
                variable=self.var_list[i],
                style='LargeToggle.TCheckbutton',
                bootstyle="round-toggle"
            )
            cb.pack(anchor="w", pady=5, fill='x')
            self.checkboxes.append(cb)

        # 4. Навігація
        nav_frame = ttk.Frame(self)
        nav_frame.pack(side="bottom", fill="x", pady=20, padx=50)

        ttk.Button(nav_frame, text=" Повернутись до вибору", image=self.back_icon, compound="left",
                   bootstyle="secondary", command=lambda: controller.show_frame("StudentMenu")).pack(side="left")
        ttk.Button(nav_frame, text=" Далі", image=self.next_icon, compound="right", bootstyle="success",
                   command=self.next_question).pack(side="right")

    def on_show(self, test_name, student_name):
        self.test_name, self.student_name = test_name, student_name
        self.questions = self.test_manager.tests.get(test_name, [])
        if not self.questions:
            messagebox.showerror("Помилка", f"Не вдалося завантажити питання для '{test_name}'.")
            self.controller.show_frame("StudentMenu")
            return

        self.index, self.user_answers = 0, []
        self.progressbar["maximum"] = len(self.questions)
        self.show_question()

    def show_question(self):
        q = self.questions[self.index]
        total = len(self.questions)

        self.progress_label.config(text=f"Прогрес: {self.index + 1}/{total}")
        self.progressbar["value"] = self.index + 1

        self.question_label.config(text=q['question'])
        for j, cb in enumerate(self.checkboxes):
            cb.config(text=q.get('options', [''] * 4)[j])
            self.var_list[j].set(0)

    def next_question(self):
        self.user_answers.append([i for i, var in enumerate(self.var_list) if var.get() == 1])
        self.index += 1

        if self.index < len(self.questions):
            self.show_question()
        else:
            self.controller.show_frame("ResultsScreen", test_name=self.test_name, student_name=self.student_name,
                                       questions=self.questions, user_answers=self.user_answers)