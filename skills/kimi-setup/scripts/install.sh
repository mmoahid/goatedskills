#!/usr/bin/env bash
# install.sh — install Kimi K2.6 wrappers into ~/.local/bin from the skill's bin/.
# Idempotent; safe to re-run.
#
# Usage:
#   bash install.sh              # link wrappers
#   bash install.sh --dry-run     # show what would change
#   bash install.sh --force       # replace existing files

set -euo pipefail

SCRIPT_PATH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
SKILL_DIR="$(cd "$(dirname "$SCRIPT_PATH")/.." && pwd)"
BIN_SRC="$SKILL_DIR/bin"
BIN_DST="$HOME/.local/bin"

DRY_RUN=0
FORCE=0

for arg in "$@"; do
  case "$arg" in
    --dry-run|-n) DRY_RUN=1 ;;
    --force|-f)   FORCE=1 ;;
    -h|--help)
      sed -n '2,10p' "$SCRIPT_PATH"
      exit 0 ;;
  esac
done

echo "kimi-setup: installing wrappers from $BIN_SRC -> $BIN_DST"

mkdir -p "$BIN_DST"

WRAPPERS=(claude-kk ct-kk claude-kk-sync)

for name in "${WRAPPERS[@]}"; do
  src="$BIN_SRC/$name"
  dst="$BIN_DST/$name"
  [[ -x "$src" ]] || { echo "  [error] $src is not executable — skill is broken" >&2; exit 2; }

  if [[ -L "$dst" ]]; then
    current="$(readlink "$dst")"
    if [[ "$current" == "$src" ]]; then
      echo "  [ok]     $dst (already linked)"
      continue
    fi
    if (( DRY_RUN )); then
      echo "  [update] $dst -> $src (was $current)"
    else
      ln -sfn "$src" "$dst"
      echo "  [update] $dst -> $src"
    fi
  elif [[ -e "$dst" ]]; then
    if (( FORCE )); then
      STAMP="$(date +%Y%m%d-%H%M%S)"
      backup="$dst.pre-install-$STAMP"
      if (( DRY_RUN )); then
        echo "  [backup] $dst -> $backup; then -> $src"
      else
        mv "$dst" "$backup"
        ln -sfn "$src" "$dst"
        echo "  [backup] $dst -> $backup; linked -> $src"
      fi
    else
      echo "  [skip]   $dst exists as a real file (use --force to replace)" >&2
    fi
  else
    if (( DRY_RUN )); then
      echo "  [new]    $dst -> $src"
    else
      ln -sfn "$src" "$dst"
      echo "  [new]    $dst -> $src"
    fi
  fi
done

# Warn if ~/.local/bin isn't on PATH.
case ":$PATH:" in
  *":$BIN_DST:"*) ;;
  *)
    echo ""
    echo "  WARNING: $BIN_DST is not on PATH."
    echo "  Add to your shell rc:"
    echo '    export PATH="$HOME/.local/bin:$PATH"'
    ;;
esac

echo ""
echo "  Run 'bash $SKILL_DIR/scripts/verify.sh' to verify the setup"