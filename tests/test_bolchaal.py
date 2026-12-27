import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from bolchaal import fix, score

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

    def test_cli_fix_json_stdin(self):
        r = self.run_cli("fix", "--json", stdin=HERO)
        data = json.loads(r.stdout)
        self.assertLess(data["after_score"], data["before_score"])


if __name__ == "__main__":
    unittest.main()
