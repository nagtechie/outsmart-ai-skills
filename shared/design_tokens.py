"""Shared visual design system for Kids AI Skill Suite printables.

Inherits the clean pastel-card aesthetic, SVG badges, handwriting line presets,
and headless-Chrome PDF renderer from kids-story-outline-worksheet.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from typing import Dict

GRADE_PRESETS: Dict[str, Dict[str, object]] = {
    "primary": {
        "line_h": 32,
        "compact_h": 27,
        "primary_midline": True,
        "font_size": "10.3pt",
    },
    "standard": {
        "line_h": 26,
        "compact_h": 22,
        "primary_midline": False,
        "font_size": "9.8pt",
    },
    "upper": {
        "line_h": 22,
        "compact_h": 19,
        "primary_midline": False,
        "font_size": "9.4pt",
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

BADGE_SVGS: Dict[str, str] = {
    "detective": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#3b0764"/>
      <circle cx="28" cy="28" r="13" fill="#e0f2fe" stroke="#fbbf24" stroke-width="3.5"/>
      <circle cx="24" cy="24" r="3" fill="#ffffff" opacity="0.8"/>
      <line x1="38" y1="38" x2="49" y2="49" stroke="#fbbf24" stroke-width="5.5" stroke-linecap="round"/>
      <circle cx="28" cy="28" r="5" fill="#4c1d95"/>
      <circle cx="29.5" cy="26.5" r="1.5" fill="#ffffff"/>
    </svg>""",
    "robot": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#0f766e"/>
      <line x1="32" y1="10" x2="32" y2="18" stroke="#fde047" stroke-width="3" stroke-linecap="round"/>
      <circle cx="32" cy="10" r="3.5" fill="#f97316"/>
      <rect x="16" y="18" width="32" height="28" rx="7" fill="#f0fdfa" stroke="#134e4a" stroke-width="2"/>
      <circle cx="25" cy="30" r="4" fill="#0ea5e9"/>
      <circle cx="39" cy="30" r="4" fill="#0ea5e9"/>
      <circle cx="26.2" cy="28.8" r="1.3" fill="#ffffff"/>
      <circle cx="40.2" cy="28.8" r="1.3" fill="#ffffff"/>
      <rect x="23" y="38" width="18" height="4" rx="2" fill="#134e4a"/>
      <rect x="11" y="27" width="5" height="10" rx="2" fill="#fbbf24"/>
      <rect x="48" y="27" width="5" height="10" rx="2" fill="#fbbf24"/>
    </svg>""",
    "science": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#0369a1"/>
      <path d="M26,14 L38,14 L38,24 L48,45 C49,47 47.5,50 45,50 L19,50 C16.5,50 15,47 16,45 L26,24 Z" fill="#ffffff"/>
      <path d="M22,37 L42,37 L46,46 C46.5,47.5 45.5,48.5 44,48.5 L20,48.5 C18.5,48.5 17.5,47.5 18,46 Z" fill="#38bdf8"/>
      <rect x="24" y="12" width="16" height="4" rx="2" fill="#fbbf24"/>
      <circle cx="29" cy="43" r="2.2" fill="#ffffff"/>
      <circle cx="36" cy="41" r="1.7" fill="#ffffff"/>
      <circle cx="33" cy="31" r="2" fill="#7dd3fc"/>
    </svg>""",
    "math": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#4c1d95"/>
      <rect x="15" y="15" width="15" height="15" rx="3" fill="#fde047"/>
      <rect x="34" y="15" width="15" height="15" rx="3" fill="#a78bfa"/>
      <rect x="15" y="34" width="15" height="15" rx="3" fill="#f9a8d4"/>
      <rect x="34" y="34" width="15" height="15" rx="3" fill="#6ee7b7"/>
      <text x="22.5" y="26.5" text-anchor="middle" font-size="13" font-weight="800" fill="#3b0764">+</text>
      <text x="41.5" y="26" text-anchor="middle" font-size="14" font-weight="800" fill="#ffffff">&minus;</text>
      <text x="22.5" y="45.5" text-anchor="middle" font-size="13" font-weight="800" fill="#831843">&times;</text>
      <text x="41.5" y="45.5" text-anchor="middle" font-size="13" font-weight="800" fill="#065f46">=</text>
    </svg>""",
    "space": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#1e1b4b"/>
      <circle cx="16" cy="20" r="1.5" fill="#fde047"/>
      <circle cx="48" cy="18" r="1.8" fill="#fde047"/>
      <path d="M32,12 C39,19 41,29 40,40 L24,40 C23,29 25,19 32,12 Z" fill="#ffffff"/>
      <path d="M32,12 C35.5,15.5 37.5,19 38.5,23 L25.5,23 C26.5,19 28.5,15.5 32,12 Z" fill="#ef4444"/>
      <polygon points="24,33 17,42 24,41" fill="#ef4444"/>
      <polygon points="40,33 47,42 40,41" fill="#ef4444"/>
      <circle cx="32" cy="30" r="4.5" fill="#38bdf8" stroke="#1e3a8a" stroke-width="1.5"/>
      <path d="M27,41 L32,52 L37,41 Z" fill="#f97316"/>
    </svg>""",
    "ocean": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#0369a1"/>
      <path d="M10,40 Q18,34 26,40 T42,40 T54,40 L54,54 L10,54 Z" fill="#38bdf8"/>
      <ellipse cx="32" cy="28" rx="13" ry="8" fill="#fbbf24"/>
      <polygon points="43,28 52,21 52,35" fill="#f59e0b"/>
      <circle cx="25" cy="26.5" r="2.2" fill="#1f2937"/>
      <circle cx="25.6" cy="25.9" r="0.7" fill="#ffffff"/>
      <circle cx="15" cy="21" r="2.3" fill="#e0f2fe"/>
      <circle cx="18" cy="15" r="1.6" fill="#e0f2fe"/>
    </svg>""",
    "dino": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#15803d"/>
      <path d="M22,49 L22,36 C22,25 28,18 37,18 C44,18 48,22 48,27 C48,31 44,33 39,33 L36,33 L36,49 Z" fill="#86efac"/>
      <polygon points="24,22 20,25 25,27" fill="#fde047"/>
      <polygon points="22,29 17,32 22,34" fill="#fde047"/>
      <circle cx="39" cy="24" r="2.2" fill="#1f2937"/>
      <circle cx="39.7" cy="23.3" r="0.7" fill="#ffffff"/>
    </svg>""",
    "wildcard": """<svg class="theme-badge" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <circle cx="32" cy="32" r="30" fill="#b45309"/>
      <polygon points="32,10 38,24 53,25 41.5,35 45,50 32,42 19,50 22.5,35 11,25 26,24" fill="#fde047" stroke="#ffffff" stroke-width="2"/>
      <text x="32" y="37" text-anchor="middle" font-size="16" font-weight="900" fill="#78350f">?</text>
    </svg>""",
}

