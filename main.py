import os
import random
from collections import Counter

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from PIL import Image as PILImage, ImageDraw, ImageFont

# Orden desde la A hasta el Rey (K)
RANKS = ['A', 'K', 'Q', 'J', 'T', '9', '8', '7', '6', '5', '4', '3', '2']
SUITS = ['♠', '♥', '♦', '♣']
SUIT_SLUGS = {'♠': 'S', '♥': 'H', '♦': 'D', '♣': 'C'}

# Valores numéricos reales para evaluar jugadas (As puede valer 14 o 1 en escalera A-2-3-4-5)
RANK_VALUES = {
    'A': 14, 'K': 13, 'Q': 12, 'J': 11, 'T': 10,
    '9': 9, '8': 8, '7': 7, '6': 6, '5': 5, '4': 4, '3': 3, '2': 2
}

HAND_NAMES = {
    8: "Escalera de Color",
    7: "Póker (Four of a Kind)",
    6: "Full House",
    5: "Color (Flush)",
    4: "Escalera (Straight)",
    3: "Trío (Three of a Kind)",
    2: "Doble Pareja",
    1: "Pareja",
    0: "Carta Alta"
}

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "card_assets")


def generate_card_images():
    """Genera imágenes gráficas PNG para cada carta y para el reverso '?'."""
    os.makedirs(ASSETS_DIR, exist_ok=True)
    paths = {}

    font_paths = [
        "/system/fonts/DroidSans-Bold.ttf",
        "/system/fonts/Roboto-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    font_path = next((p for p in font_paths if os.path.exists(p)), None)

    def get_font(size):
        if font_path:
            return ImageFont.truetype(font_path, size)
        return ImageFont.load_default()

    # Reverso / casilla vacía '?'
    back_path = os.path.join(ASSETS_DIR, "card_back.png")
    img = PILImage.new("RGBA", (180, 250), (233, 236, 239, 255))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([6, 6, 174, 244], radius=18, outline=(33, 37, 41, 255), width=5)
    draw.rounded_rectangle([18, 18, 162, 232], radius=12, fill=(45, 106, 79, 255), outline=(255, 209, 102, 255), width=3)
    f_q = get_font(86)
    bbox = draw.textbbox((0, 0), "?", font=f_q)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((180 - w) / 2, (250 - h) / 2 - 6), "?", fill=(255, 209, 102, 255), font=f_q)
    img.save(back_path)
    paths["BACK"] = back_path

    # Cartas de la baraja (A -> K)
    for rank in RANKS:
        for suit in SUITS:
            slug = f"{rank}{SUIT_SLUGS[suit]}"
            c_path = os.path.join(ASSETS_DIR, f"{slug}.png")
            is_red = suit in ("♥", "♦")
            ink = (217, 4, 41, 255) if is_red else (24, 28, 34, 255)

            card_img = PILImage.new("RGBA", (180, 250), (255, 255, 255, 255))
            d = ImageDraw.Draw(card_img)
            d.rounded_rectangle([6, 6, 174, 244], radius=18, outline=ink, width=5)
            d.rounded_rectangle([14, 14, 166, 236], radius=12, outline=(210, 215, 220, 255), width=2)

            label_rank = "10" if rank == "T" else rank
            f_corner = get_font(34)
            f_center = get_font(78)

            # Esquina superior izquierda
            d.text((22, 18), label_rank, fill=ink, font=f_corner)
            d.text((22, 54), suit, fill=ink, font=f_corner)

            # Esquina inferior derecha
            b_r = d.textbbox((0, 0), label_rank, font=f_corner)
            b_s = d.textbbox((0, 0), suit, font=f_corner)
            d.text((158 - (b_r[2] - b_r[0]), 186), label_rank, fill=ink, font=f_corner)
            d.text((158 - (b_s[2] - b_s[0]), 150), suit, fill=ink, font=f_corner)

            # Símbolo central
            b_c = d.textbbox((0, 0), suit, font=f_center)
            cw, ch = b_c[2] - b_c[0], b_c[3] - b_c[1]
            d.text(((180 - cw) / 2, (250 - ch) / 2 - 4), suit, fill=ink, font=f_center)

            card_img.save(c_path)
            paths[(rank, suit)] = c_path

    return paths


def create_deck():
    return [(r, s) for r in RANKS for s in SUITS]


