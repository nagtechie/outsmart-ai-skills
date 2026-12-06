"""Shared visual design system for Outsmart AI Skills printables & HTML5 labs.

Centralizes color palettes, B&W-proof print tokens, dyslexia-friendly typography,
age-band ergonomics (6-8 primary, 9-11 standard, 12-14 upper Lab Journal),
vector iconography, detective rank medallions, and headless-Chrome PDF rendering.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

GRADE_PRESETS: Dict[str, Dict[str, object]] = {
    "primary": {
        "line_h": 34,
        "compact_h": 29,
        "primary_midline": True,
        "font_size": "10.4pt",
        "line_height": 1.48,
        "letter_spacing": "0.015em",
        "prompt_size": "9.8pt",
        "checkbox_px": 17,
        "card_radius": "12px",
        "pill_radius": "999px",
        "touch_min_px": 52,
    },
    "standard": {
        "line_h": 28,
        "compact_h": 23,
        "primary_midline": False,
        "font_size": "9.8pt",
        "line_height": 1.42,
        "letter_spacing": "0",
        "prompt_size": "9.2pt",
        "checkbox_px": 14,
        "card_radius": "10px",
        "pill_radius": "999px",
        "touch_min_px": 48,
    },
    "upper": {
        "line_h": 24,
        "compact_h": 20,
        "primary_midline": False,
        "font_size": "9.4pt",
        "line_height": 1.38,
        "letter_spacing": "0",
        "prompt_size": "9.0pt",
        "checkbox_px": 13,
        "card_radius": "6px",
        "pill_radius": "4px",
        "touch_min_px": 48,
    },
}

SUBJECT_ACCENTS: Dict[str, Dict[str, str]] = {
    "science": {"primary": "#0369a1", "bg": "#e0f2fe", "border": "#7dd3fc", "dark": "#0c4a6e"},
    "math": {"primary": "#4c1d95", "bg": "#ede9fe", "border": "#c4b5fd", "dark": "#3b0764"},
    "technology": {"primary": "#0f766e", "bg": "#ccfbf1", "border": "#5eead4", "dark": "#134e4a"},
    "communication": {"primary": "#be185d", "bg": "#fce7f3", "border": "#f9a8d4", "dark": "#831843"},
    "logic": {"primary": "#b45309", "bg": "#fef3c7", "border": "#fcd34d", "dark": "#78350f"},
    "systems": {"primary": "#15803d", "bg": "#dcfce7", "border": "#86efac", "dark": "#14532d"},
    "mixed": {"primary": "#6d28d9", "bg": "#f3f0ff", "border": "#c4b5fd", "dark": "#3b0764"},
}

CANONICAL_THEMES: Tuple[str, ...] = (
    "detective",
    "robot",
    "science",
    "math",
    "space",
    "ocean",
    "dino",
)

# Normalize legacy plural slugs & prevent student-facing wildcard badge spoilers.
THEME_ALIASES: Dict[str, str] = {
    "oceans": "ocean",
    "dinosaurs": "dino",
    "dinosaur": "dino",
    "robots": "robot",
    "rockets": "space",
    "rocket": "space",
    "wildcard": "detective",
}

BADGE_SVGS: Dict[str, str] = {
    "detective": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#3b0764"/>
      <circle cx="28" cy="28" r="13" fill="#e0f2fe" stroke="#fbbf24" stroke-width="3.5"/>
      <circle cx="24" cy="24" r="3" fill="#ffffff" opacity="0.85"/>
      <line x1="38" y1="38" x2="49" y2="49" stroke="#fbbf24" stroke-width="5.5" stroke-linecap="round"/>
      <circle cx="28" cy="28" r="5" fill="#4c1d95"/>
      <circle cx="29.5" cy="26.5" r="1.5" fill="#ffffff"/>
    </svg>""",
    "robot": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#0f766e"/>
      <line x1="32" y1="10" x2="32" y2="18" stroke="#fde047" stroke-width="3" stroke-linecap="round"/>
      <circle cx="32" cy="10" r="3.5" fill="#f97316" stroke="#134e4a" stroke-width="1"/>
      <rect x="16" y="18" width="32" height="28" rx="7" fill="#f0fdfa" stroke="#134e4a" stroke-width="2"/>
      <circle cx="25" cy="30" r="4" fill="#0ea5e9" stroke="#134e4a" stroke-width="1"/>
      <circle cx="39" cy="30" r="4" fill="#0ea5e9" stroke="#134e4a" stroke-width="1"/>
      <circle cx="26.2" cy="28.8" r="1.3" fill="#ffffff"/>
      <circle cx="40.2" cy="28.8" r="1.3" fill="#ffffff"/>
      <rect x="23" y="38" width="18" height="4" rx="2" fill="#134e4a"/>
      <rect x="11" y="27" width="5" height="10" rx="2" fill="#fbbf24" stroke="#134e4a" stroke-width="1"/>
      <rect x="48" y="27" width="5" height="10" rx="2" fill="#fbbf24" stroke="#134e4a" stroke-width="1"/>
    </svg>""",
    "science": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#0369a1"/>
      <path d="M26,14 L38,14 L38,24 L48,45 C49,47 47.5,50 45,50 L19,50 C16.5,50 15,47 16,45 L26,24 Z" fill="#ffffff" stroke="#0c4a6e" stroke-width="1.4"/>
      <path d="M22,37 L42,37 L46,46 C46.5,47.5 45.5,48.5 44,48.5 L20,48.5 C18.5,48.5 17.5,47.5 18,46 Z" fill="#38bdf8"/>
      <rect x="24" y="12" width="16" height="4" rx="2" fill="#fbbf24" stroke="#0c4a6e" stroke-width="1"/>
      <circle cx="29" cy="43" r="2.2" fill="#ffffff"/>
      <circle cx="36" cy="41" r="1.7" fill="#ffffff"/>
      <circle cx="33" cy="31" r="2" fill="#0369a1"/>
    </svg>""",
    "math": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#4c1d95"/>
      <rect x="15" y="15" width="15" height="15" rx="3" fill="#fde047" stroke="#3b0764" stroke-width="1"/>
      <rect x="34" y="15" width="15" height="15" rx="3" fill="#a78bfa" stroke="#3b0764" stroke-width="1"/>
      <rect x="15" y="34" width="15" height="15" rx="3" fill="#f9a8d4" stroke="#3b0764" stroke-width="1"/>
      <rect x="34" y="34" width="15" height="15" rx="3" fill="#6ee7b7" stroke="#3b0764" stroke-width="1"/>
      <text x="22.5" y="26.5" text-anchor="middle" font-size="13" font-weight="800" fill="#3b0764">+</text>
      <text x="41.5" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#ffffff">&minus;</text>
      <text x="22.5" y="45.5" text-anchor="middle" font-size="13" font-weight="800" fill="#831843">&times;</text>
      <text x="41.5" y="45.5" text-anchor="middle" font-size="13" font-weight="800" fill="#065f46">=</text>
    </svg>""",
    "space": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#1e1b4b"/>
      <circle cx="16" cy="20" r="1.6" fill="#fde047"/>
      <circle cx="48" cy="18" r="1.9" fill="#fde047"/>
      <circle cx="49" cy="44" r="1.3" fill="#ffffff"/>
      <path d="M32,12 C39,19 41,29 40,40 L24,40 C23,29 25,19 32,12 Z" fill="#ffffff" stroke="#0f172a" stroke-width="1.2"/>
      <path d="M32,12 C35.5,15.5 37.5,19 38.5,23 L25.5,23 C26.5,19 28.5,15.5 32,12 Z" fill="#ef4444"/>
      <polygon points="24,33 17,42 24,41" fill="#ef4444"/>
      <polygon points="40,33 47,42 40,41" fill="#ef4444"/>
      <circle cx="32" cy="30" r="4.5" fill="#38bdf8" stroke="#1e3a8a" stroke-width="1.6"/>
      <path d="M27,41 L32,52 L37,41 Z" fill="#f97316"/>
    </svg>""",
    "ocean": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#0369a1"/>
      <path d="M10,40 Q18,34 26,40 T42,40 T54,40 L54,54 L10,54 Z" fill="#38bdf8" stroke="#0c4a6e" stroke-width="1.2"/>
      <polygon points="42,28 52,20 52,36" fill="#f59e0b" stroke="#0c4a6e" stroke-width="1.4" stroke-linejoin="round"/>
      <ellipse cx="31" cy="28" rx="13" ry="8.2" fill="#fbbf24" stroke="#0c4a6e" stroke-width="1.4"/>
      <circle cx="24.5" cy="26.5" r="2.2" fill="#0f172a"/>
      <circle cx="25.1" cy="25.9" r="0.7" fill="#ffffff"/>
      <circle cx="14.5" cy="21" r="2.3" fill="#e0f2fe" stroke="#0c4a6e" stroke-width="0.9"/>
      <circle cx="18" cy="15" r="1.6" fill="#e0f2fe" stroke="#0c4a6e" stroke-width="0.9"/>
    </svg>""",
    "dino": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="#15803d"/>
      <polygon points="24,21 19,25 25,27" fill="#fde047" stroke="#14532d" stroke-width="1.4" stroke-linejoin="round"/>
      <polygon points="22,28 16,32 22,34" fill="#fde047" stroke="#14532d" stroke-width="1.4" stroke-linejoin="round"/>
      <path d="M22,49 L22,36 C22,25 28,18 37,18 C44,18 48,22 48,27 C48,31 44,33 39,33 L36,33 L36,49 Z" fill="#86efac" stroke="#14532d" stroke-width="1.5" stroke-linejoin="round"/>
      <path d="M40,29 Q43,31 46,29" fill="none" stroke="#14532d" stroke-width="1.4" stroke-linecap="round"/>
      <circle cx="39" cy="24" r="2.2" fill="#0f172a"/>
      <circle cx="39.7" cy="23.3" r="0.7" fill="#ffffff"/>
    </svg>""",
}

