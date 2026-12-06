.DEFAULT_GOAL := help

# ---- Configurable Defaults (override on CLI, e.g. `make video VOICE=male`) ----
PYTHON       ?= python3
UV           ?= uv
UV_VIDEO     := $(UV) run --with edge-tts --with playwright --with pillow
UV_TTS       := $(UV) run --with edge-tts

VOICE        ?= female
RATE         ?= +6%
PITCH        ?= +0Hz
FPS          ?= 30
ASPECT       ?= 9:16
LOCALE       ?= en-
GENDER       ?=

VIDEO_CONFIG ?= skills/kinetic-short-video/examples/kids_ai_skills_short.json
VIDEO_OUT    ?= output/kids_ai_skills_short_$(VOICE).mp4

CASE_CONFIG  ?= skills/kids-casefile-worksheet/examples/case01_science_oceans.json
CASE_OUT     ?= output/Case01_Ocean_Mystery.pdf

LAB_CONFIG   ?= skills/kids-interactive-lab/examples/yes_bot_ocean_challenge.json
LAB_OUT      ?= output/Trap_The_Yes_Bot.html
LAB_CARD_OUT ?= output/Ocean_Reality_Lab_Card.pdf

PROFILE      ?= output/demo_profile.json
NICKNAME     ?= Explorer
AGE_BAND     ?= 9-11
THEMES       ?= ocean,space,dino
GROWTH_OUT   ?= output/Growth_Map.pdf

PORT         ?= 18400
HOST         ?= 0.0.0.0
SERVE_PID    := /tmp/outsmart-ai-skills-http.pid
SERVE_LOG    := /tmp/outsmart-ai-skills-http.log

.PHONY: help sync sync-status sync-project sync-global unlink test \
        voices voices-presets video video-male video-female video-kid video-short \
        audition casefile casefile-wildcard lab growth-init growth-next growth-map \
        demo-all serve serve-bg serve-stop serve-status clean

help: ## Show all available commands and configurable variables
	@printf "\n"
	@printf "\033[36m╭────────────────────────────────────────────╮\033[0m\n"
	@printf "\033[36m│\033[0m  \033[1;35m[o_o]\033[0m  \033[1;36mO U T S M A R T\033[0m   \033[1;33mA I\033[0m  \033[2m(Ages 6-14)\033[0m \033[36m│\033[0m\n"
	@printf "\033[36m│\033[0m  \033[1;35m/| |\\\\\033[0m  \033[33mPredict First. Trust, But Verify!\033[0m  \033[36m│\033[0m\n"
	@printf "\033[36m╰────────────────────────────────────────────╯\033[0m\n"
	@printf "\n"
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Common overrides:"
	@echo "  make video VOICE=male              # female | male | kid | male-warm | male-deep | female-uk | male-in ..."
	@echo "  make video VOICE=kid FPS=30 ASPECT=16:9 VIDEO_OUT=output/explainer.mp4"
	@echo "  make audition VOICE=male-uk        # Fast ~3s voiceover preview without encoding MP4"
	@echo "  make voices LOCALE=en-US GENDER=Male"
	@echo ""

# ---- Skill & Agent Sync (Claude Code, Antigravity, OpenCode, Codex) ----

sync: ## Sync all skills & agents to .agents, .claude, Claude Code, Antigravity & OpenCode
	./scripts/sync-skills.sh

sync-claude: ## Sync skills & agents to Claude Code (.claude/ and ~/.claude/)
	./scripts/sync-skills.sh --claude

sync-codex: ## Sync skills & agents to Codex / universal standard (.agents/ and ~/.agents/)
	./scripts/sync-skills.sh --codex

sync-status: ## Show symlink sync status across all agent targets
	./scripts/sync-skills.sh --status

sync-project: ## Sync skills only to repo-local .agents/skills/
	./scripts/sync-skills.sh --project

sync-global: ## Sync skills only to global ~/.agents, Antigravity & OpenCode
	./scripts/sync-skills.sh --global

unlink: ## Remove symlinks managed by this repo
	./scripts/sync-skills.sh --unlink

# ---- Kinetic Video & Multi-Voice TTS (uv-managed) ----

voices: ## List curated voice presets + live Edge-TTS voices (LOCALE=en- GENDER=)
	$(UV_TTS) $(PYTHON) skills/kinetic-short-video/scripts/generate_video.py \
		--list-voices $(if $(LOCALE),--locale $(LOCALE),) $(if $(GENDER),--gender $(GENDER),)

voices-presets: ## Print curated male/female/kid/accent voice presets offline
	$(UV_TTS) $(PYTHON) skills/kinetic-short-video/scripts/generate_video.py \
		--list-voices --presets-only

audition: ## Fast ~3s voiceover audition (no MP4 encode) - e.g. `make audition VOICE=male`
	$(UV_VIDEO) $(PYTHON) skills/kinetic-short-video/scripts/generate_video.py \
		--config $(VIDEO_CONFIG) \
		--voice $(VOICE) --rate "$(RATE)" --pitch "$(PITCH)" \
		--audio-only --output $(VIDEO_OUT)