def evaluate_5cards(cards):
    values = sorted([RANK_VALUES[c[0]] for c in cards], reverse=True)
    suits = [c[1] for c in cards]
    is_flush = len(set(suits)) == 1

    unique_vals = sorted(set(values), reverse=True)
    is_straight = False
    straight_high = 0
    if len(unique_vals) == 5:
        if unique_vals[0] - unique_vals[4] == 4:
            is_straight = True
            straight_high = unique_vals[0]
        elif unique_vals == [14, 5, 4, 3, 2]:
            is_straight = True
            straight_high = 5

    if is_straight and is_flush:
        return (8, straight_high)

    counts = Counter(values)
    freq = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)

    if freq[0][1] == 4:
        return (7, freq[0][0], freq[1][0])
    if freq[0][1] == 3 and freq[1][1] == 2:
        return (6, freq[0][0], freq[1][0])
    if is_flush:
        return (5, values)
    if is_straight:
        return (4, straight_high)
    if freq[0][1] == 3:
        kickers = [x[0] for x in freq[1:]]
        return (3, freq[0][0], kickers)
    if freq[0][1] == 2 and freq[1][1] == 2:
        high_pair = max(freq[0][0], freq[1][0])
        low_pair = min(freq[0][0], freq[1][0])
        return (2, high_pair, low_pair, freq[2][0])
    if freq[0][1] == 2:
        kickers = [x[0] for x in freq[1:]]
        return (1, freq[0][0], kickers)

    return (0, values)


def best_hand(cards):
    n = len(cards)
    if n == 5:
        return evaluate_5cards(cards)

    best = (-1,)
    for i in range(n):
        for j in range(i + 1, n):
            if n == 7:
                hand = [cards[k] for k in range(n) if k != i and k != j]
                score = evaluate_5cards(hand)
                if score > best:
                    best = score
        if n == 6:
            hand = [cards[k] for k in range(n) if k != i]
            score = evaluate_5cards(hand)
            if score > best:
                best = score
    return best


def monte_carlo_simulation(hero_cards, board_cards, num_opponents, iterations=4000):
    full_deck = create_deck()
    used_cards = set(hero_cards + board_cards)
    remaining_deck = [c for c in full_deck if c not in used_cards]

    wins = 0
    ties = 0
    losses = 0
    cards_to_deal = 5 - len(board_cards)

    for _ in range(iterations):
        needed = cards_to_deal + (num_opponents * 2)
        sampled = random.sample(remaining_deck, needed)

        sim_board = board_cards + sampled[:cards_to_deal]
        hero_score = best_hand(hero_cards + sim_board)

        opp_best = (-1,)
        idx = cards_to_deal
        for _ in range(num_opponents):
            opp_hand = sampled[idx:idx + 2]
            idx += 2
            score = best_hand(opp_hand + sim_board)
            if score > opp_best:
                opp_best = score

        if hero_score > opp_best:
            wins += 1
        elif hero_score == opp_best:
            ties += 1
        else:
            losses += 1

    return (wins / iterations) * 100, (ties / iterations) * 100, (losses / iterations) * 100


