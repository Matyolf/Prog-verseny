import os
import random
import tkinter as tk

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

creature_skill = 7
creature_HP = 7

player_skill = 0
player_HP = 10
player_luck = 0
player_gold = 0

start_skill = 0
start_HP = 0
start_luck = 0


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
                self.canvas.create_image(0, 0, anchor=tk.NW, image=bg, tags="bg_image")

    def on_show(self):
        pass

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


class MenuPage(BasePage):

    bg_image_file = "menű 1.png"

    # Coordinates of START, LOAD GAME, SETTINGS in menű 1.png (2x scaled)
    MENU_BUTTONS = [
        {"id": "start", "label": "START", "box": (254, 264, 380, 310)},
        {"id": "load", "label": "LOAD GAME", "box": (252, 360, 466, 404)},
        {"id": "settings", "label": "SETTINGS", "box": (250, 452, 440, 498)},
    ]

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self._hovered_btn = None
        self._popup_open = False
        self._build_menu_overlays()
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        self.canvas.bind("<Button-1>", self._on_click)

    def _build_menu_overlays(self):
        for item in self.MENU_BUTTONS:
            x1, y1, x2, y2 = item["box"]
            bid = item["id"]
            self.canvas.create_rectangle(
                x1, y1, x2, y2,
                outline="#8a6d4b",
                width=1,
                tags=("menu_btn", f"btn_box_{bid}"),
            )
            self.canvas.create_text(
                x1 - 14,
                (y1 + y2) // 2,
                text="",
                font=("Segoe UI", 14, "bold"),
                fill=HUD_GOLD,
                tags=("menu_arrow", f"btn_arrow_{bid}"),
            )

    def _hit_test(self, x, y):
        for item in self.MENU_BUTTONS:
            x1, y1, x2, y2 = item["box"]
            if x1 <= x <= x2 and y1 <= y <= y2:
                return item["id"]
        return None

    def _set_hover(self, btn_id):
        if btn_id == self._hovered_btn:
            return
        self._hovered_btn = btn_id
        for item in self.MENU_BUTTONS:
            bid = item["id"]
            is_hi = bid == btn_id
            self.canvas.itemconfigure(
                f"btn_box_{bid}",
                outline=HUD_GOLD if is_hi else "#8a6d4b",
                width=2 if is_hi else 1,
            )
            self.canvas.itemconfigure(
                f"btn_arrow_{bid}",
                text="▶" if is_hi else "",
            )
        self.canvas.configure(cursor="hand2" if btn_id else "")

    def _on_mouse_move(self, event):
        if self._popup_open:
            return
        self._set_hover(self._hit_test(event.x, event.y))

    def _on_mouse_leave(self, _event):
        self._set_hover(None)

    def _on_click(self, event):
        if self._popup_open:
            self.canvas.delete("menu_popup")
            self._popup_open = False
            return

        hit = self._hit_test(event.x, event.y)
        if hit == "start":
            self.controller.reset_game()
            self.controller.show_page("1")
        elif hit == "load":
            self._show_placeholder_bubble("LOAD GAME\n\n(Betöltés funkció később)")
        elif hit == "settings":
            self._show_placeholder_bubble("SETTINGS\n\n(Beállítások később)")

    def _show_placeholder_bubble(self, msg):
        self.canvas.delete("menu_popup")
        self._draw_bubble(
            96, 250, 416, 390,
            text=f"{msg}\n\n[Kattints bárhová a bezáráshoz]",
            font=("Georgia", 10, "bold"),
            tag="menu_popup",
        )
        self._popup_open = True


