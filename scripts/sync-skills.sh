#!/usr/bin/env bash
set -euo pipefail

# Sync all skills in ./skills/ AND specialist agents in ./agents/ across major
# Agent Skills-compatible hosts:
#   - Universal / Codex CLI / Antigravity / OpenCode: ./.agents/ and ~/.agents/
#   - Claude Code: ./.claude/ and ~/.claude/
#   - Antigravity global: ~/.gemini/config/
#   - OpenCode global: ~/.config/opencode/
#   - Cursor (opt-in via --cursor): ./.cursor/ and ~/.cursor/

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILLS_SOURCE_DIR="$REPO_ROOT/skills"
AGENTS_SOURCE_DIR="$REPO_ROOT/agents"

PROJECT_AGENTS_ROOT="$REPO_ROOT/.agents"
PROJECT_CLAUDE_ROOT="$REPO_ROOT/.claude"
PROJECT_CURSOR_ROOT="$REPO_ROOT/.cursor"

HOME_AGENTS_ROOT="${HOME}/.agents"
CLAUDE_ROOT="${HOME}/.claude"
ANTIGRAVITY_ROOT="${HOME}/.gemini/config"
OPENCODE_ROOT="${HOME}/.config/opencode"
CURSOR_ROOT="${HOME}/.cursor"

MODE="symlink"
SCOPE="all"
ACTION="sync"
INCLUDE_CURSOR=0

usage() {
  cat <<'EOF'
Usage: ./scripts/sync-skills.sh [options]

Syncs both skills/ and agents/ to Claude Code, Antigravity, OpenCode, Codex (.agents), and optionally Cursor.

Options:
  --all          Sync to project (.agents, .claude) + global (~/.agents, ~/.claude, ~/.gemini/config, ~/.config/opencode) [default]
  --project      Sync only to repo-local .agents/ and .claude/
  --global       Sync only to global ~/.agents/, ~/.claude/, ~/.gemini/config/, and ~/.config/opencode/
  --claude       Sync only to Claude Code (.claude/ and ~/.claude/)
  --antigravity  Sync only to Antigravity (.agents/ and ~/.gemini/config/)
  --opencode     Sync only to OpenCode (.agents/ and ~/.config/opencode/)
  --codex        Sync only to Codex / universal standard (.agents/ and ~/.agents/)
  --cursor       Also include Cursor (.cursor/ and ~/.cursor/)
  --copy         Copy files/directories instead of creating symlinks
  --status       Show sync status across selected target directories
  --unlink       Remove symlinks/copies managed by this repo from selected targets
  -h, --help     Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all) SCOPE="all" ;;
    --project) SCOPE="project" ;;
    --global) SCOPE="global" ;;
    --claude) SCOPE="claude" ;;
    --antigravity) SCOPE="antigravity" ;;
    --opencode) SCOPE="opencode" ;;
    --codex) SCOPE="codex" ;;
    --cursor) INCLUDE_CURSOR=1 ;;
    --copy) MODE="copy" ;;
    --status) ACTION="status" ;;
    --unlink) ACTION="unlink" ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
  shift
done

ROOTS=()
case "$SCOPE" in
  all)
    ROOTS=(
      "$PROJECT_AGENTS_ROOT"
      "$PROJECT_CLAUDE_ROOT"
      "$HOME_AGENTS_ROOT"
      "$CLAUDE_ROOT"
      "$ANTIGRAVITY_ROOT"
      "$OPENCODE_ROOT"
    )
    ;;
  project)
    ROOTS=("$PROJECT_AGENTS_ROOT" "$PROJECT_CLAUDE_ROOT")
    ;;
  global)
    ROOTS=("$HOME_AGENTS_ROOT" "$CLAUDE_ROOT" "$ANTIGRAVITY_ROOT" "$OPENCODE_ROOT")
    ;;
  claude)
    ROOTS=("$PROJECT_CLAUDE_ROOT" "$CLAUDE_ROOT")
    ;;
  antigravity)
    ROOTS=("$PROJECT_AGENTS_ROOT" "$ANTIGRAVITY_ROOT")
    ;;
  opencode)
    ROOTS=("$PROJECT_AGENTS_ROOT" "$OPENCODE_ROOT")
    ;;
  codex)
    ROOTS=("$PROJECT_AGENTS_ROOT" "$HOME_AGENTS_ROOT")
    ;;
esac

if [[ "$INCLUDE_CURSOR" -eq 1 ]]; then
  ROOTS+=("$PROJECT_CURSOR_ROOT" "$CURSOR_ROOT")
fi

if [[ ! -d "$SKILLS_SOURCE_DIR" ]]; then
  echo "Error: source skills directory not found at $SKILLS_SOURCE_DIR" >&2
  exit 1
fi

resolve_link() {
  local p="$1"
  if readlink -f "$p" 2>/dev/null; then
    return 0
  fi
  if command -v python3 >/dev/null 2>&1; then
    python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$p" 2>/dev/null && return 0
  fi
  readlink "$p" 2>/dev/null || true
}

SKILLS=()
while IFS= read -r item; do
  [[ -n "$item" ]] && SKILLS+=("$item")
