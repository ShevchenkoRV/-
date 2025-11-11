# /my_app/frames/student_stats.py
import ttkbootstrap as ttk
from tkinter import Text
import os
import json
from .base_frame import BaseFrame, SelectionScreen
from config import STYLE, RESULTS_DIR
import tkfontawesome as fa


class StudentStatisticsSelection(SelectionScreen):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, title_text="Статистика студентів", back_frame="AdminMenu")
        self.student_icon = fa.icon_to_image("user-graduate", fill=STYLE["colors"]["accent"], scale_to_height=20)

    def on_show(self, **kwargs):
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
        student_list = []
        if os.path.exists(RESULTS_DIR):
            student_list = [name for name in os.listdir(RESULTS_DIR) if os.path.isdir(os.path.join(RESULTS_DIR, name))]

        if not student_list:
            ttk.Label(self.buttons_frame, text="Немає збережених результатів.", font=STYLE["fonts"]["button"],
                      bootstyle="danger").pack(pady=10)
        else:
            for student_name in sorted(student_list):
                ttk.Button(self.buttons_frame, text=f" {student_name}", image=self.student_icon, compound="left",
                           bootstyle="primary-outline",
                           command=lambda name=student_name: self.controller.show_frame("StudentStatisticsViewer",
                                                                                        student_name=name)).pack(pady=5,
                                                                                                                 fill="x",
                                                                                                                 ipady=5)


class StudentStatisticsViewer(BaseFrame):
    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self.back_icon = fa.icon_to_image("arrow-left", fill="white", scale_to_height=20)

        self.label = ttk.Label(self, text="", font=STYLE["fonts"]["header"])
        self.label.pack(pady=20)

        table_frame = ttk.Frame(self)
        table_frame.pack(pady=10, fill="both", expand=True, padx=20)

        columns = ("date", "test_name", "score", "percent")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", bootstyle="primary")

        self.tree.heading("date", text="Дата проходження")
        self.tree.heading("test_name", text="Назва тесту")
        self.tree.heading("score", text="Результат")
        self.tree.heading("percent", text="Відсоток, %")

        self.tree.column("date", width=180, anchor="center")
        self.tree.column("test_name", width=400)
        self.tree.column("score", width=120, anchor="center")
        self.tree.column("percent", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview, bootstyle="round-primary")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.summary_label = ttk.Label(self, text="", font=STYLE["fonts"]["header"])
        self.summary_label.pack(pady=(10, 20))

        ttk.Button(self, text=" Назад до вибору студента", image=self.back_icon, compound="left",
                   bootstyle="secondary",
                   command=lambda: controller.show_frame("StudentStatisticsSelection")).pack(pady=20)

    def on_show(self, student_name):
        self.label.config(text=f"Статистика для: {student_name}")

        for item in self.tree.get_children():
            self.tree.delete(item)

        student_dir = os.path.join(RESULTS_DIR, student_name)
        all_results, total_percentage = [], 0

        if os.path.exists(student_dir):
            result_files = [f for f in os.listdir(student_dir) if f.endswith('.json')]
            for filename in sorted(result_files, reverse=True):
                try:
                    with open(os.path.join(student_dir, filename), 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        all_results.append(data)
                        total_percentage += data.get("score", {}).get("percentage", 0)
                except (IOError, json.JSONDecodeError):
                    continue

        if not all_results:
            self.summary_label.config(text="Для цього студента немає результатів.", bootstyle="danger")
        else:
            for result in all_results:
                score_data = result.get("score", {})
                score_str = f"{score_data.get('correct', '?')} / {score_data.get('total', '?')}"
                percent_str = f"{score_data.get('percentage', '?')}%"
                self.tree.insert("", "end",
                                 values=(result.get('date_time', 'N/A'), result.get('test_name', 'N/A'), score_str,
                                         percent_str))

            average_percent = total_percentage / len(all_results)
            self.summary_label.config(text=f"Середній бал по всіх тестах: {average_percent:.2f}%", bootstyle="success")