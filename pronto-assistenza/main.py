"""Pronto, assistenza? — avventura didattica locale. Avvio: python main.py"""
import argparse
import sys
import tkinter as tk
from tkinter import messagebox, filedialog
from pathlib import Path

from content import CASES
from engine import Game
from case_ui import CaseInterface
from conversation import CharacterImages
from scenes import SceneCanvas, SceneImages

ROOT = Path(__file__).resolve().parent
BG = "#101E29"
PANEL = "#182C39"
CARD = "#203A47"
INK = "#F5F1E8"
MUTED = "#A9BEC7"
TEAL = "#71DCCD"
GOLD = "#FFBF69"
RED = "#FF9F96"
FONT = "Segoe UI"


class ScrollPane(tk.Frame):
    def __init__(self, parent, bg=PANEL):
        super().__init__(parent, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.bar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview,
                                bg=CARD, troughcolor=BG, activebackground=TEAL)
        self.canvas.configure(yscrollcommand=self.bar.set)
        self.bar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self.win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.win, width=e.width))


class App(CaseInterface):
    scroll_class = ScrollPane
    def __init__(self, root, save_path):
        self.root = root
        self.game = Game(save_path)
        self.scene_images = SceneImages(root, ROOT / "assets")
        self.character_images = CharacterImages(root, ROOT / "assets" / "characters")
        self.photos = self.scene_images.originals
        self.scene_canvas = None
        self.screen = "case" if self.game.state["intro"] and not self.game.complete else "hub"
        self.result = None
        self.drafts = {}
        self.replay_index = 0
        self.active_tab = "action"
        self.selected_evidence = None
        self.feedback = None
        self.fullscreen = False
        self.root.title("Pronto, assistenza? | Indagini digitali")
        self.root.configure(bg=BG)
        width = min(1420, root.winfo_screenwidth() - 70)
        height = min(960, root.winfo_screenheight() - 85)
        root.geometry(f"{width}x{height}+25+25")
        root.minsize(1000, 690)
        root.option_add("*Font", (FONT, 11))
        root.option_add("*Button.Cursor", "hand2")
        root.protocol("WM_DELETE_WINDOW", self.quit)
        root.bind("<F11>", self.toggle_fullscreen)
        root.bind("<Escape>", self.escape)
        root.bind("<Configure>", self.resize_scene, add="+")
        root.bind_all("<MouseWheel>", self.wheel)
        root.bind_all("<Button-4>", lambda e: self.wheel(e, -1))
        root.bind_all("<Button-5>", lambda e: self.wheel(e, 1))
        self.render()
        if self.game.warning:
            root.after(300, lambda: messagebox.showwarning("Salvataggio", self.game.warning, parent=root))

    def label(self, parent, text, size=11, fg=INK, bold=False, **kw):
        wrap_title = size >= 15 and "wraplength" not in kw
        if wrap_title:
            kw["wraplength"] = 650
        w = tk.Label(parent, text=text, bg=parent.cget("bg"), fg=fg,
                     font=(FONT, size, "bold" if bold else "normal"), justify="left", anchor="w", **kw)
        if wrap_title:
            w.bind("<Configure>", lambda e: w.configure(wraplength=max(180, e.width - 6)))
        return w

    def button(self, parent, text, command, primary=False, disabled=False, wrap=0, size=11, padx=14, pady=10, **kw):
        bg = TEAL if primary else CARD
        b = tk.Button(parent, text=text, command=lambda: self.invoke(command),
                      bg=bg, fg=BG if primary else INK, activebackground=GOLD,
                      activeforeground=BG, disabledforeground="#7B929D", bd=0,
                      highlightthickness=1, highlightbackground="#345160", highlightcolor=GOLD,
                      relief="flat", padx=padx, pady=pady, anchor="w", justify="left",
                      font=(FONT, size, "bold" if primary else "normal"),
                      wraplength=wrap, takefocus=True, **kw)
        if disabled:
            b.config(state="disabled", bg=PANEL)
        return b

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
                winsound.PlaySound(str(path), winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except (RuntimeError, ImportError):
            pass

    def wheel(self, event, units=None):
        widget = self.root.winfo_containing(event.x_root, event.y_root)
        while widget:
            if isinstance(widget, ScrollPane):
                widget.canvas.yview_scroll(units if units is not None else -int(event.delta / 120), "units")
                return "break"
            widget = getattr(widget, "master", None)

    def toggle_fullscreen(self, _=None):
        self.fullscreen = not self.fullscreen
        self.root.attributes("-fullscreen", self.fullscreen)
        return "break"

    def escape(self, _=None):
        if self.fullscreen:
            self.toggle_fullscreen()
        elif self.screen != "hub":
            self.go_hub()

    def quit(self):
        if messagebox.askyesno("Fine del turno?", "Vuoi uscire? I progressi vengono salvati automaticamente.", parent=self.root):
            self.game.save()
            self.root.destroy()

    def render(self):
        self.scene_canvas = None
        for w in self.root.winfo_children():
            if isinstance(w, tk.Toplevel):
                continue
            w.destroy()
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        if self.screen == "case":
            self.build_case_shell()
            return
        top = tk.Frame(self.root, bg=BG, height=68)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(16, 8))
        self.label(top, "PRONTO, ASSISTENZA?", 19, GOLD, True).pack(side="left")
        self.label(top, "  /  INDAGINI DIGITALI", 10, MUTED).pack(side="left")
        self.button(top, "Suoni: " + ("sì" if self.game.data["sound"] else "no"), self.toggle_sound).pack(side="right", padx=(8, 0))
        self.button(top, "Come si gioca", self.help).pack(side="right")
        side = tk.Frame(self.root, bg=PANEL, width=192)
        side.grid(row=1, column=0, sticky="nsew", padx=(24, 14), pady=(4, 12))
        side.pack_propagate(False)
        side_pane = ScrollPane(side)
        side_pane.pack(fill="both", expand=True)
        self.build_sidebar(side_pane.inner)
        self.main = tk.Frame(self.root, bg=BG)
        self.main.grid(row=1, column=1, sticky="nsew", padx=(0, 24), pady=(4, 12))
        self.main.grid_columnconfigure(0, weight=1)
        if self.screen == "hub":
            self.build_hub()
        elif self.screen == "journal":
            self.build_journal()
        else:
            self.build_case()
        footer = tk.Frame(self.root, bg=BG)
        footer.grid(row=2, column=0, columnspan=2, sticky="ew", padx=24, pady=(0, 10))
        status = self.game.save_error or "SIMULAZIONE OFFLINE · Dati e servizi fittizi."
        self.label(footer, status, 9, RED if self.game.save_error else MUTED).pack(side="left")
        self.label(footer, "F11  Schermo intero    ESC  Laboratorio    TAB  Naviga", 9, MUTED).pack(side="right")

    def build_case_shell(self):
        bar = tk.Frame(self.root, bg=BG, padx=14, pady=5)
        bar.grid(row=0, column=0, columnspan=2, sticky='ew')
        self.label(bar, 'PRONTO, ASSISTENZA?', 14, GOLD, True).pack(side='left', padx=(0, 15))
        self.button(bar, 'Laboratorio', self.go_hub, size=10, pady=5, padx=10).pack(side='left')
        for key, title in [('evidence', 'Fascicolo'), ('dialogue', 'Dialoghi')]:
            self.button(bar, title, lambda k=key: self.tab(k), size=10, pady=5, padx=10,
                        disabled=self.game.state['intro'] < len(self.game.case['intro']) or self.game.complete or bool(self.result),
                        primary=self.active_tab == key).pack(side='left', padx=4)
        self.button(bar, 'Suoni: ' + ('sì' if self.game.data['sound'] else 'no'), self.toggle_sound,
                    size=10, pady=5, padx=10).pack(side='right')
        self.button(bar, 'Come si gioca', self.help, size=10, pady=5, padx=10).pack(side='right', padx=4)
        self.main = tk.Frame(self.root, bg=BG)
        self.main.grid(row=1, column=0, columnspan=2, sticky='nsew', padx=12)
        self.build_case()
        footer = tk.Frame(self.root, bg=BG)
        footer.grid(row=2, column=0, columnspan=2, sticky='ew', padx=14, pady=3)
        self.label(footer, self.game.save_error or self.location, 9,
                   RED if self.game.save_error else MUTED).pack(side='left')
        self.button(footer, 'Ingrandisci scena',
                    lambda: self.enlarge_scene(self.scene_canvas.name, self.location),
                    size=9, padx=8, pady=2).pack(side='right')
        self.label(footer, 'F11 Schermo intero · ESC Laboratorio', 9, MUTED).pack(side='right', padx=14)

    def toggle_sound(self):
        self.remember_draft()
        self.game.data["sound"] = not self.game.data["sound"]
        self.game.save()
        self.render()

    def build_sidebar(self, side):
        inside = tk.Frame(side, bg=PANEL)
        inside.pack(fill="both", expand=True, padx=16, pady=18)
        self.label(inside, "IL TUO TURNO", 10, TEAL, True).pack(fill="x")
        self.label(inside, "Una chiamata.\nUn problema da capire.", 14, INK, True, wraplength=155).pack(fill="x", pady=(8, 16))
        self.button(inside, "Il laboratorio", self.go_hub, primary=self.screen == "hub").pack(fill="x", pady=(0, 14))
        self.label(inside, "REGISTRO INTERVENTI", 9, MUTED, True).pack(fill="x", pady=(0, 8))
        for i, c in enumerate(CASES):
            s = self.game.data["cases"][i]
            done = s["step"] == len(c["stages"])
            unlocked = self.game.unlocked(i)
            status = f"RISOLTO · {self.game.score(i)}/100" if done else ("DISPONIBILE" if unlocked else "DA SBLOCCARE")
            box = tk.Frame(inside, bg=CARD if i == self.game.index and self.screen == "case" else PANEL)
            box.pack(fill="x", pady=4)
            self.label(box, f"{i+1:02d}   {status}", 9, c["color"] if unlocked else MUTED, True).pack(fill="x", padx=8, pady=(7, 0))
            self.button(box, c["title"], lambda j=i: self.open_case(j), disabled=not unlocked, wrap=145).pack(fill="x")
        self.button(inside, "Taccuino e rapporti", self.go_journal).pack(fill="x", pady=(18, 8))
        total = sum(s["step"] == len(c["stages"]) for c, s in zip(CASES, self.game.data["cases"]))
        self.label(inside, f"{total} / 4 incarichi risolti", 11, TEAL, True).pack(fill="x", pady=8)
        self.label(inside, "I progressi si salvano\nsu questo computer.", 9, MUTED).pack(fill="x")

    def go_hub(self):
        self.remember_draft()
        self.screen = "hub"
        self.render()

    def go_journal(self):
        self.remember_draft()
        self.screen = "journal"
        self.render()

    def resize_scene(self, event=None):
        if self.screen == "case":
            return
        if event is not None and event.widget != self.root:
            return
        if self.scene_canvas is not None and self.scene_canvas.winfo_exists():
            available = max(690, self.root.winfo_height())
            height = min(420, round(available * (0.42 if self.screen == "hub" else 0.32)))
            self.scene_canvas.configure(height=height)

    def scene(self, parent, image, title, caption):
        frame = tk.Frame(parent, bg=PANEL)
        frame.pack(fill="x", pady=(0, 12))
        self.scene_canvas = SceneCanvas(frame, self.scene_images, image, height=260, bg=BG)
        self.scene_canvas.pack(fill="x")
        # Le scritte stanno sotto la scena: nessuna parte dell'immagine viene coperta.
        info = tk.Frame(frame, bg=PANEL, padx=14, pady=10)
        info.pack(fill="x")
        self.button(info, "Ingrandisci scena", lambda: self.enlarge_scene(image, title)).pack(side="right", padx=(12, 0))
        text = tk.Frame(info, bg=PANEL)
        text.pack(side="left", fill="x", expand=True)
        self.label(text, title, 18, INK, True).pack(fill="x")
        label = self.label(text, caption, 10, TEAL, wraplength=500)
        label.pack(fill="x")
        label.bind("<Configure>", lambda e: label.configure(wraplength=max(100, e.width - 6)))
        self.resize_scene()
        return self.scene_canvas

    def enlarge_scene(self, image, title):
        win = tk.Toplevel(self.root)
        win.title(title + " · Scena completa")
        win.configure(bg=BG)
        win.transient(self.root)
        width = max(600, min(1500, self.root.winfo_screenwidth() - 80))
        height = max(400, min(1000, self.root.winfo_screenheight() - 100))
        win.geometry(f"{width}x{height}")
        win.minsize(480, 320)
        bar = tk.Frame(win, bg=PANEL, padx=16, pady=8)
        bar.pack(fill="x")
        self.button(bar, "Torna al gioco", win.destroy, primary=True).pack(side="right")
        self.label(bar, title, 16, GOLD, True).pack(side="left")
        canvas = SceneCanvas(win, self.scene_images, image, bg=BG)
        canvas.pack(fill="both", expand=True, padx=12, pady=12)
        def close(_=None):
            win.destroy()
            return "break"
        win.bind("<Escape>", close)
        win.focus_set()

    def build_hub(self):
        self.main.grid_rowconfigure(0, weight=1)
        pane = ScrollPane(self.main, BG)
        pane.grid(row=0, column=0, sticky="nsew")
        body = pane.inner
        self.scene(body, "workshop.png", "Il telefono sta per squillare.", "IL LABORATORIO  /  Borgoluce, una città come tante")
        self.label(body, "PICCOLI PROBLEMI. GRANDI INDIZI.", 10, GOLD, True).pack(fill="x", pady=(8, 6))
        self.label(body, "Ascolta. Indaga. Rimetti le cose a posto.", 21, INK, True).pack(fill="x")
        self.paragraph(body, "Sei il tecnico di fiducia del quartiere. Da una multa sospetta a un'azienda bloccata: ogni intervento ti insegna qualcosa per affrontare il successivo.", 13)
        available = next((i for i, (c, s) in enumerate(zip(CASES, self.game.data["cases"])) if s["step"] < len(c["stages"])), None)
        row = tk.Frame(body, bg=BG)
        row.pack(fill="x", pady=12)
        if available is not None:
            c = CASES[available]
            self.button(row, "Rispondi alla chiamata" if self.game.data["cases"][available]["intro"] == 0 else "Riprendi l'intervento", lambda: self.open_case(available), primary=True).pack(side="left", padx=(0, 14))
            self.label(row, f"{c['client']}\n{c['title']}", 11, MUTED).pack(side="left")
        else:
            self.button(row, "Apri il rapporto finale", self.go_journal, primary=True).pack(side="left")
            self.label(row, "   Campagna completata. Ottimo turno!", 12, TEAL).pack(side="left")
        cards = tk.Frame(body, bg=BG)
        cards.pack(fill="x", pady=(10, 0))
        for i, (head, text) in enumerate([
            ("01 / ASCOLTA", "I clienti raccontano il problema. Fai attenzione ai dettagli."),
            ("02 / COLLEGA", "Apri il fascicolo e confronta le prove prima di decidere."),
            ("03 / RISOLVI", "Scegli un intervento e scopri perché funziona.")]):
            cards.columnconfigure(i, weight=1, uniform="cards")
            frame = tk.Frame(cards, bg=PANEL, padx=16, pady=14)
            frame.grid(row=0, column=i, sticky="nsew", padx=(0, 8))
            self.label(frame, head, 10, TEAL, True).pack(fill="x")
            self.paragraph(frame, text, 11)

    def paragraph(self, parent, text, size=11, fg=INK):
        label = self.label(parent, text, size, fg, wraplength=650)
        label.pack(fill="x", pady=(8, 10), anchor="w")
        parent.bind("<Configure>", lambda e, w=label: w.configure(wraplength=max(180, e.width - 30)), add="+")
        return label

    def open_case(self, index):
        self.remember_draft()
        if self.game.select(index):
            self.result = None
            self.replay_index = 0
            self.screen = "case"
            self.active_tab = "action"
            self.selected_evidence = None
            self.feedback = None
            self.sound("ring" if self.game.state["intro"] == 0 else "click")
            self.render()

    def build_journal(self):
        self.main.grid_rowconfigure(0, weight=1)
        pane = ScrollPane(self.main)
        pane.grid(row=0, column=0, sticky="nsew")
        body = tk.Frame(pane.inner, bg=PANEL, padx=24, pady=24)
        body.pack(fill="both", expand=True)
        self.label(body, "IL TACCUINO DEL TECNICO", 11, TEAL, True).pack(fill="x")
        self.label(body, "Ogni caso lascia una lezione.", 23, INK, True).pack(fill="x", pady=10)
        for i, (case, state) in enumerate(zip(CASES, self.game.data["cases"])):
            self.label(body, case["title"], 16, case["color"], True).pack(fill="x", pady=(18, 5))
            self.paragraph(body, f"Passaggi risolti: {state['step']}/{len(case['stages'])}  ·  Punteggio {'finale' if state['step'] == len(case['stages']) else 'provvisorio'}: {self.game.score(i)}/100", 10, MUTED)
            for text in state["history"]:
                self.paragraph(body, "✓  " + text, 11)
            if not state["history"]:
                self.paragraph(body, "Nessuna annotazione: completa un passaggio per aggiungere il tuo ragionamento.", 10, MUTED)
        row = tk.Frame(body, bg=PANEL)
        row.pack(fill="x", pady=18)
        self.button(row, "Esporta rapporto (.txt)", self.export, primary=True).pack(side="left", padx=(0, 10))
        self.button(row, "Nuova campagna", self.reset).pack(side="left")

    def export(self):
        dest = filedialog.asksaveasfilename(parent=self.root, title="Esporta il rapporto", defaultextension=".txt",
                                          initialfile="Rapporto_Pronto_Assistenza.txt", filetypes=[("Testo", "*.txt")])
        if dest:
            try:
                Path(dest).write_text(self.game.report(), encoding="utf-8")
                messagebox.showinfo("Rapporto salvato", "Il rapporto è stato esportato nella posizione scelta.", parent=self.root)
            except OSError as exc:
                messagebox.showerror("Esportazione non riuscita", str(exc), parent=self.root)

    def reset(self):
        if messagebox.askyesno("Nuova campagna", "Ripartire dal primo caso? I progressi attuali saranno sostituiti. Puoi prima esportare il rapporto.", parent=self.root):
            self.game.reset()
            self.screen = "hub"
            self.feedback = None
            self.result = None
            self.drafts.clear()
            self.input_stage = None
            self.render()

    def help(self):
        win = tk.Toplevel(self.root)
        win.title("Come si gioca")
        win.geometry("680x620")
        win.configure(bg=PANEL)
        win.transient(self.root)
        pane = ScrollPane(win)
        pane.pack(fill="both", expand=True, padx=24, pady=20)
        body = pane.inner
        self.label(body, "Il metodo conta più della fretta.", 20, GOLD, True).pack(fill="x")
        for title, text in [
            ("Ascolta", "Scegli un incarico sbloccato e segui le nuvolette accanto al personaggio che parla. Usa Continua il testo per le battute lunghe e Continua la conversazione per andare avanti."),
            ("Indaga", "Apri le prove indicate nel fascicolo. Puoi tornare a leggerle in qualsiasi momento. Nessun link o servizio è reale."),
            ("Decidi", "Scegli una risposta, inserisci un codice fittizio, seleziona un piano o riordina una cronologia. Leggi la spiegazione dopo ogni decisione."),
            ("Impara", "Ogni caso parte da 100 punti. Il primo errore di un passaggio costa 10 punti; gli errori successivi nello stesso passaggio non aggiungono penalità. Un indizio costa 5 punti una sola volta per passaggio. Non c'è un timer."),
            ("Riprendi", "Ogni azione rilevante viene salvata. Chiudi e riapri il gioco per riprendere. I nuovi casi si sbloccano completando quelli precedenti."),
            ("Comandi", "Mouse: scegli e consulta. Le decisioni sono sempre visibili. Rotella: scorri registro e documenti. Tab e Spazio: naviga e attiva i pulsanti. Invio: verifica il codice. F11: schermo intero. Esc: torna al laboratorio.")]:
            self.label(body, title, 12, TEAL, True).pack(fill="x", pady=(12, 0))
            self.paragraph(body, text, 11)
        self.button(body, "Ho capito", win.destroy, primary=True).pack(anchor="w", pady=12)


def main():
    parser = argparse.ArgumentParser(description="Pronto, assistenza? — gioco locale in italiano")
    parser.add_argument("--save", type=Path, default=ROOT / "saves" / "progress.json", help="Percorso del salvataggio (utile per profili separati)")
    args = parser.parse_args()
    root = tk.Tk()
    App(root, args.save)
    root.mainloop()


if __name__ == "__main__":
    main()