done < <(find "$SKILLS_SOURCE_DIR" -mindepth 1 -maxdepth 1 -type d -exec test -f "{}/SKILL.md" \; -print | sort)

AGENTS=()
if [[ -d "$AGENTS_SOURCE_DIR" ]]; then
  while IFS= read -r item; do
    [[ -n "$item" ]] && AGENTS+=("$item")
  done < <(find "$AGENTS_SOURCE_DIR" -mindepth 1 -maxdepth 1 -type f -name "*.md" | sort)
fi

if [[ "$ACTION" == "status" ]]; then
  echo "Repository skills ($SKILLS_SOURCE_DIR):"
  for s in "${SKILLS[@]}"; do
    echo "  - $(basename "$s")"
  done
  echo "Repository agents ($AGENTS_SOURCE_DIR):"
  for a in "${AGENTS[@]}"; do
    echo "  - $(basename "$a")"
  done
  echo ""

  for root in "${ROOTS[@]}"; do
    target="$root/skills"
    echo "Target skills: $target"
    for s in "${SKILLS[@]}"; do
      name="$(basename "$s")"
      dest="$target/$name"
      if [[ -L "$dest" ]]; then
        link_target="$(resolve_link "$dest")"
        if [[ "$link_target" == "$s" ]]; then
          echo "  [OK symlink] $name -> $link_target"
        else
          echo "  [OTHER link] $name -> $link_target"
        fi
      elif [[ -d "$dest" ]]; then
        echo "  [DIR copy ]  $name"
      else
        echo "  [MISSING  ]  $name"
      fi
    done

    if [[ ${#AGENTS[@]} -gt 0 ]]; then
      atarget="$root/agents"
      echo "Target agents: $atarget"
      for a in "${AGENTS[@]}"; do
        name="$(basename "$a")"
        dest="$atarget/$name"
        if [[ -L "$dest" ]]; then
          link_target="$(resolve_link "$dest")"
          if [[ "$link_target" == "$a" ]]; then
            echo "  [OK symlink] $name -> $link_target"
          else
            echo "  [OTHER link] $name -> $link_target"
          fi
        elif [[ -f "$dest" ]]; then
          echo "  [FILE copy]  $name"
        else
          echo "  [MISSING  ]  $name"
        fi
      done
    fi
  done
  exit 0
fi

for root in "${ROOTS[@]}"; do
  # ---- Sync Skills (directories) ----
  target="$root/skills"
  if [[ "$ACTION" == "sync" ]]; then
    mkdir -p "$target"
  fi
  for s in "${SKILLS[@]}"; do
    name="$(basename "$s")"
    dest="$target/$name"

    if [[ "$ACTION" == "unlink" ]]; then
      if [[ -L "$dest" ]]; then
        link_target="$(resolve_link "$dest")"
        if [[ "$link_target" == "$s" ]]; then
          rm "$dest"
          echo "Removed skill symlink: $dest"
        else
          echo "Skipped (points elsewhere): $dest -> $link_target"
        fi
      elif [[ -f "$dest/.outsmart-ai-skills-managed" || -f "$dest/.kids-ai-skills-managed" ]]; then
        rm -rf "$dest"
        echo "Removed managed skill copy: $dest"
      fi
      continue
    fi

    if [[ -e "$dest" && ! -L "$dest" && ! -f "$dest/.outsmart-ai-skills-managed" && ! -f "$dest/.kids-ai-skills-managed" ]]; then
      echo "WARNING: $dest exists and is not managed by outsmart-ai-skills; skipping." >&2
      continue
    fi

    rm -rf "$dest"
    if [[ "$MODE" == "symlink" ]]; then
      ln -s "$s" "$dest"
      echo "Linked skill: $dest -> $s"
    else
      cp -R "$s" "$dest"
      touch "$dest/.outsmart-ai-skills-managed"
      echo "Copied skill: $s -> $dest"
    fi
  done

  # ---- Sync Agents (markdown files) ----
  if [[ ${#AGENTS[@]} -gt 0 ]]; then
    atarget="$root/agents"
    if [[ "$ACTION" == "sync" ]]; then
      mkdir -p "$atarget"
    fi
    for a in "${AGENTS[@]}"; do
      name="$(basename "$a")"
      dest="$atarget/$name"

      if [[ "$ACTION" == "unlink" ]]; then
        if [[ -L "$dest" ]]; then
          link_target="$(resolve_link "$dest")"
          if [[ "$link_target" == "$a" ]]; then
            rm "$dest"
            echo "Removed agent symlink: $dest"
          else
            echo "Skipped (points elsewhere): $dest -> $link_target"
          fi
        fi
        continue
      fi

      if [[ -e "$dest" && ! -L "$dest" ]]; then
        echo "WARNING: $dest exists as a non-symlink file; skipping to avoid overwriting user agent." >&2
        continue
      fi

      rm -f "$dest"
      if [[ "$MODE" == "symlink" ]]; then
        ln -s "$a" "$dest"
        echo "Linked agent: $dest -> $a"
      else
        cp "$a" "$dest"
        echo "Copied agent: $a -> $dest"
      fi
    done
  fi
done

echo ""
echo "Sync complete (${#SKILLS[@]} skills, ${#AGENTS[@]} agents across ${#ROOTS[@]} roots)."
