#!/bin/sh
# Zero-dependency POSIX installer for prismiq across Antigravity, Claude Code, Codex, and Kiro.
set -eu

TARGET="antigravity"
SCOPE="global"
DRY_RUN=0

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [options]

Options:
  --target <name>   antigravity | claude | codex | kiro | all (default: antigravity)
  --scope <scope>   global | workspace (default: global)
  --dry-run         Print actions without copying files
  -h, --help        Show this help message
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --target)
      [ $# -ge 2 ] || { echo "Missing value for --target" >&2; exit 1; }
      TARGET="$2"
      shift 2
      ;;
    --scope)
      [ $# -ge 2 ] || { echo "Missing value for --scope" >&2; exit 1; }
      SCOPE="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "$SCOPE" in
  global|workspace) ;;
  *) echo "Invalid --scope: $SCOPE (expected global or workspace)" >&2; exit 1 ;;
esac

SCRIPT_DIR="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
REPO_ROOT="$(CDPATH= cd -- "$SCRIPT_DIR/.." && pwd)"

copy_skill() {
  dest="$1"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] mkdir -p \"$dest\""
    echo "[dry-run] copy prismiq skill files -> \"$dest\""
    return 0
  fi
  mkdir -p "$dest"
  for item in SKILL.md workflows templates references scripts adapters examples LICENSE; do
    if [ -e "$REPO_ROOT/$item" ]; then
      rm -rf "$dest/$item"
      cp -R "$REPO_ROOT/$item" "$dest/$item"
    fi
  done
  echo "Installed prismiq skill -> $dest"
}

copy_file() {
  src="$1"
  dest="$2"
  dir="$(dirname "$dest")"
  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] mkdir -p \"$dir\""
    echo "[dry-run] cp \"$src\" \"$dest\""
    return 0
  fi
  mkdir -p "$dir"
  cp "$src" "$dest"
  echo "Installed adapter -> $dest"
}

install_one() {
  t="$1"
  case "$t" in
    antigravity)
      if [ "$SCOPE" = "global" ]; then
        copy_skill "$HOME/.gemini/config/skills/prismiq"
      else
        copy_skill ".agents/skills/prismiq"
      fi
      ;;
    claude)
      if [ "$SCOPE" = "global" ]; then
        copy_skill "$HOME/.claude/skills/prismiq"
      else
        copy_skill ".claude/skills/prismiq"
      fi
      ;;
    codex)
      if [ "$SCOPE" = "global" ]; then
        copy_skill "$HOME/.codex/skills/prismiq"
      else
        copy_skill ".codex/skills/prismiq"
        echo "Tip: append adapters/AGENTS.md to your repo AGENTS.md if your Codex workflow uses AGENTS.md."
      fi
      ;;
    kiro)
      if [ "$SCOPE" = "global" ]; then
        copy_skill "$HOME/.kiro/skills/prismiq"
        copy_file "$REPO_ROOT/adapters/kiro-prismiq.md" "$HOME/.kiro/steering/prismiq.md"
      else
        copy_skill ".kiro/skills/prismiq"
        copy_file "$REPO_ROOT/adapters/kiro-prismiq.md" ".kiro/steering/prismiq.md"
      fi
      ;;
    *)
      echo "Invalid --target: $t (expected antigravity, claude, codex, kiro, or all)" >&2
      exit 1
      ;;
  esac
}

if [ "$TARGET" = "all" ]; then
  for t in antigravity claude codex kiro; do
    install_one "$t"
  done
else
  install_one "$TARGET"
fi
