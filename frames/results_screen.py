# /my_app/frames/results_screen.py
import ttkbootstrap as ttk
from tkinter import messagebox, Text
import os
import json
from datetime import datetime
from .base_frame import BaseFrame
from config import STYLE, RESULTS_DIR
import tkfontawesome as fa


class ResultsScreen(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)

        self.home_icon = fa.icon_to_image("home", fill="white", scale_to_height=20)

        container = ttk.Frame(self)
        container.pack(expand=True, fill="both", padx=50, pady=20)
        container.rowconfigure(1, weight=1)
        container.columnconfigure(0, weight=1)

        # 1. Блок підсумків
        summary_frame = ttk.Frame(container, bootstyle="light", padding=20)
        summary_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        summary_frame.columnconfigure(1, weight=1)

        self.meter = ttk.Meter(
            summary_frame,
            metersize=150,
            padding=10,
            amountused=0,
            metertype="semi",
            subtext="Результат",
            interactive=False,
            bootstyle="success"
        )
        self.meter.grid(row=0, column=0, rowspan=2, padx=(0, 20), pady=10)

        self.label = ttk.Label(summary_frame, text="Результати тесту: ...", font=STYLE["fonts"]["header"])
        self.label.grid(row=0, column=1, sticky="w", padx=10)

        self.score_label = ttk.Label(summary_frame, text="Правильних відповідей: 0/0", font=STYLE["fonts"]["default"])
        self.score_label.grid(row=1, column=1, sticky="w", padx=10)

        # 2. Детальний розбір
        details_frame = ttk.LabelFrame(container, text="Детальний розбір відповідей", padding=(15, 10))
        details_frame.grid(row=1, column=0, sticky="nsew")
        details_frame.rowconfigure(0, weight=1)
        details_frame.columnconfigure(0, weight=1)

        self.result_box = Text(details_frame, font=STYLE["fonts"]["default"], height=10,
                               bg=STYLE["colors"]["bg_secondary"], fg=STYLE["colors"]["text"],
                               relief="solid", bd=1, wrap="word", padx=10, pady=10)

        scrollbar = ttk.Scrollbar(details_frame, orient="vertical", command=self.result_box.yview, bootstyle="round")
        self.result_box.configure(yscrollcommand=scrollbar.set)

        self.result_box.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        # теги для кольорів
        self.result_box.tag_config("question", font=(STYLE["fonts"]["default"][0], 16, "bold"), spacing3=10)
        self.result_box.tag_config("correct", foreground=STYLE["colors"]["success"])
        self.result_box.tag_config("wrong", foreground=STYLE["colors"]["danger"])
        self.result_box.tag_config("missed", foreground=STYLE["colors"]["text_secondary"])

        # 3. Навігація
        ttk.Button(self, text=" Головне меню", image=self.home_icon, compound="left",
                   bootstyle="primary", command=lambda: controller.show_frame("MainMenu")).pack(side="bottom", pady=20)

    def on_show(self, test_name, student_name, questions, user_answers):
        correct_count = 0
        results_details = []
        for i, q in enumerate(questions):
            user_ans, correct_ans = set(user_answers[i]), set(q.get("answer", []))
            is_correct = user_ans == correct_ans
            if is_correct:
                correct_count += 1
            results_details.append(
                {"question": q.get('question'), "user_answer": user_answers[i], "correct_answer": q.get('answer'),
                 "is_correct": is_correct})

        percent = round(correct_count / len(questions) * 100, 1) if questions else 0
        self.save_results(student_name, test_name, correct_count, len(questions), percent, results_details)

        # оновлюємо лейбли
        self.label.config(text=f"Результати тесту: {test_name}")
        self.score_label.config(text=f"Правильних відповідей: {correct_count} із {len(questions)}")
        self.meter.configure(amountused=percent)

        # міняєм колір спідометра
        if percent >= 75:
            self.meter.configure(bootstyle="success")
        elif percent >= 50:
            self.meter.configure(bootstyle="warning")
        else:
            self.meter.configure(bootstyle="danger")

        # заповнюємо текстове поле
        self.result_box.config(state="normal")
        self.result_box.delete(1.0, "end")

        for i, q in enumerate(questions):
            user_ans, correct_ans = set(user_answers[i]), set(q.get("answer", []))
            self.result_box.insert("end", f"{i + 1}. {q.get('question', '???')}\n", "question")

            for j, opt in enumerate(q.get("options", [""] * 4)):
                is_correct_ans, is_user_choice = j in correct_ans, j in user_ans
                prefix, tag = "⚪️", "normal"  # не обрано, невірно
                if is_correct_ans and is_user_choice:
                    prefix, tag = "✅", "correct"  # обрано, вірно
                elif not is_correct_ans and is_user_choice:
                    prefix, tag = "❌", "wrong"  # обрано, невірно
                elif is_correct_ans and not is_user_choice:
                    prefix, tag = "🔘", "missed"  # не обрано, вірно

                self.result_box.insert("end", f"    {prefix} {opt}\n", tag)
            self.result_box.insert("end", "\n")

        self.result_box.config(state="disabled")

    def save_results(self, student_name, test_name, correct, total, percent, details):
        try:
            os.makedirs(RESULTS_DIR, exist_ok=True)
            student_dir = os.path.join(RESULTS_DIR, student_name)
            os.makedirs(student_dir, exist_ok=True)

            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_name = "".join(x for x in test_name if x.isalnum() or x in " -_").rstrip()
            filename = f"{safe_name}_{timestamp}.json"
            filepath = os.path.join(student_dir, filename)

            data_to_save = {"student_name": student_name, "test_name": test_name,
                            "date_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            "score": {"correct": correct, "total": total, "percentage": percent},
                            "results_details": details}

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data_to_save, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Помилка збереження", f"Не вдалося зберегти результати.\n\nДеталі: {e}")