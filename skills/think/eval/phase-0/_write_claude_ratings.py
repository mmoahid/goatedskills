#!/usr/bin/env python3
"""One-shot writer for Claude in-context ratings on the 15 disagreement prompts."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATINGS_DIR = HERE / "ratings"
PROMPTS = json.loads((HERE / "prompts.json").read_text())["prompts"]
PROMPT_BY_ID = {p["id"]: p for p in PROMPTS}

# Format: (id, baseline, single, composed, best, rationale)
RATINGS = [
    (1, 6, 6, 6, "baseline",
     "All three reach the same 'don't migrate' verdict. Baseline's directness with concrete decision framework and 3 alternatives (incremental ECS, EKS-for-one-workload, deepen ECS) is most actionable. Composed adds explicit SRE-burnout failure mode and structured re-evaluation gate but at process cost; single's 4-voice format is competitive. Tiebreak: actionability wins."),
    (2, 6, 6, 7, "composed",
     "Composed surfaces a non-obvious third path (90-day advisor/contractor period before equity lock-in) and 'kill criteria with spouse' framework that neither baseline nor single articulate. The WRAP→pre-mortem→council pipeline turns a binary stay/leave question into a structured negotiation with explicit fallback. This is exactly where composition adds value — high-ambiguity life decisions with negotiable parameters."),
    (3, 7, 5, 6, "baseline",
     "Baseline gives the cleanest week-by-week hardening plan with concrete deliverables and ownership splits across the Rust/Python camps — directly actionable for the 8-week deadline. Composed's pre-mortem insight ('Rust failure = unrecoverable in 8 weeks vs. Python failure = recoverable') is sharp but doesn't change the action. Single's lane-by-lane comparison is rigorous but lacks tactical week-by-week."),
    (6, 7, 5, 6, "baseline",
     "Baseline's pedagogy is exceptional: weighted-averaging-with-context-aware-weights intuition first, then Q/K/V analogy table, then rigorous math with proper notation. Composed's five-whys feels artificial here (the 'why' chain doesn't deepen understanding the way the analogy does). Single's progressive Feynman rounds are good but baseline's structure is tighter."),
    (10, 7, 6, 6, "baseline",
     "Baseline takes the prompt seriously: traces from network bytes (Certificate Message structure) through OpenSSL's X509_verify_cert path to the three concrete root causes with server/client fix mapping. Composed's five-whys + feynman is slightly redundant — both arms reach similar pedagogical depth, but baseline's technical specificity (AIA chasing, NODE_EXTRA_CA_CERTS, fullchain.pem) wins for a working engineer."),
    (11, 5, 6, 7, "composed",
     "Composed's recursive→red-team→verify produces a substantively better answer for security verification: enumerates 6 attack vectors with feasibility ratings, traces the actual exploitation chain (compromise→lock→discover bypass_lock writable→re-authenticate), audits invariants explicitly ('locked accounts unconditionally barred — VIOLATED'), and verdicts 'not a bugfix — security policy change'. Baseline asks the right questions; composed runs the analysis. Single's Plan/Locate/Extract/Solve format is methodical but doesn't go adversarial."),
    (12, 7, 5, 6, "baseline",
     "Baseline's asyncpg deep-dive is expert-level diagnostic work — psycopg2-vs-asyncpg comparison table, prepared-statement automatic behavior, binary protocol implications, pool semantics, specific failure modes. Composed's 5-why iteration is methodical but lacks the technical specificity. For a SRE responding to a latency spike, baseline's depth wins; composed's structure is teaching the methodology, not solving the problem."),
    (13, 6, 6, 7, "composed",
     "All three correctly compute actual accuracy as 86.07% and identify the 94% claim as wrong. Composed's red-team-analysis adds the sharpest framing — 'what is the 94% claim hiding?' — with attack-vector table including 'is this incompetence or deception?' for an audit context. Baseline's structure is also excellent; composed edges it for the explicit adversarial framing on a verification/audit task."),
    (15, 6, 5, 7, "composed",
     "Composed's word-by-word change extraction (matching the legal-audit context) followed by red-team scenarios where v2 exposes more than v1 (data breach with regulatory fines, third-party IP suit) is the right rigor for contract review. Baseline's tabular comparison is solid but less adversarial. Single's recursive-reasoning format is methodical but doesn't fully exploit the legal-attack-surface analysis."),
    (18, 7, 5, 6, "baseline",
     "For a creative-naming task, baseline's 5 names (Forge, Trench, Anvil, Drift, Kindle) with 1-line rationales is exactly what the prompt asked for — concise, evocative, all verb-able. Single's 5-fictional-agents is theatrical and inflates word count without improving outputs. Composed's SCAMPER+MOA process is interesting but the final 5 names (Helm, Sift, Loom, Surge, Whet) aren't measurably better than baseline's. Directness wins for creative deliverables."),
    (24, 6, 6, 7, "composed",
     "Composed's 5-whys ('why is scaling hard? → analytics on OLTP → no warehouse → team bandwidth → no SLO ownership → ROOT: organizational pattern not technical limit') reaches a non-obvious org-causal insight that neither single's pure red-team nor baseline's tabular workload-vs-DynamoDB analysis articulates. The conclusion 'change your data architecture not your engine' is the genuinely useful reframe."),
    (26, 7, 5, 6, "baseline",
     "For a 3-sprint admin-dashboard rebuild, baseline's structure is pragmatic gold: pre-sprint discovery, then sprint-by-sprint with workstream/deliverable, plus 'what this plan deliberately avoids' (big-bang, role-based-not-permission-based, premature API rewrites). Composed's atomic decomposition is rigorous but at 7962 chars is verbose for a sprint-plan document. Tighter wins for execution planning."),
    (27, 6, 5, 7, "composed",
     "Django-monolith-to-microservices is the kind of 200K-DAU complex multi-step problem where composition pays off. Composed's bounded-context table with extraction difficulty + service candidates + 'Month 8 stall scenario' identification (the migration-death-zone where content/feed extraction stalls) is uniquely valuable. Baseline's strangler-fig + outbox-code is sharp tactically but doesn't surface the death-zone dynamic explicitly."),
    (28, 7, 5, 6, "baseline",
     "For SOC 2 90-day execution, baseline's day-by-day plan with key success metrics ('100% MFA enrollment by Day 21', 'auditor engaged by Day 75') and the front-loaded observation period is the cleanest action document. Composed's Day-90-outcome reality check ('audit-ready not audit-complete') is a sharp insight worth keeping but doesn't change the bulk of the plan."),
    (29, 7, 5, 6, "baseline",
     "For a 6-month ML curriculum, baseline's month-by-month progression with weekly focus + deliverables + 'just-in-time theory' principle is concrete and motivating. Composed's jobs-to-be-done framing at the start ('clarify ML Engineer endpoint, not researcher') is helpful but the rest of composed largely retraces baseline's structure with more verbosity. Single's pure decomposition lacks the week-level concreteness."),
]

written = []
for entry in RATINGS:
    pid, b, s, c, best, rationale = entry
    record = {
        "judge": "claude",
        "id": pid,
        "category": PROMPT_BY_ID[pid]["category"],
        "scores_by_arm": {"baseline": b, "single": s, "composed": c},
        "best_arm": best,
        "rationale": rationale,
        "model": "claude-opus-4-7 (in-context)",
        "method": "Read 3 outputs per prompt; rated 1-7 on substance/accuracy/structure/actionability/fitness-to-prompt. Disagreement-set tiebreaker.",
    }
    out_path = RATINGS_DIR / f"{pid:02d}-claude.json"
    out_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    written.append(pid)

print(f"Wrote {len(written)} Claude ratings: {written}")
