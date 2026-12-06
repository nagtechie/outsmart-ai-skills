# Licensing, Brand & Child-Privacy Boundaries

`outsmart-ai-skills` follows a transparent **Open-Core** model designed so parents, teachers, schools, and developers can inspect every line of code we run for kids while sustaining long-term curriculum and product development.

---

## 1. What Is Open Source (MIT License)

All source code, skill specifications, and templates in this repository are licensed under the **[MIT License](./LICENSE)**, including:

- **Skill specifications & prompts:** `skills/*/SKILL.md` and `skills/*/references/`
- **Specialist review agent prompts:** `agents/*.md`
- **Generator & helper scripts:** `skills/*/scripts/`, `shared/` (including `readability.py` and `design_tokens.py`), `scripts/`, and `Makefile`
- **Interactive web templates & showcase:** `docs/` HTML5 mini-games and landing page
- **Sample configs & automated tests:** `skills/*/examples/` and `tests/`

You are free to read, audit, self-host, adapt for your home or classroom, and contribute improvements back under MIT.

---

## 2. What Is Reserved (Brand, Story Canon & Commercial Offerings)

The MIT License grants rights to the **code and skill specifications in this repository**, not trademark rights or exclusive commercial publications:

- **Brand & Trademarks (All Rights Reserved):** The *Outsmart AI Skills* / *Kids AI Skill Suite* name, official logos, domain names, and official badge artwork may not be used to imply official endorsement or to sell competing hosted services or curriculum packs under our brand.
- **Curated Story Canon & Commercial Packs (All Rights Reserved):** Commercial print workbooks, curated multi-case Season Bundles (e.g., *Season 1* print/digital editions), and serialized *Detective Vera & Bot-3PO* official storyline continuity published outside this repository are copyright-protected commercial works. You are welcome to create your own original characters and Case Files with the open-source generators!
- **Future Hosted Service & School/District Tier (Open-Core Boundary):** Any separately distributed hosted web application, cloud profile sync, school rostering, teacher analytics dashboard, or district compliance tooling will be released under its own license (such as **AGPLv3** or a commercial license). Existing MIT-licensed files in this repository remain MIT-licensed permanently.

---

## 3. Zero-PII & Child Privacy Commitment

Because this project serves children ages 6–14, privacy is an architectural requirement, not an afterthought:

- **No telemetry or tracking:** The open-source generators, PDFs, and offline HTML5 mini-games make zero tracking calls and include zero third-party ad scripts.
- **Local, pseudonymous profiles only:** `kids-growth-coach` stores only a **nickname** and **age band** (`6-8`, `9-11`, or `12-14`) in local JSON — never real names, birthdates, emails, school names, or photos.
- **Transparent AI:** Every conversational persona (`kids-outsmart-sidekick`) explicitly identifies as a play-along AI character and never claims human friendship or asks for personal information.
- **COPPA / FERPA readiness:** Any parent- or school-hosted deployment built on this toolkit must gate accounts behind adult/parental consent, avoid behavioral advertising, and never collect or sell student PII.

---

## Questions or Commercial / School Licensing

- **Contributing Case Files or code:** See [CONTRIBUTING.md](./CONTRIBUTING.md).
- **School pilots, district bundles, or commercial permissions:** Open a GitHub Discussion or contact the repository maintainer via the repository profile.