class ColoredBox(BoxLayout):
    def __init__(self, bg_color=(0.11, 0.26, 0.20, 1), **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._bg_color = Color(*bg_color)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _update_rect(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size


class CardSlotWidget(BoxLayout):
    """Casilla interactiva con imagen gráfica de la carta."""
    def __init__(self, index, image_path, on_select, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.index = index
        self.on_select = on_select

        with self.canvas.before:
            self._border_color = Color(0.91, 0.93, 0.95, 1)
            self._border = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        self.img = Image(source=image_path, allow_stretch=True, keep_ratio=True)
        self.add_widget(self.img)

    def _update_bg(self, *args):
        self._border.pos = (self.x - 2, self.y - 2)
        self._border.size = (self.width + 4, self.height + 4)

    def set_selected(self, selected):
        if selected:
            self._border_color.rgba = (1.0, 0.82, 0.40, 1)
        else:
            self._border_color.rgba = (0.15, 0.18, 0.20, 1)

    def set_card_image(self, path):
        self.img.source = path
        self.img.reload()

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.on_select(self.index)
            return True
        return super().on_touch_down(touch)


class CardDeckButton(Button):
    """Botón de baraja que muestra la imagen gráfica de la carta."""
    def __init__(self, card, image_path, on_pick, **kwargs):
        super().__init__(text="", background_normal="", background_down="", **kwargs)
        self.card = card
        self.image_path = image_path
        self.on_pick = on_pick

        self.img = Image(source=image_path, allow_stretch=True, keep_ratio=True)
        self.add_widget(self.img)
        self.bind(pos=self._sync_img, size=self._sync_img)

    def _sync_img(self, *args):
        pad = 2
        self.img.pos = (self.x + pad, self.y + pad)
        self.img.size = (max(1, self.width - 2 * pad), max(1, self.height - 2 * pad))

    def set_used(self, used):
        self.disabled = used
        self.img.opacity = 0.35 if used else 1.0

    def on_release(self):
        if not self.disabled:
            self.on_pick(self.card)


def show_alert(title, message):
    content = BoxLayout(orientation="vertical", padding=12, spacing=10)
    lbl = Label(text=message, halign="center", valign="middle")
    lbl.bind(size=lbl.setter("text_size"))
    btn = Button(text="Aceptar", size_hint_y=None, height=44)
    popup = Popup(title=title, content=content, size_hint=(0.82, 0.38))
    btn.bind(on_release=popup.dismiss)
    content.add_widget(lbl)
    content.add_widget(btn)
    popup.open()


class TeamRamirezPokerApp(App):
    def build(self):
        self.title = "Team Ramirez Poker"
        Window.clearcolor = (0.10, 0.26, 0.20, 1)

        self.card_images = generate_card_images()
        self.selected_slot = None
        self.slots = [None] * 7
        self.slot_widgets = []
        self.deck_buttons = {}

        root = ColoredBox(bg_color=(0.10, 0.26, 0.20, 1), orientation="vertical", padding=8, spacing=6)

        # Encabezado
        root.add_widget(Label(
            text="Team Ramirez Poker",
            font_size="20sp",
            bold=True,
            color=(1, 0.82, 0.40, 1),
            size_hint_y=None,
            height=34
        ))

        # Tu mano (2 cartas)
        hero_box = ColoredBox(bg_color=(0.18, 0.42, 0.31, 1), orientation="vertical", padding=6, spacing=4, size_hint_y=0.22)
        hero_box.add_widget(Label(text="Tu Mano (Obligatorio)", font_size="13sp", bold=True, color=(1, 0.82, 0.40, 1), size_hint_y=None, height=20))
        hero_row = BoxLayout(orientation="horizontal", spacing=10, padding=[24, 0, 24, 0])
        for i in range(2):
            sw = CardSlotWidget(i, self.card_images["BACK"], self.select_slot)
            self.slot_widgets.append(sw)
            hero_row.add_widget(sw)
        hero_box.add_widget(hero_row)
        root.add_widget(hero_box)

        # Cartas comunitarias (5 cartas)
        board_box = ColoredBox(bg_color=(0.18, 0.42, 0.31, 1), orientation="vertical", padding=6, spacing=4, size_hint_y=0.22)
        board_box.add_widget(Label(text="Cartas Comunitarias (Flop / Turn / River)", font_size="13sp", bold=True, color=(1, 1, 1, 1), size_hint_y=None, height=20))
        board_row = BoxLayout(orientation="horizontal", spacing=6)
        for i in range(2, 7):
            sw = CardSlotWidget(i, self.card_images["BACK"], self.select_slot)
            self.slot_widgets.append(sw)
            board_row.add_widget(sw)
        board_box.add_widget(board_row)
        root.add_widget(board_box)

        # Baraja gráfica: A hasta K (13 columnas x 4 palos)
        deck_grid = GridLayout(cols=13, rows=4, spacing=3, size_hint_y=0.28)
        for suit in SUITS:
            for rank in RANKS:
                card = (rank, suit)
                btn = CardDeckButton(card, self.card_images[card], self.assign_card)
                self.deck_buttons[card] = btn
                deck_grid.add_widget(btn)
        root.add_widget(deck_grid)

        # Controles de rivales y simulaciones
        cfg_row = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=38)
        cfg_row.add_widget(Label(text="Rivales:", font_size="13sp", bold=True, size_hint_x=None, width=62))
        self.opp_spinner = Spinner(
            text="1",
            values=[str(n) for n in range(1, 9)],
            size_hint_x=None,
            width=65,
            background_color=(0.95, 0.95, 0.95, 1),
            color=(0.1, 0.1, 0.1, 1)
        )
        cfg_row.add_widget(self.opp_spinner)

        cfg_row.add_widget(Label(text="Simulaciones:", font_size="13sp", bold=True, size_hint_x=None, width=96))
        self.sim_spinner = Spinner(
            text="4000",
            values=["1000", "4000", "10000", "20000"],
            size_hint_x=1,
            background_color=(0.95, 0.95, 0.95, 1),
            color=(0.1, 0.1, 0.1, 1)
        )
        cfg_row.add_widget(self.sim_spinner)
        root.add_widget(cfg_row)

        # Botones de acción
        act_row = BoxLayout(orientation="horizontal", spacing=8, size_hint_y=None, height=44)
        calc_btn = Button(
            text="Calcular Probabilidades",
            font_size="13sp",
            bold=True,
            background_normal="",
            background_color=(1.0, 0.72, 0.02, 1),
            color=(0, 0, 0, 1)
        )
        calc_btn.bind(on_release=lambda *_: self.calculate())

        clear_btn = Button(
            text="Limpiar Mesa",
            font_size="13sp",
            bold=True,
            background_normal="",
            background_color=(0.90, 0.22, 0.27, 1),
            color=(1, 1, 1, 1)
        )
        clear_btn.bind(on_release=lambda *_: self.clear_all())

        act_row.add_widget(calc_btn)
        act_row.add_widget(clear_btn)
        root.add_widget(act_row)

        # Panel de resultados
        res_box = ColoredBox(bg_color=(0.03, 0.11, 0.08, 1), orientation="vertical", padding=8, spacing=2, size_hint_y=None, height=112)
        self.hand_label = Label(text="Jugada actual: -", font_size="13sp", bold=True, color=(0.56, 0.88, 0.94, 1), halign="left", valign="middle")
        self.win_label = Label(text="Probabilidad de GANAR: -- %", font_size="15sp", bold=True, color=(0.
