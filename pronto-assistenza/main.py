"""Pronto, assistenza? — avventura didattica locale di cybersecurity. Avvio: python main.py"""
import argparse
import ctypes
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

from case_ui import CaseInterface
from content import CASES
from conversation import CharacterImages, DialoguePanel
from engine import Game
from scenes import SceneCanvas, SceneImages

ROOT = Path(__file__).resolve().parent
BG = "#09131A"
PANEL = "#132532"
PANEL_ALT = "#193040"
CARD = "#213D50"
CARD_HOVER = "#2B4F66"
BORDER = "#325970"
INK = "#F4F0E6"
MUTED = "#9EB7C4"
TEAL = "#5CE0CE"
GOLD = "#FFC46B"
RED = "#FF857A"
GREEN = "#6EE7A8"
FONT = "Segoe UI"


class ThinScrollBar(tk.Canvas):
    """Barra di scorrimento scura discreta: invisibile quando non serve, senza mai alterare il layout."""

    def __init__(self, parent, command, trough=BG, thumb="#33586E", active=TEAL, width=7):
        super().__init__(parent, width=width, bg=trough, highlightthickness=0, bd=0)
        self.command = command
        self.thumb_color = thumb
        self.active_color = active
        self.lo, self.hi = 0.0, 1.0
        self.hover = False
        self.drag_start = None
        self.visible = False
        self.bind("<Configure>", lambda _e: self._draw())
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._drag)
        self.bind("<ButtonRelease-1>", self._release)

    def set(self, lo, hi):
        new_lo, new_hi = float(lo), float(hi)
        new_vis = (new_hi - new_lo) < 0.995
        if abs(new_lo - self.lo) < 0.001 and abs(new_hi - self.hi) < 0.001 and new_vis == self.visible:
            return
        self.lo, self.hi, self.visible = new_lo, new_hi, new_vis
        self._draw()

    def _set_hover(self, state):
        self.hover = state
        self._draw()

    def _press(self, event):
        h = max(1, self.winfo_height())
        y0, y1 = self.lo * h, self.hi * h
        if y0 <= event.y <= y1:
            self.drag_start = (event.y, self.lo)
        else:
            span = self.hi - self.lo
            target = max(0.0, min(1.0 - span, (event.y / h) - span / 2))
            self.command("moveto", target)

    def _drag(self, event):
        if self.drag_start is None:
            return
        h = max(1, self.winfo_height())
        dy = (event.y - self.drag_start[0]) / h
        target = max(0.0, min(1.0 - (self.hi - self.lo), self.drag_start[1] + dy))
        self.command("moveto", target)

    def _release(self, _event):
        self.drag_start = None

    def _draw(self):
        self.delete("all")
        if not self.visible:
            return
        w, h = self.winfo_width(), self.winfo_height()
        if w < 2 or h < 4:
            return
        y0 = max(2, int(self.lo * h))
        y1 = min(h - 2, max(y0 + 22, int(self.hi * h)))
        color = self.active_color if (self.hover or self.drag_start) else self.thumb_color
        self.create_rectangle(1, y0, w - 1, y1, fill=color, outline="")


class ScrollPane(tk.Frame):
    def __init__(self, parent, bg=PANEL):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        is_dark = bg in (BG, PANEL, PANEL_ALT, "#081219", "#10202C")
        thumb = "#3A6279" if is_dark else "#B5AA92"
        self.bar = ThinScrollBar(self, command=self.canvas.yview, trough=bg, thumb=thumb)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self._last_width = 0
        self.inner.bind("<Configure>", self._update_region)
        self.canvas.bind("<Configure>", self._resize_inner)

    def _update_region(self, _event=None):
        bbox = self.canvas.bbox("all") or (0, 0, 1, 1)
        self.canvas.configure(scrollregion=bbox)

    def _resize_inner(self, event):
        if abs(event.width - self._last_width) > 1:
            self._last_width = event.width
            self.canvas.itemconfigure(self.win, width=event.width)