UI_ICONS_SVG: Dict[str, str] = {
    "stop_octagon": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <polygon points="7.5,2 16.5,2 22,7.5 22,16.5 16.5,22 7.5,22 2,16.5 2,7.5" fill="#b45309" stroke="#1f2937" stroke-width="1.8"/>
      <line x1="12" y1="7" x2="12" y2="13.5" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round"/>
      <circle cx="12" cy="17.2" r="1.4" fill="#ffffff"/>
    </svg>""",
    "robot_mini": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <line x1="12" y1="2.5" x2="12" y2="6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      <circle cx="12" cy="2.5" r="1.4" fill="currentColor"/>
      <rect x="4" y="6" width="16" height="14" rx="3.5" fill="#ffffff" stroke="currentColor" stroke-width="1.9"/>
      <circle cx="9.2" cy="12" r="1.6" fill="#0f172a"/>
      <circle cx="14.8" cy="12" r="1.6" fill="#0f172a"/>
      <line x1="8.5" y1="16.2" x2="15.5" y2="16.2" stroke="#0f172a" stroke-width="1.8" stroke-linecap="round"/>
    </svg>""",
    "magnifier": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="10.5" cy="10.5" r="6.5" fill="#ffffff" stroke="currentColor" stroke-width="2.1"/>
      <line x1="15.5" y1="15.5" x2="21" y2="21" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/>
      <circle cx="10.5" cy="10.5" r="2.2" fill="currentColor"/>
    </svg>""",
    "warning_triangle": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M12 3L22 20H2L12 3Z" fill="#fef2f2" stroke="#991b1b" stroke-width="2" stroke-linejoin="round"/>
      <line x1="12" y1="9.2" x2="12" y2="14.2" stroke="#991b1b" stroke-width="2.2" stroke-linecap="round"/>
      <circle cx="12" cy="17.2" r="1.2" fill="#991b1b"/>
    </svg>""",
    "lock": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <rect x="5" y="10.5" width="14" height="10.5" rx="2.5" fill="#ffffff" stroke="currentColor" stroke-width="2"/>
      <path d="M8 10.5V7.5C8 5.3 9.8 3.5 12 3.5C14.2 3.5 16 5.3 16 7.5V10.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      <circle cx="12" cy="15.5" r="1.4" fill="currentColor"/>
    </svg>""",
    "check_circle": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="12" cy="12" r="9.5" fill="#15803d" stroke="#14532d" stroke-width="1.6"/>
      <path d="M7.5 12.2L10.6 15.3L16.8 9" stroke="#ffffff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "flag_bug": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <line x1="5" y1="3" x2="5" y2="21" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M5 4H19L16 9L19 14H5V4Z" fill="#dc2626" stroke="#7f1d1d" stroke-width="1.6" stroke-linejoin="round"/>
    </svg>""",
    "shield_check": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M12 2.5L20 5.5V11.5C20 16.5 16.5 20 12 21.8C7.5 20 4 16.5 4 11.5V5.5L12 2.5Z" fill="#dcfce7" stroke="#14532d" stroke-width="2" stroke-linejoin="round"/>
      <path d="M8.2 12L10.9 14.7L16.2 9.4" stroke="#14532d" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "fold_scissors": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="6.5" cy="7.5" r="2.6" stroke="currentColor" stroke-width="1.8"/>
      <circle cx="6.5" cy="16.5" r="2.6" stroke="currentColor" stroke-width="1.8"/>
      <line x1="8.7" y1="8.9" x2="20" y2="16" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
      <line x1="8.7" y1="15.1" x2="20" y2="8" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
    </svg>""",
    "star_outline": """<svg class="ui-icon star-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <polygon points="12,2.4 14.9,8.4 21.5,9.3 16.7,13.9 17.9,20.5 12,17.3 6.1,20.5 7.3,13.9 2.5,9.3 9.1,8.4" fill="#ffffff" stroke="#1f2937" stroke-width="1.9" stroke-linejoin="round"/>
    </svg>""",
    "star_filled": """<svg class="ui-icon star-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <polygon points="12,2.4 14.9,8.4 21.5,9.3 16.7,13.9 17.9,20.5 12,17.3 6.1,20.5 7.3,13.9 2.5,9.3 9.1,8.4" fill="#f59e0b" stroke="#78350f" stroke-width="1.8" stroke-linejoin="round"/>
    </svg>""",
    "trophy": """<svg class="ui-icon" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <path d="M7 4H17V10C17 12.8 14.8 15 12 15C9.2 15 7 12.8 7 10V4Z" fill="#fde047" stroke="#78350f" stroke-width="1.8"/>
      <path d="M7 6H4.2C4.2 9.2 5.4 10.8 7 11" stroke="#78350f" stroke-width="1.8" stroke-linecap="round"/>
      <path d="M17 6H19.8C19.8 9.2 18.6 10.8 17 11" stroke="#78350f" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="12" y1="15" x2="12" y2="19" stroke="#78350f" stroke-width="2"/>
      <rect x="7.5" y="19" width="9" height="2.4" rx="1" fill="#78350f"/>
    </svg>""",
}

RANK_BADGE_SVGS: Dict[str, str] = {
    "Bug Hunter": """<svg class="rank-svg" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="18" cy="18" r="16" fill="#ede9fe" stroke="#3b0764" stroke-width="2"/>
      <circle cx="16" cy="16" r="6.8" fill="#ffffff" stroke="#3b0764" stroke-width="2"/>
      <line x1="21.2" y1="21.2" x2="27" y2="27" stroke="#3b0764" stroke-width="3" stroke-linecap="round"/>
      <ellipse cx="16" cy="16.5" rx="2.6" ry="3.4" fill="#4c1d95"/>
      <circle cx="16" cy="12.5" r="1.4" fill="#1f2937"/>
    </svg>""",
    "Fact Auditor": """<svg class="rank-svg" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="18" cy="18" r="16" fill="#e0f2fe" stroke="#0c4a6e" stroke-width="2"/>
      <rect x="11" y="9" width="14" height="18" rx="2" fill="#ffffff" stroke="#0c4a6e" stroke-width="1.9"/>
      <rect x="14.5" y="7" width="7" height="3.5" rx="1" fill="#0369a1"/>
      <path d="M14 19L16.8 21.8L22.5 15.5" fill="none" stroke="#15803d" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>""",
    "Prompt Whisperer": """<svg class="rank-svg" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="18" cy="18" r="16" fill="#ccfbf1" stroke="#134e4a" stroke-width="2"/>
      <path d="M9 12.5C9 10.6 10.6 9 12.5 9H23.5C25.4 9 27 10.6 27 12.5V20C27 21.9 25.4 23.5 23.5 23.5H16L11 27.5V23.5H12.5C10.6 23.5 9 21.9 9 20V12.5Z" fill="#ffffff" stroke="#134e4a" stroke-width="1.9" stroke-linejoin="round"/>
      <polygon points="18,12 19.3,15 22.5,15.5 20.1,17.6 20.8,20.8 18,19.1 15.2,20.8 15.9,17.6 13.5,15.5 16.7,15" fill="#0f766e"/>
    </svg>""",
    "Myth Buster": """<svg class="rank-svg" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="18" cy="18" r="16" fill="#fef3c7" stroke="#78350f" stroke-width="2"/>
      <path d="M18 7L26.5 10.5V17.5C26.5 22.8 22.8 26.8 18 29C13.2 26.8 9.5 22.8 9.5 17.5V10.5L18 7Z" fill="#ffffff" stroke="#78350f" stroke-width="2" stroke-linejoin="round"/>
      <polygon points="19,11.5 14,19 18,19 16.8,25.2 22.2,17 18.2,17" fill="#b45309"/>
    </svg>""",
    "Bot Boss": """<svg class="rank-svg" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="18" cy="18" r="16" fill="#3b0764" stroke="#1f2937" stroke-width="2"/>
      <polygon points="9.5,14.5 13,18.5 18,10.5 23,18.5 26.5,14.5 25,24.5 11,24.5" fill="#fde047" stroke="#ffffff" stroke-width="1.3" stroke-linejoin="round"/>
      <rect x="13" y="21" width="10" height="2.4" rx="1" fill="#3b0764"/>
    </svg>""",
}

SIDEKICK_PINS: List[Tuple[str, str, str]] = [
    ("alien_trainer", "Alien Trainer", "Zorp-9"),
    ("bug_squasher", "Bug Squasher", "Spec-Bot"),
    ("clue_master", "Clue Master", "Inspector Clue"),
    ("counter_puncher", "Counter Puncher", "Captain Counter"),
]

SIDEKICK_PIN_SVGS: Dict[str, str] = {
    "alien_trainer": """<svg class="pin-svg" viewBox="0 0 28 28" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="14" cy="14" r="12.5" fill="#dcfce7" stroke="#14532d" stroke-width="1.8"/>
      <ellipse cx="14" cy="16" rx="8.5" ry="3.5" fill="#15803d" stroke="#14532d" stroke-width="1.3"/>
      <path d="M9.5 14.5C9.5 11.2 11.5 9 14 9C16.5 9 18.5 11.2 18.5 14.5" fill="#ffffff" stroke="#14532d" stroke-width="1.4"/>
      <circle cx="10.5" cy="16" r="1" fill="#fde047"/>
      <circle cx="14" cy="16.4" r="1" fill="#fde047"/>
      <circle cx="17.5" cy="16" r="1" fill="#fde047"/>
    </svg>""",
    "bug_squasher": """<svg class="pin-svg" viewBox="0 0 28 28" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="14" cy="14" r="12.5" fill="#ccfbf1" stroke="#134e4a" stroke-width="1.8"/>
      <rect x="8" y="9" width="12" height="10" rx="2.5" fill="#ffffff" stroke="#134e4a" stroke-width="1.6"/>
      <circle cx="11.8" cy="13.5" r="1.3" fill="#0f766e"/>
      <circle cx="16.2" cy="13.5" r="1.3" fill="#0f766e"/>
      <line x1="11" y1="16.8" x2="17" y2="16.8" stroke="#134e4a" stroke-width="1.5" stroke-linecap="round"/>
      <line x1="14" y1="5.5" x2="14" y2="9" stroke="#134e4a" stroke-width="1.6" stroke-linecap="round"/>
    </svg>""",
    "clue_master": """<svg class="pin-svg" viewBox="0 0 28 28" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="14" cy="14" r="12.5" fill="#fef3c7" stroke="#78350f" stroke-width="1.8"/>
      <circle cx="12.5" cy="12.5" r="5" fill="#ffffff" stroke="#78350f" stroke-width="1.8"/>
      <line x1="16.2" y1="16.2" x2="20.8" y2="20.8" stroke="#78350f" stroke-width="2.4" stroke-linecap="round"/>
    </svg>""",
    "counter_puncher": """<svg class="pin-svg" viewBox="0 0 28 28" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="14" cy="14" r="12.5" fill="#fce7f3" stroke="#831843" stroke-width="1.8"/>
      <line x1="14" y1="7" x2="14" y2="20" stroke="#831843" stroke-width="1.9" stroke-linecap="round"/>
      <line x1="8" y1="11" x2="20" y2="11" stroke="#831843" stroke-width="1.9" stroke-linecap="round"/>
      <path d="M6.5 15.5L8.5 11L10.5 15.5Z" fill="#ffffff" stroke="#831843" stroke-width="1.3"/>
      <path d="M17.5 15.5L19.5 11L21.5 15.5Z" fill="#ffffff" stroke="#831843" stroke-width="1.3"/>
      <line x1="10.5" y1="20" x2="17.5" y2="20" stroke="#831843" stroke-width="2" stroke-linecap="round"/>
    </svg>""",
}

# Unified 1:1 with kids-growth-coach `compute_rank()` (0-case profiles start as "Rookie Detective").
RANK_LADDER: List[Tuple[str, str]] = [
    ("Bug Hunter", "Complete your 1st mission"),
    ("Fact Auditor", "Finish 3 missions & catch 3 flaws"),
    ("Prompt Whisperer", "Finish 5 missions & catch 6 flaws"),
    ("Myth Buster", "Pass a Zero-Error Wildcard & 6 missions"),
    ("Bot Boss", "Finish 8 missions, 1 Boss Mission & teach 2×"),
]


def normalize_theme(theme: str) -> str:
    """Resolve plural/legacy theme aliases to a canonical singular badge slug."""
    cleaned = (theme or "").strip().lower()
    cleaned = THEME_ALIASES.get(cleaned, cleaned)
    return cleaned if cleaned in BADGE_SVGS else "detective"


def get_badge_svg(theme: str, size_class: str = "theme-badge") -> str:
    """Return the normalized vector badge SVG for a theme slug."""
    svg = BADGE_SVGS[normalize_theme(theme)]
    if size_class != "theme-badge":
        return svg.replace('class="theme-badge"', f'class="{size_class}"', 1)
    return svg


def lines_html(count: int, primary_midline: bool = False, compact: bool = False) -> str:
    cls = "write-line primary-line" if primary_midline else "write-line"
    if compact:
        cls += " compact-line"
    return "".join(f'<div class="{cls}"></div>' for _ in range(max(0, count)))


def find_chrome_binary() -> str:
    """Locate a Chrome/Chromium/Edge/Brave binary across Linux, macOS, and Windows."""
    env_bin = os.environ.get("CHROME_BIN", "").strip()
    if env_bin:
        resolved = shutil.which(env_bin) or (env_bin if os.path.isfile(env_bin) else None)
        if resolved:
            return resolved

    for candidate in (
        "google-chrome",
        "google-chrome-stable",
        "chromium",
        "chromium-browser",
        "chrome",
        "brave-browser",
        "microsoft-edge",
        "msedge",
    ):
        found = shutil.which(candidate)
        if found:
            return found

    platform_paths = [
        # macOS standard application bundles
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        # Windows standard install paths
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    local_app_data = os.environ.get("LOCALAPPDATA", "")
    if local_app_data:
        platform_paths.append(os.path.join(local_app_data, "Google", "Chrome", "Application", "chrome.exe"))

    for path in platform_paths:
        if os.path.isfile(path):
            return path

    raise RuntimeError(
        "No Chrome/Chromium binary found for PDF rendering. "
        "Install Google Chrome or Chromium, or set CHROME_BIN=/path/to/chrome."
    )


def render_html_to_pdf(html_content: str, pdf_path: str) -> None:
    """Render an HTML document to a print-ready US Letter PDF using headless Chrome."""
    os.makedirs(os.path.dirname(os.path.abspath(pdf_path)), exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_content)
        tmp_html = tmp.name
    try:
        chrome_bin = find_chrome_binary()
        subprocess.run(
            [
                chrome_bin,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                Path(tmp_html).resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)


def base_print_css(grade_style: str = "standard", accent: Dict[str, str] | None = None) -> str:
    """Common US Letter print CSS: B&W-proof, dyslexia-friendly, and age-band calibrated."""
    preset = GRADE_PRESETS.get(grade_style, GRADE_PRESETS["standard"])
    acc = accent or SUBJECT_ACCENTS["mixed"]
    upper_css = ""
    if grade_style == "upper":
        upper_css = f"""
  .header {{
    background: #f8fafc;
    border: 2px solid #0f172a;
    border-left: 6px solid {acc["primary"]};
    border-radius: 6px;
    padding: 8px 13px;
  }}
  .theme-badge {{
    width: 38px;
    height: 38px;
  }}
  .title {{
    font-size: 14.5pt;
    letter-spacing: 0.4px;
    color: #0f172a;
  }}
  .subtitle, .card-tag, .mono-meta {{
    font-family: "DejaVu Sans Mono", "Liberation Mono", Consolas, monospace;
    letter-spacing: 0.5px;
  }}
  .card {{
    border: 1.5px solid #334155;
    border-radius: 6px;
  }}
  .step-badge {{
    border-radius: 4px;
  }}
  .checkbox-box {{
    border-radius: 2px;
  }}
"""
    return f"""
  :root {{
    --accent-primary: {acc["primary"]};
    --accent-bg: {acc["bg"]};
    --accent-border: {acc["border"]};
    --accent-dark: {acc["dark"]};
    --card-radius: {preset["card_radius"]};
    --pill-radius: {preset["pill_radius"]};
    --checkbox-px: {preset["checkbox_px"]}px;
    --ink-body: #1e293b;
    --ink-muted: #475569;
  }}
  @page {{
    size: letter portrait;
    margin: 0.44in 0.48in;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    font-family: "DejaVu Sans", "Liberation Sans", "Segoe UI", Arial, sans-serif;
    color: var(--ink-body);
    margin: 0;
    padding: 0;
    font-size: {preset["font_size"]};
    line-height: {preset["line_height"]};
    letter-spacing: {preset["letter_spacing"]};
  }}
  .nowrap {{
    white-space: nowrap;
  }}
  .ui-icon {{
    width: 15px;
    height: 15px;
    vertical-align: -2.5px;
    flex-shrink: 0;
    display: inline-block;
  }}
  .page {{
    width: 100%;
    page-break-after: always;
  }}
  .page:last-child {{
    page-break-after: auto;
  }}
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: {acc["bg"]};
    border: 2.2px solid {acc["primary"]};
    border-radius: {preset["card_radius"]};
    padding: 9px 14px;
    margin-bottom: 8px;
  }}
  .header-left {{
    display: flex;
    align-items: center;
    gap: 11px;
  }}
  .theme-badge {{
    width: 44px;
    height: 44px;
    flex-shrink: 0;
  }}
  .title {{
    font-size: 15pt;
    font-weight: 800;
    color: {acc["dark"]};
    letter-spacing: 0.25px;
    margin: 0;
    line-height: 1.12;
  }}
  .subtitle {{
    font-size: 9pt;
    color: {acc["primary"]};
    margin: 3px 0 0 0;
    font-weight: 700;
  }}
  .header-meta {{
    text-align: right;
    font-size: 8.8pt;
    color: #334155;
    line-height: 1.75;
    min-width: 182px;
    flex-shrink: 0;
  }}
  .meta-blank {{
    display: inline-block;
    border-bottom: 1.4px solid {acc["primary"]};
    width: 114px;
    height: 11px;
  }}
  .meta-blank.short {{
    width: 84px;
  }}
  .card {{
    border: 1.6px solid #475569;
    border-radius: {preset["card_radius"]};
    margin-bottom: 8px;
    overflow: hidden;
    background: #ffffff;
  }}
  .card.predict-card {{
    border: 2.2px dashed #1f2937;
    border-left: 5.5px solid #b45309;
  }}
  .card.ai-card {{
    border: 1.8px solid #1e293b;
  }}
  .card-header {{
    background: {acc["bg"]};
    border-bottom: 1.4px solid {acc["border"]};
    padding: 5px 11px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }}
  .card-header.amber {{ background: #fffbeb; border-bottom: 1.6px solid #b45309; }}
  .card-header.teal {{ background: #e0f2fe; border-bottom-color: #7dd3fc; }}
  .card-header.coral {{ background: #ffedd5; border-bottom-color: #fdba74; }}
  .card-header.green {{ background: #dcfce7; border-bottom-color: #86efac; }}
  .card-header.pink {{ background: #fce7f3; border-bottom-color: #f9a8d4; }}
  .card-header.slate {{ background: #f1f5f9; border-bottom-color: #94a3b8; }}
  .card-header.ai-header {{
    background: #1e293b;
    color: #ffffff;
    border-bottom: 2px solid #0f172a;
  }}
  .card-header.ai-header .card-title,
  .card-header.ai-header .card-tag {{
    color: #ffffff;
  }}
  .card-title {{
    font-size: 9.8pt;
    font-weight: 800;
    color: #0f172a;
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .step-badge {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    background: {acc["primary"]};
    color: #ffffff;
    font-size: 8.8pt;
    font-weight: 800;
    flex-shrink: 0;
  }}
  .step-badge.amber {{ background: #b45309; }}
  .step-badge.slate {{ background: #334155; }}
  .step-badge.coral {{ background: #c2410c; }}
  .step-badge.teal {{ background: #0369a1; }}
  .step-badge.green {{ background: #15803d; }}
  .step-badge.dark {{ background: #0f172a; border: 1.2px solid #ffffff; }}
  .card-tag {{
    font-size: 7.6pt;
    font-weight: 700;
    color: #334155;
    text-transform: uppercase;
    letter-spacing: 0.35px;
    white-space: nowrap;
  }}
  .card-body {{
    padding: 7px 12px 9px 12px;
  }}
  .prompt {{
    font-size: {preset["prompt_size"]};
    color: #1e293b;
    font-style: normal;
    line-height: {preset["line_height"]};
    margin: 0 0 6px 0;
    padding: 2px 0 2px 8px;
    border-left: 3px solid {acc["primary"]};
    text-align: left;
  }}
  .anti-peek-divider {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 7px;
    margin: 6px 0 8px 0;
    padding: 4px 10px;
    border-top: 1.8px dashed #1f2937;
    border-bottom: 1.8px dashed #1f2937;
    background: #f8fafc;
    font-size: 7.7pt;
    font-weight: 800;
    color: #0f172a;
    letter-spacing: 0.4px;
    text-transform: uppercase;
  }}
  .callout-safety {{
    display: flex;
    align-items: flex-start;
    gap: 7px;
    border: 1.5px solid #991b1b;
    border-left: 4.5px solid #991b1b;
    background: #fef2f2;
    color: #7f1d1d;
    padding: 5px 8px;
    border-radius: 6px;
    font-size: 8.6pt;
    font-weight: 700;
    margin-top: 5px;
    line-height: 1.38;
  }}
  .checkbox-box {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: {preset["checkbox_px"]}px;
    height: {preset["checkbox_px"]}px;
    border: 1.7px solid #1f2937;
    border-radius: 3px;
    flex-shrink: 0;
    background: #ffffff;
    font-size: 9pt;
    font-weight: 900;
    line-height: 1;
  }}
  .checkbox-box.checked {{
    background: #1f2937;
    color: #ffffff;
  }}
  .sig-row {{
    display: flex;
    gap: 14px;
    margin-top: 8px;
    font-size: 8.5pt;
    font-weight: 700;
    color: #334155;
  }}
  .sig-field {{
    flex: 1;
    display: flex;
    align-items: flex-end;
    gap: 6px;
  }}
  .sig-line {{
    flex: 1;
    border-bottom: 1.3px solid #64748b;
    height: 16px;
  }}
  .dot-grid-box {{
    border: 1.3px solid #64748b;
    border-radius: 6px;
    background-color: #ffffff;
    background-image: radial-gradient(#94a3b8 0.9px, transparent 0.9px);
    background-size: 12px 12px;
    padding: 5px 8px;
    min-height: 98px;
  }}
  .sketch-box {{
    border: 1.5px dashed #475569;
    border-radius: 8px;
    background: #ffffff;
    min-height: 94px;
    padding: 5px 8px;
  }}
  .box-micro-label {{
    font-size: 7.4pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.35px;
    color: #475569;
    margin: 0 0 3px 0;
  }}
  .choice-pill-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin: 6px 0 8px 0;
  }}
  .choice-pill {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    border: 1.6px solid #334155;
    border-radius: {preset["pill_radius"]};
    padding: 4px 11px;
    font-weight: 700;
    font-size: 9.4pt;
    color: #0f172a;
    background: #ffffff;
  }}
  .confidence-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-top: 7px;
    padding-top: 6px;
    border-top: 1px dashed #94a3b8;
    font-size: 8.2pt;
    font-weight: 700;
    color: #1e293b;
  }}
  .conf-cells {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }}
  .conf-cell {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 19px;
    height: 19px;
    border: 1.3px solid #334155;
    border-radius: 3px;
    background: #ffffff;
    font-size: 7.8pt;
    font-weight: 800;
    color: #0f172a;
  }}
  .write-line {{
    border-bottom: 1.3px solid #6b7280;
    height: {preset["line_h"]}px;
    width: 100%;
    position: relative;
  }}
  .write-line.compact-line {{
    height: {preset["compact_h"]}px;
  }}
  .primary-line::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    top: 52%;
    border-bottom: 1.1px dashed #9ca3af;
  }}
  .footer {{
    margin-top: 5px;
    text-align: center;
    font-size: 7.8pt;
    color: #475569;
  }}
{upper_css}
"""


def base_web_tokens_css(age_band: str = "9-11", accent: Dict[str, str] | None = None) -> str:
    """Shared CSS custom properties for offline HTML5 Interactive Labs."""
    style_key = "primary" if age_band == "6-8" else ("upper" if age_band == "12-14" else "standard")
    preset = GRADE_PRESETS[style_key]
    acc = accent or SUBJECT_ACCENTS["mixed"]
    return f"""
  :root {{
    --primary: {acc["primary"]};
    --primary-dark: {acc["dark"]};
    --bg-soft: {acc["bg"]};
    --border-accent: {acc["border"]};
    --card-radius: {preset["card_radius"]};
    --pill-radius: {preset["pill_radius"]};
    --touch-min: {preset["touch_min_px"]}px;
    --body-lh: {preset["line_height"]};
    --body-tracking: {preset["letter_spacing"]};
    --ink: #0f172a;
    --muted: #475569;
  }}
"""