class StoryPage(BasePage):
    page_badge = ""
    story_text = ""
    left_target_label = ""
    left_choice_text = "Balra"
    left_target = None
    right_target_label = ""
    right_choice_text = "Jobbra"
    right_target = None

    def __init__(self, parent, controller):
        super().__init__(parent, controller)
        self._hovered_hand = None
        self._story_visible = True

        self._build_top_hud()
        self._build_main_text_bubble()
        self._build_hand_buttons()

        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        self.canvas.bind("<Button-1>", self._on_canvas_click)

    def on_show(self):
        self._set_hand_hover(None)
        self._refresh_stats_hud()
        self.set_story_text(self.story_text)

    def _build_top_hud(self):
        # Page number pill (top-left)
        self.canvas.create_rectangle(
            12, 10, 118, 36,
            fill=HUD_BG, outline=HUD_GOLD, width=1,
        )
        self.canvas.create_text(
            65, 23,
            text=self.page_badge,
            font=("Georgia", 10, "bold"),
            fill=HUD_GOLD,
        )

        # Stats pill (top-center)
        self.canvas.create_rectangle(
            124, 10, 358, 36,
            fill=HUD_BG, outline="#8a6d4b", width=1,
        )
        self.stats_hud_item = self.canvas.create_text(
            241, 23,
            text="",
            font=("Segoe UI", 8, "bold"),
            fill=HUD_TEXT,
        )

        # Toggle story bubble button (top-right, next to Menü)
        self.toggle_btn = tk.Button(
            self.canvas,
            text="Szöveg",
            font=("Segoe UI", 8, "bold"),
            fg=HUD_TEXT,
            bg=HUD_BG,
            activebackground="#3b2b1e",
            activeforeground=HUD_GOLD,
            relief=tk.FLAT,
            bd=1,
            highlightbackground=HUD_GOLD,
            cursor="hand2",
            command=self._toggle_story_bubble,
        )
        self.canvas.create_window(396, 23, window=self.toggle_btn, width=62, height=26)

        # Menu button layered on top-right
        self.menu_btn = tk.Button(
            self.canvas,
            text="Menü",
            font=("Segoe UI", 8, "bold"),
            fg=HUD_TEXT,
            bg=HUD_BG,
            activebackground="#3b2b1e",
            activeforeground=HUD_GOLD,
            relief=tk.FLAT,
            bd=1,
            cursor="hand2",
            command=lambda: self.controller.show_page("menu"),
        )
        self.canvas.create_window(466, 23, window=self.menu_btn, width=62, height=26)

    def _refresh_stats_hud(self):
        self.canvas.itemconfigure(
            self.stats_hud_item,
            text=f"ÜGY: {player_skill}  ÉLE: {player_HP}  SZE: {player_luck}  AR: {player_gold}",
        )

    def _build_main_text_bubble(self):
        self.set_story_text(self.story_text)

    def set_story_text(self, text):
        self.story_text = text
        self.canvas.delete("main_story_bubble")

        tmp_id = self.canvas.create_text(
            0, 0,
            text=text,
            font=("Georgia", 10),
            width=SCENE_WIDTH - 64,
            anchor=tk.NW,
        )
        bbox = self.canvas.bbox(tmp_id)
        self.canvas.delete(tmp_id)
        text_h = (bbox[3] - bbox[1]) if bbox else 80

        y1 = 46
        y2 = min(334, y1 + text_h + 26)
        self._draw_bubble(
            18, y1, SCENE_WIDTH - 18, y2,
            text=text,
            font=("Georgia", 10),
            tag="main_story_bubble",
        )
        if not self._story_visible:
            self.canvas.itemconfigure("main_story_bubble", state=tk.HIDDEN)

    def _toggle_story_bubble(self):
        self._story_visible = not self._story_visible
        state = tk.NORMAL if self._story_visible else tk.HIDDEN
        self.canvas.itemconfigure("main_story_bubble", state=state)

    def _build_hand_buttons(self):
        hands = self.controller.get_hand_sprites()
        self.left_pos = (16, 420)
        self.right_pos = (286, 430)

        self.left_hand_item = self.canvas.create_image(
            self.left_pos[0],
            self.left_pos[1],
            anchor=tk.NW,
            image=hands["left_normal"],
            tags="hand_left",
        )
        self.right_hand_item = self.canvas.create_image(
            self.right_pos[0],
            self.right_pos[1],
            anchor=tk.NW,
            image=hands["right_normal"],
            tags="hand_right",
        )

    def _hit_test_hand(self, cx, cy):
        hands = self.controller.get_hand_sprites()

        lx = (cx - self.left_pos[0]) // SCALE
        ly = (cy - self.left_pos[1]) // SCALE
        left_mask = hands["left_mask"]
        if 0 <= ly < len(left_mask) and 0 <= lx < len(left_mask[0]):
            if left_mask[ly][lx]:
                return "left"

        rx = (cx - self.right_pos[0]) // SCALE
        ry = (cy - self.right_pos[1]) // SCALE
        right_mask = hands["right_mask"]
        if 0 <= ry < len(right_mask) and 0 <= rx < len(right_mask[0]):
            if right_mask[ry][rx]:
                return "right"

        return None

    def _set_hand_hover(self, side):
        if side == self._hovered_hand:
            return
        self._hovered_hand = side
        hands = self.controller.get_hand_sprites()

        self.canvas.itemconfigure(
            self.left_hand_item,
            image=hands["left_highlight"] if side == "left" else hands["left_normal"],
        )
        self.canvas.itemconfigure(
            self.right_hand_item,
            image=hands["right_highlight"] if side == "right" else hands["right_normal"],
        )

        self.canvas.delete("choice_bubble")
        if side == "left":
            bubble_text = (
                f"{self.left_target_label}\n{self.left_choice_text}"
                if self.left_target_label else self.left_choice_text
            )
            self._draw_bubble(
                14, 342, 246, 412,
                text=bubble_text,
                font=("Georgia", 9, "bold"),
                tag="choice_bubble",
                tail_x=110,
                tail_y=432,
            )
        elif side == "right":
            bubble_text = (
                f"{self.right_target_label}\n{self.right_choice_text}"
                if self.right_target_label else self.right_choice_text
            )
            self._draw_bubble(
                266, 342, 498, 412,
                text=bubble_text,
                font=("Georgia", 9, "bold"),
                tag="choice_bubble",
                tail_x=402,
                tail_y=438,
            )

        self.canvas.configure(cursor="hand2" if side else "")

    def _on_mouse_move(self, event):
        self._set_hand_hover(self._hit_test_hand(event.x, event.y))

    def _on_mouse_leave(self, _event):
        self._set_hand_hover(None)

    def _on_canvas_click(self, event):
        hit = self._hit_test_hand(event.x, event.y)
        if hit == "left" and self.left_target:
            self._set_hand_hover(None)
            self.on_left_selected()
        elif hit == "right" and self.right_target:
            self._set_hand_hover(None)
            self.on_right_selected()

    def on_left_selected(self):
        self.controller.show_page(self.left_target)

    def on_right_selected(self):
        self.controller.show_page(self.right_target)


