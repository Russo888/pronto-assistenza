"""Scena adattiva con personaggio in primo piano e fumetto."""
from collections import OrderedDict
import json
import math
import tkinter as tk
from tkinter import font as tkfont
from scenes import SceneCanvas

BG = "#09131A"
INK = "#152836"
PAPER = "#FFF8EB"
SHADOW = "#071017"
TEAL = "#5CE0CE"
GOLD = "#FFC46B"
CORAL = "#FF857A"
GREEN = "#6EE7A8"


def character_id(speaker):
    name = speaker.split("·")[0].strip().lower()
    if name in ("tu", "tecnico"):
        return "tecnico"
    return name


def speaker_display_name(speaker):
    raw = speaker.strip()
    if raw == "TU":
        return "TU · TECNICO"
    return raw


def rounded_rect_points(x1, y1, x2, y2, radius, steps=6):
    """Genera i vertici esatti di un rettangolo arrotondato (senza distorsioni spline)."""
    r = max(4, min(radius, (x2 - x1) // 2 - 2, (y2 - y1) // 2 - 2))
    pts = []
    corners = [
        (x2 - r, y1 + r, -math.pi / 2, 0),
        (x2 - r, y2 - r, 0, math.pi / 2),
        (x1 + r, y2 - r, math.pi / 2, math.pi),
        (x1 + r, y1 + r, math.pi, 3 * math.pi / 2),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(steps + 1):
            ang = a0 + (a1 - a0) * i / steps
            pts.extend((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


class CharacterImages:
    def __init__(self, master, directory):
        self.master, self.directory = master, directory
        self.variants = json.loads((directory / "index.json").read_text(encoding="utf-8"))
        self.cache = OrderedDict()

    def fit(self, speaker, width, height):
        key = character_id(speaker)
        if key not in self.variants:
            key = "tecnico"
        zoom = 2 if min(width, height) >= 640 else 1
        candidates = [v for v in self.variants[key] if v["width"] * zoom <= width and v["height"] * zoom <= height]
        variant = max(candidates, key=lambda v: v["height"]) if candidates else self.variants[key][0]
        filename = variant["file"]
        cache_key = (filename, zoom)
        if cache_key not in self.cache:
            photo = tk.PhotoImage(master=self.master, file=str(self.directory / filename))
            # I ritratti hanno un margine trasparente in basso pari a 8 px su 512.
            if variant["height"] > 64:
                photo.configure(height=variant["height"] - math.ceil(variant["height"] / 64))
            self.cache[cache_key] = photo.zoom(zoom) if zoom > 1 else photo
        self.cache.move_to_end(cache_key)
        while len(self.cache) > 28:
            self.cache.popitem(last=False)
        return self.cache[cache_key]


class DialoguePanel(tk.Frame):
    """Posiziona personaggi, fumetto e pannelli nell'area visibile della scena."""

    def __init__(
        self,
        parent,
        images,
        speaker,
        text,
        next_label=None,
        command=None,
        scene_images=None,
        scene_name="workshop.png",
        mood="normal",
        badge_text="",
        hide_bubble=False,
    ):
        super().__init__(parent, bg=BG)
        self.images = images
        self.speaker = speaker
        self.text = text
        self.next_label = next_label
        self.command = command
        self.mood = mood
        self.badge_text = badge_text
        self.hide_bubble = hide_bubble

        self.overlay_widget = None
        self.overlay_mode = None  # None | "dock" | "drawer" | "hub" | "corner"
        self.overlay_window = None

        self.page = 0
        self.pages = [text]
        self.photo = None
        self.portrait_item = None
        self.bubble_item = None
        self.name_item = None
        self.text_item = None
        self.controls_y = 0
        self.bubble_bounds = (0, 0, 0, 0)

        self.font = tkfont.Font(self, family="Segoe UI", size=-16)
        self.title_font = tkfont.Font(self, family="Segoe UI", size=-13, weight="bold")
        self.badge_font = tkfont.Font(self, family="Segoe UI", size=-11, weight="bold")
        self.scale = None
        self.canvas = SceneCanvas(self, scene_images, scene_name, bg=BG, width=1, height=1)
        self.canvas.pack(fill="both", expand=True)

        self.controls = tk.Frame(self.canvas, bg=PAPER)
        self.counter = tk.Label(self.controls, bg=PAPER, fg="#4E656B")
        self.counter.pack(side="left")
        self.back = tk.Button(
            self.controls,
            text="‹",
            command=self.previous,
            bg="#213D50",
            fg="#FFFFFF",
            activebackground=GOLD,
            activeforeground=INK,
            bd=0,
            padx=9,
            pady=3,
            takefocus=True,
            cursor="hand2",
        )
        self.next = tk.Button(
            self.controls,
            text=next_label or "Continua il testo ›",
            command=self.advance,
            bg=TEAL,
            fg=INK,
            activebackground=GOLD,
            activeforeground=INK,
            bd=0,
            padx=12,
            pady=4,
            takefocus=True,
            cursor="hand2",
        )
        self.canvas.bind("<Configure>", self.paint)

    def set_overlay(self, widget, mode="dock"):
        self.overlay_widget = widget
        self.overlay_mode = mode

    def _accent(self):
        if self.mood == "error":
            return CORAL, "#7D2323"
        if self.mood == "hint":
            return GOLD, "#6E4A10"
        if self.mood == "success":
            return GREEN, "#165B3D"
        cid = character_id(self.speaker)
        if cid == "marta":
            return GOLD, "#6E4A10"
        if cid == "tecnico":
            return TEAL, "#145550"
        return "#FFBF69", "#5E3A14"

    def lines(self, width):
        result = []
        width = max(80, width)
        for paragraph in self.text.split("\n"):
            line = ""
            for word in paragraph.split():
                candidate = (line + " " + word).strip()
                if line and self.font.measure(candidate) > width:
                    result.append(line)
                    line = word
                else:
                    line = candidate
            result.append(line)
        return result

    def paint(self, _=None):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w < 80 or h < 80:
            return
        SceneCanvas.paint(self.canvas)
        self.canvas.delete("conversation")
        self.canvas.delete("overlay_win")

        # La scena può estendersi oltre la finestra. Solo l'area visibile
        # determina le posizioni e lo spazio a disposizione per il testo.
        scale = max(1.0, min(self.winfo_fpixels("1i") / 96, w / 1000, h / 600))
        if self.scale != scale:
            self.scale = scale
            self.font.configure(size=-round(16 * scale))
            self.title_font.configure(size=-round(40 / 3 * scale))
            self.badge_font.configure(size=-round(32 / 3 * scale))
            # Assegna i font ai controlli prima di misurarli, già al primo disegno.
            self.next.configure(font=self.title_font)
            for widget in (self.back, self.counter):
                widget.configure(font=("Segoe UI", -round(12 * scale), "bold"))

        max_w, max_h = {
            "drawer": (0.27, 0.78),
            "hub": (0.30, 0.80),
            "dock": (0.30, 0.82),
        }.get(self.overlay_mode, (0.38, 0.88))
        portrait_size = max(96, int(min(w * max_w, h * max_h)))
        self.photo = self.images.fit(self.speaker, portrait_size, portrait_size)
        px, py = 10, h
        self.portrait_item = self.canvas.create_image(
            px, py, image=self.photo, anchor="sw", tags="conversation"
        )
        p_bbox = self.canvas.bbox(self.portrait_item) or (px, py - portrait_size, px + portrait_size, py)

        # Posizionamento colonna destra (fumetto + eventuale pannello overlay)
        right_col_left = max(p_bbox[2] - int(self.photo.width() * 0.08), int(w * 0.28))
        right_col_left = min(right_col_left, w - 360)
        if self.overlay_mode == "hub":
            hub_w = min(round(430 * scale), max(315, int(w * 0.34)))
            bubble_right = w - hub_w - 28
            # Sui display stretti lascia spazio anche al contatore e al tasto indietro.
            right_col_left = min(right_col_left, bubble_right - round(310 * scale))
        else:
            bubble_right = w - 16

        # Se è aperto il cassetto del Fascicolo a tutta altezza, lascia il personaggio visibile e mostra il drawer
        if self.overlay_mode == "drawer" and self.overlay_widget is not None:
            drawer_left = max(int(w * 0.25), min(p_bbox[2] - 8, w - 620))
            drawer_right = w - 14
            drawer_top = 10
            drawer_bottom = h - 10
            self.canvas.create_window(
                drawer_left,
                drawer_top,
                anchor="nw",
                window=self.overlay_widget,
                width=max(420, drawer_right - drawer_left),
                height=max(320, drawer_bottom - drawer_top),
                tags="overlay_win",
            )
            return

        # Calcolo spazio riservato in basso per il dock decisionale (se presente)
        dock_req_h = 0
        dock_left = right_col_left
        dock_right = w - 14
        dock_width = max(420, dock_right - dock_left)
        if self.overlay_mode == "dock" and self.overlay_widget is not None:
            self.overlay_widget.update_idletasks()
            dock_req_h = min(int(h * 0.62), max(110, self.overlay_widget.winfo_reqheight()))

        # Disegno del Fumetto (Comic Speech Bubble)
        if not self.hide_bubble:
            left = max(16, right_col_left)
            right = max(left + 260, bubble_right)
            top = 14

            if self.overlay_mode == "dock" and dock_req_h > 0:
                avail_bubble_h = max(108, h - top - dock_req_h - 22)
                max_bubble_h = min(round(230 * scale), avail_bubble_h)
            else:
                max_bubble_h = min(round(260 * scale), int(h * 0.56), h - top - 16)

            text_width = max(140, right - left - 44)
            disp_name = speaker_display_name(self.speaker)
            name_y = top + 12
            badge_y = name_y
            header_h = self.title_font.metrics("linespace")
            header_width = self.title_font.measure(disp_name) + self.badge_font.measure(self.badge_text) + 10
            if self.badge_text and header_width > text_width:
                badge_y += header_h
                header_h += self.badge_font.metrics("linespace")
            text_y = name_y + header_h + 4
            controls_h = max(widget.winfo_reqheight() for widget in (self.next, self.back, self.counter))
            line_h = self.font.metrics("linespace")
            all_lines = self.lines(text_width)
            reserved = text_y - top + 12
            needs_controls = bool(self.command) or (reserved + len(all_lines) * line_h > max_bubble_h)
            if needs_controls:
                reserved += controls_h + 8
            lines_per_page = max(1, int((max_bubble_h - reserved) // line_h))
            self.pages = [
                "\n".join(all_lines[i : i + lines_per_page])
                for i in range(0, len(all_lines), lines_per_page)
            ] or [""]
            self.page = min(max(0, self.page), len(self.pages) - 1)
            page_line_count = len(self.pages[self.page].split("\n"))
            bubble_h = max(92, reserved + page_line_count * line_h)
            bottom = top + bubble_h
            self.bubble_bounds = (left, top, right, bottom)

            pill_bg, pill_fg = self._accent()
            outline_col = pill_bg if self.mood in ("error", "hint", "success") else INK

            # Ombra morbida del fumetto
            shadow_pts = rounded_rect_points(left + 4, top + 5, right + 4, bottom + 5, radius=20)
            self.canvas.create_polygon(shadow_pts, fill=SHADOW, outline="", tags="conversation")

            # Corpo principale del fumetto arrotondato
            body_pts = rounded_rect_points(left, top, right, bottom, radius=20)
            self.bubble_item = self.canvas.create_polygon(
                body_pts, fill=PAPER, outline=outline_col, width=3, tags="conversation"
            )

            # Codina del fumetto orientata verso il personaggio
            tail_y = min(bottom - 26, max(top + 32, p_bbox[1] + int((p_bbox[3] - p_bbox[1]) * 0.28)))
            tail_tip_x = max(p_bbox[0] + int(self.photo.width() * 0.65), left - 26)
            tail_tip_x = min(left - 14, tail_tip_x)
            tail_tip_y = min(h - 12, tail_y + 18)
            self.canvas.create_polygon(
                left + 2,
                tail_y,
                tail_tip_x,
                tail_tip_y,
                left + 2,
                tail_y + 20,
                fill=PAPER,
                outline=outline_col,
                width=3,
                tags="conversation",
            )
            # Maschera la giunzione interna della codina
            self.canvas.create_line(
                left + 1, tail_y + 2, left + 1, tail_y + 18, fill=PAPER, width=5, tags="conversation"
            )

            # Targhetta nome interlocutore in stile fumetto
            self.name_item = self.canvas.create_text(
                left + 20,
                name_y,
                anchor="nw",
                text=disp_name,
                font=self.title_font,
                fill=pill_fg,
                tags="conversation",
            )
            if self.badge_text:
                self.canvas.create_text(
                    right - 18,
                    badge_y,
                    anchor="ne",
                    text=self.badge_text,
                    font=self.badge_font,
                    fill="#4E656B",
                    tags="conversation",
                )

            # Testo della battuta
            self.text_item = self.canvas.create_text(
                left + 20,
                text_y,
                anchor="nw",
                text=self.pages[self.page],
                font=self.font,
                fill=INK,
                tags="conversation",
            )

            self.counter.configure(text=f"{self.page + 1}/{len(self.pages)}" if len(self.pages) > 1 else "")
            self.back.pack_forget()
            self.next.pack_forget()
            if self.page > 0:
                self.back.pack(side="left", padx=(6, 0))
            if self.page < len(self.pages) - 1:
                self.next.configure(text="Continua il testo ›")
                self.next.pack(side="right")
            elif self.command and self.next_label:
                self.next.configure(text=self.next_label)
                self.next.pack(side="right")

            self.controls_y = bottom - 12 - (controls_h if needs_controls else 0)
            if needs_controls:
                self.canvas.create_window(
                    left + 18,
                    self.controls_y,
                    anchor="nw",
                    window=self.controls,
                    width=max(80, right - left - 36),
                    height=controls_h,
                    tags="conversation",
                )

        # Posizionamento degli overlay sul palco a tutto schermo
        if self.overlay_widget is not None:
            if self.overlay_mode == "dock":
                dock_y = h - 10
                max_dock_h = max(140, h - self.bubble_bounds[3] - 14) if not self.hide_bubble else h - 24
                win_kw = {"width": dock_width, "tags": "overlay_win"}
                if dock_req_h > max_dock_h:
                    win_kw["height"] = max_dock_h
                self.canvas.create_window(
                    dock_left,
                    dock_y,
                    anchor="sw",
                    window=self.overlay_widget,
                    **win_kw,
                )
            elif self.overlay_mode == "hub":
                hub_h = min(h - 24, max(360, h - 28))
                self.canvas.create_window(
                    w - 14,
                    max(12, (h - hub_h) // 2),
                    anchor="ne",
                    window=self.overlay_widget,
                    width=hub_w,
                    height=hub_h,
                    tags="overlay_win",
                )
            elif self.overlay_mode == "corner":
                self.canvas.create_window(
                    w - 16,
                    h - 14,
                    anchor="se",
                    window=self.overlay_widget,
                    tags="overlay_win",
                )

    def advance(self):
        if self.page < len(self.pages) - 1:
            self.page += 1
            self.paint()
        elif self.command:
            self.command()

    def previous(self):
        self.page = max(0, self.page - 1)
        self.paint()
