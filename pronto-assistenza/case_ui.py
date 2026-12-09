"""Interventi su scena quasi a tutto schermo con personaggi, fumetti, fascicolo a comparsa e dock decisioni."""
import tkinter as tk
from content import CASES
from conversation import DialoguePanel

BG = "#09131A"
PANEL = "#132532"
PANEL_ALT = "#193040"
CARD = "#213D50"
BORDER = "#325970"
INK = "#F4F0E6"
MUTED = "#9EB7C4"
TEAL = "#5CE0CE"
GOLD = "#FFC46B"
CORAL = "#FF857A"
GREEN = "#6EE7A8"
PAPER = "#F7F2E4"
PAPER_INK = "#162834"
TERM_BG = "#081219"
TERM_INK = "#DCEEF5"

LOCATIONS = [c["location"] for c in CASES]


class CaseInterface:
    def build_case(self):
        c, state = self.game.case, self.game.state
        self.main.grid_rowconfigure(0, weight=1)
        self.main.grid_columnconfigure(0, weight=1)

        self.location = "Laboratorio · intervento concluso" if self.game.complete else c["location"]
        image = "workshop.png" if self.game.complete else c["image"]
        in_intro = state["intro"] < len(c["intro"])
        showing_drawer = (
            self.active_tab == "evidence"
            and not in_intro
            and not self.game.complete
            and not self.result
        )

        speaker, text, next_label, command, mood, badge = self.conversation_state()
        self.dialogue = DialoguePanel(
            self.main,
            self.character_images,
            speaker,
            text,
            next_label,
            command,
            scene_images=self.scene_images,
            scene_name=image,
            mood=mood,
            badge_text=badge,
            hide_bubble=showing_drawer,
        )
        self.dialogue.grid(row=0, column=0, sticky="nsew")
        self.scene_canvas = self.dialogue.canvas
        self.decision_controls = []

        # Adatta l'overlay sopra la scena quasi a tutto schermo in base alla fase
        if in_intro:
            corner = self.build_intro_corner(self.dialogue.canvas)
            self.dialogue.set_overlay(corner, mode="corner")
        elif self.result:
            dock = self.build_result_dock(self.dialogue.canvas)
            self.dialogue.set_overlay(dock, mode="dock")
        elif self.game.complete:
            dock = self.build_complete_dock(self.dialogue.canvas)
            self.dialogue.set_overlay(dock, mode="dock")
        elif showing_drawer:
            drawer = self.build_evidence_drawer(self.dialogue.canvas)
            self.dialogue.set_overlay(drawer, mode="drawer")
        else:
            dock = self.build_action_dock(self.dialogue.canvas)
            self.dialogue.set_overlay(dock, mode="dock")

    def conversation_state(self):
        c, state = self.game.case, self.game.state
        if self.result:
            return "MARTA · COLLEGA", self.result[1], None, None, "success", "✓ OTTIMA SCELTA"
        if state["intro"] < len(c["intro"]):
            speaker, text = c["intro"][state["intro"]]
            is_last = state["intro"] == len(c["intro"]) - 1
            label = "Apri l'intervento" if is_last else "Continua la conversazione"
            badge = f"CHIAMATA {state['intro'] + 1}/{len(c['intro'])}"
            return speaker, text, label, self.next_intro, "normal", badge
        if self.game.complete:
            outro_speaker = c["intro"][0][0]
            outro_text = c["outro"].split(":", 1)[-1].strip(" «»")
            return outro_speaker, outro_text, None, None, "success", "✓ CLIENTE AIUTATO"
        if self.feedback:
            kind, msg = self.feedback
            mood = "hint" if kind == "hint" else "error"
            badge = "💡 INDIZIO DI MARTA" if kind == "hint" else "⚠ RIVEDIAMO I DATI"
            return "MARTA · COLLEGA", msg, "Rileggi la domanda", self.clear_feedback, mood, badge
        return "TU", self.game.current["question"], None, None, "normal", f"PASSAGGIO {state['step'] + 1}/{len(c['stages'])}"

    def clear_feedback(self):
        self.remember_draft()
        self.feedback = None
        self.render()

    def next_intro(self):
        self.game.state["intro"] = min(len(self.game.case["intro"]), self.game.state["intro"] + 1)
        self.game.save()
        self.render()

    def skip_intro(self):
        self.game.skip_intro()
        self.render()

    def tab(self, key):
        self.remember_draft()
        if key == "evidence" and self.active_tab == "evidence":
            self.active_tab = "action"
        else:
            self.active_tab = key
        self.render()

    # ------------------------------------------------------------------
    # FASE 1: Badge discreto d'angolo durante la chiamata a tutto schermo
    # ------------------------------------------------------------------
    def build_intro_corner(self, parent):
        c, state = self.game.case, self.game.state
        card = tk.Frame(parent, bg=PANEL, highlightthickness=2, highlightbackground=c["color"], padx=14, pady=9)
        top = tk.Frame(card, bg=PANEL)
        top.pack(fill="x")
        self.label(top, f"📞 {c['title']}  ·  {c['client']}", 10, GOLD, True, wraplength=0).pack(side="left")
        if state["intro"] < len(c["intro"]) - 1:
            self.button(
                top,
                "Salta introduzione »",
                self.skip_intro,
                size=9,
                padx=9,
                pady=3,
            ).pack(side="right", padx=(14, 0))
        self.label(card, "Obiettivo: " + c["goal"], 9, MUTED, wraplength=440).pack(anchor="w", pady=(3, 0))
        return card

    # ------------------------------------------------------------------
    # FASE 2: Cassetto del Fascicolo sovrapposto a destra sulla scena
    # ------------------------------------------------------------------
    def view_call_transcript(self):
        self.remember_draft()
        self.selected_evidence = "__call__"
        self.active_tab = "evidence"
        self.render()

    def read_evidence(self, key):
        self.remember_draft()
        self.game.read(key)
        self.selected_evidence = key
        self.active_tab = "evidence"
        self.render()

    def build_evidence_drawer(self, parent):
        state = self.game.state
        unlocked = self.game.available_evidence()
        unlocked_ids = [e[0] for e in unlocked]
        locked_count = self.game.locked_evidence_count()
        missing = set(self.game.missing())

        if self.selected_evidence != "__call__" and self.selected_evidence not in unlocked_ids:
            req_unread = [eid for eid in unlocked_ids if eid in missing]
            read_avail = [eid for eid in state["read"] if eid in unlocked_ids]
            self.selected_evidence = (
                req_unread[0] if req_unread else (read_avail[-1] if read_avail else (unlocked_ids[0] if unlocked_ids else "__call__"))
            )
            if self.selected_evidence in unlocked_ids:
                self.game.read(self.selected_evidence)
                missing = set(self.game.missing())

        drawer = tk.Frame(parent, bg=PANEL, highlightthickness=2, highlightbackground=TEAL, padx=14, pady=10)
        drawer.grid_columnconfigure(0, minsize=192, weight=0)
        drawer.grid_columnconfigure(1, weight=1)
        drawer.grid_rowconfigure(1, weight=1)

        header = tk.Frame(drawer, bg=PANEL)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        self.label(header, "📁 FASCICOLO D'INDAGINE", 11, TEAL, True, wraplength=0).pack(side="left")
        read_count = sum(1 for e in unlocked if e[0] in state["read"])
        meta = f"Prove lette: {read_count}/{len(unlocked)}"
        if locked_count > 0:
            meta += f"  ·  🔒 +{locked_count} nei prossimi passaggi"
        self.label(header, meta, 9, MUTED, wraplength=0).pack(side="right")

        rail = tk.Frame(drawer, bg=PANEL)
        rail.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        rail.grid_columnconfigure(0, weight=1)

        for i, (key, title, _tag, _) in enumerate(unlocked):
            is_selected = key == self.selected_evidence
            is_read = key in state["read"]
            is_req_missing = key in missing
            prefix = "● " if is_req_missing else ("✓ " if is_read else "○ ")
            btn = self.button(
                rail,
                prefix + title,
                lambda k=key: self.read_evidence(k),
                primary=is_selected,
                wrap=168,
                size=9,
                padx=8,
                pady=6,
            )
            if is_req_missing and not is_selected:
                btn.configure(highlightbackground=GOLD, highlightthickness=2, fg=GOLD)
            btn.grid(row=i, column=0, sticky="ew", pady=2)

        call_btn = self.button(
            rail,
            "💬 Rileggi chiamata",
            self.view_call_transcript,
            primary=self.selected_evidence == "__call__",
            wrap=168,
            size=9,
            padx=8,
            pady=6,
        )
        call_btn.grid(row=len(unlocked), column=0, sticky="ew", pady=(8, 2))

        self.render_document_viewer(drawer, unlocked)

        foot = tk.Frame(drawer, bg=PANEL)
        foot.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(9, 0))
        if missing:
            self.label(
                foot,
                f"● Consulta ancora {len(missing)} prova/e richiesta/e prima di decidere.",
                9,
                GOLD,
                True,
                wraplength=0,
            ).pack(side="left")
        else:
            self.label(
                foot,
                "✓ Tutte le prove richieste per questo passaggio sono state esaminate.",
                9,
                GREEN,
                True,
                wraplength=0,
            ).pack(side="left")
        self.button(
            foot,
            "Torna alla decisione",
            lambda: self.tab("action"),
            primary=True,
            size=10,
            padx=14,
            pady=6,
        ).pack(side="right")
        return drawer

    def render_document_viewer(self, panel, unlocked):
        if self.selected_evidence == "__call__":
            viewer = self.scroll_class(panel, bg="#10202C")
            viewer.grid(row=1, column=1, sticky="nsew")
            body = tk.Frame(viewer.inner, bg="#10202C", padx=12, pady=10)
            body.pack(fill="x")
            self.label(body, "TRASCRIZIONE CHIAMATA INIZIALE", 9, TEAL, True, wraplength=0).pack(
                fill="x", pady=(0, 6)
            )
            for sp, line in self.game.case["intro"]:
                col = TEAL if sp == "TU" else (GOLD if "MARTA" in sp else self.game.case["color"])
                item = tk.Frame(body, bg="#162C3B", padx=10, pady=7)
                item.pack(fill="x", pady=3)
                self.label(item, sp, 9, col, True, wraplength=0).pack(fill="x")
                self.paragraph(item, line, 10, INK, pady=(2, 0))
            return

        _, title, tag, text = next(e for e in unlocked if e[0] == self.selected_evidence)
        if tag in ("REGISTRO", "CONTROLLO", "ALLARME", "ANALISI DEL LINK"):
            accent = CORAL if tag == "ALLARME" else (GOLD if tag == "ANALISI DEL LINK" else TEAL)
            viewer = self.scroll_class(panel, bg=TERM_BG)
            viewer.grid(row=1, column=1, sticky="nsew")
            body = tk.Frame(viewer.inner, bg=TERM_BG, padx=14, pady=12)
            body.pack(fill="x")
            top = tk.Frame(body, bg=TERM_BG)
            top.pack(fill="x")
            tk.Label(
                top,
                text=f" {tag} ",
                bg=accent,
                fg=BG,
                font=("Consolas", 9, "bold"),
                padx=6,
                pady=1,
            ).pack(side="left")
            self.label(body, title, 14, accent, True).pack(fill="x", pady=(7, 7))
            log_label = tk.Label(
                body,
                text=text,
                bg=TERM_BG,
                fg=TERM_INK,
                font=("Consolas", 10),
                justify="left",
                anchor="w",
                wraplength=380,
            )
            log_label.pack(fill="x")
            body.bind("<Configure>", lambda e, w=log_label: self._set_wrap(w, max(180, e.width - 30)))
            return

        viewer = self.scroll_class(panel, bg=PAPER)
        viewer.grid(row=1, column=1, sticky="nsew")
        body = tk.Frame(viewer.inner, bg=PAPER, padx=14, pady=12)
        body.pack(fill="x")

        badge_bg = "#204A5B" if tag == "MESSAGGIO" else "#355E58"
        top = tk.Frame(body, bg=PAPER)
        top.pack(fill="x")
        tk.Label(
            top,
            text=f" ✉ {tag} " if tag == "MESSAGGIO" else f" 📋 {tag} ",
            bg=badge_bg,
            fg="#FFFFFF",
            font=("Segoe UI", 8, "bold"),
            padx=6,
            pady=2,
        ).pack(side="left")
        self.label(body, title, 14, PAPER_INK, True).pack(fill="x", pady=(7, 7))
        if tag == "MESSAGGIO" and ("\n\n" in text) and any(text.startswith(p) for p in ("Da:", "Ore", "Smartphone")):
            header_part, rest_part = text.split("\n\n", 1)
            hdr = tk.Frame(body, bg="#EAE3D0", highlightthickness=1, highlightbackground="#CEC4AC", padx=9, pady=6)
            hdr.pack(fill="x", pady=(0, 7))
            hdr_lbl = tk.Label(
                hdr,
                text=header_part,
                bg="#EAE3D0",
                fg=PAPER_INK,
                font=("Consolas", 9, "bold"),
                justify="left",
                anchor="w",
                wraplength=360,
            )
            hdr_lbl.pack(fill="x")
            hdr.bind("<Configure>", lambda e, w=hdr_lbl: self._set_wrap(w, max(160, e.width - 20)))
            self.paragraph(body, rest_part, 10, PAPER_INK, pady=(2, 2))
        else:
            self.paragraph(body, text, 10, PAPER_INK, pady=(2, 2))

    # ------------------------------------------------------------------
    # FASE 3: Dock compatto delle decisioni in basso a destra sulla scena
    # ------------------------------------------------------------------
    def remember_draft(self):
        key = (self.game.index, self.game.state["step"])
        if self.active_tab != "action" or getattr(self, "input_stage", None) != key or not self.game.current:
            return
        kind = self.game.current.get("kind", "choice")
        if kind == "code" and hasattr(self, "code"):
            self.drafts[key] = self.code.get()
        elif kind in ("multi", "inspect") and hasattr(self, "checks"):
            self.drafts[key] = list(self.checks)
        elif kind == "timeline" and hasattr(self, "timeline"):
            self.drafts[key] = list(self.timeline)

    def tracked_button(self, parent, text, command, **kw):
        button = self.button(parent, text, command, **kw)
        self.decision_controls.append(button)
        return button

    def answer_grid(self, parent, columns=2):
        grid = tk.Frame(parent, bg=PANEL)
        grid.pack(fill="x", pady=(4, 0))
        for col in range(columns):
            grid.columnconfigure(col, weight=1, uniform="answers")
        return grid

    def place_answer(self, control, index, columns=2):
        row = index // columns
        col = index % columns
        padx = (0, 4) if (columns == 2 and col == 0) else ((4, 0) if columns == 2 else (0, 0))
        control.grid(row=row, column=col, sticky="nsew", padx=padx, pady=2)
        control.bind("<Configure>", lambda e, w=control: self._set_wrap(w, max(110, e.width - 24)))

    def build_action_dock(self, parent):
        s = self.game.current
        key = (self.game.index, self.game.state["step"])
        draft = self.drafts.get(key)
        self.input_stage = None

        work = tk.Frame(parent, bg=PANEL, highlightthickness=2, highlightbackground=BORDER, padx=13, pady=8)
        work.grid_columnconfigure(0, weight=1)
        body = tk.Frame(work, bg=PANEL)
        body.grid(row=0, column=0, sticky="ew")
        self.work_footer = tk.Frame(work, bg=PANEL)
        self.work_footer.grid(row=1, column=0, sticky="ew", pady=(6, 0))

        # Intestazione + accesso rapido alle prove sbloccate
        heading = tk.Frame(body, bg=PANEL)
        heading.pack(fill="x")
        self.label(heading, f"⚡ {s['title']}", 11, GOLD, True, wraplength=0).pack(side="left")
        self.label(
            heading,
            f"PASSAGGIO {key[1] + 1}/{len(self.game.case['stages'])}  ·  {self.game.score()}/100",
            9,
            TEAL,
            True,
            wraplength=0,
        ).pack(side="right")

        # Se Marta sta parlando nel fumetto, mantieni visibile la domanda anche qui nel dock!
        if self.feedback:
            q_rem = self.label(body, "Domanda: " + s["question"], 9, MUTED, True, wraplength=580)
            q_rem.pack(fill="x", pady=(2, 2))
            body.bind("<Configure>", lambda e, w=q_rem: self._set_wrap(w, max(220, e.width - 12)))

        missing = self.game.missing()
        if missing:
            self.label(
                body,
                "Prima di decidere, esamina queste prove nel fascicolo:",
                9,
                GOLD,
                True,
                wraplength=0,
            ).pack(fill="x", pady=(3, 2))
            grid = self.answer_grid(body, columns=2)
            pos = 0
            for evidence_id, title, _, _ in self.game.available_evidence():
                if evidence_id in missing:
                    b = self.tracked_button(
                        grid,
                        "Apri: " + title,
                        lambda k=evidence_id: self.read_evidence(k),
                        wrap=280,
                        size=9,
                        padx=10,
                        pady=7,
                    )
                    b.configure(highlightbackground=GOLD, highlightthickness=1)
                    self.place_answer(b, pos, columns=2)
                    pos += 1
        else:
            # Pillole rapide per riaprire prove già lette con un clic senza perdere le bozze
            quick = tk.Frame(body, bg=PANEL)
            quick.pack(fill="x", pady=(2, 2))
            self.label(quick, "Prove:", 8, MUTED, True, wraplength=0).pack(side="left", padx=(0, 4))
            for eid, etitle, _, _ in self.game.available_evidence():
                prefix = "✓ " if eid in self.game.state["read"] else "○ "
                self.button(
                    quick,
                    prefix + etitle,
                    lambda k=eid: self.read_evidence(k),
                    size=8,
                    padx=6,
                    pady=1,
                ).pack(side="left", padx=2)

            self.input_stage = key
            kind = s.get("kind", "choice")
            if kind == "choice":
                cols = 2 if len(s["choices"]) >= 4 else 1
                grid = self.answer_grid(body, columns=cols)
                for i, option in enumerate(s["choices"]):
                    b = self.tracked_button(
                        grid,
                        option["label"],
                        lambda j=i: self.submit(j),
                        wrap=290 if cols == 2 else 590,
                        size=9,
                        padx=9,
                        pady=5,
                    )
                    self.place_answer(b, i, columns=cols)
            elif kind == "code":
                self.code = tk.StringVar(value=draft or "")
                row = tk.Frame(body, bg=PANEL_ALT, highlightthickness=1, highlightbackground=BORDER, padx=12, pady=8)
                row.pack(fill="x", pady=4)
                self.label(row, "Codice monouso:", 10, MUTED, True, wraplength=0).pack(side="left", padx=(0, 12))
                entry = tk.Entry(
                    row,
                    textvariable=self.code,
                    bg=TERM_BG,
                    fg=TEAL,
                    insertbackground=TEAL,
                    width=12,
                    font=("Consolas", 18, "bold"),
                    bd=0,
                    highlightthickness=2,
                    highlightbackground=TEAL,
                    highlightcolor=GOLD,
                    justify="center",
                )
                entry.pack(side="left", fill="x", expand=True, ipady=3, padx=(0, 12))
                entry.bind("<Return>", lambda e: self.submit(self.code.get()))
                self.decision_controls.append(entry)
                self.tracked_button(
                    row,
                    "Verifica il codice",
                    lambda: self.submit(self.code.get()),
                    primary=True,
                    size=10,
                    padx=14,
                    pady=6,
                ).pack(side="right")
            elif kind in ("multi", "inspect"):
                pool = s["options"] if kind == "multi" else s["items"]
                self.checks = (
                    list(draft) if (isinstance(draft, list) and len(draft) == len(pool)) else [False] * len(pool)
                )
                self.toggle_buttons = []
                stack = self.answer_grid(body, columns=1)
                for i, _item_text in enumerate(pool):
                    b = self.tracked_button(
                        stack,
                        "",
                        lambda j=i: self.toggle_option(j, kind),
                        wrap=600,
                        size=9,
                        padx=8,
                        pady=3,
                    )
                    self.place_answer(b, i, columns=1)
                    self.toggle_buttons.append(b)
                self.refresh_toggles(kind)
                confirm_label = "Conferma il piano" if kind == "multi" else "Conferma l'analisi"
                self.tracked_button(
                    self.work_footer,
                    confirm_label,
                    lambda: self.submit([i for i, flag in enumerate(self.checks) if flag]),
                    primary=True,
                    size=9,
                    padx=13,
                    pady=4,
                ).pack(side="right")
            elif kind == "timeline":
                self.timeline = (
                    list(draft)
                    if (isinstance(draft, list) and len(draft) == len(s["initial"]))
                    else list(s["initial"])
                )
                self.timeline_selected = 0
                self.timeline_frame = self.answer_grid(body, columns=1)
                self.timeline_buttons = []
                for i in range(len(self.timeline)):
                    b = self.tracked_button(
                        self.timeline_frame,
                        "",
                        lambda j=i: self.select_event(j),
                        wrap=600,
                        size=9,
                        padx=8,
                        pady=3,
                    )
                    self.place_answer(b, i, columns=1)
                    self.timeline_buttons.append(b)
                self.fill_timeline(0)
                nav = tk.Frame(self.work_footer, bg=PANEL)
                nav.pack(side="right")
                self.tracked_button(nav, "▲ Sposta su", lambda: self.move_event(-1), size=9, padx=9, pady=4).pack(
                    side="left", padx=(0, 4)
                )
                self.tracked_button(nav, "▼ Sposta giù", lambda: self.move_event(1), size=9, padx=9, pady=4).pack(
                    side="left", padx=(0, 8)
                )
                self.tracked_button(
                    nav,
                    "Verifica la cronologia",
                    lambda: self.submit(list(self.timeline)),
                    primary=True,
                    size=9,
                    padx=12,
                    pady=4,
                ).pack(side="right")

        already_hinted = key[1] in self.game.state["hints"]
        hint_label = "💡 Rileggi indizio" if already_hinted else "Chiedi un indizio (−5)"
        self.button(self.work_footer, hint_label, self.hint, size=9, padx=10, pady=4).pack(side="left")
        return work

    def toggle_option(self, index, kind):
        self.checks[index] = not self.checks[index]
        self.refresh_toggles(kind)

    def refresh_toggles(self, kind):
        pool = self.game.current["options"] if kind == "multi" else self.game.current["items"]
        for i, (btn, active) in enumerate(zip(self.toggle_buttons, self.checks)):
            if kind == "inspect":
                prefix = "🚩 SEGNALATO · " if active else "○  "
                bg = "#3B2426" if active else CARD
                fg = GOLD if active else INK
                border = CORAL if active else BORDER
            else:
                prefix = "☑  " if active else "☐  "
                bg = "#1A424C" if active else CARD
                fg = TEAL if active else INK
                border = TEAL if active else BORDER
            btn.configure(text=prefix + pool[i], bg=bg, fg=fg, highlightbackground=border)
            btn._rest_bg = bg
            btn._rest_fg = fg

    def select_event(self, index):
        self.fill_timeline(index)

    def fill_timeline(self, selection):
        self.timeline_selected = selection
        for i, (button, event_idx) in enumerate(zip(self.timeline_buttons, self.timeline)):
            selected = i == selection
            bg = TEAL if selected else CARD
            fg = BG if selected else INK
            button.configure(
                text=f"{i + 1}º  ·  {self.game.current['events'][event_idx]}",
                bg=bg,
                fg=fg,
                highlightbackground=GOLD if selected else BORDER,
            )
            button._rest_bg = bg
            button._rest_fg = fg

    def move_event(self, direction):
        i = self.timeline_selected
        j = i + direction
        if 0 <= j < len(self.timeline):
            self.timeline[i], self.timeline[j] = self.timeline[j], self.timeline[i]
            self.fill_timeline(j)

    def submit(self, value):
        self.remember_draft()
        key = (self.game.index, self.game.state["step"])
        title = self.game.current["title"]
        status, message = self.game.answer(value)
        self.feedback = None
        if status == "correct":
            self.drafts.pop(key, None)
            self.sound("success")
            self.result = (title, message)
        else:
            if status == "wrong":
                self.sound("error")
            self.feedback = (status, message)
        self.render()

    def hint(self):
        self.remember_draft()
        self.feedback = ("hint", self.game.hint())
        self.render()

    # ------------------------------------------------------------------
    # FASE 4: Conferma passaggio risolto e Rapporto finale sul palco
    # ------------------------------------------------------------------
    def build_result_dock(self, parent):
        box = tk.Frame(parent, bg=PANEL, highlightthickness=2, highlightbackground=GREEN, padx=14, pady=10)
        top = tk.Frame(box, bg=PANEL)
        top.pack(fill="x")
        self.label(top, "✓ " + self.result[0], 12, GREEN, True, wraplength=0).pack(side="left")
        self.label(top, f"Qualità dell'intervento: {self.game.score()}/100", 10, TEAL, True, wraplength=0).pack(
            side="right"
        )
        foot = tk.Frame(box, bg=PANEL)
        foot.pack(fill="x", pady=(8, 0))
        self.label(foot, "Marta commenta la scelta nel fumetto · Nota salvata nel taccuino.", 9, MUTED, wraplength=0).pack(
            side="left"
        )
        label = "Apri il rapporto del caso" if self.game.complete else "Prosegui l'intervento"
        self.button(foot, label, self.continue_result, primary=True, size=10, padx=14, pady=6).pack(side="right")
        return box

    def continue_result(self):
        self.result = None
        self.active_tab = "action"
        self.render()

    def build_complete_dock(self, parent):
        c = self.game.case
        box = tk.Frame(parent, bg=PANEL, highlightthickness=2, highlightbackground=GOLD, padx=14, pady=10)
        head = tk.Frame(box, bg=PANEL)
        head.pack(fill="x", pady=(0, 6))
        self.label(head, f"✓ INTERVENTO CONCLUSO · {c['title']}", 12, GOLD, True, wraplength=0).pack(side="left")
        self.label(head, f"PUNTEGGIO {self.game.score()}/100", 11, GREEN, True, wraplength=0).pack(side="right")

        for lesson in c["lessons"]:
            row = tk.Frame(box, bg=PANEL_ALT, padx=9, pady=4)
            row.pack(fill="x", pady=2)
            self.label(row, "✓  " + lesson, 9, INK, wraplength=580).pack(fill="x")

        foot = tk.Frame(box, bg=PANEL)
        foot.pack(fill="x", pady=(8, 0))
        if self.game.index == len(CASES) - 1:
            self.label(foot, "Turno completato: tutti i 5 clienti aiutati!", 9, GREEN, True, wraplength=0).pack(
                side="left"
            )
        else:
            nxt = CASES[self.game.index + 1]
            self.label(foot, f"Sbloccato: {nxt['title']} ({nxt['client']})", 9, TEAL, wraplength=0).pack(side="left")
        self.button(foot, "Torna al laboratorio", self.go_hub, primary=True, size=10, padx=14, pady=6).pack(
            side="right"
        )
        return box
