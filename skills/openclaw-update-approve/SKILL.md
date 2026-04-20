---
name: openclaw-update-approve
description: >
  Handle explicit approval or cancellation of a pending OpenClaw update by
  checking the pending state and running or cancelling the update workflow.
metadata:
  author: podhi
  version: 1.0.0
related_skills: [gstack-ship, gstack-guard, gstack-careful]
---

# SKILL: openclaw-update-approve
# Triggered by: AR saying "approve openclaw update" or "cancel openclaw update"
# Version: 1.0 | Owner: Podhi | Created: 2026-03-30

## When to activate
- AR says "approve openclaw update", "yes update", "go ahead with the update", or similar explicit approval
- AR says "cancel openclaw update", "cancel the update", "hold off on the update"

## On APPROVE

1. Read state file to confirm we have a pending update:
   `cat /home/podhi/.openclaw/workspace/orchestration/reports/openclaw-updates/pending-update.json`

2. Confirm installed + latest versions from the state file

3. Spawn a codex-worker or ops-runner subagent with the approval handler prompt:
   `/home/podhi/.openclaw/workspace/scripts/openclaw-update-pipeline/APPROVAL_HANDLER_PROMPT.md`

4. Report to AR: "Executing OpenClaw update {installed} → {latest}. Will report back when done."

## On CANCEL

1. Read state file
2. Update status to "cancelled"
3. Report to AR: "Update cancelled. Still on {installed}. Will re-check in 12 hours."

## On no pending update

If state file doesn't exist or status != "pending-approval":
Report: "No pending OpenClaw update found. Currently on {current_version}."

## related_skills
- gstack-ship
- gstack-guard
- gstack-careful
