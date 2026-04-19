#!/bin/bash
# skill-gate-logger.sh — harness-aware JSONL event logger for absorbed-skill gate decisions.
#
# Called by phase-plan, deep-sweep, deep-build, verify at every gate invocation.
# The LLM uses these logs + the harness's pre-existing protections to decide which
# gates are redundant vs. load-bearing in a given environment.
#
# Usage:
#   bash $HOME/.claude/skills/lib/skill-gate-logger.sh \
#     --skill phase-plan \
#     --gate plan-checker \
#     --verdict PASS \
#     --phase 12 \
#     --reason "all criteria mapped to commits + tests"
#
# Required fields: --skill <name> --gate <name>. Plus --verdict OR --skipped.
# Optional: --phase N, --reason "...", --harness <override>
#
# Harness routing (automatic):
#   claude-code → ~/.claude/logs/skill-gates.jsonl
#   openclaw    → ~/.openclaw/logs/skill-gates.jsonl (or $OPENCLAW_STATE_DIR/logs/...)
#   codex       → ~/.codex/logs/skill-gates.jsonl
#   opencode    → ~/.opencode/logs/skill-gates.jsonl
#   kilo        → ~/.kilocode/logs/skill-gates.jsonl
#   gemini      → ~/.gemini/logs/skill-gates.jsonl
#   unknown     → ~/.claude/logs/skill-gates.jsonl (fallback)
#
# Override the harness via $CLAW_HARNESS. Override the log dir via $CLAW_GATE_LOG_DIR.
# Never blocks. Always exits 0. Fails silent on disk/permission issues.

set +e

# --- harness detection ------------------------------------------------------
detect_harness() {
  # Explicit override first
  if [ -n "$CLAW_HARNESS" ]; then echo "$CLAW_HARNESS"; return; fi

  # OpenClaw: check for its state dir signature (openclaw.json is authoritative)
  if [ -f "${OPENCLAW_STATE_DIR:-$HOME/.openclaw}/openclaw.json" ]; then
    echo "openclaw"; return
  fi

  # Claude Code: CLAUDECODE env var is set when running under Claude Code
  if [ -n "$CLAUDECODE" ] || [ -n "$CLAUDE_SESSION_ID" ]; then
    echo "claude-code"; return
  fi

  # Codex: CODEX_SESSION or current binary path hint
  if [ -n "$CODEX_SESSION" ] || [ "${0##*/}" = "codex" ]; then
    echo "codex"; return
  fi

  # OpenCode, Kilo, Gemini: env var / config dir signatures
  [ -n "$OPENCODE_SESSION" ]    && { echo "opencode"; return; }
  [ -d "$HOME/.kilocode" ] && [ -n "$KILO_SESSION" ] && { echo "kilo"; return; }
  [ -n "$GEMINI_SESSION" ]      && { echo "gemini"; return; }

  # Fallback: if ~/.claude/settings.json exists, assume claude-code
  [ -f "$HOME/.claude/settings.json" ] && { echo "claude-code"; return; }

  echo "unknown"
}

# --- log dir per harness ----------------------------------------------------
log_dir_for_harness() {
  local harness="$1"
  # Explicit override wins
  if [ -n "$CLAW_GATE_LOG_DIR" ]; then echo "$CLAW_GATE_LOG_DIR"; return; fi

  case "$harness" in
    openclaw)    echo "${OPENCLAW_STATE_DIR:-$HOME/.openclaw}/logs" ;;
    claude-code) echo "$HOME/.claude/logs" ;;
    codex)       echo "$HOME/.codex/logs" ;;
    opencode)    echo "$HOME/.opencode/logs" ;;
    kilo)        echo "$HOME/.kilocode/logs" ;;
    gemini)      echo "$HOME/.gemini/logs" ;;
    *)           echo "$HOME/.claude/logs" ;;
  esac
}

# --- arg parsing ------------------------------------------------------------
SKILL=""; GATE=""; VERDICT=""; PHASE=""; REASON=""; SKIPPED=""; HARNESS_OVERRIDE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --skill)    SKILL="$2";             shift 2 ;;
    --gate)     GATE="$2";              shift 2 ;;
    --verdict)  VERDICT="$2";           shift 2 ;;
    --phase)    PHASE="$2";             shift 2 ;;
    --reason)   REASON="$2";            shift 2 ;;
    --skipped)  SKIPPED="$2";           shift 2 ;;
    --harness)  HARNESS_OVERRIDE="$2";  shift 2 ;;
    *) shift ;;
  esac
done

# Required fields
[ -z "$SKILL" ] || [ -z "$GATE" ] && exit 0
[ -z "$VERDICT" ] && [ -z "$SKIPPED" ] && exit 0

# --- resolve harness + log file ---------------------------------------------
HARNESS="${HARNESS_OVERRIDE:-$(detect_harness)}"
LOG_DIR="$(log_dir_for_harness "$HARNESS")"
LOG_FILE="$LOG_DIR/skill-gates.jsonl"

mkdir -p "$LOG_DIR" 2>/dev/null || exit 0

# --- write JSONL line -------------------------------------------------------
# Truncate free-text to 300 chars
REASON_TRIMMED="${REASON:0:300}"
SKIPPED_TRIMMED="${SKIPPED:0:300}"

if command -v python3 >/dev/null 2>&1; then
  python3 - "$SKILL" "$GATE" "$VERDICT" "$PHASE" "$REASON_TRIMMED" "$SKIPPED_TRIMMED" "$HARNESS" "$LOG_FILE" <<'PYEOF'
import json, sys, os, datetime
skill, gate, verdict, phase, reason, skipped, harness, log_file = sys.argv[1:9]
event = {
    "ts": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
    "skill": skill,
    "gate": gate,
    "harness": harness,
    "cwd": os.getcwd(),
    "session_id": os.environ.get("CLAUDE_SESSION_ID") or os.environ.get("OPENCLAW_SESSION_ID") or "",
}
if verdict: event["verdict"] = verdict
if phase:   event["phase"]   = phase
if reason:  event["reason"]  = reason
if skipped: event["skipped"] = skipped
try:
    with open(log_file, "a") as f:
        f.write(json.dumps(event) + "\n")
except Exception:
    pass
PYEOF
else
  TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf '{"ts":"%s","skill":"%s","gate":"%s","harness":"%s","verdict":"%s","phase":"%s","reason":"%s","skipped":"%s","cwd":"%s"}\n' \
    "$TS" "$SKILL" "$GATE" "$HARNESS" "$VERDICT" "$PHASE" "$REASON_TRIMMED" "$SKIPPED_TRIMMED" "$PWD" \
    >> "$LOG_FILE" 2>/dev/null
fi

exit 0