class App(CaseInterface):
    scroll_class = ScrollPane

    def __init__(self, root, save_path):
        self.root = root
        self.game = Game(save_path)
        self.scene_images = SceneImages(root, ROOT / "assets")
        self.character_images = CharacterImages(root, ROOT / "assets" / "characters")
        self.photos = self.scene_images.originals
        self.scene_canvas = None
        self.dialogue = None
        self.portrait_refs = []
        self.screen = "case" if self.game.state["intro"] and not self.game.complete else "hub"
        self.active_tab = "action"
        self.result = None
        self.drafts = {}
        self.input_stage = None
        self.selected_evidence = None
        self.feedback = None
        self.fullscreen = False

        self.root.title("Pronto, assistenza? | Indagini digitali a Borgoluce")
        self.root.configure(bg=BG)

        # Dimensioni della finestra quando si esce dalla modalità a schermo intero.
        dpi_scale = max(1.0, root.winfo_fpixels("1i") / 96.0)
        screen_w, screen_h = root.winfo_screenwidth(), root.winfo_screenheight()
        min_w = min(screen_w - 40, round(1000 * dpi_scale))
        min_h = min(screen_h - 90, round(690 * dpi_scale))
        width = min(screen_w - 48, max(min_w, round(1380 * dpi_scale)))
        height = min(screen_h - 108, max(min_h, round(835 * dpi_scale)))
        pos_x = max(8, (screen_w - width) // 2)
        pos_y = max(6, (screen_h - 64 - height) // 2)
        root.geometry(f"{width}x{height}+{pos_x}+{pos_y}")
        root.minsize(min(1000, min_w), min(690, min_h))

        root.option_add("*Font", (FONT, 10))
        root.option_add("*Button.Cursor", "hand2")
        root.protocol("WM_DELETE_WINDOW", self.quit)
        root.bind("<F11>", self.toggle_fullscreen)
        root.bind("<Escape>", self.escape)
        root.bind_all("<MouseWheel>", self.wheel)
        root.bind_all("<Button-4>", lambda e: self.wheel(e, -1))
        root.bind_all("<Button-5>", lambda e: self.wheel(e, 1))
        self.render()
        if self.game.warning:
            root.after(300, lambda: messagebox.showwarning("Salvataggio", self.game.warning, parent=root))

    @staticmethod
    def _set_wrap(widget, target):
        if abs(int(widget.cget("wraplength")) - target) > 2:
            widget.configure(wraplength=target)

    def label(self, parent, text, size=10, fg=INK, bold=False, **kw):
        wrap_title = size >= 15 and "wraplength" not in kw
        if wrap_title:
            kw["wraplength"] = 620
        w = tk.Label(
            parent,
            text=text,
            bg=parent.cget("bg"),
            fg=fg,
            font=(FONT, size, "bold" if bold else "normal"),
            justify="left",
            anchor="w",
            **kw,
        )
        if wrap_title:
            w.bind("<Configure>", lambda e, lbl=w: self._set_wrap(lbl, max(160, e.width - 8)))
        return w

    def paragraph(self, parent, text, size=10, fg=INK, pady=(4, 6)):
        lbl = self.label(parent, text, size, fg, wraplength=600)
        lbl.pack(fill="x", pady=pady, anchor="w")
        lbl.bind("<Configure>", lambda e, w=lbl: self._set_wrap(w, max(150, e.width - 6)))
        return lbl

    def button(
        self,
        parent,
        text,
        command,
        primary=False,
        disabled=False,
        wrap=0,
        size=10,
        padx=12,
        pady=7,
        anchor="w",
        **kw,
    ):
        bg = TEAL if primary else CARD
        fg = BG if primary else INK
        border = TEAL if primary else BORDER
        b = tk.Button(
            parent,
            text=text,
            command=lambda: self.invoke(command),
            bg=bg,
            fg=fg,
            activebackground=GOLD,
            activeforeground=BG,
            disabledforeground="#6D8694",
            bd=0,
            highlightthickness=1,
            highlightbackground=border,
            highlightcolor=GOLD,
            relief="flat",
            padx=padx,
            pady=pady,
            anchor=anchor,
            justify="left",
            font=(FONT, size, "bold" if primary else "normal"),
            wraplength=wrap,
            takefocus=True,
            **kw,
        )
        b._rest_bg = bg
        b._rest_fg = fg
        if disabled:
            b.config(state="disabled", bg=PANEL, highlightbackground="#203746", cursor="arrow")
        else:
            hover_bg = "#83ECE0" if primary else CARD_HOVER
            b.bind("<Enter>", lambda _e, btn=b, hbg=hover_bg: self._hover_button(btn, True, hbg))
            b.bind("<Leave>", lambda _e, btn=b: self._hover_button(btn, False, None))
        return b

    @staticmethod
    def _hover_button(btn, entering, hover_bg):
        if str(btn.cget("state")) == "disabled":
            return
        if entering:
            btn.configure(bg=hover_bg)
        else:
            btn.configure(bg=getattr(btn, "_rest_bg", CARD), fg=getattr(btn, "_rest_fg", INK))

    def invoke(self, fn):
        self.sound("click")
        fn()

    def sound(self, kind):
        if not self.game.data["sound"] or sys.platform != "win32":
            return
        try:
            import winsound

            path = ROOT / "assets" / (kind + ".wav")
            if path.exists():
                winsound.PlaySound(
                    str(path),
                    winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT,
                )
        except (RuntimeError, ImportError):
            pass

    def wheel(self, event, units=None):
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        while widget:
            if isinstance(widget, ScrollPane):
                if widget.bar.visible:
                    step = units if units is not None else -int(event.delta / 120)
                    widget.canvas.yview_scroll(step or (-1 if event.delta > 0 else 1), "units")
                    return "break"
                return None
            widget = getattr(widget, "master", None)

    def toggle_fullscreen(self, _=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)
        self.view_button.configure(text=self.view_label())
        return "break"

    def view_label(self):
        return "F11 · In finestra" if self.fullscreen else "F11 · Schermo intero"

    def add_view_button(self, footer):
        self.view_button = self.button(footer, self.view_label(), self.toggle_fullscreen, size=8, padx=8, pady=1)
        self.view_button.pack(side="right", padx=(0, 6))

    def escape(self, _=None):
        if self.fullscreen:
            self.toggle_fullscreen()
        elif self.screen == "case" and self.active_tab == "evidence":
            self.tab("action")
        elif self.screen != "hub":
            self.go_hub()

    def quit(self):
        if messagebox.askyesno(
            "Fine del turno?",
            "Vuoi chiudere il laboratorio? Tutti i progressi confermati sono già salvati automaticamente.",
            parent=self.root,
        ):
            self.game.save()
            self.root.destroy()

    def toggle_sound(self):
        self.remember_draft()
        self.game.data["sound"] = not self.game.data["sound"]
        self.game.save()
        self.render()

    def go_hub(self):
        self.remember_draft()
        self.screen = "hub"
        self.active_tab = "action"
        self.render()

    def go_journal(self):
        self.remember_draft()
        self.screen = "journal"
        self.render()

    # ------------------------------------------------------------------
    # Barre sopra e sotto l'area della scena
    # ------------------------------------------------------------------
    def render(self):
        self.scene_canvas = None
        self.portrait_refs.clear()
        for w in self.root.winfo_children():
            if isinstance(w, tk.Toplevel):
                continue
            w.destroy()

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_rowconfigure(2, weight=0)
        self.root.grid_columnconfigure(0, weight=1)

        if self.screen == "case":
            self.build_case_shell()
            return

        # Barra superiore sottile (Hub & Taccuino)
        top = tk.Frame(self.root, bg=PANEL, highlightthickness=1, highlightbackground=BORDER, padx=14, pady=5)
        top.grid(row=0, column=0, sticky="ew")

        brand = tk.Frame(top, bg=PANEL)
        brand.pack(side="left")
        self.label(brand, "☎ PRONTO, ASSISTENZA?", 13, GOLD, True, wraplength=0).pack(side="left")
        self.label(brand, "  ·  INDAGINI DIGITALI A BORGOLUCE", 9, MUTED, True, wraplength=0).pack(
            side="left", pady=(2, 0)
        )

        solved = self.game.solved_count()
        nav = tk.Frame(top, bg=PANEL)
        nav.pack(side="right")
        if self.screen == "journal":
            self.button(nav, "← Torna al laboratorio", self.go_hub, primary=True, size=9, padx=10, pady=4).pack(
                side="left", padx=(0, 5)
            )
        else:
            self.button(
                nav,
                f"Taccuino e rapporti ({solved}/{len(CASES)})",
                self.go_journal,
                size=9,
                padx=10,
                pady=4,
            ).pack(side="left", padx=(0, 5))
        self.button(nav, "Come si gioca", self.help, size=9, padx=9, pady=4).pack(side="left", padx=(0, 5))
        self.button(
            nav,
            "Suoni: " + ("sì" if self.game.data["sound"] else "no"),
            self.toggle_sound,
            size=9,
            padx=9,
            pady=4,
        ).pack(side="left")

        self.main = tk.Frame(self.root, bg=BG)
        self.main.grid(row=1, column=0, sticky="nsew")
        if self.screen == "journal":
            self.main.grid_configure(padx=6, pady=3)
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(0, weight=1)

        if self.screen == "hub":
            self.build_hub()
        else:
            self.build_journal()

        footer = tk.Frame(self.root, bg=BG, padx=14, pady=2)
        footer.grid(row=2, column=0, sticky="ew")
        status = self.game.save_error or "IL LABORATORIO · Borgoluce  (Simulazione offline con dati fittizi)"
        self.label(footer, status, 8, RED if self.game.save_error else MUTED, wraplength=0).pack(side="left")
        if self.screen == "hub":
            self.button(
                footer,
                "Ingrandisci scena",
                lambda: self.enlarge_scene("workshop.png", "Il laboratorio di Borgoluce"),
                size=8,
                padx=8,
                pady=1,
            ).pack(side="right")
        self.add_view_button(footer)
        self.label(
            footer,
            "ESC Laboratorio · TAB Naviga",
            8,
            MUTED,
            wraplength=0,
        ).pack(side="right", padx=(0, 10))

    def build_case_shell(self):
        c, state = self.game.case, self.game.state
        in_intro = state["intro"] < len(c["intro"])
        can_open_docs = not in_intro and not self.game.complete and not self.result
        missing_n = len(self.game.missing()) if can_open_docs else 0

        bar = tk.Frame(self.root, bg=PANEL, highlightthickness=1, highlightbackground=BORDER, padx=12, pady=4)
        bar.grid(row=0, column=0, sticky="ew")

        left_nav = tk.Frame(bar, bg=PANEL)
        left_nav.pack(side="left")
        self.button(left_nav, "← Laboratorio", self.go_hub, size=9, padx=9, pady=3).pack(side="left", padx=(0, 8))

        fascicolo_lbl = f"📁 Fascicolo ({missing_n} da leggere)" if missing_n else "📁 Fascicolo"
        f_btn = self.button(
            left_nav,
            fascicolo_lbl,
            lambda: self.tab("evidence"),
            disabled=not can_open_docs,
            primary=(self.active_tab == "evidence" and can_open_docs),
            size=9,
            padx=10,
            pady=3,
        )
        if missing_n and self.active_tab != "evidence":
            f_btn.configure(highlightbackground=GOLD, highlightthickness=2, fg=GOLD)
        f_btn.pack(side="left", padx=(0, 10))

        self.label(
            left_nav,
            f"CASO {self.game.index + 1:02d}/{len(CASES):02d} · {c['title']}",
            10,
            GOLD,
            True,
            wraplength=0,
        ).pack(side="left")

        right_nav = tk.Frame(bar, bg=PANEL)
        right_nav.pack(side="right")
        self.button(right_nav, "Taccuino", self.go_journal, size=9, padx=8, pady=3).pack(side="left", padx=(0, 4))
        self.button(right_nav, "Come si gioca", self.help, size=9, padx=8, pady=3).pack(side="left", padx=(0, 4))
        self.button(
            right_nav,
            "Suoni: " + ("sì" if self.game.data["sound"] else "no"),
            self.toggle_sound,
            size=9,
            padx=8,
            pady=3,
        ).pack(side="left")

        stepper = tk.Frame(bar, bg=PANEL)
        stepper.pack(side="right", padx=10)
        call_bg = GOLD if in_intro else "#1B4036"
        call_fg = BG if in_intro else GREEN
        tk.Label(
            stepper,
            text="📞 Chiamata" if in_intro else "✓ Chiamata",
            bg=call_bg,
            fg=call_fg,
            font=(FONT, 8, "bold"),
            padx=6,
            pady=2,
        ).pack(side="left", padx=2)
        for s_idx in range(len(c["stages"])):
            done = state["step"] > s_idx
            current = (not in_intro) and (state["step"] == s_idx) and not self.game.complete
            p_bg = GREEN if done else (TEAL if current else CARD)
            p_fg = BG if (done or current) else MUTED
            label_txt = f"✓ {s_idx + 1}" if done else f"● {s_idx + 1}" if current else f"{s_idx + 1}"
            tk.Label(
                stepper,
                text=label_txt,
                bg=p_bg,
                fg=p_fg,
                font=(FONT, 8, "bold"),
                padx=6,
                pady=2,
            ).pack(side="left", padx=2)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.grid(row=1, column=0, sticky="nsew")
        self.build_case()

        footer = tk.Frame(self.root, bg=BG, padx=14, pady=2)
        footer.grid(row=2, column=0, sticky="ew")
        self.label(
            footer,
            self.game.save_error or f"📍 {self.location}  ·  {c['client']}",
            8,
            RED if self.game.save_error else MUTED,
            wraplength=0,
        ).pack(side="left")
        self.button(
            footer,
            "Ingrandisci scena",
            lambda: self.enlarge_scene(self.scene_canvas.name, self.location),
            size=8,
            padx=8,
            pady=1,
        ).pack(side="right")
        self.add_view_button(footer)
        self.label(
            footer,
            "ESC Chiudi fascicolo / Laboratorio",
            8,
            MUTED,
            wraplength=0,
        ).pack(side="right", padx=(0, 10))

    # ------------------------------------------------------------------
    # Laboratorio con Marta, fumetto e registro degli interventi
    # ------------------------------------------------------------------
    def build_hub(self):
        available = next(
            (i for i, (c, s) in enumerate(zip(CASES, self.game.data["cases"])) if s["step"] < len(c["stages"])),
            None,
        )
        if available is not None:
            c = CASES[available]
            st = self.game.data["cases"][available]
            in_progress = st["intro"] > 0 or st["step"] > 0
            if in_progress:
                msg = (
                    f"L'intervento per {c['client']} («{c['title']}») è ancora aperto in {c['location']}. "
                    f"Siamo al passaggio {min(st['step'] + 1, len(c['stages']))} di {len(c['stages'])}. Riprendiamo?"
                )
                cta_label = "Riprendi l'intervento"
                badge = f"CASO {available + 1:02d} IN CORSO"
            else:
                msg = (
                    f"Squilla il telefono del laboratorio! È {c['client']} ({c['location']}): "
                    f"{c['subtitle']} Vuoi prendere la chiamata?"
                )
                cta_label = "Rispondi alla chiamata"
                badge = f"CHIAMATA {available + 1:02d}/05"
            cta_cmd = lambda idx=available: self.open_case(idx)
            mood = "normal"
        else:
            msg = (
                f"Ottimo turno! Tutti i 5 clienti di Borgoluce sono al sicuro con una qualità media di "
                f"{self.game.average_score()}/100. Puoi rivedere o esportare il rapporto finale."
            )
            cta_label = "Apri il rapporto finale"
            cta_cmd = self.go_journal
            badge = "CAMPAGNA COMPLETATA"
            mood = "success"

        self.dialogue = DialoguePanel(
            self.main,
            self.character_images,
            "MARTA · COLLEGA",
            msg,
            next_label=cta_label,
            command=cta_cmd,
            scene_images=self.scene_images,
            scene_name="workshop.png",
            mood=mood,
            badge_text=badge,
        )
        self.dialogue.grid(row=0, column=0, sticky="nsew")
        self.scene_canvas = self.dialogue.canvas

        # Scheda flottante Registro Interventi sul lato destro del laboratorio
        roster = tk.Frame(
            self.dialogue.canvas,
            bg=PANEL,
            highlightthickness=2,
            highlightbackground=BORDER,
            padx=11,
            pady=9,
        )
        roster.grid_columnconfigure(0, weight=1)
        roster.grid_rowconfigure(1, weight=1)

        r_head = tk.Frame(roster, bg=PANEL)
        r_head.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        self.label(r_head, "📋 REGISTRO INTERVENTI", 10, GOLD, True, wraplength=0).pack(side="left")
        self.label(
            r_head,
            f"{self.game.solved_count()}/{len(CASES)} risolti",
            9,
            TEAL,
            True,
            wraplength=0,
        ).pack(side="right")

        pane = ScrollPane(roster, bg=PANEL)
        pane.grid(row=1, column=0, sticky="nsew")
        list_body = tk.Frame(pane.inner, bg=PANEL)
        list_body.pack(fill="x")

        for i, c in enumerate(CASES):
            st = self.game.data["cases"][i]
            done = st["step"] == len(c["stages"])
            unlocked = self.game.unlocked(i)
            in_prog = unlocked and not done and (st["step"] > 0 or st["intro"] > 0)

            border_c = GREEN if done else (c["color"] if in_prog else (BORDER if unlocked else "#1B313F"))
            card_bg = PANEL_ALT if unlocked else "#0E1C26"
            card = tk.Frame(
                list_body,
                bg=card_bg,
                highlightthickness=1,
                highlightbackground=border_c,
                padx=8,
                pady=5,
            )
            card.pack(fill="x", pady=3)
            card.grid_columnconfigure(1, weight=1)

            thumb = self.character_images.fit(c["character"], 52, 52)
            self.portrait_refs.append(thumb)
            tk.Label(card, image=thumb, bg="#0B1720", width=54, height=54).grid(
                row=0, column=0, rowspan=2, sticky="nw", padx=(0, 8)
            )

            top_line = tk.Frame(card, bg=card_bg)
            top_line.grid(row=0, column=1, sticky="ew")
            client_loc = c["client"] if "·" in c["client"] else f"{c['client']} · {c['location']}"
            self.label(
                top_line,
                f"{i + 1:02d} · {client_loc}",
                8,
                c["color"] if unlocked else MUTED,
                True,
                wraplength=0,
            ).pack(side="left")

            if done:
                b_txt, b_fg = f"✓ {self.game.score(i)}/100", GREEN
            elif in_prog:
                b_txt, b_fg = f"● {st['step']}/{len(c['stages'])}", GOLD
            elif unlocked:
                b_txt, b_fg = "ATTIVO", TEAL
            else:
                b_txt, b_fg = "🔒", MUTED
            self.label(top_line, b_txt, 8, b_fg, True, wraplength=0).pack(side="right")

            bottom_line = tk.Frame(card, bg=card_bg)
            bottom_line.grid(row=1, column=1, sticky="ew", pady=(3, 0))
            self.button(
                bottom_line,
                c["title"],
                lambda j=i: self.open_case(j),
                disabled=not unlocked,
                primary=(unlocked and not done and i == available),
                size=9,
                padx=9,
                pady=4,
            ).pack(side="left", fill="x", expand=True)

        self.dialogue.set_overlay(roster, mode="hub")

    def enlarge_scene(self, image, title):
        win = tk.Toplevel(self.root)
        win.title(title + " · Scena completa")
        win.configure(bg=BG)
        win.transient(self.root)
        if self.fullscreen:
            win.attributes("-fullscreen", True)
        else:
            width = max(600, self.root.winfo_width(), min(1600, self.root.winfo_screenwidth() - 40))
            height = max(400, self.root.winfo_height(), min(1020, self.root.winfo_screenheight() - 60))
            win.geometry(f"{width}x{height}")
            win.minsize(480, 320)
        bar = tk.Frame(win, bg=PANEL, padx=14, pady=6)
        bar.pack(fill="x")
        self.button(bar, "Torna al gioco", win.destroy, primary=True, size=10, padx=12, pady=4).pack(side="right")
        self.label(bar, title, 14, GOLD, True, wraplength=0).pack(side="left")
        canvas = SceneCanvas(win, self.scene_images, image, cover=False, bg=BG)
        canvas.pack(fill="both", expand=True)

        def close(_=None):
            win.destroy()
            return "break"

        win.bind("<Escape>", close)
        win.focus_set()

    def open_case(self, index):
        self.remember_draft()
        if self.game.select(index):
            self.result = None
            self.screen = "case"
            self.active_tab = "action"
            self.selected_evidence = None
            self.feedback = None
            self.sound("ring" if self.game.state["intro"] == 0 else "click")
            self.render()

    # ------------------------------------------------------------------
    # TACCUINO E RAPPORTI
    # ------------------------------------------------------------------
    def build_journal(self):
        pane = ScrollPane(self.main, bg=PANEL)
        pane.grid(row=0, column=0, sticky="nsew")
        body = tk.Frame(pane.inner, bg=PANEL, padx=22, pady=18)
        body.pack(fill="both", expand=True)

        head = tk.Frame(body, bg=PANEL)
        head.pack(fill="x")
        titles = tk.Frame(head, bg=PANEL)
        titles.pack(side="left")
        self.label(titles, "📓 IL TACCUINO DEL TECNICO", 10, TEAL, True, wraplength=0).pack(fill="x")
        self.label(titles, "Ogni intervento lascia un metodo riutilizzabile.", 18, INK, True).pack(
            fill="x", pady=(2, 0)
        )

        actions = tk.Frame(head, bg=PANEL)
        actions.pack(side="right")
        self.button(actions, "Esporta rapporto (.txt)", self.export, primary=True, size=10, padx=13, pady=7).pack(
            side="left", padx=(0, 8)
        )
        self.button(actions, "Nuova campagna", self.reset, size=10, padx=12, pady=7).pack(side="left")

        total_steps = sum(len(c["stages"]) for c in CASES)
        done_steps = sum(s["step"] for s in self.game.data["cases"])
        summary = tk.Frame(body, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER, padx=14, pady=9)
        summary.pack(fill="x", pady=(12, 10))
        self.label(
            summary,
            f"Incarichi risolti: {self.game.solved_count()}/{len(CASES)}   ·   "
            f"Decisioni completate: {done_steps}/{total_steps}   ·   "
            f"Qualità media: {self.game.average_score()}/100",
            10,
            GOLD,
            True,
            wraplength=0,
        ).pack(anchor="w")

        for i, (case, state) in enumerate(zip(CASES, self.game.data["cases"])):
            done = state["step"] == len(case["stages"])
            card = tk.Frame(
                body,
                bg=PANEL_ALT,
                highlightthickness=1,
                highlightbackground=GREEN if done else BORDER,
                padx=14,
                pady=11,
            )
            card.pack(fill="x", pady=6)

            c_head = tk.Frame(card, bg=PANEL_ALT)
            c_head.pack(fill="x")
            self.label(
                c_head,
                f"{i + 1:02d}. {case['title']}  —  {case['client']}",
                13,
                case["color"],
                True,
                wraplength=0,
            ).pack(side="left")
            score_kind = "finale" if done else "provvisorio"
            self.label(
                c_head,
                f"Passaggi {state['step']}/{len(case['stages'])}  ·  Punteggio {score_kind}: {self.game.score(i)}/100",
                9,
                GREEN if done else MUTED,
                True,
                wraplength=0,
            ).pack(side="right")

            if state["history"]:
                for entry in state["history"]:
                    self.paragraph(card, "✓  " + entry, 10, INK, pady=(3, 2))
            else:
                self.paragraph(
                    card,
                    "Nessuna annotazione registrata: completa i passaggi del caso per raccogliere il ragionamento.",
                    9,
                    MUTED,
                    pady=(4, 2),
                )
            if done:
                l_box = tk.Frame(card, bg="#11222E", padx=10, pady=7)
                l_box.pack(fill="x", pady=(6, 0))
                self.label(l_box, "LEZIONI CONSOLIDATE:", 8, TEAL, True, wraplength=0).pack(anchor="w")
                for lesson in case["lessons"]:
                    self.paragraph(l_box, "• " + lesson, 9, MUTED, pady=(2, 1))

    def export(self):
        dest = filedialog.asksaveasfilename(
            parent=self.root,
            title="Esporta il rapporto",
            defaultextension=".txt",
            initialfile="Rapporto_Pronto_Assistenza.txt",
            filetypes=[("Testo", "*.txt")],
        )
        if dest:
            try:
                Path(dest).write_text(self.game.report(), encoding="utf-8")
                messagebox.showinfo(
                    "Rapporto salvato",
                    "Il rapporto è stato esportato nella posizione scelta.",
                    parent=self.root,
                )
            except OSError as exc:
                messagebox.showerror("Esportazione non riuscita", str(exc), parent=self.root)

    def reset(self):
        if messagebox.askyesno(
            "Nuova campagna",
            "Ripartire dal primo caso? I progressi attuali saranno sostituiti. Puoi prima esportare il rapporto.",
            parent=self.root,
        ):
            self.game.reset()
            self.screen = "hub"
            self.active_tab = "action"
            self.feedback = None
            self.result = None
            self.drafts.clear()
            self.input_stage = None
            self.selected_evidence = None
            self.render()

    def help(self):
        win = tk.Toplevel(self.root)
        win.title("Come si gioca")
        win.geometry("700x610")
        win.configure(bg=PANEL)
        win.transient(self.root)
        pane = ScrollPane(win, bg=PANEL)
        pane.pack(fill="both", expand=True, padx=22, pady=18)
        body = pane.inner
        self.label(body, "Il metodo conta più della fretta.", 18, GOLD, True).pack(fill="x")
        for title, text in [
            (
                "1 · Scena a tutto schermo e fumetti",
                "I clienti, Marta e il tecnico parlano nei fumetti direttamente davanti all'ambientazione. Usa il pulsante nel fumetto per avanzare nella conversazione.",
            ),
            (
                "2 · Fascicolo a comparsa",
                "Apri il Fascicolo dalla barra superiore o dai pulsanti rapidi sul pannello decisionale per esaminare email, URL, log e testimonianze. Nuove prove si sbloccano avanzando nei passaggi; premi Esc o 'Torna alla decisione' per chiuderlo.",
            ),
            (
                "3 · Cinque tipi di intervento",
                "Affronterai scelte ragionate a 4 opzioni, ispezioni forensi per segnalare anomalie (🚩), codici di recupero monouso, piani d'azione multipli (☑) e cronologie verticali ordinabili (▲ / ▼).",
            ),
            (
                "4 · Punteggio e indizi di Marta",
                "Ogni caso parte da 100 punti: −10 alla prima risposta errata di un passaggio, −5 se chiedi l'indizio a Marta (rileggerlo o sbagliare ancora nello stesso passaggio non aggiunge penalità). La domanda resta visibile anche nel pannello in basso.",
            ),
            (
                "5 · Comandi rapidi",
                "Mouse o Tab/Spazio per interagire · Rotella per scorrere i documenti · Invio per verificare un codice · F11 per alternare schermo intero e finestra · Esc per uscire dallo schermo intero, chiudere il fascicolo o tornare al laboratorio.",
            ),
        ]:
            self.label(body, title, 11, TEAL, True, wraplength=0).pack(fill="x", pady=(11, 0))
            self.paragraph(body, text, 10, INK, pady=(3, 4))
        self.button(body, "Ho capito", win.destroy, primary=True, size=10, padx=16, pady=7).pack(anchor="w", pady=12)


def enable_windows_dpi():
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


def main():
    parser = argparse.ArgumentParser(description="Pronto, assistenza? — serious game locale in italiano")
    parser.add_argument(
        "--save",
        type=Path,
        default=ROOT / "saves" / "progress.json",
        help="Percorso del salvataggio (utile per profili separati)",
    )
    args = parser.parse_args()
    enable_windows_dpi()
    root = tk.Tk()
    app = App(root, args.save)
    app.toggle_fullscreen()
    root.mainloop()


if __name__ == "__main__":
    main()
