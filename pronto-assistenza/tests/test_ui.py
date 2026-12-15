"""Prova integrata della scena con personaggi, fumetti, fascicolo a comparsa e 5 casi."""
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

from content import CASES
from conversation import character_id
from main import App, ScrollPane
from scenes import SceneCanvas


def descendants(parent):
    for widget in parent.winfo_children():
        yield widget
        yield from descendants(widget)


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Display Tk non disponibile: {exc}")
        self.addCleanup(self.root.destroy)
        self.errors = []
        self.root.report_callback_exception = lambda *error: self.errors.append(error)
        self.app = App(self.root, Path(self.tmp.name) / "test.json")
        self.app.game.data["sound"] = False
        try:
            self.root.attributes("-disabled", True)
        except tk.TclError:
            pass
        self.root.update_idletasks()
        self.root.geometry("1000x690+3000+3000")
        self.root.update()

    def refresh(self):
        self.root.update()
        self.assertEqual(self.errors, [], f"Errore in un callback Tkinter: {self.errors}")

    def click(self, text):
        self.refresh()
        buttons = [
            w for w in descendants(self.root)
            if isinstance(w, tk.Button) and w.cget("text") == text
        ]
        self.assertEqual(len(buttons), 1, f"Pulsante non univoco o assente: {text}")
        self.assertNotEqual(buttons[0].cget("state"), "disabled")
        buttons[0].invoke()
        self.refresh()

    def finish_speech(self):
        self.refresh()
        while self.app.dialogue.page < len(self.app.dialogue.pages) - 1:
            self.click("Continua il testo ›")

    def assert_bubble_bounds(self, panel):
        for item in [panel.portrait_item, panel.name_item, panel.text_item, panel.bubble_item]:
            self.assertIsNotNone(item)
            left, top, right, bottom = panel.canvas.bbox(item)
            self.assertGreaterEqual(left, 0)
            self.assertGreaterEqual(top, 0)
            self.assertLessEqual(right, panel.canvas.winfo_width())
            self.assertLessEqual(bottom, panel.canvas.winfo_height())
        self.assertLessEqual(
            panel.canvas.bbox(panel.text_item)[3],
            panel.controls_y,
            "Testo e controlli nel fumetto non devono sovrapporsi",
        )
        self.assertLessEqual(panel.canvas.bbox(panel.name_item)[3], panel.canvas.bbox(panel.text_item)[1])
        self.assertEqual(panel.canvas.bbox(panel.portrait_item)[3], panel.canvas.winfo_height())
        if panel.next.winfo_ismapped():
            self.assertEqual(panel.next.winfo_pixels(panel.next.cget("wraplength")), 0)
            self.assertGreaterEqual(panel.next.winfo_height(), panel.next.winfo_reqheight())
            self.assertGreaterEqual(panel.next.winfo_width(), panel.next.winfo_reqwidth())
            self.assertLessEqual(panel.controls_y + panel.controls.winfo_height(), panel.bubble_bounds[3])

    def assert_scene_covered(self, canvas):
        left, top, right, bottom = canvas.bbox(canvas.item)
        self.assertLessEqual(left, 0)
        self.assertLessEqual(top, 0)
        self.assertGreaterEqual(right, canvas.winfo_width())
        self.assertGreaterEqual(bottom, canvas.winfo_height())
        self.assertLessEqual(abs(left + right - canvas.winfo_width()), 1)
        self.assertLessEqual(abs(top + bottom - canvas.winfo_height()), 1)
        self.assertEqual(canvas.winfo_width(), self.root.winfo_width())

    def assert_decisions_visible(self):
        self.refresh()
        self.assertTrue(self.app.decision_controls, "Nessun controllo decisionale tracciato")
        canvas = self.app.scene_canvas
        # Lo scenario deve occupare quasi tutto lo schermo (almeno ~600px anche alla risoluzione minima 1000x690)
        self.assertGreaterEqual(
            canvas.winfo_height(),
            580,
            "Lo scenario con personaggio e fumetto deve occupare quasi tutto lo schermo",
        )
        bubble_bottom = self.app.dialogue.bubble_bounds[3]
        for control in self.app.decision_controls:
            self.assertTrue(
                control.winfo_viewable(),
                control.cget("text") if "text" in control.keys() else str(control),
            )
            self.assertGreaterEqual(
                control.winfo_height(),
                control.winfo_reqheight(),
                "Testo di un controllo tagliato verticalmente",
            )
            # Il dock delle decisioni non deve mai sovrapporsi al fumetto in alto
            self.assertGreaterEqual(
                control.winfo_rooty(),
                canvas.winfo_rooty() + bubble_bottom,
                "I controlli decisionali non devono coprire il fumetto",
            )
            ancestor = control.master
            while ancestor != self.root:
                if not isinstance(ancestor, tk.Canvas):
                    self.assertGreaterEqual(control.winfo_rootx(), ancestor.winfo_rootx())
                    self.assertGreaterEqual(control.winfo_rooty(), ancestor.winfo_rooty())
                    self.assertLessEqual(
                        control.winfo_rootx() + control.winfo_width(),
                        ancestor.winfo_rootx() + ancestor.winfo_width(),
                    )
                    self.assertLessEqual(
                        control.winfo_rooty() + control.winfo_height(),
                        ancestor.winfo_rooty() + ancestor.winfo_height(),
                    )
                self.assertNotIsInstance(
                    ancestor,
                    ScrollPane,
                    "Le decisioni non devono trovarsi in un pannello scorrevole",
                )
                ancestor = ancestor.master

    def test_full_5_case_campaign_through_widgets(self):
        self.finish_speech()
        self.click("Rispondi alla chiamata")
        for index, case in enumerate(CASES):
            self.assertEqual(self.app.game.index, index)
            self.assertEqual(self.app.scene_canvas.name, case["image"])
            for speaker, _ in case["intro"][:-1]:
                self.assertEqual(self.app.dialogue.speaker, speaker)
                self.finish_speech()
                self.click("Continua la conversazione")
            self.finish_speech()
            self.click("Apri l'intervento")

            for step in case["stages"]:
                for evidence_id in list(self.app.game.missing()):
                    title = next(e[1] for e in case["evidence"] if e[0] == evidence_id)
                    self.click("Apri: " + title)
                    self.assertIn(evidence_id, self.app.game.state["read"])
                    self.assertEqual(self.app.active_tab, "evidence")
                    self.click("Torna alla decisione")

                self.assert_decisions_visible()
                before = self.app.game.state["step"]
                kind = step.get("kind", "choice")
                if kind == "choice":
                    self.click(next(c["label"] for c in step["choices"] if c["ok"]))
                elif kind == "code":
                    self.app.code.set("000000")
                    self.click("Verifica il codice")
                    self.assertEqual(self.app.game.state["step"], before)
                    self.app.code.set("731-924")
                    self.click("Verifica il codice")
                elif kind in ("multi", "inspect"):
                    for option_idx in step["answer"]:
                        self.app.toggle_buttons[option_idx].invoke()
                    self.refresh()
                    self.click("Conferma il piano" if kind == "multi" else "Conferma l'analisi")
                elif kind == "timeline":
                    for position, event in enumerate(step["answer"]):
                        while self.app.timeline.index(event) > position:
                            selected = self.app.timeline.index(event)
                            self.app.timeline_buttons[selected].invoke()
                            self.click("▲ Sposta su")
                    self.click("Verifica la cronologia")

                self.assertEqual(self.app.game.state["step"], before + 1)
                self.click("Apri il rapporto del caso" if self.app.game.complete else "Prosegui l'intervento")

            self.assertEqual(self.app.scene_canvas.name, "workshop.png")
            self.click("Torna al laboratorio")
            self.assertEqual(self.app.screen, "hub")
            self.assertEqual(self.app.scene_canvas.name, "workshop.png")
            if index < len(CASES) - 1:
                self.finish_speech()
                self.click("Rispondi alla chiamata")

        self.finish_speech()
        self.click("Apri il rapporto finale")
        self.assertEqual(self.app.screen, "journal")
        self.assertEqual(sum(s["step"] for s in self.app.game.data["cases"]), 18)
        exported = Path(self.tmp.name) / "rapporto.txt"
        with patch("main.filedialog.asksaveasfilename", return_value=str(exported)), patch(
            "main.messagebox.showinfo"
        ):
            self.click("Esporta rapporto (.txt)")
        report = exported.read_text(encoding="utf-8")
        self.assertTrue(all(c["title"] in report for c in CASES))

    def test_assets_help_and_journal_reset_guard(self):
        self.root.geometry("1000x690+3000+3000")
        self.root.update_idletasks()
        for case in CASES:
            self.assertTrue((Path(__file__).resolve().parents[1] / "assets" / case["image"]).exists())
        self.assertIn("workshop.png", self.app.photos)
        self.finish_speech()
        self.click("Rispondi alla chiamata")
        self.assertIn("home.png", self.app.photos)
        panes = [w for w in descendants(self.root) if isinstance(w, ScrollPane)]
        self.assertEqual(len(panes), 0, "Durante la chiamata scena e fumetto non devono richiedere scorrimento")
        self.app.help()
        self.refresh()
        self.click("Ho capito")
        self.app.go_journal()
        with patch("main.messagebox.askyesno", return_value=False):
            self.click("Nuova campagna")
        self.assertEqual(self.app.screen, "journal")

    def test_dialogue_buttons_fit_at_different_display_scales(self):
        original = self.root.tk.call("tk", "scaling")
        self.addCleanup(self.root.tk.call, "tk", "scaling", original)
        self.root.maxsize(4096, 2400)
        for width, height, scale in [(1000, 690, 1), (1366, 768, 1.25), (1920, 1080, 1.5),
                                     (2760, 1670, 2), (2880, 1800, 2), (1000, 690, 2)]:
            with self.subTest(width=width, height=height, scale=scale):
                self.root.tk.call("tk", "scaling", scale * 96 / 72)
                self.root.geometry(f"{width}x{height}+3000+3000")
                self.app.go_hub()
                self.refresh()
                panel = self.app.dialogue
                self.assert_scene_covered(panel.canvas)
                self.assert_bubble_bounds(panel)
                self.assertLessEqual(panel.bubble_bounds[2], panel.overlay_widget.winfo_x())
                # Controlla anche il passaggio dall'ultima pagina al pulsante della chiamata.
                panel.text = (panel.text + " ") * 6
                panel.paint()
                self.refresh()
                self.assertGreater(len(panel.pages), 1)
                self.assert_bubble_bounds(panel)
                self.finish_speech()
                self.assertEqual(panel.next.cget("text"), "Rispondi alla chiamata")
                self.assertTrue(panel.next.winfo_ismapped())
                self.assert_bubble_bounds(panel)
                self.click("Rispondi alla chiamata")
                self.finish_speech()
                self.assertEqual(self.app.dialogue.next.cget("text"), "Continua la conversazione")
                self.assert_bubble_bounds(self.app.dialogue)

    def test_scenes_fill_window_and_preview_shows_complete_illustration(self):
        self.finish_speech()
        self.click("Rispondi alla chiamata")
        self.root.deiconify()
        self.root.update()
        for geometry in ["1000x690+3000+3000", "1280x760+3000+3000", "1420x960+3000+3000"]:
            self.root.geometry(geometry)
            self.root.update()
            self.refresh()
            canvas = self.app.scene_canvas
            for name in ["workshop.png", "home.png", "studio.png", "cafe.png", "company.png"]:
                canvas.name = name
                self.app.dialogue.paint()
                self.refresh()
                source = self.app.scene_images.source(name)
                self.assertGreater(source.height(), 800)
                self.assert_scene_covered(canvas)
                self.assertAlmostEqual(
                    canvas.photo.width() / canvas.photo.height(),
                    source.width() / source.height(),
                    delta=0.015,
                )
                self.assertEqual(canvas, self.app.dialogue.canvas)
                self.assertGreater(
                    len(canvas.find_withtag("conversation")),
                    1,
                    "Personaggio e fumetto devono sovrapporsi direttamente allo sfondo",
                )

        canvas.name = "cafe.png"
        self.app.dialogue.paint()
        before = self.app.game.report()
        self.click("Ingrandisci scena")
        self.root.update()
        self.refresh()
        windows = [w for w in self.root.winfo_children() if isinstance(w, tk.Toplevel)]
        self.assertEqual(len(windows), 1)
        enlarged = next(w for w in descendants(windows[0]) if isinstance(w, SceneCanvas))
        left, top, right, bottom = enlarged.bbox(enlarged.item)
        self.assertGreaterEqual(left, 0)
        self.assertGreaterEqual(top, 0)
        self.assertLessEqual(right, enlarged.winfo_width())
        self.assertLessEqual(bottom, enlarged.winfo_height())
        self.assertEqual(len(enlarged.find_all()), 1)
        self.click("Torna al gioco")
        self.assertEqual(before, self.app.game.report())

    def prepare_case(self, index, step=0):
        for i in range(index):
            self.app.game.data["cases"][i]["step"] = len(CASES[i]["stages"])
        self.app.game.data["active"] = index
        self.app.game.state.update(
            step=step,
            intro=len(CASES[index]["intro"]),
            read=[e[0] for e in CASES[index]["evidence"]],
        )
        self.app.screen = "case"
        self.app.active_tab = "action"
        self.app.result = None
        self.app.feedback = None
        self.app.render()
        self.refresh()

    def test_decisions_fit_all_18_stages_at_supported_window_sizes(self):
        for geometry in ["1000x690+3000+3000", "1280x720+3000+3000", "1420x960+3000+3000"]:
            self.root.geometry(geometry)
            for index, case in enumerate(CASES):
                for step in range(len(case["stages"])):
                    with self.subTest(geometry=geometry, case=index, step=step):
                        self.prepare_case(index, step)
                        self.assert_decisions_visible()
                        panel = self.app.dialogue
                        self.assertEqual(panel.text, case["stages"][step]["question"])
                        self.assertEqual(" ".join(panel.pages).split(), panel.text.split())
                        self.assert_bubble_bounds(panel)

    def test_all_7_speakers_and_all_bubble_pages_stay_visible(self):
        self.finish_speech()
        self.click("Rispondi alla chiamata")
        seen_ids = set()
        for case in CASES:
            for speaker, text in case["intro"]:
                panel = self.app.dialogue
                panel.speaker, panel.text, panel.page = speaker, text, 0
                panel.paint()
                self.refresh()
                cid = character_id(speaker)
                seen_ids.add(cid)
                self.assertIn(cid, self.app.character_images.variants)
                self.assertTrue(panel.photo.transparency_get(0, 0), f"Sfondo non trasparente per {cid}")
                self.assertFalse(panel.photo.transparency_get(panel.photo.width() // 2, panel.photo.height() - 1),
                                 f"Margine sotto il personaggio {cid}")
                self.assertEqual(" ".join(panel.pages).split(), text.split())
                for i in range(len(panel.pages)):
                    panel.page = i
                    panel.paint()
                    self.refresh()
                    self.assert_bubble_bounds(panel)
        self.assertEqual(seen_ids, {"rosa", "carlo", "matteo", "giulia", "elena", "marta", "tecnico"})

    def test_drafts_survive_drawer_and_hints_while_question_stays_visible(self):
        # Caso 2, Passaggio 1 (code)
        self.prepare_case(1, 1)
        self.app.code.set("731")
        self.click("📁 Fascicolo")
        self.click("Torna alla decisione")
        self.assertEqual(self.app.code.get(), "731")
        self.click("Chiedi un indizio (−5)")
        self.assertEqual(self.app.dialogue.speaker, "MARTA · COLLEGA")
        self.assertEqual(self.app.code.get(), "731")
        # La domanda resta visibile nel dock anche mentre Marta parla nel fumetto!
        question_text = "Domanda: " + CASES[1]["stages"][1]["question"]
        visible_labels = [
            w.cget("text") for w in descendants(self.app.main)
            if isinstance(w, tk.Label) and w.winfo_viewable()
        ]
        self.assertIn(question_text, visible_labels)
        self.finish_speech()
        self.click("Rileggi la domanda")
        self.assertEqual(self.app.dialogue.speaker, "TU")
        self.assertEqual(self.app.code.get(), "731")

        # Caso 4, Passaggio 1 (multi)
        self.prepare_case(3, 1)
        self.app.toggle_buttons[0].invoke()
        self.click("Chiedi un indizio (−5)")
        self.assertTrue(self.app.checks[0])

        # Caso 5, Passaggio 1 (timeline verticale a 5 eventi)
        self.prepare_case(4, 1)
        self.click("▼ Sposta giù")
        order = list(self.app.timeline)
        self.click("📁 Fascicolo")
        self.click("Torna alla decisione")
        self.assertEqual(order, self.app.timeline)
        ys = [b.winfo_rooty() for b in self.app.timeline_buttons]
        self.assertEqual(ys, sorted(ys), "Gli eventi della cronologia devono essere ordinati verticalmente")
        self.assertEqual(len(set(ys)), 5)

    def test_resume_case_starts_in_its_location(self):
        self.prepare_case(2, 1)
        self.app.game.save()
        other = tk.Tk()
        self.addCleanup(other.destroy)
        resumed = App(other, self.app.game.path)
        other.geometry("1000x690+3000+3000")
        other.update()
        self.assertEqual(resumed.screen, "case")
        self.assertEqual(resumed.scene_canvas.name, "cafe.png")
        self.assertEqual(resumed.location, "Caffè Centrale · bancone")


if __name__ == "__main__":
    unittest.main()