video: ## Render 30fps kinetic MP4 + interactive player - override VOICE, RATE, ASPECT, VIDEO_CONFIG, VIDEO_OUT
	$(UV_VIDEO) $(PYTHON) skills/kinetic-short-video/scripts/generate_video.py \
		--config $(VIDEO_CONFIG) \
		--voice $(VOICE) --rate "$(RATE)" --pitch "$(PITCH)" \
		--aspect $(ASPECT) --fps $(FPS) --output $(VIDEO_OUT)

video-female: ## Shortcut: render Short with female creator voice (en-US-AriaNeural)
	$(MAKE) video VOICE=female VIDEO_OUT=output/kids_ai_skills_short_female.mp4

video-male: ## Shortcut: render Short with male explainer voice (en-US-GuyNeural)
	$(MAKE) video VOICE=male VIDEO_OUT=output/kids_ai_skills_short_male.mp4

video-kid: ## Shortcut: render Short with kid narrator voice (en-US-AnaNeural)
	$(MAKE) video VOICE=kid VIDEO_OUT=output/kids_ai_skills_short_kid.mp4

video-short: ## Re-render the docs/video/out/kids_ai_skills_short.mp4 showcase video
	$(UV_VIDEO) $(PYTHON) docs/video/render_short.py --voice $(if $(filter female,$(VOICE)),en-US-AriaNeural,$(if $(filter male,$(VOICE)),en-US-GuyNeural,$(if $(filter kid,$(VOICE)),en-US-AnaNeural,$(VOICE)))) --rate "$(RATE)" --fps $(FPS)

# ---- Printable Worksheets, Interactive Labs & Growth Coach ----

casefile: ## Generate sample 2-page Case File PDF + 1-page Parent Answer Key
	$(PYTHON) skills/kids-casefile-worksheet/scripts/generate_casefile.py \
		--config $(CASE_CONFIG) --output $(CASE_OUT) --strict-readability

casefile-wildcard: ## Generate sample Zero-Error Wildcard Math Case File PDF + Key
	$(PYTHON) skills/kids-casefile-worksheet/scripts/generate_casefile.py \
		--config skills/kids-casefile-worksheet/examples/case02_math_zero_error.json \
		--output output/Case05_Rocket_Wildcard.pdf --strict-readability

lab: ## Generate offline HTML5 Trap-the-Yes-Bot game + 1-page Reality Lab PDF
	$(PYTHON) skills/kids-interactive-lab/scripts/generate_lab_game.py \
		--config $(LAB_CONFIG) --output $(LAB_OUT) --lab-card-pdf $(LAB_CARD_OUT)

growth-init: ## Initialize a zero-PII kid profile (NICKNAME, AGE_BAND, THEMES)
	$(PYTHON) skills/kids-growth-coach/scripts/growth_tracker.py init-profile \
		--profile $(PROFILE) --nickname "$(NICKNAME)" --age-band $(AGE_BAND) --themes "$(THEMES)"

growth-next: ## Recommend the next mission (re-injection / interleaving / wildcard)
	$(PYTHON) skills/kids-growth-coach/scripts/growth_tracker.py recommend-next \
		--profile $(PROFILE)

growth-map: ## Render 1-page printable Growth Map & Trophy Wall PDF
	$(PYTHON) skills/kids-growth-coach/scripts/growth_tracker.py render-growth-map \
		--profile $(PROFILE) --output $(GROWTH_OUT)

demo-all: casefile casefile-wildcard lab growth-init growth-map ## Generate all sample PDFs and interactive HTML demos into output/
	@echo "All sample printables and interactive HTML demos generated in output/."

# ---- Local / LAN HTTP Showcase Server (http://<host>.local:18400) ----

serve: ## Serve docs/ and output/ over LAN HTTP in foreground (PORT=18400)
	$(PYTHON) scripts/serve_docs.py --host $(HOST) --port $(PORT)

serve-bg: ## Start LAN HTTP server in background (PORT=18400)
	@if [ -f $(SERVE_PID) ] && kill -0 $$(cat $(SERVE_PID)) 2>/dev/null; then \
		echo "Server already running (PID $$(cat $(SERVE_PID))) on port $(PORT)."; \
	else \
		nohup $(PYTHON) scripts/serve_docs.py --host $(HOST) --port $(PORT) </dev/null > $(SERVE_LOG) 2>&1 & \
		echo $$! > $(SERVE_PID); \
		sleep 0.5; \
		cat $(SERVE_LOG); \
	fi

serve-status: ## Check whether the background HTTP server is running
	@if [ -f $(SERVE_PID) ] && kill -0 $$(cat $(SERVE_PID)) 2>/dev/null; then \
		echo "Running (PID $$(cat $(SERVE_PID))):"; \
		cat $(SERVE_LOG); \
	else \
		echo "HTTP server is not running. Start with: make serve-bg"; \
	fi

serve-stop: ## Stop the background HTTP server
	@if [ -f $(SERVE_PID) ] && kill -0 $$(cat $(SERVE_PID)) 2>/dev/null; then \
		kill $$(cat $(SERVE_PID)) && rm -f $(SERVE_PID) && echo "Stopped HTTP server."; \
	else \
		rm -f $(SERVE_PID); echo "HTTP server was not running."; \
	fi

# ---- QA & Cleanup ----

test: ## Run full automated test suite
	$(PYTHON) -m unittest discover -s tests -v

clean: ## Remove generated output/ artifacts (preserves committed docs/assets)
	rm -rf output/
