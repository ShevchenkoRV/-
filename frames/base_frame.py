# /my_app/frames/base_frame.py
import ttkbootstrap as ttk
from config import STYLE
from widgets import StyledButton  # хоча ми його вже не юзаєм, хай буде


class BaseFrame(ttk.Frame):
    # базовий клас для всіх моїх екранів
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.test_manager = controller.test_manager


class SelectionScreen(BaseFrame):
    # базовий клас для екранів з вибором
    def __init__(self, parent, controller, title_text, back_frame):
        super().__init__(parent, controller)
        container = ttk.Frame(self)
        container.pack(expand=True)

        self.title_label = ttk.Label(container, text=title_text, font=STYLE["fonts"]["title"])
        self.title_label.pack(pady=40)

        self.buttons_frame = ttk.Frame(container)
        self.buttons_frame.pack(pady=10, fill="x", padx=100)

        self.back_button = ttk.Button(container, text="Назад", width=25,
                                      command=lambda: controller.show_frame(back_frame),
                                      bootstyle="secondary")
        self.back_button.pack(pady=40)