class Page1(StoryPage):
    page_badge = "1. oldal"
    bg_image_file = "1. oldal.png"
    story_text = (
        "Miután öt percet haladtál lassan az alagútban, egy kőasztalhoz érsz, "
        "amely a bal oldali fal mellett áll. Hat doboz van rajta, egyikükre "
        "a te neved festették. Ha ki akarod nyitni a dobozt, lapozz a 270-re. "
        "Ha inkább tovább haladsz észak felé, lapozz a 66-ra."
    )
    left_target_label = "➔ 270. oldal"
    left_choice_text = "Kinyitod a dobozt"
    left_target = "270"
    right_target_label = "➔ 66. oldal"
    right_choice_text = "Tovább haladsz észak felé"
    right_target = "66"


class Page56(StoryPage):
    page_badge = "56. oldal"
    bg_image_file = "56.png"
    story_text = (
        "Látod, hogy az akadály egy széles, barna, sziklaszerű tárgy. "
        "Megérinted, és meglepve tapasztalod, hogy lágy, szivacsszerű. "
        "Ha át szeretnél mászni rajta, lapozz a 373-ra. Ha ketté akarod vágni "
        "a kardoddal, lapozz a 215-re."
    )
    left_target_label = "➔ 373. oldal"
    left_choice_text = "Átmászol rajta"
    left_target = "373"
    right_target_label = "➔ 215. oldal"
    right_choice_text = "Kettévágod a kardoddal"
    right_target = "215"


class Page66(StoryPage):
    page_badge = "66. oldal"
    bg_image_file = "66.png"
    story_text = (
        "Néhány perc gyaloglás után egy elágazáshoz érsz az alagútban. Egy, a "
        "falra festett fehér nyíl nyugat felé mutat. A földön nedves lábnyomok "
        "jelzik, merre haladtak az előtted járók: három a nyíl irányába, egy "
        "pedig keletnek. Nyugat felé: 293. oldal. Keletnek: 56. oldal."
    )
    left_target_label = "➔ 293. oldal"
    left_choice_text = "Nyugat felé mész"
    left_target = "293"
    right_target_label = "➔ 56. oldal"
    right_choice_text = "Keletnek mész"
    right_target = "56"


