import json
from pathlib import Path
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
            self.game.read(key)

    def right_answer(self):
        stage = self.game.current
        return next(i for i, c in enumerate(stage["choices"]) if c["ok"]) if stage.get("kind", "choice") == "choice" else stage["answer"]

    def test_entire_campaign_save_resume_and_no_score_farming(self):
        for index in range(len(CASES)):
            self.assertTrue(self.game.select(index))
            while not self.game.complete:
                self.prepare()
                self.assertEqual(self.game.answer(self.right_answer())[0], "correct")
                self.game = Game(self.path)
                self.assertEqual(self.game.warning, "")
            self.assertEqual(self.game.score(), 100)
            self.assertEqual(self.game.answer(0)[0], "complete")
        self.assertIn("Il punteggio descrive questa partita", self.game.report())
        self.assertEqual(sum(s["step"] for s in self.game.data["cases"]), 13)

    def test_lock_and_required_evidence(self):
        self.assertFalse(self.game.select(3))
        self.assertEqual(self.game.answer(1)[0], "blocked")
        self.game.state["intro"] = len(self.game.case["intro"])
        self.assertEqual(self.game.answer(1)[0], "blocked")
        self.game.read("email")
        self.assertEqual(self.game.answer(1)[0], "blocked")
        self.game.read("link")
        self.assertEqual(self.game.answer(1)[0], "correct")

    def test_errors_and_hints_only_penalize_once_per_stage(self):
        self.prepare()
        for _ in range(3):
            self.assertEqual(self.game.answer(0)[0], "wrong")
            self.game.hint()
        self.assertEqual(self.game.score(), 85)
        self.assertEqual(self.game.answer(1)[0], "correct")
        self.prepare()
        self.game.answer(0)
        self.assertEqual(self.game.score(), 75)

    def test_reset_clears_campaign_and_preserves_sound_setting(self):
        self.prepare()
        self.game.answer(1)
        self.game.data["sound"] = False
        self.game.reset()
        self.assertEqual(self.game.state["step"], 0)
        self.assertFalse(self.game.data["sound"])
        self.assertEqual(self.game.state["read"], [])

    def test_corrupt_save_is_preserved(self):
        self.path.write_text('{broken', encoding="utf-8")
        game = Game(self.path)
        self.assertTrue(game.warning)
        self.assertEqual(self.path.with_suffix(".invalid").read_text(), '{broken')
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
                if kind == "multi":
                    self.assertEqual(self.game.answer([0, 1, 2, 3])[0], "wrong")
                if kind == "timeline":
                    self.assertEqual(self.game.answer([1, 0, 2, 3])[0], "wrong")
                self.assertEqual(self.game.answer(self.right_answer())[0], "correct")

    def test_required_evidence_ids_exist(self):
        for case in CASES:
            ids = {e[0] for e in case["evidence"]}
            for stage in case["stages"]:
                self.assertTrue(set(stage["required"]).issubset(ids))
                if stage.get("kind", "choice") == "choice":
                    self.assertTrue(any(c["ok"] for c in stage["choices"]))


if __name__ == "__main__":
    unittest.main()
