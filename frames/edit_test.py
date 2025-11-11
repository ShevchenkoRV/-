# /my_app/frames/edit_test.py
import ttkbootstrap as ttk
from tkinter import messagebox, PanedWindow, Listbox, Scrollbar
import copy
from .base_frame import BaseFrame, SelectionScreen
from config import STYLE
import tkfontawesome as fa


class EditTestSelection(SelectionScreen):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, title_text="Оберіть тест для редагування:", back_frame="AdminMenu")

    def on_show(self, **kwargs):
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
        all_tests = self.test_manager.load_tests()
        if not all_tests:
            ttk.Label(self.buttons_frame, text="Немає доступних тестів!", font=STYLE["fonts"]["button"],
                      bootstyle="danger").pack(pady=10)
        else:
            for test_name in all_tests.keys():
                ttk.Button(self.buttons_frame, text=test_name, bootstyle="primary-outline",
                           command=lambda name=test_name: self.controller.show_frame("EditTest", test_name=name)).pack(
                    pady=5, fill="x", ipady=5)


class EditTest(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.original_test_name = ""
        self.questions = []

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
        ttk.Label(left_frame, text="Питання:", font=STYLE["fonts"]["default"]).pack(anchor="w", padx=5, pady=5)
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
        editor_frame = ttk.LabelFrame(paned_window, text="Редактор питання", padding=(15, 15))
        ttk.Label(editor_frame, text="Текст питання:", font=STYLE["fonts"]["default"]).pack(anchor="w")
        self.q_text_entry = ttk.Entry(editor_frame, font=STYLE["fonts"]["entry"])
        self.q_text_entry.pack(fill="x", pady=(5, 15), ipady=5)

        ttk.Label(editor_frame, text="Варіанти відповідей (відмітьте правильні):", font=STYLE["fonts"]["default"]).pack(
            anchor="w")
        self.option_entries, self.option_vars = [], []
        for i in range(4):
            option_frame = ttk.Frame(editor_frame)
            option_frame.pack(fill="x", pady=5)
            var = ttk.IntVar()
            cb = ttk.Checkbutton(option_frame, variable=var, bootstyle="primary-square-toggle")
            cb.pack(side="left", padx=(0, 10))
            entry = ttk.Entry(option_frame, font=STYLE["fonts"]["entry"])
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            self.option_entries.append(entry)
            self.option_vars.append(var)
        paned_window.add(editor_frame)

        self.q_listbox.bind("<<ListboxSelect>>", self.on_question_select)

        # Кнопки редактора
        editor_buttons_frame = ttk.Frame(editor_frame)
        ttk.Button(editor_buttons_frame, text=" Зберегти зміни", image=self.save_icon, compound="left",
                   bootstyle="info", command=self.save_question_changes).pack(pady=5, fill="x", ipady=5)
        ttk.Button(editor_buttons_frame, text=" Додати як нове", image=self.add_icon, compound="left", bootstyle="info",
                   command=self.add_new_question).pack(pady=5, fill="x", ipady=5)
        ttk.Button(editor_buttons_frame, text=" Видалити питання", image=self.delete_icon, compound="left",
                   bootstyle="danger", command=self.delete_question).pack(pady=5, fill="x", ipady=5)
        editor_buttons_frame.pack(side="bottom", fill="x", pady=(20, 0))

        # Нижні кнопки
        bottom_buttons_frame = ttk.Frame(self)
        ttk.Button(bottom_buttons_frame, text=" Зберегти весь тест", image=self.save_icon, compound="left",
                   bootstyle="success", command=self.save_entire_test).pack(side="left", padx=10, ipady=8)
        ttk.Button(bottom_buttons_frame, text=" Назад", image=self.back_icon, compound="left", bootstyle="secondary",
                   command=self.confirm_back).pack(side="left", padx=10, ipady=8)
        bottom_buttons_frame.pack(side="bottom", pady=20)

    def on_show(self, test_name):
        self.original_test_name = test_name
        self.questions = copy.deepcopy(self.test_manager.tests.get(test_name, []))
        self.test_name_entry.delete(0, "end")
        self.test_name_entry.insert(0, test_name)
        self.update_listbox()
        self.clear_fields()

    def confirm_back(self):
        # TODO: тут можна додати перевірку, чи були зміни
        if messagebox.askyesno("Підтвердження", "Ви впевнені, що хочете вийти без збереження змін?"):
            self.controller.show_frame("AdminMenu")

    def update_listbox(self):
        self.q_listbox.delete(0, "end")
        for i, q in enumerate(self.questions):
            self.q_listbox.insert("end", f"{i + 1}. {q['question']}")

    def clear_fields(self):
        self.q_text_entry.delete(0, "end")
        for i in range(4):
            self.option_entries[i].delete(0, "end")
            self.option_vars[i].set(0)

    def on_question_select(self, event):
        selected_indices = self.q_listbox.curselection()
        if not selected_indices: return
        index = selected_indices[0]
        question = self.questions[index]
        self.clear_fields()
        self.q_text_entry.insert(0, question["question"])
        for i, option in enumerate(question["options"]):
            self.option_entries[i].insert(0, option)
        for i in question["answer"]:
            self.option_vars[i].set(1)

    def save_question_changes(self):
        selected_indices = self.q_listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Помилка", "Спочатку оберіть питання зі списку.")
            return
        index = selected_indices[0]
        q_text = self.q_text_entry.get().strip()
        options = [entry.get().strip() for entry in self.option_entries]
        correct_indices = [i for i, var in enumerate(self.option_vars) if var.get() == 1]
        if not q_text or any(not opt for opt in options) or not correct_indices:
            messagebox.showerror("Помилка", "Заповніть усі поля.")
            return
        self.questions[index] = {"question": q_text, "options": options, "answer": correct_indices}
        self.update_listbox()
        self.q_listbox.selection_set(index)
        messagebox.showinfo("Збережено", "Зміни у питанні збережено.")

    def delete_question(self):
        selected_indices = self.q_listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Помилка", "Оберіть питання для видалення.")
            return
        if messagebox.askyesno("Підтвердження", "Видалити це питання?"):
            del self.questions[selected_indices[0]]
            self.update_listbox()
            self.clear_fields()

    def add_new_question(self):
        q_text = self.q_text_entry.get().strip()
        if not q_text:
            messagebox.showerror("Помилка", "Введіть дані для нового питання.")
            return
        options = [entry.get().strip() for entry in self.option_entries]
        correct_indices = [i for i, var in enumerate(self.option_vars) if var.get() == 1]
        if any(not opt for opt in options) or not correct_indices:
            messagebox.showerror("Помилка", "Заповніть усі поля.")
            return
        self.questions.append({"question": q_text, "options": options, "answer": correct_indices})
        self.update_listbox()
        self.clear_fields()
        self.q_listbox.selection_clear(0, "end")

    def save_entire_test(self):
        new_test_name = self.test_name_entry.get().strip()
        if not new_test_name:
            messagebox.showerror("Помилка", "Назва тесту не може бути порожньою.")
            return

        # перевірка на перезапис
        if new_test_name != self.original_test_name and new_test_name in self.test_manager.tests:
            if not messagebox.askyesno("Конфлікт імен",
                                       f"Тест з назвою '{new_test_name}' вже існує. Перезаписати його?"):
                return
        # видаляємо старий тест, якщо назва змінилась
        if new_test_name != self.original_test_name and self.original_test_name in self.test_manager.tests:
            del self.test_manager.tests[self.original_test_name]

        self.test_manager.tests[new_test_name] = self.questions
        if self.test_manager.save_tests():
            messagebox.showinfo("Успіх", f"Тест '{new_test_name}' успішно збережено!")
            self.controller.show_frame("AdminMenu")