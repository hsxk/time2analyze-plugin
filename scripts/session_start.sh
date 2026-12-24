#!/usr/bin/env bash
# SessionStart hook: injects research rules and performs a 24h-cached,
# non-blocking check for newer Time2Analyze Plugin releases.
set -euo pipefail

ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

# 1. Always inject research guardrails first.
cat "${ROOT}/rules/AGENTS.md"

# 2. Optional, non-blocking upgrade notice (cached 24h, 1.5s timeout, silent on offline).
if [ "${TIME2ANALYZE_NO_UPDATE_CHECK:-0}" = "1" ]; then
  exit 0
fi

LOCAL_VER="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "${ROOT}/plugin.json" 2>/dev/null || true)"
[ -n "${LOCAL_VER}" ] || exit 0

CACHE_FILE="${TMPDIR:-/tmp}/time2analyze-plugin-latest-version.txt"
NOW="$(date +%s)"
REMOTE_VER=""

if [ -f "${CACHE_FILE}" ]; then
  MTIME="$(python3 -c 'import os,sys; print(int(os.path.getmtime(sys.argv[1])))' "${CACHE_FILE}" 2>/dev/null || echo 0)"
  if [ $((NOW - MTIME)) -lt 86400 ]; then
    REMOTE_VER="$(cat "${CACHE_FILE}" 2>/dev/null || true)"
  fi
fi

if [ -z "${REMOTE_VER}" ] && command -v curl >/dev/null 2>&1; then
  REMOTE_JSON="$(curl -fsSL --max-time 1.5 "https://raw.githubusercontent.com/hsxk/time2analyze-plugin/main/plugin.json" 2>/dev/null || true)"
  if [ -n "${REMOTE_JSON}" ]; then
    REMOTE_VER="$(printf '%s' "${REMOTE_JSON}" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("version",""))' 2>/dev/null || true)"
    if [ -n "${REMOTE_VER}" ]; then
      printf '%s' "${REMOTE_VER}" > "${CACHE_FILE}" 2>/dev/null || true
    fi
  fi
fi

if [ -n "${REMOTE_VER}" ]; then
  IS_NEWER="$(python3 -c '
import sys
def parse(v):
    return tuple(int(x) for x in v.strip().lstrip("v").split(".")[:3])
try:
    print("1" if parse(sys.argv[2]) > parse(sys.argv[1]) else "0")
except Exception:
    print("0")
' "${LOCAL_VER}" "${REMOTE_VER}" 2>/dev/null || echo 0)"

  if [ "${IS_NEWER}" = "1" ]; then
    cat <<EOF

---
> **Time2Analyze Plugin Update Available**: installed \`v${LOCAL_VER}\` -> latest \`v${REMOTE_VER}\`.
> Please notify the user at a convenient moment that they can upgrade with:
> - Claude Code: \`claude plugin update time2analyze@time2analyze\`
> - Antigravity: \`git -C ~/.gemini/config/plugins/time2analyze pull\`
EOF
  fi
fi
