#!/usr/bin/env bash
set -euo pipefail

# Official SkillHub batch publisher (per https://skillhub.cn/ai/release.md)
# Usage:
#   SKILLHUB_KEY="..." ./skillhub/publish_all.sh --dry-run
#   SKILLHUB_KEY="..." ./skillhub/publish_all.sh

HOST="https://api.skillhub.cn"
DRY_RUN=""
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN="--dry-run"
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "${SCRIPT_DIR}/validate_skillhub.py"

if ! command -v skillhub >/dev/null 2>&1; then
  echo "ERROR: skillhub CLI not installed. Install via:"
  echo "  curl -fsSL https://skillhub-1388575217.cos.ap-guangzhou.myqcloud.com/install/install.sh | bash -s -- --cli-only"
  exit 1
fi

if [[ -z "${SKILLHUB_KEY:-}" ]]; then
  echo "ERROR: SKILLHUB_KEY environment variable is required (never commit keys)."
  exit 1
fi

skillhub login --key "${SKILLHUB_KEY}" --host "${HOST}" || \
  skillhub auth login --token "${SKILLHUB_KEY}" --host "${HOST}"

for skill_dir in "${SCRIPT_DIR}"/skills/*/; do
  slug="$(basename "${skill_dir}")"
  echo "=== Publishing ${slug} ${DRY_RUN} ==="
  skillhub publish "${skill_dir}" --host "${HOST}" ${DRY_RUN}
done
