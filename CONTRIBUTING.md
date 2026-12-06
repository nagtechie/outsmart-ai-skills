# Contributing to Kids AI Skill Suite

Thank you for helping kids build real curiosity, scientific skepticism, and critical AI literacy!

You do **not** need to know how to code to contribute here. Some of the most valuable contributions come from **teachers, homeschoolers, tutors, and parents** sharing classroom-tested mysteries, misconceptions, and hands-on living-room experiments.

---

## Path 1: Teachers & Parents — Share a Case File Idea (No Coding Needed, ~5 Minutes)

Have a great science myth, tricky math trap, logic puzzle, or real-world misconception your kids fell for?

1. Go to the **Issues** tab and click **New Issue**.
2. Choose **🕵️ Submit a Case File Idea (Teachers & Parents — No Code Needed)**.
3. Fill out the guided form:
   - **Age band** (`6-8`, `9-11`, or `12-14`) and **subject** (`science`, `math`, `technology`, `communication`, `logic`, or `systems`)
   - **Predict-First question** (what the child guesses *before* reading the AI report)
   - **Bot-3PO's 4–5 sentence report** (with 1–2 subtle, plausible mistakes — **or 0 mistakes** if you're submitting a *Zero-Error Wildcard*!)
   - **The real fix & why it fools kids** (for the 1-page Parent/Teacher Answer Key)
   - **Optional:** Standards tags (`NGSS`, `CCSS`, `CSTA`, `AI4K12`) and a 5-minute kitchen/classroom reality test!
4. Click **Submit new issue**.

A maintainer (or community contributor) will convert approved submissions into a validated Case File JSON, run the readability & print layout checks, and credit you by name or handle!

> **Classroom Privacy Reminder:** Never include real student names, student handwriting photos with names visible, school email addresses, or personal data in any issue or attachment.

---

## Path 2: Developers & Technical Parents — Submit a Pull Request

You can contribute new Case File JSON examples, interactive HTML5 lab configs, readability/layout fixes, or skill improvements.

### 1. Case File Quality & Safety Checklist (Non-Negotiable)

Every Case File in `skills/kids-casefile-worksheet/examples/` must satisfy all six rules:

1. **Predict → Reveal → Reconcile:** `predict_first_prompt` asks the child to commit to a guess or strategy *before* reading Bot-3PO's report.
2. **Age-Band Flesch-Kincaid Readability Gate** (enforced by `shared/readability.py`):
   | Age Band | Target Flesch-Kincaid Grade | Print Style |
   | :--- | :--- | :--- |
   | `6-8` | `0.0 – 2.8` | Primary dotted lines |
   | `9-11` | `2.8 – 6.0` | Standard lined workbench |
   | `12-14` | `5.5 – 9.0` | Compact analytical workbench |
3. **3-Tier Upside-Down Hints (`hints`):** Exactly 3 progressive hints:
   - **Hint 1 (Nudge):** Points attention to a clue without giving it away.
   - **Hint 2 (Analogy):** Everyday comparison to unlock intuition.
   - **Hint 3 (First Step):** Concrete first verification move (still lets the kid finish the proof).
4. **Calibration (~1 in 5 Zero-Error Wildcards):**
   - For standard bug-hunt cases: set `"zero_error_wildcard": false` and list each planted bug under `answer_key.planted_flaws`.
   - For Zero-Error Wildcard cases: set `"zero_error_wildcard": true`, `"difficulty": {"error_count": 0, ...}`, `"answer_key": {"is_zero_error": true, "planted_flaws": [], "verification_notes": [...]}` — and **never spoil** on Page 1 or Page 2 that Bot-3PO is 100% right!
5. **60-Second Parent Defense + Screen-to-World Bonus:** Every case ends with an out-loud explanation check and a short off-screen reality test.
6. **Zero PII & Transparent AI:** No real child names, external tracking URLs, or AI personas pretending to be human friends.

### 2. Reference Examples

Start by copying one of our validated templates:
- **Standard Bug-Hunt Case:** `skills/kids-casefile-worksheet/examples/case01_science_oceans.json`
- **Zero-Error Wildcard Case:** `skills/kids-casefile-worksheet/examples/case02_math_zero_error.json`

### 3. Validate Locally Before Opening a PR

```bash
# 1. Validate your Case File JSON & enforce Flesch-Kincaid readability band
python3 skills/kids-casefile-worksheet/scripts/generate_casefile.py \
  --config skills/kids-casefile-worksheet/examples/your_new_case.json \
  --check-only --strict-readability

# 2. (Optional) Render the 2-page PDF + 1-page Parent Key to visually inspect in B&W and color
python3 skills/kids-casefile-worksheet/scripts/generate_casefile.py \
  --config skills/kids-casefile-worksheet/examples/your_new_case.json \
  --output output/test_case.pdf \
  --key-output output/test_key.pdf

# 3. Run the full automated test suite
python3 -m unittest discover -s tests -v
```

### 4. Other Great Ways to Contribute

- **Classroom & Print QA:** Print a Case File in black-and-white on a home or school copier and report any contrast, margin, or line-spacing issues via our **Bug Report** issue form.
- **Standards Alignment:** Help map existing or new Case Files to `NGSS`, `CCSS`, `CSTA`, or `AI4K12` standards.
- **Unplugged AI Games (Ages 6–8):** Submit 10-minute screen-free living-room or classroom games to `skills/kids-growth-coach/references/unplugged-games.md`.
- **Interactive Lab Scenarios:** Add new offline mini-game configs to `skills/kids-interactive-lab/examples/` (`trap_yes_bot`, `trick_classifier`, `spot_the_bug`, or `fermi_duel`).

---

## Licensing of Contributions

By submitting a contribution (code, skill specification, or community Case File) to this repository, you agree that your contribution will be licensed under the repository's **[MIT License](./LICENSE)**. See [LICENSING.md](./LICENSING.md) for details on open-source vs. reserved brand/commercial boundaries.