class Page215(StoryPage):
    page_badge = "215. oldal"
    bg_image_file = "215.png"
    story_text = (
        "Kardod könnyedén áthatol a spóragolyó vékony külső burkán. Sűrű barna "
        "spórafelhő csap ki a golyóból, és körülvesz. Némelyik spóra a bőrödhöz tapad, és "
        "rettenetes viszketést okoz. Nagy daganatok nőnek az arcodon és karodon, és a "
        "bőröd mintha égne. 2 ÉLETERŐ pontot veszítesz. Vadul vakarózva átléped a "
        "leeresztett golyót, és keletnek veszed az utad."
    )
    left_target_label = "➔ Vége"
    left_choice_text = "Balra mész"
    left_target = "end"
    right_target_label = "➔ Vége"
    right_choice_text = "Jobbra mész"
    right_target = "end"

    def on_show(self):
        global player_HP
        if not self.controller.visited_215:
            self.controller.visited_215 = True
            player_HP = max(0, player_HP - 2)
        super().on_show()


class Page270(StoryPage):
    page_badge = "270. oldal"
    bg_image_file = "270_2.png"
    story_text = (
        "A doboz teteje könnyedén nyílik. Benne két aranypénzt találsz, és egy üzenetet, "
        "amely egy kis pergamenen neked szól. Előbb zsebre vágod az aranyakat, aztán "
        "elolvasod az üzenetet: „Jól tetted. Legalább volt annyi eszed, hogy megállj és "
        "elfogadd az ajándékot. Most azt tanácsolom neked, hogy keress és használj "
        "különféle tárgyakat, ha sikerrel akarsz áthaladni Halállabirintusomon.” Az aláírás "
        "Szukumvit. Megjegyzed a tanácsot, apró darabokra téped a pergament, és tovább "
        "mész észak felé. Lapozz a 66-ra."
    )
    left_target_label = "➔ 66. oldal"
    left_choice_text = "Tovább mész észak felé"
    left_target = "66"
    right_target_label = "➔ 66. oldal"
    right_choice_text = "Tovább mész észak felé"
    right_target = "66"

    def on_show(self):
        global player_gold
        if not self.controller.visited_270:
            self.controller.visited_270 = True
            player_gold += 2
        super().on_show()


class Page293(StoryPage):
    page_badge = "293. oldal"
    bg_image_file = "293.png"
    story_text = (
        "Nyugat felé követed a folyosót a nedves lábnyomok mentén. "
        "A három pár nedves lábnyomot követve az alagút nyugati elágazásában "
        "hamarosan egy újabb elágazáshoz érsz. Ha továbbmész nyugat felé a "
        "lábnyomokat követve, lapozz a 137-re. Ha inkább észak felé mész a harmadik pár "
        "lábnyom után, lapozz a 387-re."
    )
    left_target_label = "➔ 387. oldal"
    left_choice_text = "Észak felé mész (387)"
    left_target = "387"
    right_target_label = "➔ Vége"
    right_choice_text = "Nyugat felé mész (Vége)"
    right_target = "end"


class Page373(StoryPage):
    page_badge = "373. oldal"
    bg_image_file = "373.png"
    story_text = (
        "Fölmászol a lágy sziklára, attól tartasz, hogy bármelyik pillanatban elnyelhet. "
        "Nehéz átvergődni rajta, mert puha anyagában alig tudod a lábadat emelni, de végül "
        "átvergődsz rajta. Megkönnyebbülten érsz újra szilárd talajra, és fordulsz kelet felé."
    )
    left_target_label = "➔ Vége"
    left_choice_text = "Balra mész"
    left_target = "end"
    right_target_label = "➔ Vége"
    right_choice_text = "Jobbra mész"
    right_target = "end"


class Page387(StoryPage):
    page_badge = "387. oldal"
    bg_image_file = "387.png"
    left_target_label = "➔ Támadás"
    left_choice_text = "Támadás"
    left_target = "fight"
    right_target_label = "➔ Támadás"
    right_choice_text = "Támadás"
    right_target = "fight"

    def on_show(self):
        self.story_text = (
            "Hallod, hogy elölről súlyos lépések közelednek. Egy széles, állatbőrökbe öltözött, "
            "kőbaltás, primitív lény lép elő. Ahogy meglát, morog, a földre köp, majd a kőbaltát "
            "felemelve közeledik, és mindennek kinéz, csak barátságosnak nem. Előhúzod "
            "kardodat, és felkészülsz, hogy megküzdj a Barlangi Emberrel.\n"
            f"Barlangi Ember — ÜGYESSÉG: {creature_skill}, ÉLETERŐ: {creature_HP}"
        )
        super().on_show()


