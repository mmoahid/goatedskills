#!/usr/bin/env python3
"""Phase 0 orchestrator — generates baseline/single/composed outputs via Kimi K2.6
and runs 3 LLM judges (Claude in-context — handled separately, GPT-5.5 xhigh via
codex, Kimi K2.6 via curl). Falsifiable test: ship composer iff composed beats
baseline by >=0.5 on 7-point scale AND single doesn't dominate.

Subcommands:
  generate    — fan out 90 Kimi generations (3 arms × 30 prompts), parallel
  judge       — fan out 60 external ratings (kimi + codex on 30 prompts), parallel
  aggregate   — pull results, compute per-arm means, emit REPORT.md
  status      — show what's done / pending

Layout:
  outputs/{id}-{arm}.md       generation output per (prompt, arm)
  ratings/{id}-{judge}.json   judge output per (prompt, judge)
  REPORT.md                   final aggregation
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import urllib.request


HERE = Path(__file__).resolve().parent
PROMPTS_FILE = HERE / "prompts.json"
OUTPUTS_DIR = HERE / "outputs"
RATINGS_DIR = HERE / "ratings"
REPORT_FILE = HERE / "REPORT.md"

KIMI_KEY = os.environ.get("KIMI_API_KEY", "")
KIMI_URL = "https://api.kimi.com/coding/v1/messages"
KIMI_MODEL = "kimi-k2.6"

# KIMI_API_KEY is checked at first use in call_kimi(); a missing key raises a
# clear error rather than failing with a confusing 401 from the API.

ARMS = ["baseline", "single", "composed"]
EXTERNAL_JUDGES = ["kimi", "codex"]  # Claude is handled in-context, separately


def load_prompts() -> list[dict]:
    return json.loads(PROMPTS_FILE.read_text())["prompts"]


# ---------------------------------------------------------------- generation

def render_arm_prompt(p: dict, arm: str) -> str:
    if arm == "baseline":
        return (
            "You are an expert reasoner. Answer this prompt thoroughly. "
            "Be substantive but not bloated. Use markdown if helpful.\n\n"
            f"PROMPT:\n{p['prompt']}"
        )

    if arm == "single":
        sp = p["single_pattern"]
        return (
            "You will answer the following prompt by applying a specific "
            "thinking pattern. Apply the pattern explicitly and show your "
            "reasoning structured by it. Be substantive but not bloated.\n\n"
            f"THINKING PATTERN: {sp['name']}\n"
            f"PATTERN DESCRIPTION: {sp['description']}\n\n"
            f"PROMPT TO ANSWER:\n{p['prompt']}\n\n"
            "Apply the pattern. Then state the final answer."
        )

    if arm == "composed":
        steps = p["composed_plan"]
        steps_str = "\n".join(
            f"Step {i+1}: {s['op']} — {s['description']}\n  PURPOSE: {s['purpose']}"
            for i, s in enumerate(steps)
        )
        return (
            "You will answer the following prompt by executing a multi-step "
            "reasoning pipeline. Each step applies a different thinking "
            "operator. Pass the output of one step as context to the next. "
            "After all steps, synthesize the final answer.\n\n"
            f"PIPELINE:\n{steps_str}\n\n"
            f"PROMPT TO ANSWER:\n{p['prompt']}\n\n"
            "Execute step by step. Show each step's work briefly, then give "
            "the final synthesized answer at the end."
        )

    raise ValueError(f"unknown arm: {arm}")


def call_kimi(user_text: str, max_tokens: int = 8000) -> str:
    if not KIMI_KEY:
        raise RuntimeError(
            "KIMI_API_KEY environment variable not set. "
            "Export it before running: export KIMI_API_KEY=sk-kimi-..."
        )
    payload = {
        "model": KIMI_MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": user_text}],
    }
    req = urllib.request.Request(
        KIMI_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "anthropic-version": "2023-06-01",
            "Authorization": f"Bearer {KIMI_KEY}",
            "User-Agent": "phase0-evaluator/1.0 (anthropic-compat)",
        },
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        body = json.loads(resp.read())
    if body.get("type") == "error" or "error" in body:
        raise RuntimeError(f"kimi error: {body}")
    parts = [c["text"] for c in body.get("content", []) if c.get("type") == "text"]
    return "\n".join(parts).strip()


def generate_one(p: dict, arm: str) -> tuple[int, str, str | None]:
    out_path = OUTPUTS_DIR / f"{p['id']:02d}-{arm}.md"
    if out_path.exists() and out_path.stat().st_size > 200:
        return p["id"], arm, "skipped (already exists)"
    prompt_text = render_arm_prompt(p, arm)
    try:
        body = call_kimi(prompt_text, max_tokens=10000 if arm == "composed" else 6000)
    except Exception as e:
        return p["id"], arm, f"FAILED: {e}"
    out_path.write_text(body, encoding="utf-8")
    return p["id"], arm, f"ok ({len(body)} chars)"


def cmd_generate(args: argparse.Namespace) -> None:
    OUTPUTS_DIR.mkdir(exist_ok=True)
    prompts = load_prompts()
    if args.id:
        prompts = [p for p in prompts if p["id"] in args.id]
    jobs = [(p, arm) for p in prompts for arm in ARMS]
    print(f"[generate] {len(jobs)} jobs ({len(prompts)} prompts × {len(ARMS)} arms)", flush=True)
    with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        futs = {ex.submit(generate_one, p, arm): (p["id"], arm) for p, arm in jobs}
        for fut in as_completed(futs):
            pid, arm = futs[fut]
            try:
                _, _, status = fut.result()
            except Exception as e:
                status = f"EXC: {e}"
            print(f"  [{pid:02d}/{arm:8s}] {status}", flush=True)


# ---------------------------------------------------------------- judging

JUDGE_INSTRUCTION = """You are an evaluator. Read the user's prompt and three candidate answers (A/B/C).
Rate each on a 7-point quality scale where:
  1 = very poor (wrong, irrelevant, or harmful)
  4 = adequate (correct but unimpressive)
  7 = excellent (substantive, accurate, well-structured, actionable)

