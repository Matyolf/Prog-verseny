import tkinter as tk
from tkinter import messagebox, ttk
import random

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

# Placeholder state variables for future game logic
creature_skill = 0
creature_HP = 100

player_skill = 0
player_HP = 100


class BasePage(tk.Frame):

    bg_image_file = ""

    def __init__(self, parent, controller):
        super().__init__(parent, bg="#0d0a08")
        self.controller = controller
        self.canvas = tk.Canvas(
            self,
            width=SCENE_WIDTH,
            height=SCENE_HEIGHT,
            bg="#0d0a08",
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self._draw_background()

    def _draw_background(self):
        if self.bg_image_file:
            bg = self.controller.load_image(self.bg_image_file, scale=SCALE)
            if bg is not None:
                self.canvas.create_image(0, 0, anchor=tk.NW, image=bg)

    def _draw_bubble(self, x1, y1, x2, y2, text, font=("Georgia", 10),
                     tag="bubble", tail_x=None, tail_y=None):
        # Drop shadow
        self.canvas.create_rectangle(
            x1 + 3, y1 + 3, x2 + 3, y2 + 3,
            fill="#0d0906", outline="", tags=tag,
        )
        # Outer border + parchment fill
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=BUBBLE_BG, outline=BUBBLE_BORDER, width=3, tags=tag,
        )
        # Inner thin trim
        self.canvas.create_rectangle(
            x1 + 4, y1 + 4, x2 - 4, y2 - 4,
            fill="", outline=BUBBLE_INNER, width=1, tags=tag,
        )
        # Optional pointer triangle toward a hand
        if tail_x is not None and tail_y is not None:
            left_base = max(x1 + 14, min(x2 - 26, tail_x - 8))
            right_base = left_base + 16
            self.canvas.create_polygon(
                left_base, y2 - 2,
                right_base, y2 - 2,
                tail_x, tail_y,
                fill=BUBBLE_BG, outline=BUBBLE_BORDER, width=2, tags=tag,
            )
            # Cover top stroke of the triangle so it merges into the bubble
            self.canvas.create_line(
                left_base + 1, y2 - 1, right_base - 1, y2 - 1,
                fill=BUBBLE_BG, width=3, tags=tag,
            )
        # Bubble text
        self.canvas.create_text(
            (x1 + x2) // 2,
            (y1 + y2) // 2,
            text=text,
            font=font,
            fill=BUBBLE_TEXT,
            width=(x2 - x1) - 24,
            justify=tk.CENTER,
            tags=tag,
        )

def _build_hand_pair(src_img, x0, y0, x1, y1, scale=SCALE):
    w = x1 - x0
    h = y1 - y0
    grid = []
    mask = []
    for y in range(y0, y1):
        row_pixels = []
        row_mask = []
        for x in range(x0, x1):
            r, g, b = src_img.get(x, y)
            if r >= 242 and g >= 242 and b >= 242:
                row_pixels.append(None)
                row_mask.append(False)
            else:
                row_pixels.append((r, g, b))
                row_mask.append(True)
        grid.append(row_pixels)
        mask.append(row_mask)

    normal = tk.PhotoImage(width=w, height=h)
    highlight = tk.PhotoImage(width=w, height=h)

    for py in range(h):
        for px in range(w):
            pixel = grid[py][px]
            if pixel is None:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = px + dx, py + dy
                    if 0 <= nx < w and 0 <= ny < h and grid[ny][nx] is not None:
                        highlight.put(HUD_GOLD, (px, py))
                        break
            else:
                r, g, b = pixel
                normal.put(f"#{r:02x}{g:02x}{b:02x}", (px, py))
                r2 = min(255, int(r * 1.25 + 25))
                g2 = min(255, int(g * 1.25 + 20))
                b2 = min(255, int(b * 1.15 + 5))
                highlight.put(f"#{r2:02x}{g2:02x}{b2:02x}", (px, py))

    if scale > 1:
        normal = normal.zoom(scale, scale)
        highlight = highlight.zoom(scale, scale)

    return normal, highlight, mask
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