def _roll_2d6():
    return random.randint(1, 6) + random.randint(1, 6)


class Fight(StoryPage):
    page_badge = "387. Harc"
    bg_image_file = "387.png"

    def on_show(self):
        global creature_HP, player_HP

        if creature_HP <= 0:
            self.story_text = (
                "A Barlangi Ember legyőzve fekszik a földön!\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
            )
            self._set_continue_end()
            super().on_show()
            return

        if player_HP <= 0:
            self.story_text = (
                "Elfogyott az életerőd, nem tudod folytatni a harcot!\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
            )
            self._set_continue_end()
            super().on_show()
            return

        creature_attack_force = _roll_2d6() + creature_skill
        player_attack_force = _roll_2d6() + player_skill

        roll_summary = (
            f"Támadóerőd: {player_attack_force} | "
            f"Barlangi Ember támadóereje: {creature_attack_force}\n"
        )

        if creature_attack_force > player_attack_force:
            player_HP = max(0, player_HP - 2)
            if player_HP <= 0:
                self.story_text = (
                    roll_summary
                    + "A Barlangi Ember erősebbnek bizonyult és halálos sebet ejtett rajtad!\n"
                    f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
                )
                self._set_continue_end()
            else:
                self.story_text = (
                    roll_summary
                    + "A Barlangi Ember erősebbnek bizonyult (2 sebzést kaptál).\n"
                    f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
                )
                self.left_target_label = "➔ Támadás"
                self.left_choice_text = "Következő forduló"
                self.left_target = "fight"
                if player_luck > 0:
                    self.right_target_label = "➔ Szerencse"
                    self.right_choice_text = "Szerencse próbálása"
                    self.right_target = "luck_defend"
                else:
                    self.right_target_label = "➔ Támadás"
                    self.right_choice_text = "Nincs több szerencséd"
                    self.right_target = "fight"

        elif creature_attack_force == player_attack_force:
            self.story_text = (
                roll_summary
                + "Egyenlő erősek voltatok, kivédtétek egymás csapását!\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
            )
            self.left_target_label = "➔ Támadás"
            self.left_choice_text = "Következő forduló"
            self.left_target = "fight"
            self.right_target_label = "➔ Támadás"
            self.right_choice_text = "Következő forduló"
            self.right_target = "fight"

        else:
            creature_HP = max(0, creature_HP - 2)
            if creature_HP <= 0:
                self.story_text = (
                    roll_summary
                    + "Te voltál erősebb, és legyőzted a Barlangi Embert!\n"
                    f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
                )
                self._set_continue_end()
            else:
                self.story_text = (
                    roll_summary
                    + "Te voltál erősebb (2 sebzést okoztál).\n"
                    f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}"
                )
                self.left_target_label = "➔ Támadás"
                self.left_choice_text = "Következő forduló"
                self.left_target = "fight"
                if player_luck > 0:
                    self.right_target_label = "➔ Szerencse"
                    self.right_choice_text = "Szerencse próbálása"
                    self.right_target = "luck_attack"
                else:
                    self.right_target_label = "➔ Támadás"
                    self.right_choice_text = "Nincs több szerencséd"
                    self.right_target = "fight"

        super().on_show()

    def _set_continue_end(self):
        self.left_target_label = "➔ Vége"
        self.left_choice_text = "Tovább"
        self.left_target = "end"
        self.right_target_label = "➔ Vége"
        self.right_choice_text = "Tovább"
        self.right_target = "end"


class Luck_attack(StoryPage):
    page_badge = "387. Szerencse"
    bg_image_file = "387.png"

    def on_show(self):
        global creature_HP, player_luck

        luck_roll = _roll_2d6()
        lucky = luck_roll < player_luck
        player_luck = max(0, player_luck - 1)

        if lucky:
            creature_HP = max(0, creature_HP - 2)
            msg = f"Szerencséd volt! (Dobás: {luck_roll}) További 2 sebzést okoztál."
        else:
            creature_HP += 1
            msg = f"Balszerencséd volt! (Dobás: {luck_roll}) A Barlangi Ember kivédte a sebzés egy részét."

        if creature_HP <= 0:
            self.story_text = (
                f"{msg} Legyőzted a Barlangi Embert!\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}, Szerencséd: {player_luck}"
            )
            self.left_target_label = "➔ Vége"
            self.left_choice_text = "Tovább"
            self.left_target = "end"
            self.right_target_label = "➔ Vége"
            self.right_choice_text = "Tovább"
            self.right_target = "end"
        else:
            self.story_text = (
                f"{msg}\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}, Szerencséd: {player_luck}"
            )
            self.left_target_label = "➔ Támadás"
            self.left_choice_text = "Következő forduló"
            self.left_target = "fight"
            self.right_target_label = "➔ Támadás"
            self.right_choice_text = "Következő forduló"
            self.right_target = "fight"

        super().on_show()


