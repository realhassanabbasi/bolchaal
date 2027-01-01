import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from bolchaal import __version__, check, fix, score

HERO = ("Aaj ke is khaas mauqay par, hum aap ko dil ki gehraiyon se "
        "mubarakbaad pesh karte hain. Umeed hai ke ye din aap ke liye "
        "khushiyon aur kamyabiyon se bharpoor hoga.")
NATURAL = "Yaar aaj ka din bohat acha tha, bas thak gaya hun. Kal baat karte hain, theek hai na?"


class TestScore(unittest.TestCase):
    def test_hero_scores_high(self):
        self.assertGreaterEqual(score(HERO, "caption")["score"], 60)

    def test_natural_scores_low(self):
        self.assertLessEqual(score(NATURAL, "whatsapp")["score"], 15)

    def test_named_tells_present(self):
        tells = {f["tell"] for f in score(HERO, "caption")["findings"]}
        self.assertIn("news_anchor_register", tells)
        self.assertIn("missing_particles", tells)

    def test_every_finding_inspectable(self):
        for f in score(HERO, "caption")["findings"]:
            self.assertGreater(f["points"], 0)
            self.assertTrue(f["fix"])

    def test_score_capped_100(self):
        stiff = (HERO + " ") * 5
        self.assertLessEqual(score(stiff, "caption")["score"], 100)

    def test_corporate_filler(self):
        r = score("Furthermore, ye seamless aur game-changer hai, moreover delve karo is mein zara.", "caption")
        self.assertIn("corporate_filler", {f["tell"] for f in r["findings"]})

    def test_hindi_leaning(self):
        r = score("Kripya dhanyavaad, hardik shubhkamnayen aap sab ko is avsar par.", "whatsapp")
        self.assertIn("hindi_leaning_vocab", {f["tell"] for f in r["findings"]})

    def test_scholarly_romanization(self):
        r = score("Āp ko mubārak ho, ye din ṭhīk guzre aur sab khush rahen hamesha.", "whatsapp")
        self.assertIn("scholarly_romanization", {f["tell"] for f in r["findings"]})

    def test_mode_changes_particle_penalty(self):
        text = "Kal subah nau bajay class hogi aur sab students waqt par hazir honge lazmi tor par."
        self.assertGreater(score(text, "whatsapp")["score"], score(text, "customer")["score"])

    def test_bad_mode_rejected(self):
        with self.assertRaises(ValueError):
            score("kuch bhi", "academic")


class TestFix(unittest.TestCase):
    def test_hero_fix_lowers_score(self):
        result = fix(HERO, "caption")
        self.assertLess(score(result["text"], "caption")["score"],
                        score(HERO, "caption")["score"])
        self.assertNotIn("pesh karte hain", result["text"].lower())

    def test_changes_reported(self):
        self.assertTrue(fix(HERO, "caption")["changes"])

    def test_natural_text_untouched(self):
        self.assertEqual(fix(NATURAL, "whatsapp")["text"], NATURAL)


class TestDataset(unittest.TestCase):
    def test_pairs_after_beats_before(self):
        path = Path(__file__).parent.parent / "data" / "pairs.jsonl"
        pairs = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertGreaterEqual(len(pairs), 100)
        for p in pairs:
            self.assertLess(score(p["after"], p["mode"])["score"],
                            score(p["before"], p["mode"])["score"], p)


class TestCli(unittest.TestCase):
    def run_cli(self, *args, stdin=None):
        return subprocess.run(
            [sys.executable, "-m", "bolchaal.cli", *args],
            capture_output=True, text=True, input=stdin,
            cwd=str(Path(__file__).parent.parent),
        )

    def test_cli_score(self):
        r = self.run_cli("score", "--mode", "caption", HERO)
        self.assertEqual(r.returncode, 0)
        self.assertIn("AI-tell:", r.stdout)

    def test_cli_check_fails_stiff_text(self):
        r = self.run_cli("check", "--mode", "caption", HERO)
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAIL", r.stdout)

    def test_cli_check_passes_natural_text(self):
        r = self.run_cli("check", NATURAL)
        self.assertEqual(r.returncode, 0)
        self.assertIn("PASS", r.stdout)

    def test_cli_check_json_and_max(self):
        r = self.run_cli("check", "--json", "--max", "100", HERO)
        self.assertEqual(r.returncode, 0)
        data = json.loads(r.stdout)
        self.assertTrue(data["passed"])
        self.assertEqual(data["maximum"], 100)

    def test_cli_version_and_module_entry(self):
        r = subprocess.run([sys.executable, "-m", "bolchaal", "--version"],
                           capture_output=True, text=True,
                           cwd=str(Path(__file__).parent.parent))
        self.assertEqual(r.returncode, 0)
        self.assertIn(__version__, r.stdout)

    def test_cli_fix_json_stdin(self):
        r = self.run_cli("fix", "--json", stdin=HERO)
        data = json.loads(r.stdout)
        self.assertLess(data["after_score"], data["before_score"])


class TestCheck(unittest.TestCase):
    def test_stiff_text_fails_default_bar(self):
        r = check(HERO, "caption")
        self.assertFalse(r["passed"])
        self.assertEqual(r["maximum"], 35)
        self.assertTrue(r["findings"])

    def test_natural_text_passes(self):
        self.assertTrue(check(NATURAL, "whatsapp")["passed"])

    def test_score_exactly_at_bar_passes(self):
        value = score(HERO, "caption")["score"]
        self.assertTrue(check(HERO, "caption", maximum=value)["passed"])
        self.assertFalse(check(HERO, "caption", maximum=value - 1)["passed"])

    def test_bad_maximum_rejected(self):
        for bad in (-1, 101, 3.5, True, "35"):
            with self.assertRaises(ValueError):
                check(NATURAL, "whatsapp", maximum=bad)


class TestExamples(unittest.TestCase):
    def run_example(self, name):
        root = Path(__file__).parent.parent
        r = subprocess.run([sys.executable, str(root / "examples" / name)],
                           capture_output=True, text=True, cwd=str(root))
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_score_caption_example(self):
        out = self.run_example("score_caption.py")
        self.assertIn("AI-tell: 87/100", out)
        self.assertIn("news_anchor_register", out)

    def test_fix_and_check_example(self):
        out = self.run_example("fix_and_check.py")
        self.assertIn("Before: 87/100", out)
        self.assertIn("FAIL", out)
        self.assertIn("After:  19/100", out)
        self.assertIn("PASS (bar 35)", out)

    def test_modes_example(self):
        out = self.run_example("modes.py")
        for mode in ("whatsapp", "caption", "student", "customer"):
            self.assertIn(mode, out)
        self.assertIn("caption    25/100", out)


if __name__ == "__main__":
    unittest.main()
