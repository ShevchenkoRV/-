# /my_app/frames/export_test.py
import ttkbootstrap as ttk
from tkinter import filedialog, messagebox
import json
from .base_frame import SelectionScreen
from config import STYLE
import tkfontawesome as fa

class ExportTestSelection(SelectionScreen):
    def __init__(self, parent, controller):
        super().__init__(parent, controller, title_text="Оберіть тест для експорту:", back_frame="AdminMenu")
        self.export_icon = fa.icon_to_image("file-export", fill=STYLE["colors"]["accent"], scale_to_height=20)


    def on_show(self, **kwargs):
        for widget in self.buttons_frame.winfo_children():
            widget.destroy()
        all_tests = self.test_manager.load_tests()
        if not all_tests:
            ttk.Label(self.buttons_frame, text="Немає доступних тестів!", font=STYLE["fonts"]["button"], bootstyle="danger").pack(pady=10)
        else:
            for test_name in all_tests.keys():
                ttk.Button(self.buttons_frame, text=f" {test_name}", image=self.export_icon, compound="left",
                            bootstyle="primary-outline",
                            command=lambda name=test_name: self.perform_export(name)).pack(pady=5, fill="x", ipady=5)

    def perform_export(self, test_name):
        file_path = filedialog.asksaveasfilename(title="Зберегти тест як...", initialfile=f"{test_name}.json", defaultextension=".json", filetypes=[("JSON файли", "*.json")])
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump({"test_name": test_name, "questions": self.test_manager.tests[test_name]}, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Успіх", f"Тест '{test_name}' успішно експортовано!")
        except Exception as e:
            messagebox.showerror("Помилка експорту", f"Не вдалося зберегти файл.\nДеталі: {e}")