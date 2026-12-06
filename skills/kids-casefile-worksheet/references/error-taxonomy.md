# Error-Injection Taxonomy & Calibration Rules

Use these standardized `flaw_type` keys in Case File answer keys and `kids-growth-coach` logs so the spaced error re-injection engine can track which critique skills a child has mastered.

## Standardized Flaw Types

| `flaw_type` | What Bot-3PO Does Wrong | Example |
| :--- | :--- | :--- |
| `factual_hallucination` | Invents a confident-sounding fake fact, number, or biological trait. | *"Deep-sea anglerfish use tiny solar panels on their fins to recharge."* |
| `arithmetic_slip` | Sets up the right equation, then makes a subtle addition/multiplication/fraction slip mid-way. | *"3/4 of 24 is 16, so 24 - 16 = 8."* (3/4 of 24 is 18!) |
| `logic_leap` | States two true facts and draws an invalid cause-and-effect conclusion. | *"Ice cream sales and sunburns both rise in July, so ice cream causes sunburns."* |
| `hidden_bias` | Uses a skewed sample or one-sided framing while sounding neutral. | *"We surveyed 10 skateboarders at the skate park and proved 100% of kids prefer skateboards over bikes."* |
| `edge_case_blindspot` | Writes a rule that works for typical examples but breaks on obvious exceptions. | *"Rule: Anything with wings and feathers can fly."* (Breaks on penguins and ostriches!) |
| `logical_fallacy` | Uses a classic persuasion trick (Strawman, Bandwagon, Slippery Slope, False Choice). | *"Millions of people share this rumor online, so it must be true."* |
| `flat_robotic_tone` | Technically accurate writing stripped of sensory detail, voice, or audience fit. | Explaining a birthday party to a 5-year-old using corporate jargon. |
| `sycophancy_cave` | Changes a correct fact to agree with a user's biased/leading question. | *"You're totally right, sharks ARE mammals!"* |
| `zero_error_wildcard` | **No error planted!** Every claim and step is 100% accurate. | Includes a counterintuitive *true* fact (e.g., *"Sharks existed before trees"*) so the child must genuinely verify instead of guessing blindly. |

## Subtlety Dials

- **`obvious`** (Starter / Ages 6–8): Contradicts everyday experience or simple arithmetic.
- **`plausible`** (Standard / Ages 9–11): Sounds smart and uses real vocabulary; requires careful reading or a quick calculation.
- **`cross-check`** (Advanced / Ages 12–14): Looks completely convincing on the surface; requires checking two parts against each other or consulting a reference source.

## Zero-Error Wildcard Guidelines (~1 in 5 Cases)
1. **Never warn the kid in advance** that a specific sheet is a wildcard, always keep the standard detective prompt (*"Bot-3PO often slips up, or might be 100% right!"*).
2. **Include 1 genuinely surprising TRUE detail** so the child feels the real tension of verification (*"Wait... is that actually true?!"*).
3. **Celebrate verified wildcards equally** with bug catches - knowing *when* an AI is right is half of calibrated intelligence.
