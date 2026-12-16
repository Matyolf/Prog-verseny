import tkinter as tk
from tkinter import messagebox, ttk
import random
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "kepek")

SCALE = 2
SCENE_WIDTH = 256 * SCALE   # 512
SCENE_HEIGHT = 320 * SCALE  # 640

BUBBLE_BG = "#f5e8c8"
BUBBLE_BORDER = "#4a2e16"
BUBBLE_INNER = "#8c6239"
BUBBLE_TEXT = "#23160c"
HUD_BG = "#1f1610"
HUD_GOLD = "#ffd966"
HUD_TEXT = "#f5e8c8"


class StoryGameApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Halállabirintus")
        self.geometry(f"{SCENE_WIDTH}x{SCENE_HEIGHT}")
        self.resizable(False, False)
        self.configure(bg="#0d0a08")

        self._image_cache = {}
        self._hand_sprites = None

        self.container = tk.Frame(self, bg="#0d0a08")
        self.container.pack(fill=tk.BOTH, expand=True)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for page_id, page_cls in PAGES.items():
            frame = page_cls(self.container, self)
            self.frames[page_id] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_page("menu")

    def load_image(self, filename, scale=SCALE):
        key = (filename, scale)
        if key not in self._image_cache:
            path = os.path.join(IMAGES_DIR, filename)
            if not os.path.exists(path):
                return None
            img = tk.PhotoImage(file=path)
            if scale > 1:
                img = img.zoom(scale, scale)
            self._image_cache[key] = img
        return self._image_cache[key]

    def get_hand_sprites(self):
        if self._hand_sprites is None:
            raw_hands = self.load_image("kez.png", scale=1)
            left_norm, left_hi, left_mask = _build_hand_pair(
                raw_hands, 0, 210, 105, 320, scale=SCALE
            )
            right_norm, right_hi, right_mask = _build_hand_pair(
                raw_hands, 135, 215, 240, 320, scale=SCALE
            )
            self._hand_sprites = {
                "left_normal": left_norm,
                "left_highlight": left_hi,
                "left_mask": left_mask,
                "right_normal": right_norm,
                "right_highlight": right_hi,
                "right_mask": right_mask,
            }
        return self._hand_sprites

    def show_page(self, page_id):
        frame = self.frames.get(page_id)
        if frame is not None:
            frame.tkraise()


if __name__ == "__main__":
    app = StoryGameApp()
    app.mainloop()