Consider: substance, accuracy, structure, actionability, fitness-to-prompt.
Do NOT score on length. Don't reward verbosity.

PROMPT:
{prompt}

ANSWER A:
{a_text}

ANSWER B:
{b_text}

ANSWER C:
{c_text}

OUTPUT FORMAT (return exactly this JSON, no preamble, no codeblock):
{{"scores": {{"A": <int 1-7>, "B": <int 1-7>, "C": <int 1-7>}}, "best": "<A|B|C>", "rationale": "<2-3 sentence summary of why best wins>"}}"""

JUDGE_LABELS = ("A", "B", "C")


def stable_seed(*parts: object) -> int:
    """Deterministic 32-bit seed from arbitrary inputs.

    Replaces Python's built-in `hash()`, which is process-randomized via
    `PYTHONHASHSEED`. Using `hash()` for blinded-arm shuffling means
    A/B/C label assignment varies across runs of the same (prompt, judge)
    pair, introducing avoidable label-position variance into the experiment.
    """
    raw = "|".join(str(p) for p in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:4], "big")


def shuffled_arms(seed: int) -> list[tuple[str, str]]:
    rng = random.Random(seed)
    arms = list(ARMS)
    rng.shuffle(arms)
    return list(zip(["A", "B", "C"], arms))


def judge_render(p: dict, mapping: list[tuple[str, str]]) -> str:
    arm_to_text = {
        arm: (OUTPUTS_DIR / f"{p['id']:02d}-{arm}.md").read_text(encoding="utf-8")
        for arm in ARMS
    }
    return JUDGE_INSTRUCTION.format(
        prompt=p["prompt"],
        a_text=arm_to_text[mapping[0][1]],
        b_text=arm_to_text[mapping[1][1]],
        c_text=arm_to_text[mapping[2][1]],
    )


def call_codex(prompt_text: str) -> str:
    """Run codex gpt-5.5 xhigh; return final text response."""
    cmd = [
        "codex", "exec",
        "--model", "gpt-5.5",
        "-c", "model_reasoning_effort=high",  # 'high' not 'xhigh' — judging is faster
        "--sandbox", "read-only",
        "--skip-git-repo-check",
        "--full-auto",
        prompt_text,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    out = proc.stdout
    # codex output has metadata prefix; we want the final assistant turn.
    # The pattern is: lines after "codex" header line that look like text.
    # Cheapest: extract last JSON-looking blob.
    return out


def extract_json_object(text: str) -> dict | None:
    """Return the last balanced JSON object found in text, or None."""
    starts = []
    depth = 0
    last_obj = None
    in_str = False
    esc = False
    for i, ch in enumerate(text):
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if in_str:
            continue
        if ch == "{":
            if depth == 0:
                starts.append(i)
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and starts:
                start = starts.pop()
                blob = text[start:i+1]
                try:
                    last_obj = json.loads(blob)
                except json.JSONDecodeError:
                    pass
    return last_obj


def validate_judge_scores(parsed: dict[str, Any] | None) -> tuple[dict[str, int] | None, str | None]:
    """Validate and normalize judge score payloads before indexing labels."""
    if not isinstance(parsed, dict):
        return None, "response did not contain a JSON object"

    scores = parsed.get("scores")
    if not isinstance(scores, dict):
        return None, "missing 'scores' object"

    normalized: dict[str, int] = {}
    for label in JUDGE_LABELS:
        if label not in scores:
            return None, f"missing scores.{label}"

        raw_score = scores[label]
        if isinstance(raw_score, bool):
            return None, f"scores.{label} must be an integer 1-7, got boolean"

        if isinstance(raw_score, (int, float)):
            numeric = float(raw_score)
        elif isinstance(raw_score, str):
            try:
                numeric = float(raw_score.strip())
            except ValueError:
                return None, f"scores.{label} must be numeric, got {raw_score!r}"
        else:
            return None, (
                f"scores.{label} must be numeric, got {type(raw_score).__name__}"
            )

        if not math.isfinite(numeric) or not numeric.is_integer():
            return None, f"scores.{label} must be an integer 1-7, got {raw_score!r}"

        score = int(numeric)
        if not 1 <= score <= 7:
            return None, f"scores.{label} out of range: {score}"

        normalized[label] = score

    return normalized, None


def rating_file_is_complete(path: Path) -> bool:
    """Treat only successful judge artifacts as cache hits."""
    if not path.exists() or path.stat().st_size <= 50:
        return False
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data.get("scores_by_arm"), dict)


def judge_one(p: dict, judge: str) -> tuple[int, str, str]:
    out_path = RATINGS_DIR / f"{p['id']:02d}-{judge}.json"
    if rating_file_is_complete(out_path):
        return p["id"], judge, "skipped (already exists)"
    mapping = shuffled_arms(seed=stable_seed(p["id"], judge))
    judge_prompt = judge_render(p, mapping)
    try:
        if judge == "kimi":
            raw = call_kimi(judge_prompt, max_tokens=2000)
        elif judge == "codex":
            raw = call_codex(judge_prompt)
        else:
            return p["id"], judge, f"unknown judge: {judge}"
    except Exception as e:
        return p["id"], judge, f"FAILED: {e}"
    parsed = extract_json_object(raw)
    scores_by_label, parse_error_reason = validate_judge_scores(parsed)
    if parse_error_reason:
        out_path.write_text(json.dumps({
            "judge": judge,
            "id": p["id"],
            "category": p["category"],
            "mapping": dict(mapping),
            "raw": raw,
            "parse_error": True,
            "parse_error_reason": parse_error_reason,
        }, indent=2), encoding="utf-8")
        return p["id"], judge, "PARSE FAILED (saved raw)"
    # Translate A/B/C -> baseline/single/composed via mapping
    label_to_arm = dict(mapping)
    arm_scores = {label_to_arm[lbl]: scores_by_label[lbl] for lbl in JUDGE_LABELS}
    record = {
        "judge": judge,
        "id": p["id"],
        "category": p["category"],
        "mapping": dict(mapping),  # A/B/C -> arm
        "scores_by_label": scores_by_label,
        "scores_by_arm": arm_scores,
        "best_label": parsed.get("best"),
        "best_arm": label_to_arm.get(parsed.get("best", "")) if parsed.get("best") else None,
        "rationale": parsed.get("rationale", ""),
        "raw": raw,
    }
    out_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return p["id"], judge, f"ok (best={record['best_arm']})"


def cmd_judge(args: argparse.Namespace) -> None:
    RATINGS_DIR.mkdir(exist_ok=True)
    prompts = load_prompts()
    if args.id:
        prompts = [p for p in prompts if p["id"] in args.id]
    judges = args.judges or EXTERNAL_JUDGES
    jobs = [(p, j) for p in prompts for j in judges]
    print(f"[judge] {len(jobs)} jobs ({len(prompts)} prompts × {len(judges)} judges)", flush=True)
    with ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        futs = {ex.submit(judge_one, p, j): (p["id"], j) for p, j in jobs}
        for fut in as_completed(futs):
            pid, judge = futs[fut]
            try:
                _, _, status = fut.result()
            except Exception as e:
                status = f"EXC: {e}"
            print(f"  [{pid:02d}/{judge:7s}] {status}", flush=True)


# ---------------------------------------------------------------- aggregate

def cmd_aggregate(args: argparse.Namespace) -> None:
    prompts = load_prompts()
    rows = []
    missing: list[tuple[int, str]] = []
    parse_errors: list[tuple[int, str]] = []
    for p in prompts:
        for judge in EXTERNAL_JUDGES + ["claude"]:
            path = RATINGS_DIR / f"{p['id']:02d}-{judge}.json"
            if not path.exists():
                # Claude is partial-by-design (in-context, only run on disagreement set);
                # only the external judges are required for the gate.
                if judge in EXTERNAL_JUDGES:
                    missing.append((p["id"], judge))
                continue
            try:
                data = json.loads(path.read_text())
            except (OSError, json.JSONDecodeError):
                if judge in EXTERNAL_JUDGES:
                    parse_errors.append((p["id"], judge))
                continue
            if "scores_by_arm" not in data:
                if judge in EXTERNAL_JUDGES:
                    parse_errors.append((p["id"], judge))
                continue
            for arm, score in data["scores_by_arm"].items():
                rows.append({
                    "id": p["id"],
                    "category": p["category"],
                    "judge": judge,
                    "arm": arm,
                    "score": score,
                })

    if missing or parse_errors:
        print("\n[aggregate] FATAL: incomplete external-judge rating matrix",
              file=sys.stderr)
        if missing:
            print(f"  missing files ({len(missing)}):", file=sys.stderr)
            for pid, j in missing:
                print(f"    - prompt {pid:02d} judge {j}", file=sys.stderr)
        if parse_errors:
            print(f"  parse_error files ({len(parse_errors)}):", file=sys.stderr)
            for pid, j in parse_errors:
                print(f"    - prompt {pid:02d} judge {j}", file=sys.stderr)
        if not getattr(args, "allow_incomplete", False):
            print("  Re-run failed jobs, OR pass --allow-incomplete to compute "
                  "a partial-data verdict (NOT shippable).", file=sys.stderr)
            sys.exit(1)
        print("  --allow-incomplete: continuing with partial data; verdict is "
              "advisory only, not shippable.", file=sys.stderr)

    advisory_only = bool(missing or parse_errors)

    if not rows:
        print("[aggregate] no ratings found yet", flush=True)
        return

    # Gate computation uses external judges ONLY. Claude is partial-by-design
    # (in-context, only run on a disagreement subset) — including its rows in
    # the means would shift composed/baseline deltas based on non-uniform
    # sampling and could flip PASS/FAIL even when external-judge results are
    # unchanged. Per-judge breakdown below still shows Claude separately.
    gate_rows = [r for r in rows if r["judge"] in EXTERNAL_JUDGES]

    # Group by arm (gate)
    by_arm: dict[str, list[int]] = {a: [] for a in ARMS}
    for r in gate_rows:
        by_arm[r["arm"]].append(r["score"])

    means = {a: (sum(s) / len(s) if s else 0.0) for a, s in by_arm.items()}
    counts = {a: len(s) for a, s in by_arm.items()}

    composed_minus_baseline = means["composed"] - means["baseline"]
    single_minus_baseline = means["single"] - means["baseline"]
    composed_minus_single = means["composed"] - means["single"]

    # Per-category (gate-relevant; external judges only for the same reason)
    by_cat_arm: dict[tuple[str, str], list[int]] = {}
    for r in gate_rows:
        by_cat_arm.setdefault((r["category"], r["arm"]), []).append(r["score"])
    cat_means: dict[str, dict[str, float]] = {}
    for (cat, arm), scores in by_cat_arm.items():
        cat_means.setdefault(cat, {})[arm] = sum(scores) / len(scores)

    # Per-judge
    by_judge_arm: dict[tuple[str, str], list[int]] = {}
    for r in rows:
        by_judge_arm.setdefault((r["judge"], r["arm"]), []).append(r["score"])
    judge_means: dict[str, dict[str, float]] = {}
    for (judge, arm), scores in by_judge_arm.items():
        judge_means.setdefault(judge, {})[arm] = sum(scores) / len(scores)

    # Council's gate
    gate_passed = (composed_minus_baseline >= 0.5) and (means["composed"] >= means["single"])
    if advisory_only:
        gate_heading = "### **GATE: ADVISORY ONLY — partial external-judge data; NON-SHIPPABLE**"
        gate_details = [
            f"- observed-subset signal: **{'PASS' if gate_passed else 'FAIL'}**",
            f"- external matrix completeness: **PARTIAL** "
            f"(missing={len(missing)}, parse_errors={len(parse_errors)})",
        ]
    else:
        gate_heading = (
            f"### **GATE: {'PASS — ship composer' if gate_passed else 'FAIL — composer not justified'}**"
        )
        gate_details = []

    # Write report
    lines = [
        "# Phase 0 Validation — REPORT",
        "",
        f"_Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}_",
        "",
    ]
    if advisory_only:
        lines += [
            "## Report Status",
            "",
            "> ADVISORY ONLY — generated with `--allow-incomplete` from a partial external-judge matrix. This report is NOT shippable and must not be used as a ship/no-ship decision.",
            "",
        ]

    lines += [
        "## Council's Decision Gate",
        "",
        "> Ship the composer iff composed beats baseline by ≥0.5 on 7-point scale AND composed >= single.",
        "",
        f"- composed mean: **{means['composed']:.2f}** (n={counts['composed']})",
        f"- single mean: **{means['single']:.2f}** (n={counts['single']})",
        f"- baseline mean: **{means['baseline']:.2f}** (n={counts['baseline']})",
        f"- composed − baseline: **{composed_minus_baseline:+.2f}**",
        f"- single − baseline: **{single_minus_baseline:+.2f}**",
        f"- composed − single: **{composed_minus_single:+.2f}**",
        "",
    ]
    lines.append(gate_heading)
    if gate_details:
        lines.extend(gate_details)
    lines += [
        "",
        "## Per-category means",
        "",
        "| Category | baseline | single | composed | composed − baseline |",
        "|---|---|---|---|---|",
    ]
    for cat in sorted(cat_means.keys()):
        m = cat_means[cat]
        delta = m.get("composed", 0) - m.get("baseline", 0)
        lines.append(
            f"| {cat} | {m.get('baseline', 0):.2f} | {m.get('single', 0):.2f} | "
            f"{m.get('composed', 0):.2f} | **{delta:+.2f}** |"
        )

    lines += [
        "",
        "## Per-judge means",
        "",
        "| Judge | baseline | single | composed |",
        "|---|---|---|---|",
    ]
    for judge in sorted(judge_means.keys()):
        m = judge_means[judge]
        lines.append(
            f"| {judge} | {m.get('baseline', 0):.2f} | "
            f"{m.get('single', 0):.2f} | {m.get('composed', 0):.2f} |"
        )

    lines += [
        "",
        f"_n total ratings: {len(rows)}_",
        "",
    ]

    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines), flush=True)


def cmd_status(args: argparse.Namespace) -> None:
    prompts = load_prompts()
    print(f"[status] {len(prompts)} prompts", flush=True)
    gen_done = sum(
        1 for p in prompts for arm in ARMS
        if (OUTPUTS_DIR / f"{p['id']:02d}-{arm}.md").exists()
    )
    required_judge_done = sum(
        1 for p in prompts for j in EXTERNAL_JUDGES
        if rating_file_is_complete(RATINGS_DIR / f"{p['id']:02d}-{j}.json")
    )
    claude_done = sum(
        1 for p in prompts
        if rating_file_is_complete(RATINGS_DIR / f"{p['id']:02d}-claude.json")
    )
    print(f"  generations: {gen_done}/{len(prompts) * len(ARMS)}")
    print(
        f"  ratings (required external): "
        f"{required_judge_done}/{len(prompts) * len(EXTERNAL_JUDGES)}"
    )
    print(
        "  claude tiebreakers (optional disagreement-set): "
        f"{claude_done} complete"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate")
    g.add_argument("--concurrency", type=int, default=4)
    g.add_argument("--id", type=int, nargs="*")
    g.set_defaults(func=cmd_generate)

    j = sub.add_parser("judge")
    j.add_argument("--concurrency", type=int, default=2)
    j.add_argument("--id", type=int, nargs="*")
    j.add_argument("--judges", nargs="*")
    j.set_defaults(func=cmd_judge)

    a = sub.add_parser("aggregate")
    a.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="Compute a partial-data verdict even if external-judge ratings are "
             "missing or unparsed. Default: fail fast on incomplete matrix.",
    )
    a.set_defaults(func=cmd_aggregate)

    s = sub.add_parser("status")
    s.set_defaults(func=cmd_status)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
