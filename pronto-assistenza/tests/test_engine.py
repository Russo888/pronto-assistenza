from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch

from content import CASES
from engine import Game


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "progress.json"
        self.game = Game(self.path)

    def prepare(self):
        self.game.state["intro"] = len(self.game.case["intro"])
        for key in self.game.current["required"]:
            self.assertTrue(self.game.read(key), f"Impossibile leggere la prova richiesta {key}")

    def right_answer(self):
        stage = self.game.current
        kind = stage.get("kind", "choice")
        if kind == "choice":
            return next(i for i, c in enumerate(stage["choices"]) if c["ok"])
        return stage["answer"]

    def test_entire_5_case_campaign_save_resume_and_no_score_farming(self):
        self.assertEqual(len(CASES), 5)
        total_expected = sum(len(c["stages"]) for c in CASES)
        self.assertEqual(total_expected, 18)
        for index in range(len(CASES)):
            self.assertTrue(self.game.select(index))
            while not self.game.complete:
                self.prepare()
                self.assertEqual(self.game.answer(self.right_answer())[0], "correct")
                self.game = Game(self.path)
                self.assertEqual(self.game.warning, "")
            self.assertEqual(self.game.score(), 100)
            self.assertEqual(self.game.answer(0)[0], "complete")
        self.assertEqual(self.game.solved_count(), 5)
        self.assertEqual(self.game.average_score(), 100)
        self.assertIn("Il punteggio descrive questa partita", self.game.report())
        self.assertEqual(sum(s["step"] for s in self.game.data["cases"]), total_expected)

    def test_lock_progressive_evidence_and_no_early_spoilers(self):
        self.assertFalse(self.game.select(3))
        self.assertEqual(self.game.answer([0, 1, 2])[0], "blocked")
        self.game.state["intro"] = len(self.game.case["intro"])
        # All'inizio del Caso 1, 'comune' è bloccata (unlock_at=2): non deve essere leggibile al passaggio 0
        self.assertFalse(self.game.read("comune"))
        self.assertNotIn("comune", [e[0] for e in self.game.available_evidence()])
        self.assertEqual(self.game.answer([0, 1, 2])[0], "blocked")
        self.assertTrue(self.game.read("email"))
        self.assertEqual(self.game.answer([0, 1, 2])[0], "blocked")
        self.assertTrue(self.game.read("link"))
        self.assertEqual(self.game.answer([0, 1, 2])[0], "correct")
        # Passaggio 1 sblocca 'rosa' ma non ancora 'comune'
        self.assertIn("rosa", [e[0] for e in self.game.available_evidence()])
        self.assertNotIn("comune", [e[0] for e in self.game.available_evidence()])

    def test_empty_inputs_are_blocked_without_score_penalty(self):
        # Caso 1, Passaggio 0 (kind='inspect'): selezione vuota [] non penalizza
        self.prepare()
        status, _ = self.game.answer([])
        self.assertEqual(status, "blocked")
        self.assertEqual(self.game.score(), 100)

        # Caso 2, Passaggio 1 (kind='code'): stringa vuota "" non penalizza
        self.game.data["cases"][0]["step"] = len(CASES[0]["stages"])
        self.game.select(1)
        self.game.state["step"] = 1
        self.prepare()
        status, _ = self.game.answer("   -  ")
        self.assertEqual(status, "blocked")
        self.assertEqual(self.game.score(), 100)

        # Caso 2, Passaggio 2 (kind='multi'): lista vuota [] non penalizza
        self.game.state["step"] = 2
        self.prepare()
        status, _ = self.game.answer([])
        self.assertEqual(status, "blocked")
        self.assertEqual(self.game.score(), 100)

    def test_targeted_feedback_for_codes_partial_sets_and_timeline(self):
        # Verifica feedback mirato sulle buste del Caso 2
        self.game.data["cases"][0]["step"] = len(CASES[0]["stages"])
        self.game.select(1)
        self.game.state["step"] = 1
        self.prepare()
        st, msg_used = self.game.answer("418-605")
        self.assertEqual(st, "wrong")
        self.assertIn("monouso", msg_used.lower())
        st, msg_service = self.game.answer("592-318")
        self.assertEqual(st, "wrong")
        self.assertIn("FotoCasa", msg_service)

        # Verifica feedback parziale su inspect/multi
        self.game.reset()
        self.prepare()
        st, msg_partial = self.game.answer([0, 1])
        self.assertEqual(st, "wrong")
        self.assertIn("manca", msg_partial.lower())

    def test_errors_and_hints_only_penalize_once_per_stage(self):
        self.prepare()
        for _ in range(3):
            self.assertEqual(self.game.answer([3])[0], "wrong")
            self.game.hint()
        self.assertEqual(self.game.score(), 85)
        self.assertEqual(self.game.answer([0, 1, 2])[0], "correct")
        self.prepare()
        self.game.answer(0)
        self.assertEqual(self.game.score(), 75)

    def test_reset_clears_campaign_and_preserves_sound_setting(self):
        self.prepare()
        self.game.answer([0, 1, 2])
        self.game.data["sound"] = False
        self.game.reset()
        self.assertEqual(self.game.state["step"], 0)
        self.assertFalse(self.game.data["sound"])
        self.assertEqual(self.game.state["read"], [])

    def test_legacy_empty_v1_save_migrates_cleanly(self):
        legacy = {
            "version": 1,
            "active": 0,
            "sound": False,
            "cases": [
                {"step": 0, "intro": 0, "read": [], "mistakes": [], "hints": [], "history": []}
                for _ in range(4)
            ],
        }
        self.path.write_text(json.dumps(legacy), encoding="utf-8")
        migrated = Game(self.path)
        self.assertEqual(migrated.warning, "")
        self.assertEqual(len(migrated.data["cases"]), 5)
        self.assertFalse(migrated.data["sound"])

    def test_corrupt_save_is_preserved(self):
        self.path.write_text("{broken", encoding="utf-8")
        game = Game(self.path)
        self.assertTrue(game.warning)
        self.assertEqual(self.path.with_suffix(".invalid").read_text(), "{broken")
        self.assertEqual(game.state["step"], 0)

    def test_invalid_state_does_not_crash(self):
        self.game.data["cases"][0]["step"] = 999
        self.game.save()
        self.assertTrue(Game(self.path).warning)

    def test_failed_save_keeps_previous_file_and_can_recover(self):
        self.game.save()
        original = self.path.read_bytes()
        self.game.data["sound"] = False
        with patch.object(Path, "replace", side_effect=OSError("Disco non disponibile")):
            self.assertFalse(self.game.save())
        self.assertEqual(self.path.read_bytes(), original)
        self.assertTrue(self.game.save_error)
        self.assertTrue(self.game.save())
        self.assertEqual(self.game.save_error, "")
        self.assertFalse(Game(self.path).data["sound"])

    def test_backup_failure_never_overwrites_invalid_original(self):
        self.path.write_text("{broken", encoding="utf-8")
        with patch.object(Path, "write_bytes", side_effect=OSError("Copia non disponibile")):
            game = Game(self.path)
        self.assertFalse(game.save())
        self.assertEqual(self.path.read_text(), "{broken")
        self.assertTrue(game.save_error)

    def test_special_puzzles_reject_wrong_answers(self):
        for index in range(len(CASES)):
            self.game.select(index)
            while not self.game.complete:
                self.prepare()
                kind = self.game.current.get("kind", "choice")
                if kind == "code":
                    self.assertEqual(self.game.answer("846-210")[0], "wrong")
                    self.assertEqual(self.game.answer("731-924")[0], "correct")
                    continue
                if kind in ("multi", "inspect"):
                    self.assertEqual(self.game.answer([0, 1, 2, 3])[0], "wrong")
                if kind == "timeline":
                    wrong_order = list(reversed(self.game.current["answer"]))
                    self.assertEqual(self.game.answer(wrong_order)[0], "wrong")
                self.assertEqual(self.game.answer(self.right_answer())[0], "correct")

    def test_required_evidence_ids_exist_and_unlock_in_time(self):
        for case in CASES:
            ids = {e[0] for e in case["evidence"]}
            unlocks = case.get("unlocks", {})
            self.assertTrue(set(unlocks.keys()).issubset(ids))
            for step_idx, stage in enumerate(case["stages"]):
                self.assertTrue(set(stage["required"]).issubset(ids))
                for req in stage["required"]:
                    self.assertLessEqual(
                        unlocks.get(req, 0),
                        step_idx,
                        f"La prova {req} si sblocca troppo tardi per il passaggio {step_idx}",
                    )
                if stage.get("kind", "choice") == "choice":
                    self.assertEqual(len(stage["choices"]), 4)
                    self.assertEqual(sum(1 for c in stage["choices"] if c["ok"]), 1)


if __name__ == "__main__":
    unittest.main()
