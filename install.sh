#!/usr/bin/env bash
set -euo pipefail

SKILL_NAME="deep-research"
REPO_URL="${DEEP_RESEARCH_REPO_URL:-https://github.com/alexbui91/ai-deep-research-skill.git}"
DEFAULT_SKILLS_DIR="${HOME}/.gemini/config/skills"

SKILLS_DIR="$DEFAULT_SKILLS_DIR"
MODE="copy"
SKIP_ENV=0
RUN_VERIFY=0
CLEANUP_DIR=""

usage() {
  cat <<'EOF'
Install the Antigravity AI Deep Research skill automatically.

Usage:
  ./install.sh [options]

Options:
  --global               Install globally to ~/.gemini/config/skills/deep-research (default)
  --workspace <dir>      Install into <dir>/.agents/skills/deep-research
  --target <dir>         Install into <dir>/deep-research
  --link                 Symlink instead of copying (requires local repo checkout)
  --skip-env             Skip creating the Python virtual environment (.venv)
  --verify               Run pytest suite after installation
  -h, --help             Show this help message

Examples:
  ./install.sh
  ./install.sh --workspace /path/to/your/project
  ./install.sh --target /Volumes/Alex/agent_skills/antigravity
  ./install.sh --global --verify
EOF
}

cleanup() {
  if [ -n "$CLEANUP_DIR" ] && [ -d "$CLEANUP_DIR" ]; then
    rm -rf "$CLEANUP_DIR"
  fi
}
trap cleanup EXIT

while [ $# -gt 0 ]; do
  case "$1" in
    --global)
      SKILLS_DIR="$DEFAULT_SKILLS_DIR"
      shift
      ;;
    --workspace)
      [ $# -ge 2 ] || { echo "Error: --workspace requires a directory path." >&2; exit 2; }
      SKILLS_DIR="${2%/}/.agents/skills"
      shift 2
      ;;
    --target)
      [ $# -ge 2 ] || { echo "Error: --target requires a directory path." >&2; exit 2; }
      SKILLS_DIR="${2%/}"
      shift 2
      ;;
    --link)
      MODE="link"
      shift
      ;;
    --skip-env)
      SKIP_ENV=1
      shift
      ;;
    --verify)
      RUN_VERIFY=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Error: Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

# Locate local skill source if running from inside the repo checkout.
SCRIPT_PATH="${BASH_SOURCE[0]:-}"
LOCAL_SRC=""
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
  SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
  if [ -f "$SCRIPT_DIR/.agents/skills/${SKILL_NAME}/SKILL.md" ]; then
    LOCAL_SRC="$SCRIPT_DIR/.agents/skills/${SKILL_NAME}"
  fi
fi

SRC_DIR=""
if [ -n "$LOCAL_SRC" ]; then
  SRC_DIR="$LOCAL_SRC"
  echo "Using local skill source: $SRC_DIR"
else
  if [ "$MODE" = "link" ]; then
    echo "Error: --link requires running install.sh from a local repository checkout." >&2
    exit 1
  fi
  command -v git >/dev/null 2>&1 || { echo "Error: git is required to clone $REPO_URL." >&2; exit 1; }
  CLEANUP_DIR="$(mktemp -d)"
  echo "Cloning $REPO_URL..."
  git clone --depth 1 "$REPO_URL" "$CLEANUP_DIR/repo" >/dev/null
  SRC_DIR="$CLEANUP_DIR/repo/.agents/skills/${SKILL_NAME}"
  [ -f "$SRC_DIR/SKILL.md" ] || { echo "Error: SKILL.md not found in cloned repository." >&2; exit 1; }
fi

DEST_DIR="${SKILLS_DIR}/${SKILL_NAME}"
mkdir -p "$SKILLS_DIR"

if [ "$MODE" = "link" ]; then
  if [ -L "$DEST_DIR" ] || [ -e "$DEST_DIR" ]; then
    rm -rf "$DEST_DIR"
  fi
  ln -s "$SRC_DIR" "$DEST_DIR"
  echo "Linked $DEST_DIR -> $SRC_DIR"
else
  # Avoid copying a directory onto itself.
  if [ -d "$DEST_DIR" ] && [ "$(cd "$SRC_DIR" && pwd)" = "$(cd "$DEST_DIR" && pwd)" ]; then
    echo "Source and destination are identical ($DEST_DIR); skipping copy."
  else
    mkdir -p "$DEST_DIR"
    if command -v rsync >/dev/null 2>&1; then
      rsync -a --delete \
        --exclude='.venv' \
        --exclude='__pycache__' \
        --exclude='.pytest_cache' \
        --exclude='.DS_Store' \
        --exclude='._*' \
        "$SRC_DIR/" "$DEST_DIR/"
    else
      rm -rf "$DEST_DIR"
      mkdir -p "$DEST_DIR"
      cp -R "$SRC_DIR/." "$DEST_DIR/"
      rm -rf "$DEST_DIR/.venv" "$DEST_DIR/.pytest_cache"
      find "$DEST_DIR" -type d -name '__pycache__' -exec rm -rf {} + 2>/dev/null || true
      find "$DEST_DIR" -type f \( -name '.DS_Store' -o -name '._*' \) -delete 2>/dev/null || true
    fi
    echo "Installed skill files to: $DEST_DIR"
  fi
fi

# Warn about optional PDF/export dependencies without failing installation.
if ! command -v xelatex >/dev/null 2>&1 && [ ! -x /Library/TeX/texbin/xelatex ] && [ ! -x /usr/texbin/xelatex ]; then
  echo "Note: xelatex not found (optional). Install TeX Live/MacTeX for md_to_pdf.py, or use md_to_pdf_chrome.py."
fi

if [ "$SKIP_ENV" -eq 0 ]; then
  echo "Setting up Python virtual environment..."
  bash "$DEST_DIR/scripts/setup_env.sh"
else
  echo "Skipping Python environment setup (--skip-env)."
fi

if [ "$RUN_VERIFY" -eq 1 ]; then
  if [ ! -x "$DEST_DIR/.venv/bin/python" ]; then
    echo "Error: Cannot run --verify because $DEST_DIR/.venv/bin/python is missing." >&2
    exit 1
  fi
  echo "Running verification tests..."
  "$DEST_DIR/.venv/bin/python" -m pytest -q "$DEST_DIR/tests"
fi

echo ""
echo "Done! You can now invoke /${SKILL_NAME} in Antigravity."
echo "Installed path: $DEST_DIR"
