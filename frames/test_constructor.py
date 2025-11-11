# /my_app/frames/test_constructor.py
import ttkbootstrap as ttk
from tkinter import messagebox, PanedWindow, Listbox, Scrollbar
from .base_frame import BaseFrame
from config import STYLE
import tkfontawesome as fa


class TestConstructor(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.questions = []  # тут зберігаються питання

        # іконки
        self.save_icon = fa.icon_to_image("save", fill="white", scale_to_height=20)
        self.add_icon = fa.icon_to_image("plus-circle", fill="white", scale_to_height=20)
        self.delete_icon = fa.icon_to_image("trash-alt", fill="white", scale_to_height=20)
        self.back_icon = fa.icon_to_image("arrow-left", fill="white", scale_to_height=20)

        top_frame = ttk.Frame(self)
        top_frame.pack(fill="x", padx=20, pady=(10, 0))
        ttk.Label(top_frame, text="Назва тесту:", font=STYLE["fonts"]["default"]).pack(anchor="w")
        self.test_name_entry = ttk.Entry(top_frame, font=STYLE["fonts"]["entry"])
        self.test_name_entry.pack(fill="x", pady=(5, 10), ipady=5)

        paned_window = ttk.PanedWindow(self, orient="horizontal", bootstyle="primary")
        paned_window.pack(fill="both", expand=True, padx=20, pady=10)

        # Ліва частина
        left_frame = ttk.Frame(paned_window, width=300)
        ttk.Label(left_frame, text="Додані питання:", font=STYLE["fonts"]["default"]).pack(anchor="w", padx=5, pady=5)
        listbox_frame = ttk.Frame(left_frame)
        self.q_listbox = Listbox(listbox_frame, font=STYLE["fonts"]["entry"], height=15,
                                 bg=STYLE["colors"]["bg_secondary"], fg=STYLE["colors"]["text"], relief="solid",
                                 bd=1, selectbackground=STYLE["colors"]["accent"], highlightthickness=0,
                                 selectforeground="white", borderwidth=1)
        scrollbar = ttk.Scrollbar(listbox_frame, orient="vertical", command=self.q_listbox.yview, bootstyle="round")
        self.q_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.q_listbox.pack(side="left", fill="both", expand=True)
        listbox_frame.pack(fill="both", expand=True, padx=5, pady=5)
        paned_window.add(left_frame)

        # Права частина
        constr_frame = ttk.LabelFrame(paned_window, text="Конструктор питання", padding=(15, 15))
        ttk.Label(constr_frame, text="Текст питання:", font=STYLE["fonts"]["default"]).pack(anchor="w")
        self.q_text_entry = ttk.Entry(constr_frame, font=STYLE["fonts"]["entry"])
        self.q_text_entry.pack(fill="x", pady=(5, 15), ipady=5)

        ttk.Label(constr_frame, text="Варіанти відповідей (відмітьте правильні):", font=STYLE["fonts"]["default"]).pack(
            anchor="w")
        self.option_entries, self.option_vars = [], []
        for i in range(4):
            option_frame = ttk.Frame(constr_frame)
            option_frame.pack(fill="x", pady=5)
            var = ttk.IntVar()
            cb = ttk.Checkbutton(option_frame, variable=var, bootstyle="primary-square-toggle")
            cb.pack(side="left", padx=(0, 10))
            entry = ttk.Entry(option_frame, font=STYLE["fonts"]["entry"])
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            self.option_entries.append(entry)
            self.option_vars.append(var)
        paned_window.add(constr_frame)

        # Кнопки в правій частині
        constr_btns_frame = ttk.Frame(constr_frame)
        ttk.Button(constr_btns_frame, text=" Додати питання", image=self.add_icon, compound="left", bootstyle="primary",
                   command=self.add_question).pack(pady=5, fill="x", ipady=5)
        ttk.Button(constr_btns_frame, text=" Видалити обране", image=self.delete_icon, compound="left",
                   bootstyle="danger-outline", command=self.delete_question).pack(pady=5, fill="x", ipady=5)
        constr_btns_frame.pack(side="bottom", fill="x", pady=(20, 0))

        # Нижні кнопки
        bottom_buttons_frame = ttk.Frame(self)
        ttk.Button(bottom_buttons_frame, text=" Зберегти весь тест", image=self.save_icon, compound="left",
                   bootstyle="success", command=self.save_test).pack(side="left", padx=10, ipady=8)
        ttk.Button(bottom_buttons_frame, text=" Назад (без збереження)", image=self.back_icon, compound="left",
                   bootstyle="secondary", command=self.confirm_back).pack(side="left", padx=10, ipady=8)
        bottom_buttons_frame.pack(side="bottom", pady=20)

    def on_show(self, **kwargs):
        self.questions = []
        self.test_name_entry.delete(0, "end")
        self.update_listbox()
        self.clear_fields()

    def update_listbox(self):
        self.q_listbox.delete(0, "end")
        for i, q in enumerate(self.questions):
            self.q_listbox.insert("end", f"{i + 1}. {q['question']}")

    def clear_fields(self):
        self.q_text_entry.delete(0, "end")
        for i in range(4):
            self.option_entries[i].delete(0, "end")
            self.option_vars[i].set(0)
        self.q_text_entry.focus_set()

    def add_question(self):
        q_text = self.q_text_entry.get().strip()
        options = [entry.get().strip() for entry in self.option_entries]
        correct_indices = [i for i, var in enumerate(self.option_vars) if var.get() == 1]
        if not q_text or any(not opt for opt in options) or not correct_indices:
            messagebox.showerror("Помилка",
                                 "Заповніть текст питання, усі 4 варіанти та оберіть хоча б одну правильну відповідь.")
            return
        self.questions.append({"question": q_text, "options": options, "answer": correct_indices})
        self.update_listbox()
        self.clear_fields()

    def delete_question(self):
        selected_indices = self.q_listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Помилка", "Спочатку оберіть питання зі списку, яке потрібно видалити.")
            return
        index = selected_indices[0]
        if messagebox.askyesno("Підтвердження", f"Ви впевнені, що хочете видалити питання №{index + 1}?"):
            del self.questions[index]
            self.update_listbox()
            self.clear_fields()

    def confirm_back(self):
        if not self.questions or messagebox.askyesno("Підтвердження",
                                                     "Ви впевнені, що хочете вийти? Всі незбережені питання будуть втрачені."):
            self.controller.show_frame("AdminMenu")

    def save_test(self):
        test_name = self.test_name_entry.get().strip()
        if not test_name or not self.questions:
            messagebox.showerror("Помилка", "Введіть назву тесту та додайте хоча б одне питання!")
            return
        if test_name in self.test_manager.tests and not messagebox.askyesno("Увага",
                                                                            f"Тест '{test_name}' вже існує. Перезаписати?"):
            return

        self.test_manager.tests[test_name] = self.questions
        if self.test_manager.save_tests():
            messagebox.showinfo("Збережено", f"Тест '{test_name}' успішно створено та збережено!")
            self.controller.show_frame("AdminMenu")