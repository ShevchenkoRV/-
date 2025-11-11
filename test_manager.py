# /my_app/test_manager.py
import os
import json
from tkinter import messagebox

class TestManager:
    def __init__(self, filename):
        self.filename = filename
        self.tests = {}
        self.load_tests()

    def load_tests(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    content = f.read()
                    self.tests = json.loads(content) if content else {}
            except (json.JSONDecodeError, IOError) as e:
                messagebox.showerror("Помилка завантаження", f"Не вдалося прочитати файл {self.filename}.\n{e}")
                self.tests = {}
        else:
            self.tests = {}
        return self.tests

    def save_tests(self):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                json.dump(self.tests, f, ensure_ascii=False, indent=4)
            return True
        except IOError as e:
            messagebox.showerror("Помилка збереження", f"Не вдалося зберегти тест.\n{e}")
            return False