"""End-to-end automated tests for the Kids AI Skill Suite."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "shared"))

import readability  # noqa: E402


def count_pdf_pages(pdf_path: Path) -> int:
    """Count exact rendered PDF pages using pdftoppm."""
    with tempfile.TemporaryDirectory() as tmpdir:
        prefix = os.path.join(tmpdir, "page")
        subprocess.run(["pdftoppm", "-png", "-r", "72", str(pdf_path), prefix], check=True)
        return len(list(Path(tmpdir).glob("page-*.png")))


class TestKidsAISkillSuite(unittest.TestCase):
    def test_readability_metrics(self) -> None:
        simple = "The dog ran fast. It saw a big red ball. The dog jumped high."
        res_young = readability.check_readability(simple, "6-8")
        self.assertTrue(res_young["passed"], res_young)

        mid = (
            "Deep ocean fish live far below the waves where sunlight cannot reach. "
            "Some sea creatures make their own blue-green glow with safe body chemicals."
        )
        res_mid = readability.check_readability(mid, "9-11")
        self.assertTrue(res_mid["passed"], res_mid)

    def test_casefile_generator_exact_pages_and_readability(self) -> None:
        script = REPO_ROOT / "skills/kids-casefile-worksheet/scripts/generate_casefile.py"
        examples = [
            REPO_ROOT / "skills/kids-casefile-worksheet/examples/case01_science_oceans.json",
            REPO_ROOT / "skills/kids-casefile-worksheet/examples/case02_math_zero_error.json",
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            for ex in examples:
                out_pdf = Path(tmpdir) / f"{ex.stem}.pdf"
                key_pdf = Path(tmpdir) / f"{ex.stem}_ParentKey.pdf"
                proc = subprocess.run(
                    [sys.executable, str(script), "--config", str(ex), "--output", str(out_pdf), "--strict-readability"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                self.assertIn('"passed": true', proc.stdout)
                self.assertEqual(count_pdf_pages(out_pdf), 2, f"{ex.name} student PDF must be exactly 2 pages")
                self.assertEqual(count_pdf_pages(key_pdf), 1, f"{ex.name} parent key PDF must be exactly 1 page")

    def test_interactive_lab_html_and_reality_card(self) -> None:
        script = REPO_ROOT / "skills/kids-interactive-lab/scripts/generate_lab_game.py"
        ex1 = REPO_ROOT / "skills/kids-interactive-lab/examples/yes_bot_ocean_challenge.json"
        ex2 = REPO_ROOT / "skills/kids-interactive-lab/examples/trick_classifier_animals.json"
        with tempfile.TemporaryDirectory() as tmpdir:
            html1 = Path(tmpdir) / "yes_bot.html"
            lab_pdf = Path(tmpdir) / "reality_lab.pdf"
            subprocess.run(
                [sys.executable, str(script), "--config", str(ex1), "--output", str(html1), "--lab-card-pdf", str(lab_pdf)],
                check=True,
                capture_output=True,
            )
            content1 = html1.read_text(encoding="utf-8")
            self.assertIn("Trap the Yes-Bot", content1)
            self.assertIn("Lock In My Prediction", content1)
            self.assertEqual(count_pdf_pages(lab_pdf), 1, "Reality Lab PDF must be exactly 1 page")

            html2 = Path(tmpdir) / "classifier.html"
            subprocess.run(
                [sys.executable, str(script), "--config", str(ex2), "--output", str(html2)],
                check=True,
                capture_output=True,
            )
            content2 = html2.read_text(encoding="utf-8")
            self.assertIn("Unleash Edge Cases!", content2)
            self.assertIn("Platypus", content2)

    def test_growth_coach_reinjection_interleaving_wildcard_and_pdf(self) -> None:
        script = REPO_ROOT / "skills/kids-growth-coach/scripts/growth_tracker.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            prof = Path(tmpdir) / "profile.json"
            subprocess.run(
                [
                    sys.executable, str(script), "init-profile",
                    "--profile", str(prof), "--nickname", "Nova",
                    "--age-band", "9-11", "--themes", "ocean,space",
                ],
                check=True,
                capture_output=True,
            )
            # Log Case 1 with a missed logic_leap
            subprocess.run(
                [
                    sys.executable, str(script), "log-case",
                    "--profile", str(prof), "--case-number", "1",
                    "--subject", "science", "--theme", "ocean",
                    "--flaws-caught", "factual_hallucination",
                    "--flaws-missed", "logic_leap",
                    "--taught-someone",
                    "--trophy", "Caught the anglerfish solar-panel bug!",
                ],
                check=True,
                capture_output=True,
            )
            rec2 = json.loads(
                subprocess.run(
                    [sys.executable, str(script), "recommend-next", "--profile", str(prof)],
                    check=True, capture_output=True, text=True,
                ).stdout
            )
            self.assertEqual(rec2["next_case_number"], 2)
            self.assertEqual(rec2["reinject_flaw_type"], "logic_leap")

            # Log Cases 2 and 3 so next case is #4 (Boss Mission interleaving!)
            for n, subj in [(2, "math"), (3, "technology")]:
                subprocess.run(
                    [
                        sys.executable, str(script), "log-case",
                        "--profile", str(prof), "--case-number", str(n),
                        "--subject", subj, "--theme", "space",
                        "--flaws-caught", "logic_leap",
                    ],
                    check=True,
                    capture_output=True,
                )
            rec4 = json.loads(
                subprocess.run(
                    [sys.executable, str(script), "recommend-next", "--profile", str(prof)],
                    check=True, capture_output=True, text=True,
                ).stdout
            )
            self.assertEqual(rec4["next_case_number"], 4)
            self.assertEqual(rec4["subject"], "mixed")
            self.assertTrue(rec4["is_interleaved_boss"])
            self.assertIsNone(rec4["reinject_flaw_type"])

            # Log Case 4 so next case is #5 (Zero-Error Wildcard!)
            subprocess.run(
                [
                    sys.executable, str(script), "log-case",
                    "--profile", str(prof), "--case-number", "4",
                    "--subject", "mixed", "--theme", "ocean",
                    "--flaws-caught", "hidden_bias",
                ],
                check=True,
                capture_output=True,
            )
            rec5 = json.loads(
                subprocess.run(
                    [sys.executable, str(script), "recommend-next", "--profile", str(prof)],
                    check=True, capture_output=True, text=True,
                ).stdout
            )
            self.assertEqual(rec5["next_case_number"], 5)
            self.assertTrue(rec5["zero_error_wildcard"])

            # Render Growth Map PDF -> must be strictly 1 page
            gm_pdf = Path(tmpdir) / "growth_map.pdf"
            subprocess.run(
                [sys.executable, str(script), "render-growth-map", "--profile", str(prof), "--output", str(gm_pdf)],
                check=True,
                capture_output=True,
            )
            self.assertEqual(count_pdf_pages(gm_pdf), 1, "Growth Map PDF must be exactly 1 page")

    def test_sync_script_syntax(self) -> None:
        sync_script = REPO_ROOT / "scripts/sync-skills.sh"
        subprocess.run(["bash", "-n", str(sync_script)], check=True)

    def test_kinetic_video_voice_presets(self) -> None:
        script = REPO_ROOT / "skills/kinetic-short-video/scripts/generate_video.py"
        proc = subprocess.run(
            [sys.executable, str(script), "--list-voices", "--presets-only"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("en-US-AriaNeural", proc.stdout)
        self.assertIn("en-US-GuyNeural", proc.stdout)
        self.assertIn("en-US-AnaNeural", proc.stdout)
        self.assertIn("en-GB-RyanNeural", proc.stdout)

    def test_specialist_agents_and_council_valid(self) -> None:
        teacher = (REPO_ROOT / "agents/kids-teacher-po.md").read_text(encoding="utf-8")
        ux = (REPO_ROOT / "agents/kids-ux-designer.md").read_text(encoding="utf-8")
        social = (REPO_ROOT / "agents/social-media-producer.md").read_text(encoding="utf-8")
        council = (REPO_ROOT / "skills/kids-review-council/SKILL.md").read_text(encoding="utf-8")

        for doc, name in [
            (teacher, "kids-teacher-po"),
            (ux, "kids-ux-designer"),
            (social, "social-media-producer"),
        ]:
            self.assertTrue(doc.startswith("---\n"), f"{name} missing YAML frontmatter")
            self.assertIn("description:", doc)
            self.assertIn("mode: all", doc)

        self.assertIn("NGSS", teacher)
        self.assertIn("AI4K12", teacher)
        self.assertIn("WCAG", ux)
        self.assertIn("Dyslexia", ux)
        self.assertIn("LinkedIn", social)
        self.assertIn("YouTube Shorts", social)
        self.assertIn("name: kids-review-council", council)
        self.assertIn("social-media-producer", council)


if __name__ == "__main__":
    unittest.main()
