"""Prova integrata dei controlli Tkinter con salvataggi temporanei."""
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch

from content import CASES
from main import App, ScrollPane
from scenes import SceneCanvas
from conversation import character_id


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
        self.root.update_idletasks()
        self.root.geometry('1000x690')
        self.root.update()

    def refresh(self):
        self.root.update()
        self.assertEqual(self.errors, [], "Errore in un callback Tkinter")

    def click(self, text):
        self.refresh()
        buttons = [w for w in descendants(self.root)
                   if isinstance(w, tk.Button) and w.cget("text") == text]
        self.assertEqual(len(buttons), 1, f"Pulsante non univoco: {text}")
        self.assertNotEqual(buttons[0].cget("state"), "disabled")
        buttons[0].invoke()
        self.refresh()

    def finish_speech(self):
        self.refresh()
        while self.app.dialogue.page < len(self.app.dialogue.pages)-1:
            self.click('Continua il testo ›')

    def assert_decisions_visible(self):
        self.refresh()
        self.assertTrue(self.app.decision_controls)
        canvas=self.app.scene_canvas
        self.assertGreaterEqual(canvas.winfo_height(),250,'La scena deve restare ampia sopra le risposte')
        for control in self.app.decision_controls:
            self.assertTrue(control.winfo_viewable(), control.cget('text') if 'text' in control.keys() else str(control))
            self.assertGreaterEqual(control.winfo_height(), control.winfo_reqheight(), 'Testo di un controllo tagliato')
            self.assertGreaterEqual(control.winfo_rooty(),canvas.winfo_rooty()+canvas.winfo_height(),
                                    'Le risposte devono essere sotto la scena')
            ancestor = control.master
            while ancestor != self.root:
                self.assertGreaterEqual(control.winfo_rootx(), ancestor.winfo_rootx())
                self.assertGreaterEqual(control.winfo_rooty(), ancestor.winfo_rooty())
                self.assertLessEqual(control.winfo_rootx()+control.winfo_width(), ancestor.winfo_rootx()+ancestor.winfo_width())
                self.assertLessEqual(control.winfo_rooty()+control.winfo_height(), ancestor.winfo_rooty()+ancestor.winfo_height())
                self.assertNotIsInstance(ancestor, ScrollPane, 'Le decisioni non devono essere in un pannello scorrevole')
                ancestor = ancestor.master
    def test_campaign_through_widgets(self):
        self.click("Rispondi alla chiamata")
        for index, case in enumerate(CASES):
            self.assertEqual(self.app.game.index, index)
            self.assertEqual(self.app.scene_canvas.name, case['image'])
            for speaker, _ in case['intro'][:-1]:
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
                elif kind == "multi":
                    checkboxes = [w for w in descendants(self.app.main) if isinstance(w, tk.Checkbutton)]
                    for option in step["answer"]:
                        checkboxes[option].invoke()
                    self.click("Conferma il piano")
                elif kind == "timeline":
                    for position, event in enumerate(step["answer"]):
                        while self.app.timeline.index(event) > position:
                            selected = self.app.timeline.index(event)
                            self.app.timeline_buttons[selected].invoke()
                            self.click("Sposta su")
                    self.click("Verifica la cronologia")
                self.assertEqual(self.app.game.state["step"], before + 1)
                self.click("Apri il rapporto del caso" if self.app.game.complete else "Prosegui l'intervento")
            self.assertEqual(self.app.scene_canvas.name, "workshop.png")
            self.click("Torna al laboratorio")
            self.assertEqual(self.app.screen, "hub")
            self.assertEqual(self.app.scene_canvas.name, "workshop.png")
            if index < len(CASES)-1:
                self.click("Rispondi alla chiamata")
        self.click("Apri il rapporto finale")
        self.assertEqual(self.app.screen, "journal")
        self.assertEqual(sum(s["step"] for s in self.app.game.data["cases"]), 13)
        exported = Path(self.tmp.name) / "rapporto.txt"
        with patch("main.filedialog.asksaveasfilename", return_value=str(exported)), \
                patch("main.messagebox.showinfo"):
            self.click("Esporta rapporto (.txt)")
        report = exported.read_text(encoding="utf-8")
        self.assertTrue(all(c["title"] in report for c in CASES))

    def test_assets_and_small_window_scroll_regions(self):
        self.root.geometry("1000x690")
        self.root.update_idletasks()
        for case in CASES:
            self.assertTrue((Path(__file__).resolve().parents[1] / "assets" / case["image"]).exists())
        self.assertIn("workshop.png", self.app.photos)
        self.click("Rispondi alla chiamata")
        self.assertIn("home.png", self.app.photos)
        panes = [w for w in descendants(self.root) if isinstance(w, ScrollPane)]
        self.assertEqual(len(panes), 0, 'Durante la chiamata scena e fumetto non devono richiedere scorrimento')
        for pane in panes:
            self.assertTrue(pane.canvas.cget("scrollregion"))
        self.app.help()
        self.refresh()
        self.click("Ho capito")
        self.app.go_journal()
        with patch("main.messagebox.askyesno", return_value=False):
            self.click("Nuova campagna")
        self.assertEqual(self.app.screen, "journal")

    def test_whole_scenes_fit_after_resize_and_can_be_enlarged(self):
        self.click("Rispondi alla chiamata")
        self.root.deiconify()
        self.root.update()
        for geometry in ["1000x690", "1370x815", "1420x960"]:
            self.root.geometry(geometry)
            self.root.update()
            self.refresh()
            canvas = self.app.scene_canvas
            for name in ["workshop.png", "home.png", "studio.png", "company.png"]:
                canvas.name = name
                canvas.paint()
                self.refresh()
                source = self.app.scene_images.source(name)
                self.assertGreater(source.height(), 800, "Deve usare l'originale completo, non il vecchio ritaglio")
                left, top, right, bottom = canvas.bbox(canvas.item)
                self.assertGreaterEqual(left, 0)
                self.assertGreaterEqual(top, 0)
                self.assertLessEqual(right, canvas.winfo_width())
                self.assertLessEqual(bottom, canvas.winfo_height())
                self.assertAlmostEqual(canvas.photo.width() / canvas.photo.height(),
                                       source.width() / source.height(), delta=0.01)
                self.assertEqual(canvas, self.app.dialogue.canvas)
                self.assertGreater(len(canvas.find_withtag('conversation')), 1,
                                   'Personaggio e nuvoletta devono sovrapporsi allo sfondo')
        canvas.name = "home.png"
        canvas.paint()
        before = self.app.game.report()
        self.click("Ingrandisci scena")
        self.root.update()
        self.refresh()
        windows = [w for w in self.root.winfo_children() if isinstance(w, tk.Toplevel)]
        self.assertEqual(len(windows), 1)
        enlarged = next(w for w in descendants(windows[0]) if isinstance(w, SceneCanvas))
        self.assertGreaterEqual(enlarged.photo.width(), canvas.photo.width())
        self.assertEqual(len(enlarged.find_all()),1,'La vista ingrandita mostra solo lo sfondo completo')
        self.click("Torna al gioco")
        self.assertEqual(before, self.app.game.report())

    def prepare_case(self, index, step=0):
        for i in range(index):
            self.app.game.data['cases'][i]['step'] = len(CASES[i]['stages'])
        self.app.game.data['active'] = index
        self.app.game.state.update(step=step, intro=len(CASES[index]['intro']), read=[e[0] for e in CASES[index]['evidence']])
        self.app.screen='case'
        self.app.active_tab='action'
        self.app.result=None
        self.app.feedback=None
        self.app.render()
        self.refresh()

    def test_decisions_fit_all_stages_at_supported_window_sizes(self):
        for geometry in ['1000x690','1280x720','1420x960']:
            self.root.geometry(geometry)
            for index, case in enumerate(CASES):
                for step in range(len(case['stages'])):
                    with self.subTest(geometry=geometry,case=index,step=step):
                        self.prepare_case(index,step)
                        self.assert_decisions_visible()
                        panel=self.app.dialogue
                        self.assertEqual(panel.text,case['stages'][step]['question'])
                        self.assertEqual(' '.join(panel.pages).split(),panel.text.split())
                        self.assert_bubble_bounds(panel)

    def assert_bubble_bounds(self,panel):
        for item in [panel.portrait_item,panel.name_item,panel.text_item,panel.bubble_item]:
            left,top,right,bottom=panel.canvas.bbox(item)
            self.assertGreaterEqual(left,0)
            self.assertGreaterEqual(top,0)
            self.assertLessEqual(right,panel.canvas.winfo_width())
            self.assertLessEqual(bottom,panel.canvas.winfo_height())
        self.assertLessEqual(panel.canvas.bbox(panel.text_item)[3],
                             panel.controls_y, 'Testo e pulsante nella nuvoletta non devono sovrapporsi')

    def test_speakers_and_all_bubble_pages_stay_visible(self):
        self.click('Rispondi alla chiamata')
        for case in CASES:
            for speaker, text in case['intro']:
                panel=self.app.dialogue
                panel.speaker, panel.text, panel.page=speaker,text,0
                panel.paint()
                self.refresh()
                self.assertIn(character_id(speaker),self.app.character_images.variants)
                self.assertTrue(panel.photo.transparency_get(0,0))
                self.assertEqual(' '.join(panel.pages).split(),text.split())
                for i in range(len(panel.pages)):
                    panel.page=i
                    panel.paint()
                    self.refresh()
                    self.assert_bubble_bounds(panel)

    def test_drafts_survive_evidence_and_hints(self):
        self.prepare_case(1,1)
        self.app.code.set('731')
        self.click('Fascicolo')
        self.click('Torna alla decisione')
        self.assertEqual(self.app.code.get(),'731')
        self.click('Chiedi un indizio (−5)')
        self.assertEqual(self.app.dialogue.speaker,'MARTA · COLLEGA')
        self.assertEqual(self.app.code.get(),'731')
        self.finish_speech()
        self.click('Rileggi la domanda')
        self.assertEqual(self.app.dialogue.speaker,'TU')
        self.assertEqual(self.app.code.get(),'731')
        self.prepare_case(2,1)
        self.app.checks[0].set(True)
        self.click('Chiedi un indizio (−5)')
        self.assertTrue(self.app.checks[0].get())
        self.prepare_case(3,1)
        self.click('Sposta giù')
        order=list(self.app.timeline)
        self.click('Fascicolo')
        self.click('Torna alla decisione')
        self.assertEqual(order,self.app.timeline)

    def test_resume_rosa_starts_at_her_home(self):
        self.prepare_case(0,1)
        self.app.game.save()
        other=tk.Tk()
        self.addCleanup(other.destroy)
        resumed=App(other,self.app.game.path)
        other.update()
        self.assertEqual(resumed.screen,'case')
        self.assertEqual(resumed.scene_canvas.name,'home.png')
        self.assertEqual(resumed.location,'Casa di Rosa')


if __name__ == "__main__":
    unittest.main()
