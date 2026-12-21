#!/usr/bin/env bash
set -euo pipefail

SKILL_SRC="$(cd "$(dirname "$0")/.." && pwd)/plugins/everyinfra/skills/open-skill-hermes-migration/SKILL.md"
INSTALLED=0

for TARGET_DIR in \
  "$HOME/.hermes/skills/everyinfra-migration" \
  "$HOME/.claude/skills/everyinfra-migration" \
  "$HOME/.codex/skills/everyinfra-migration"
do
  PARENT="$(dirname "$TARGET_DIR")"
  if [ -d "$PARENT" ] || [ "${EVERYINFRA_INSTALL_ALL:-0}" = "1" ]; then
    mkdir -p "$TARGET_DIR"
    cp "$SKILL_SRC" "$TARGET_DIR/SKILL.md"
    echo "Installed Open SKILL.md -> $TARGET_DIR/SKILL.md"
    INSTALLED=$((INSTALLED + 1))
  fi
done

if [ "$INSTALLED" -eq 0 ]; then
  mkdir -p "$HOME/.hermes/skills/everyinfra-migration"
  cp "$SKILL_SRC" "$HOME/.hermes/skills/everyinfra-migration/SKILL.md"
  echo "Installed Open SKILL.md -> $HOME/.hermes/skills/everyinfra-migration/SKILL.md"
fi