RANK_LADDER = [
    ("Bug Hunter", "Spot your first 3 AI flaws"),
    ("Fact Auditor", "Verify 6 claims with real evidence"),
    ("Prompt Whisperer", "Debug & sharpen 10 prompts/rules"),
    ("Myth Buster", "Pass 2 Zero-Error Wildcard checks"),
    ("Bot Boss", "Teach the AI & complete a 4-subject Boss Mission"),
]


def lines_html(count: int, primary_midline: bool = False, compact: bool = False) -> str:
    cls = "write-line primary-line" if primary_midline else "write-line"
    if compact:
        cls += " compact-line"
    return "".join(f'<div class="{cls}"></div>' for _ in range(count))


def render_html_to_pdf(html_content: str, pdf_path: str) -> None:
    """Render an HTML document to a print-ready US Letter PDF using headless Chrome."""
    os.makedirs(os.path.dirname(os.path.abspath(pdf_path)), exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_content)
        tmp_html = tmp.name
    try:
        chrome_bin = None
        for candidate in ("google-chrome", "chromium", "chromium-browser"):
            if subprocess.run(["which", candidate], capture_output=True).returncode == 0:
                chrome_bin = candidate
                break
        if not chrome_bin:
            raise RuntimeError("No headless Chrome/Chromium binary found in PATH.")
        subprocess.run(
            [
                chrome_bin,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                f"file://{tmp_html}",
            ],
            check=True,
            capture_output=True,
        )
    finally:
        if os.path.exists(tmp_html):
            os.remove(tmp_html)


def base_print_css(grade_style: str = "standard", accent: Dict[str, str] | None = None) -> str:
    """Common US Letter print CSS matching the pastel-card worksheet design language."""
    preset = GRADE_PRESETS.get(grade_style, GRADE_PRESETS["standard"])
    acc = accent or SUBJECT_ACCENTS["mixed"]
    return f"""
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
    color: #1f2937;
    margin: 0;
    padding: 0;
    font-size: {preset["font_size"]};
    line-height: 1.32;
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
    border-radius: 12px;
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
    font-size: 15.5pt;
    font-weight: 800;
    color: {acc["dark"]};
    letter-spacing: 0.3px;
    margin: 0;
    line-height: 1.1;
  }}
  .subtitle {{
    font-size: 9.2pt;
    color: {acc["primary"]};
    margin: 3px 0 0 0;
    font-weight: 700;
  }}
  .header-meta {{
    text-align: right;
    font-size: 8.8pt;
    color: #374151;
    line-height: 1.8;
    min-width: 185px;
  }}
  .meta-blank {{
    display: inline-block;
    border-bottom: 1.4px solid {acc["primary"]};
    width: 118px;
    height: 11px;
  }}
  .meta-blank.short {{
    width: 88px;
  }}
  .card {{
    border: 1.6px solid #6b7280;
    border-radius: 10px;
    margin-bottom: 9px;
    overflow: hidden;
    background: #ffffff;
  }}
  .card-header {{
    background: {acc["bg"]};
    border-bottom: 1.4px solid {acc["border"]};
    padding: 5px 11px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .card-header.amber {{ background: #fffbeb; border-bottom-color: #fcd34d; }}
  .card-header.teal {{ background: #e0f2fe; border-bottom-color: #7dd3fc; }}
  .card-header.coral {{ background: #ffedd5; border-bottom-color: #fdba74; }}
  .card-header.green {{ background: #dcfce7; border-bottom-color: #86efac; }}
  .card-header.pink {{ background: #fce7f3; border-bottom-color: #f9a8d4; }}
  .card-header.slate {{ background: #f1f5f9; border-bottom-color: #cbd5e1; }}
  .card-title {{
    font-size: 10pt;
    font-weight: 800;
    color: #1f2937;
    display: flex;
    align-items: center;
    gap: 7px;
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
  .card-tag {{
    font-size: 7.8pt;
    font-weight: 700;
    color: #4b5563;
    text-transform: uppercase;
    letter-spacing: 0.35px;
  }}
  .card-body {{
    padding: 7px 12px 9px 12px;
  }}
  .prompt {{
    font-size: 8.6pt;
    color: #4b5563;
    font-style: italic;
    margin: 0 0 4px 0;
  }}
  .write-line {{
    border-bottom: 1.2px solid #9ca3af;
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
    border-bottom: 1px dashed #d1d5db;
  }}
  .footer {{
    margin-top: 5px;
    text-align: center;
    font-size: 7.8pt;
    color: #6b7280;
  }}
"""