class Luck_defend(StoryPage):
    page_badge = "387. Szerencse"
    bg_image_file = "387.png"

    def on_show(self):
        global player_HP, player_luck

        luck_roll = _roll_2d6()
        lucky = luck_roll < player_luck
        player_luck = max(0, player_luck - 1)

        if lucky:
            player_HP += 1
            msg = f"Szerencséd volt! (Dobás: {luck_roll}) Csak 1 ÉLETERŐ pontot vesztettél."
        else:
            player_HP = max(0, player_HP - 1)
            msg = f"Balszerencséd volt! (Dobás: {luck_roll}) Összesen 3 ÉLETERŐ pontot vesztettél."

        if player_HP <= 0:
            self.story_text = (
                f"{msg} Elfogyott az életerőd!\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}, Szerencséd: {player_luck}"
            )
            self.left_target_label = "➔ Vége"
            self.left_choice_text = "Tovább"
            self.left_target = "end"
            self.right_target_label = "➔ Vége"
            self.right_choice_text = "Tovább"
            self.right_target = "end"
        else:
            self.story_text = (
                f"{msg}\n"
                f"Életerőd: {player_HP}, Barlangi Ember életereje: {creature_HP}, Szerencséd: {player_luck}"
            )
            self.left_target_label = "➔ Támadás"
            self.left_choice_text = "Következő forduló"
            self.left_target = "fight"
            self.right_target_label = "➔ Támadás"
            self.right_choice_text = "Következő forduló"
            self.right_target = "fight"

        super().on_show()


class EndPage(StoryPage):
    page_badge = "Vége"
    bg_image_file = "vege.png"
    left_target_label = "➔ 1. oldal"
    left_choice_text = "Újrakezdés"
    left_target = "1"
    right_target_label = "➔ Menü"
    right_choice_text = "Vissza a menübe"
    right_target = "menu"

    def on_show(self):
        status = "Meghaltál a labirintusban." if player_HP <= 0 else "Túlélted a kalandot!"
        self.story_text = (
            f"Véget ért a kaland. {status}\n\n"
            f"Kezdeti — Ügyesség: {start_skill}, Életerő: {start_HP}, Szerencse: {start_luck}\n"
            f"Jelenlegi — Ügyesség: {player_skill}, Életerő: {player_HP}, "
            f"Szerencse: {player_luck}, Arany: {player_gold}"
        )
        super().on_show()

    def on_left_selected(self):
        self.controller.reset_game()
        self.controller.show_page(self.left_target)


PAGES = {
    "menu": MenuPage,
    "1": Page1,
    "56": Page56,
    "66": Page66,
    "215": Page215,
    "270": Page270,
    "293": Page293,
    "373": Page373,
    "387": Page387,
    "end": EndPage,
    "fight": Fight,
    "luck_attack": Luck_attack,
    "luck_defend": Luck_defend,
}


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


class StoryGameApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Halállabirintus")
        self.geometry(f"{SCENE_WIDTH}x{SCENE_HEIGHT}")
        self.resizable(False, False)
        self.configure(bg="#0d0a08")

        self._image_cache = {}
        self._hand_sprites = None
        self.visited_215 = False
        self.visited_270 = False
        self.reset_game()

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

    def reset_game(self):
        global creature_skill, creature_HP
        global player_skill, player_HP, player_luck, player_gold
        global start_skill, start_HP, start_luck

        creature_skill = 7
        creature_HP = 7

        start_skill = random.randint(1, 6) + 6
        start_HP = _roll_2d6() + 12
        start_luck = random.randint(1, 6) + 6

        player_skill = start_skill
        player_HP = start_HP
        player_luck = start_luck
        player_gold = 0

        self.visited_215 = False
        self.visited_270 = False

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
            frame.on_show()
            frame.tkraise()


if __name__ == "__main__":
    app = StoryGameApp()
    app.mainloop()
