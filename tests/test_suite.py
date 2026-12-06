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

import design_tokens  # noqa: E402
import readability  # noqa: E402


def count_pdf_pages(pdf_path: Path) -> int:
    """Count exact rendered PDF pages using pdftoppm."""
    with tempfile.TemporaryDirectory() as tmpdir:
        prefix = os.path.join(tmpdir, "page")
        subprocess.run(["pdftoppm", "-png", "-r", "72", str(pdf_path), prefix], check=True)
        return len(list(Path(tmpdir).glob("page-*.png")))


class TestKidsAISkillSuite(unittest.TestCase):
    def test_design_tokens_and_readability_metrics(self) -> None:
        self.assertEqual(design_tokens.normalize_theme("oceans"), "ocean")
        self.assertEqual(design_tokens.normalize_theme("dinosaurs"), "dino")
        self.assertEqual(design_tokens.normalize_theme("wildcard"), "detective")
        self.assertEqual(len(design_tokens.RANK_BADGE_SVGS), 5)
        self.assertEqual(len(design_tokens.SIDEKICK_PIN_SVGS), 4)
        for gs in ("primary", "standard", "upper"):
            css = design_tokens.base_print_css(gs)
            self.assertIn("font-style: normal;", css)
            self.assertNotIn("font-style: italic;", css)

        # Abbreviations and decimals must not artificially split sentences
        abbrev = readability.flesch_kincaid_grade("Dr. Zee poured 4.5 liters of 1,000 drops.")
        self.assertEqual(abbrev["sentences"], 1)
        self.assertEqual(abbrev["words"], 8)

        simple = "The dog ran fast. It saw a big red ball. The dog jumped high."
        res_young = readability.check_readability(simple, "6-8")
        self.assertTrue(res_young["passed"], res_young)

        mid = (
            "Deep ocean fish live far below the waves where sunlight cannot reach. "
            "Some sea fish make their own blue glow with safe body chemicals."
        )
        res_mid = readability.check_readability(mid, "9-11")
        self.assertTrue(res_mid["passed"], res_mid)

    def test_casefile_generator_exact_pages_and_readability(self) -> None:
        script = REPO_ROOT / "skills/kids-casefile-worksheet/scripts/generate_casefile.py"
        examples = [
            REPO_ROOT / "skills/kids-casefile-worksheet/examples/case01_science_oceans.json",
            REPO_ROOT / "skills/kids-casefile-worksheet/examples/case02_math_zero_error.json",
            REPO_ROOT / "skills/kids-casefile-worksheet/examples/case03_tech_6_8_robot_rules.json",
            REPO_ROOT / "skills/kids-casefile-worksheet/examples/case04_systems_12_14_bias_audit.json",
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
        examples = [
            (REPO_ROOT / "skills/kids-interactive-lab/examples/yes_bot_ocean_challenge.json", True),
            (REPO_ROOT / "skills/kids-interactive-lab/examples/yes_bot_dinosaur_challenge.json", True),
            (REPO_ROOT / "skills/kids-interactive-lab/examples/trick_classifier_animals.json", False),
            (REPO_ROOT / "skills/kids-interactive-lab/examples/spot_the_bug_space_station.json", True),
            (REPO_ROOT / "skills/kids-interactive-lab/examples/fermi_duel_pizza_party.json", True),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            for ex, has_card in examples:
                out_html = Path(tmpdir) / f"{ex.stem}.html"
                cmd = [sys.executable, str(script), "--config", str(ex), "--output", str(out_html), "--strict-readability"]
                lab_pdf = Path(tmpdir) / f"{ex.stem}_card.pdf"
                if has_card:
                    cmd.extend(["--lab-card-pdf", str(lab_pdf)])
                proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
                self.assertIn('"passed": true', proc.stdout, ex.name)
                html = out_html.read_text(encoding="utf-8")
                self.assertNotIn("alert(", html, f"{ex.name} must not use native alert()")
                if ex.stem == "yes_bot_ocean_challenge":
                    self.assertIn("Trap the Yes-Bot", html)
                    self.assertIn("Lock In My Prediction", html)
                elif ex.stem == "trick_classifier_animals":
                    self.assertIn("Unleash Edge Cases!", html)
                    self.assertIn("Platypus", html)
                if has_card:
                    self.assertEqual(count_pdf_pages(lab_pdf), 1, f"{ex.name} Reality Lab PDF must be exactly 1 page")

    def test_growth_coach_reinjection_interleaving_wildcard_and_pdf(self) -> None:
        script = REPO_ROOT / "skills/kids-growth-coach/scripts/growth_tracker.py"
        with tempfile.TemporaryDirectory() as tmpdir:
            prof = Path(tmpdir) / "profile.json"
            subprocess.run(
                [
                    sys.executable, str(script), "init-profile",
                    "--profile", str(prof), "--nickname", "Nova",
                    "--age-band", "9-11", "--themes", "oceans,space,dinosaurs",
                ],
                check=True,
                capture_output=True,
            )
            init_data = json.loads(prof.read_text(encoding="utf-8"))
            self.assertEqual(init_data["favorite_themes"], ["ocean", "space", "dino"])
            self.assertEqual(init_data["current_rank"], "Rookie Detective")

            # Log Case 1 with a missed logic_leap -> Rank becomes Bug Hunter
            subprocess.run(
                [
                    sys.executable, str(script), "log-case",
                    "--profile", str(prof), "--case-number", "1",
                    "--subject", "science", "--theme", "oceans",
                    "--flaws-caught", "factual_hallucination",
                    "--flaws-missed", "logic_leap",
                    "--taught-someone",
                    "--sidekick-pin", "alien_trainer",
                    "--trophy", "Caught the anglerfish solar-panel bug!",
                ],
                check=True,
                capture_output=True,
            )
            # Case 2 MUST be a spacing case (no immediate re-injection when diff == 1!)
            rec2 = json.loads(
                subprocess.run(
                    [sys.executable, str(script), "recommend-next", "--profile", str(prof)],
                    check=True, capture_output=True, text=True,
                ).stdout
            )
            self.assertEqual(rec2["next_case_number"], 2)
            self.assertIsNone(rec2["reinject_flaw_type"])
            self.assertEqual(rec2["current_rank"], "Bug Hunter")

            # Log Case 2 -> Case 3 now triggers spaced re-injection (diff == 2 >= 2)
            subprocess.run(
                [
                    sys.executable, str(script), "log-case",
                    "--profile", str(prof), "--case-number", "2",
                    "--subject", "math", "--theme", "space",
                    "--flaws-caught", "unit_math_error",
                ],
                check=True,
                capture_output=True,
            )
            rec3 = json.loads(
                subprocess.run(
                    [sys.executable, str(script), "recommend-next", "--profile", str(prof)],
                    check=True, capture_output=True, text=True,
                ).stdout
            )
            self.assertEqual(rec3["next_case_number"], 3)
            self.assertEqual(rec3["reinject_flaw_type"], "logic_leap")

            # Log Case 3 catching logic_leap -> Case 4 is interleaved Boss Mission & Rank is Fact Auditor
            subprocess.run(
                [
                    sys.executable, str(script), "log-case",
                    "--profile", str(prof), "--case-number", "3",
                    "--subject", "technology", "--theme", "space",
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
            self.assertEqual(rec4["current_rank"], "Fact Auditor")

            # Log Case 4 -> Case 5 triggers Zero-Error Wildcard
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

            # Fail Case 5 wildcard (--zero-error-missed) -> Case 6 must NOT fire back-to-back wildcard!
            subprocess.run(
                [
                    sys.executable, str(script), "log-case",
                    "--profile", str(prof), "--case-number", "5",
                    "--subject", "science", "--theme", "dino",
                    "--zero-error-missed",
                ],
                check=True,
                capture_output=True,
            )
            rec6 = json.loads(
                subprocess.run(
                    [sys.executable, str(script), "recommend-next", "--profile", str(prof)],
                    check=True, capture_output=True, text=True,
                ).stdout
            )
            self.assertEqual(rec6["next_case_number"], 6)
            self.assertFalse(rec6["zero_error_wildcard"])

            # Render Growth Map PDF -> must be strictly 1 page across 6-8, 9-11, and 12-14
            for band in ("6-8", "9-11", "12-14"):
                data = json.loads(prof.read_text(encoding="utf-8"))
                data["age_band"] = band
                prof.write_text(json.dumps(data), encoding="utf-8")
                gm_pdf = Path(tmpdir) / f"growth_map_{band}.pdf"
                subprocess.run(
                    [sys.executable, str(script), "render-growth-map", "--profile", str(prof), "--output", str(gm_pdf)],
                    check=True,
                    capture_output=True,
                )
                self.assertEqual(count_pdf_pages(gm_pdf), 1, f"Growth Map ({band}) PDF must be exactly 1 page")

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
            self.assertIn(f"name: {name}", doc)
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

    def test_no_em_dashes_or_workstation_hardware_mentions(self) -> None:
        skip = {".git", ".agents", ".claude", ".cursor", "out", "output", "__pycache__"}
        binary_exts = {".png", ".jpg", ".jpeg", ".pdf", ".mp3", ".mp4", ".webp", ".pyc", ".ico"}
        em_dash_hits = []
        hw_hits = []
        for path in sorted(REPO_ROOT.rglob("*")):
            if any(part in skip for part in path.parts) or not path.is_file():
                continue
            if path.suffix.lower() in binary_exts:
                continue
            if path.resolve() == Path(__file__).resolve():
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if "\u2014" in text or "&mdash;" in text:
                em_dash_hits.append(str(path.relative_to(REPO_ROOT)))
            if "gb10" in text.lower():
                hw_hits.append(str(path.relative_to(REPO_ROOT)))
        self.assertEqual(em_dash_hits, [], f"Em-dashes found in: {em_dash_hits}")
        self.assertEqual(hw_hits, [], f"Workstation hardware mentions found in: {hw_hits}")


if __name__ == "__main__":
    unittest.main()
