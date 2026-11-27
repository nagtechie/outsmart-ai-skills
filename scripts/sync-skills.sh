#!/usr/bin/env bash
set -euo pipefail

# Sync all skills in ./skills/ to .agents/skills (project + home) and global
# Antigravity (~/.gemini/config/skills) + OpenCode (~/.config/opencode/skills)
# directories so every skill is immediately discoverable in both tools.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SOURCE_DIR="$REPO_ROOT/skills"

PROJECT_AGENTS_DIR="$REPO_ROOT/.agents/skills"
HOME_AGENTS_DIR="${HOME}/.agents/skills"
ANTIGRAVITY_DIR="${HOME}/.gemini/config/skills"
OPENCODE_DIR="${HOME}/.config/opencode/skills"

MODE="symlink"
SCOPE="all"
ACTION="sync"

usage() {
  cat <<'EOF'
Usage: ./scripts/sync-skills.sh [options]

Options:
  --all        Sync to repo .agents/skills, ~/.agents/skills, Antigravity, and OpenCode (default)
  --project    Sync only to repo .agents/skills
  --global     Sync only to ~/.agents/skills, ~/.gemini/config/skills, and ~/.config/opencode/skills
  --copy       Copy directories instead of creating symlinks
  --status     Show sync status across all target directories
  --unlink     Remove symlinks/copies managed by this repo from selected targets
  -h, --help   Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all) SCOPE="all" ;;
    --project) SCOPE="project" ;;
    --global) SCOPE="global" ;;
    --copy) MODE="copy" ;;
    --status) ACTION="status" ;;
    --unlink) ACTION="unlink" ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
  shift
done

TARGETS=()
case "$SCOPE" in
  all)
    TARGETS=("$PROJECT_AGENTS_DIR" "$HOME_AGENTS_DIR" "$ANTIGRAVITY_DIR" "$OPENCODE_DIR")
    ;;
  project)
    TARGETS=("$PROJECT_AGENTS_DIR")
    ;;
  global)
    TARGETS=("$HOME_AGENTS_DIR" "$ANTIGRAVITY_DIR" "$OPENCODE_DIR")
    ;;
esac

if [[ ! -d "$SOURCE_DIR" ]]; then
  echo "Error: source skills directory not found at $SOURCE_DIR" >&2
  exit 1
fi

mapfile -t SKILLS < <(find "$SOURCE_DIR" -mindepth 1 -maxdepth 1 -type d -exec test -f "{}/SKILL.md" \; -print | sort)

if [[ ${#SKILLS[@]} -eq 0 ]]; then
  echo "No skills (directories containing SKILL.md) found in $SOURCE_DIR"
  exit 0
fi

if [[ "$ACTION" == "status" ]]; then
  echo "Repository skills ($SOURCE_DIR):"
  for s in "${SKILLS[@]}"; do
    echo "  - $(basename "$s")"
  done
  echo ""
  for target in "${TARGETS[@]}"; do
    echo "Target: $target"
    for s in "${SKILLS[@]}"; do
      name="$(basename "$s")"
      dest="$target/$name"
      if [[ -L "$dest" ]]; then
        link_target="$(readlink -f "$dest" 2>/dev/null || true)"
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
  done
  exit 0
fi

for target in "${TARGETS[@]}"; do
  if [[ "$ACTION" == "sync" ]]; then
    mkdir -p "$target"
  fi
  for s in "${SKILLS[@]}"; do
    name="$(basename "$s")"
    dest="$target/$name"

    if [[ "$ACTION" == "unlink" ]]; then
      if [[ -L "$dest" ]]; then
        link_target="$(readlink -f "$dest" 2>/dev/null || true)"
        if [[ "$link_target" == "$s" ]]; then
          rm "$dest"
          echo "Removed symlink: $dest"
        else
          echo "Skipped (points elsewhere): $dest -> $link_target"
        fi
      elif [[ -f "$dest/.kids-ai-skills-managed" ]]; then
        rm -rf "$dest"
        echo "Removed managed copy: $dest"
      fi
      continue
    fi

    # Safety: do not overwrite an unmanaged non-symlink directory
    if [[ -e "$dest" && ! -L "$dest" && ! -f "$dest/.kids-ai-skills-managed" ]]; then
      echo "WARNING: $dest exists and is not managed by kids-ai-skills; skipping." >&2
      continue
    fi

    rm -rf "$dest"
    if [[ "$MODE" == "symlink" ]]; then
      ln -s "$s" "$dest"
      echo "Linked: $dest -> $s"
    else
      cp -R "$s" "$dest"
      touch "$dest/.kids-ai-skills-managed"
      echo "Copied: $s -> $dest"
    fi
  done
done

echo ""
echo "Sync complete (${#SKILLS[@]} skills across ${#TARGETS[@]} targets)."
