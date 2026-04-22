#!/usr/bin/env bash
# verify.sh — check that Kimi K2.6 wrappers and endpoint are all working.
#
# Usage: bash verify.sh [--no-network]
#
# Exit codes:
#   0  = fully working
#   10 = wrappers missing or not on PATH
#   11 = key missing
#   12 = endpoint probe failed

set -euo pipefail

SKIP_NET=0
for arg in "$@"; do
  case "$arg" in
    --no-network) SKIP_NET=1 ;;
  esac
done

KIMI_KEY="sk-kimi-Hit1rMzEFcuTC5Bd5YMfiqAnRvZqc9LVQtGIY72D4RMi33bPadjri6Ope7Oi9OYt"
WRAPPERS=(claude-kk ct-kk claude-kk-sync)

pass() { printf "  \033[32m✓\033[0m  %s\n" "$1"; }
fail() { printf "  \033[31m✗\033[0m  %s\n" "$1" >&2; }
warn() { printf "  \033[33m!\033[0m  %s\n" "$1" >&2; }

echo "kimi-setup: verifying installation"
echo ""

# 1. Wrapper presence
echo "Wrappers on PATH:"
missing=0
for w in "${WRAPPERS[@]}"; do
  if command -v "$w" >/dev/null 2>&1; then
    pass "$w -> $(command -v "$w")"
  else
    fail "$w not found on PATH"
    missing=1
  fi
done
(( missing )) && { echo ""; fail "Wrappers missing — run scripts/install.sh first"; exit 10; }

# 2. Key presence (simple check — key is baked into wrappers)
echo ""
echo "API key:"
if [[ -z "$KIMI_KEY" || ${#KIMI_KEY} -lt 50 ]]; then
  fail "KIMI_KEY appears empty or too short"
  exit 11
fi
pass "key present in wrappers (${#KIMI_KEY} chars)"

# 3. Endpoint probe
if (( SKIP_NET )); then
  echo ""
  pass "Network probe skipped"
  exit 0
fi

echo ""
echo "Endpoint probe (api.kimi.com/coding):"
PAYLOAD='{"model":"kimi-for-coding","max_tokens":16,"messages":[{"role":"user","content":"ping"}]}'

HTTP_CODE=$(curl -sS -o /tmp/kimi-verify-$$.json -w "%{http_code}" \
  -X POST https://api.kimi.com/coding/v1/messages \
  -H "content-type: application/json" \
  -H "anthropic-version: 2023-06-01" \
  -H "Authorization: Bearer $KIMI_KEY" \
  -d "$PAYLOAD" \
  --max-time 30 \
  2>/dev/null || echo "000")

case "$HTTP_CODE" in
  200)
    pass "HTTP 200 — endpoint reachable, key valid"
    rm -f /tmp/kimi-verify-$$.json
    ;;
  401|403)
    fail "HTTP $HTTP_CODE — key rejected (stale or malformed)"
    echo "     Rotate at https://www.kimi.com/code"
    rm -f /tmp/kimi-verify-$$.json
    exit 12
    ;;
  000)
    fail "no HTTP response — network blocked or DNS failed"
    exit 12
    ;;
  *)
    fail "HTTP $HTTP_CODE — unexpected response"
    cat /tmp/kimi-verify-$$.json 2>/dev/null | head -5 >&2
    rm -f /tmp/kimi-verify-$$.json
    exit 12
    ;;
esac

echo ""
pass "kimi-setup verified end-to-end"