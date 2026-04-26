#!/usr/bin/env python3
"""B1 mini-experiment: stealth composition hypothesis.

Tests whether hiding pipeline scaffolding (step headings, operator names,
pipeline preambles) from the composed arm recovers the 'process tax' penalty
that codex penalizes in the original composed arm.

Target prompts: 16, 18, 21, 22, 23 (generation + critique categories where
original composed lost most to baseline).

Subcommands:
  generate  — generate stealth arm for 5 prompts via Kimi K2.6
  judge     — run kimi + codex judges comparing baseline/composed/stealth
  aggregate — compute per-prompt and aggregate results
  all       — run generate, judge, aggregate sequentially
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import urllib.request

HERE = Path(__file__).resolve().parent
PROMPTS_FILE = HERE / "prompts.json"
OUTPUTS_DIR = HERE / "outputs"
RATINGS_DIR = HERE / "ratings"

KIMI_KEY = os.environ.get("KIMI_API_KEY", "")
KIMI_URL = "https://api.kimi.com/coding/v1/messages"
KIMI_MODEL = "kimi-k2.6"

# KIMI_API_KEY is checked at first use in call_kimi(); a missing key raises a
# clear error rather than failing with a confusing 401 from the API.

TARGET_IDS = [16, 18, 21, 22, 23]
STEALTH_ARMS = ["baseline", "composed", "stealth"]
STEALTH_JUDGES = ["kimi", "codex"]


def load_prompts() -> list[dict]:
    return json.loads(PROMPTS_FILE.read_text())["prompts"]


def load_target_prompts() -> list[dict]:
    prompts = load_prompts()
    return [p for p in prompts if p["id"] in TARGET_IDS]


# ---------------------------------------------------------------- generation

def render_stealth_prompt(p: dict) -> str:
    """Build the stealth arm prompt: operators applied internally, zero scaffolding exposed."""
    steps = p["composed_plan"]
    op_lines = "\n".join(
        f"- {s['op']}: {s['description']} — apply for: {s['purpose']}"
        for s in steps
    )
    return (
        "You will answer the following prompt by reasoning through several cognitive "
        "operators INTERNALLY. Do NOT expose any pipeline structure, step headings "
        '("Step 1"/"Step 2"/"## STEP X"), pipeline preambles ("I\'ll execute step by '
        'step"/"I\'ll execute this pipeline"), or operator names in your output. '
        "Produce ONE coherent, integrated answer that benefits from the operators below "
        "without announcing them.\n\n"
        "OPERATORS TO APPLY INTERNALLY (their effects should appear in the substance, "
        "not the structure):\n"
        f"{op_lines}\n\n"
        "USER PROMPT:\n"
        f"{p['prompt']}\n\n"
        "Output a single integrated answer. No headings like \"## Step 1\", no "
        '"I\'ll execute the pipeline", no operator names. The reader should not be '
        "able to tell multiple operators were applied — only that the answer is "
        "unusually substantive, well-reasoned, and complete. Markdown formatting is "
        "fine when it serves the content (not the process)."
    )


def call_kimi(user_text: str, max_tokens: int = 8000, retry_with_tag: bool = False) -> str:
    """Call Kimi K2.6; retry once on 400 high-risk with a slight rephrase tag."""
    if not KIMI_KEY:
        raise RuntimeError(
            "KIMI_API_KEY environment variable not set. "
            "Export it before running: export KIMI_API_KEY=sk-kimi-..."
        )
    system_tag = "You are a helpful expert assistant." if not retry_with_tag else (
        "You are a helpful expert assistant responding to professional business queries."
    )
    payload = {
        "model": KIMI_MODEL,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "user", "content": user_text},
        ],
        "system": system_tag,
    }
    req = urllib.request.Request(
        KIMI_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "content-type": "application/json",
            "anthropic-version": "2023-06-01",
            "Authorization": f"Bearer {KIMI_KEY}",
            "User-Agent": "phase0-stealth-experiment/1.0",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            body = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        if e.code == 400 and "high risk" in raw.lower() and not retry_with_tag:
            print("  [kimi] 400 high-risk; retrying with rephrase tag...", flush=True)
            return call_kimi(user_text, max_tokens=max_tokens, retry_with_tag=True)
        raise RuntimeError(f"kimi HTTP {e.code}: {raw[:500]}")

    if body.get("type") == "error" or "error" in body:
        raise RuntimeError(f"kimi error: {body}")
    parts = [c["text"] for c in body.get("content", []) if c.get("type") == "text"]
    return "\n".join(parts).strip()


def generate_stealth(p: dict) -> tuple[int, str]:
    """Generate stealth output for prompt p. Returns (id, status_msg)."""
    out_path = OUTPUTS_DIR / f"{p['id']:02d}-stealth.md"
    if out_path.exists() and out_path.stat().st_size > 200:
        return p["id"], "skipped (already exists)"
    prompt_text = render_stealth_prompt(p)
    try:
        body = call_kimi(prompt_text, max_tokens=8000)
    except Exception as e:
        return p["id"], f"FAILED: {e}"
    out_path.write_text(body, encoding="utf-8")
    return p["id"], f"ok ({len(body)} chars)"


def cmd_generate(args: argparse.Namespace) -> None:
    OUTPUTS_DIR.mkdir(exist_ok=True)
    prompts = load_target_prompts()
    if args.id:
        prompts = [p for p in prompts if p["id"] in args.id]
    print(f"[generate-stealth] {len(prompts)} prompts", flush=True)
    with ThreadPoolExecutor(max_workers=3) as ex:
        futs = {ex.submit(generate_stealth, p): p["id"] for p in prompts}
        for fut in as_completed(futs):
            pid = futs[fut]
            try:
                _, status = fut.result()
            except Exception as e:
                status = f"EXC: {e}"
            print(f"  [{pid:02d}/stealth] {status}", flush=True)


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
    pair, introducing avoidable label-position variance into a 5-prompt
    experiment where one swapped label can flip the verdict.
    """
    raw = "|".join(str(p) for p in parts).encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:4], "big")


def shuffled_stealth_arms(seed: int) -> list[tuple[str, str]]:
    """Shuffle baseline/composed/stealth into A/B/C with given seed."""
    rng = random.Random(seed)
    arms = list(STEALTH_ARMS)
    rng.shuffle(arms)
    return list(zip(["A", "B", "C"], arms))


def build_judge_prompt(p: dict, mapping: list[tuple[str, str]]) -> str:
    arm_to_text: dict[str, str] = {}
    for arm in STEALTH_ARMS:
        path = OUTPUTS_DIR / f"{p['id']:02d}-{arm}.md"
        if not path.exists():
            raise FileNotFoundError(f"missing output: {path}")
        arm_to_text[arm] = path.read_text(encoding="utf-8")
    return JUDGE_INSTRUCTION.format(
        prompt=p["prompt"],
        a_text=arm_to_text[mapping[0][1]],
        b_text=arm_to_text[mapping[1][1]],
        c_text=arm_to_text[mapping[2][1]],
    )


def extract_json_object(text: str) -> dict | None:
    """Return the last balanced JSON object found in text."""
    starts: list[int] = []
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
                blob = text[start:i + 1]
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


def call_codex(prompt_text: str) -> str:
    """Run codex gpt-5.5 high reasoning; feed prompt via stdin using '-' argument."""
    cmd = [
        "codex", "exec",
        "--model", "gpt-5.5",
        "-c", "model_reasoning_effort=high",
        "--sandbox", "read-only",
        "--skip-git-repo-check",
        "--full-auto",
        "-",  # read prompt from stdin
    ]
    proc = subprocess.run(
        cmd,
        input=prompt_text,
        capture_output=True,
        text=True,
        timeout=600,
    )
    return proc.stdout


def rating_file_is_complete(path: Path) -> bool:
    """Treat only successful judge artifacts as cache hits."""
    if not path.exists() or path.stat().st_size <= 50:
        return False
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError):
        return False
    return isinstance(data.get("scores_by_arm"), dict)


def judge_stealth(p: dict, judge: str) -> tuple[int, str, str]:
    """Judge prompt p with given judge comparing baseline/composed/stealth."""
    out_path = RATINGS_DIR / f"{p['id']:02d}-stealth-{judge}.json"
    if rating_file_is_complete(out_path):
        return p["id"], judge, "skipped (already exists)"

    seed = stable_seed(p["id"], judge, "stealth")
    mapping = shuffled_stealth_arms(seed)

    try:
        judge_prompt = build_judge_prompt(p, mapping)
    except FileNotFoundError as e:
        return p["id"], judge, f"MISSING FILE: {e}"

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
            "experiment": "stealth",
            "mapping": dict(mapping),
            "raw": raw,
            "parse_error": True,
            "parse_error_reason": parse_error_reason,
        }, indent=2), encoding="utf-8")
        return p["id"], judge, "PARSE FAILED (saved raw)"

    label_to_arm = dict(mapping)
    arm_scores = {label_to_arm[lbl]: scores_by_label[lbl] for lbl in JUDGE_LABELS}
    best_label = parsed.get("best", "")
    best_arm = label_to_arm.get(best_label, "") if best_label else ""

    record = {
        "judge": judge,
        "id": p["id"],
        "category": p["category"],
        "experiment": "stealth",
        "mapping": dict(mapping),
        "scores_by_label": scores_by_label,
        "scores_by_arm": arm_scores,
        "best_arm": best_arm,
        "rationale": parsed.get("rationale", ""),
        "raw": raw,
    }
    out_path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return p["id"], judge, f"ok (best={best_arm}, stealth={arm_scores.get('stealth', '?')})"


def cmd_judge(args: argparse.Namespace) -> None:
    RATINGS_DIR.mkdir(exist_ok=True)
    prompts = load_target_prompts()
    if args.id:
        prompts = [p for p in prompts if p["id"] in args.id]
    judges = args.judges or STEALTH_JUDGES
    jobs = [(p, j) for p in prompts for j in judges]
    print(f"[judge-stealth] {len(jobs)} jobs ({len(prompts)} prompts × {len(judges)} judges)", flush=True)
    with ThreadPoolExecutor(max_workers=2) as ex:
        futs = {ex.submit(judge_stealth, p, j): (p["id"], j) for p, j in jobs}
        for fut in as_completed(futs):
            pid, judge = futs[fut]
            try:
                _, _, status = fut.result()
            except Exception as e:
                status = f"EXC: {e}"
            print(f"  [{pid:02d}/{judge:7s}] {status}", flush=True)


# ---------------------------------------------------------------- aggregate

def cmd_aggregate(args: argparse.Namespace) -> None:
    """Compute per-prompt and aggregate results; print summary table."""
    prompts = load_target_prompts()
    # Allow --id to scope aggregation to a subset (mirrors generate/judge),
    # so `run_stealth.py all --id 16` doesn't fail expecting prompts 18/21/22/23.
    id_filter = getattr(args, "id", None)
    if id_filter:
        prompts = [p for p in prompts if p["id"] in id_filter]
        if not prompts:
            print(f"[aggregate] no target prompts match --id {id_filter}",
                  file=sys.stderr)
            sys.exit(1)

    # Load stealth ratings — every (prompt, judge) is required for the verdict.
    rows: list[dict] = []
    missing: list[tuple[int, str]] = []
    parse_errors: list[tuple[int, str]] = []
    for p in prompts:
        for judge in STEALTH_JUDGES:
            path = RATINGS_DIR / f"{p['id']:02d}-stealth-{judge}.json"
            if not path.exists():
                missing.append((p["id"], judge))
                continue
            try:
                data = json.loads(path.read_text())
            except (OSError, json.JSONDecodeError):
                parse_errors.append((p["id"], judge))
                continue
            if data.get("parse_error") or "scores_by_arm" not in data:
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
        print("\n[aggregate] FATAL: incomplete stealth rating matrix",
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
                  "an advisory verdict from partial data (NOT shippable).",
                  file=sys.stderr)
            sys.exit(1)
        print("  --allow-incomplete: continuing with partial data; verdict is "
              "advisory only, not shippable.", file=sys.stderr)

    advisory_only = bool(missing or parse_errors)

    if not rows:
        print("[aggregate] no stealth ratings found yet", flush=True)
        return

    # Per-prompt per-judge means
    per_prompt_judge: dict[tuple[int, str], dict[str, int]] = {}
    for r in rows:
        key = (r["id"], r["judge"])
        per_prompt_judge.setdefault(key, {})[r["arm"]] = r["score"]

    # Per-prompt aggregate (mean across judges)
    per_prompt: dict[int, dict[str, list[int]]] = {}
    for r in rows:
        per_prompt.setdefault(r["id"], {}).setdefault(r["arm"], []).append(r["score"])
    per_prompt_means: dict[int, dict[str, float]] = {
        pid: {arm: sum(scores) / len(scores) for arm, scores in arms.items()}
        for pid, arms in per_prompt.items()
    }

    # Aggregate across all prompts
    by_arm: dict[str, list[int]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r["score"])
    agg_means = {arm: (sum(s) / len(s) if s else 0.0) for arm, s in by_arm.items()}

    # Per-judge aggregate
    by_judge_arm: dict[tuple[str, str], list[int]] = {}
    for r in rows:
        by_judge_arm.setdefault((r["judge"], r["arm"]), []).append(r["score"])
    judge_means: dict[str, dict[str, float]] = {}
    for (judge, arm), scores in by_judge_arm.items():
        judge_means.setdefault(judge, {})[arm] = sum(scores) / len(scores)

    # Stealth vs composed delta
    stealth_mean = agg_means.get("stealth", 0.0)
    composed_mean = agg_means.get("composed", 0.0)
    baseline_mean = agg_means.get("baseline", 0.0)
    delta_vs_composed = stealth_mean - composed_mean
    delta_vs_baseline = stealth_mean - baseline_mean

    # Verdict
    if delta_vs_composed >= 0.5:
        verdict = "CONFIRMED"
        verdict_detail = "hypothesis holds; stealth composition recovers the process tax penalty"
    elif delta_vs_composed >= 0:
        verdict = "PARTIAL"
        verdict_detail = "positive signal but not decisive (delta < 0.5)"
    else:
        verdict = "REFUTED"
        verdict_detail = "composition penalty was substantive, not cosmetic (stealth also loses)"

    if advisory_only:
        verdict_line = (
            f"  VERDICT: ADVISORY ONLY — observed-subset signal = {verdict}; "
            "partial data, NOT SHIPPABLE"
        )
        verdict_detail_lines = [
            f"  observed-subset detail: {verdict_detail}",
            "  matrix completeness: PARTIAL "
            f"(missing={len(missing)}, parse_errors={len(parse_errors)})",
        ]
    else:
        verdict_line = f"  VERDICT: {verdict} — {verdict_detail}"
        verdict_detail_lines = []

    # Print summary
    lines = [
        "",
        "=" * 70,
        "STEALTH COMPOSITION EXPERIMENT — RESULTS",
        "=" * 70,
        "",
    ]
    if advisory_only:
        lines += [
            "STATUS: ADVISORY ONLY — partial stealth rating matrix; NOT SHIPPABLE",
            "",
        ]
    lines += [
        "Prompts tested: " + ", ".join(str(i) for i in sorted(per_prompt_means.keys())),
        "",
        "-- Per-prompt means (aggregated across both judges) --",
        "",
        f"{'ID':>4}  {'cat':>10}  {'baseline':>8}  {'composed':>8}  {'stealth':>8}  {'stlth-cmp':>9}",
        "-" * 60,
    ]
    for pid in sorted(per_prompt_means.keys()):
        m = per_prompt_means[pid]
        cat = next(p["category"] for p in prompts if p["id"] == pid)
        delta = m.get("stealth", 0) - m.get("composed", 0)
        lines.append(
            f"{pid:>4}  {cat:>10}  {m.get('baseline', 0):>8.2f}  "
            f"{m.get('composed', 0):>8.2f}  {m.get('stealth', 0):>8.2f}  "
            f"{delta:>+9.2f}"
        )

    lines += [
        "",
        "-- Per-judge aggregate --",
        "",
        f"{'judge':>10}  {'baseline':>8}  {'composed':>8}  {'stealth':>8}  {'stlth-cmp':>9}",
        "-" * 55,
    ]
    for judge in sorted(judge_means.keys()):
        m = judge_means[judge]
        delta = m.get("stealth", 0) - m.get("composed", 0)
        lines.append(
            f"{judge:>10}  {m.get('baseline', 0):>8.2f}  "
            f"{m.get('composed', 0):>8.2f}  {m.get('stealth', 0):>8.2f}  "
            f"{delta:>+9.2f}"
        )

    lines += [
        "",
        "-- Overall aggregate (n={}) --".format(len(rows)),
        "",
        f"  baseline mean:  {baseline_mean:.2f}",
        f"  composed mean:  {composed_mean:.2f}",
        f"  stealth mean:   {stealth_mean:.2f}",
        f"  stealth - composed: {delta_vs_composed:+.2f}",
        f"  stealth - baseline: {delta_vs_baseline:+.2f}",
        "",
        verdict_line,
        "",
        "=" * 70,
    ]
    if verdict_detail_lines:
        lines[-2:-2] = verdict_detail_lines + [""]

    output = "\n".join(lines)
    print(output, flush=True)
    return {
        "per_prompt_means": per_prompt_means,
        "judge_means": judge_means,
        "agg": {
            "baseline": baseline_mean,
            "composed": composed_mean,
            "stealth": stealth_mean,
            "delta_vs_composed": delta_vs_composed,
            "delta_vs_baseline": delta_vs_baseline,
        },
        "verdict": verdict,
        "verdict_detail": verdict_detail,
        "advisory_only": advisory_only,
        "rows": rows,
    }


def cmd_all(args: argparse.Namespace) -> None:
    """Run full pipeline: generate -> judge -> aggregate."""
    print("[stealth] Phase 1: generate stealth outputs", flush=True)
    gen_args = argparse.Namespace(id=getattr(args, "id", None))
    cmd_generate(gen_args)

    print("\n[stealth] Phase 2: judge (kimi + codex)", flush=True)
    judge_args = argparse.Namespace(id=getattr(args, "id", None), judges=None)
    cmd_judge(judge_args)

    print("\n[stealth] Phase 3: aggregate", flush=True)
    # Thread --id through to aggregation so `all --id 16` only requires that
    # subset; otherwise aggregation would fail expecting 18/21/22/23.
    agg_args = argparse.Namespace(
        allow_incomplete=False,
        id=getattr(args, "id", None),
    )
    cmd_aggregate(agg_args)


def main() -> None:
    parser = argparse.ArgumentParser(description="Stealth composition experiment")
    sub = parser.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="Generate stealth outputs")
    g.add_argument("--id", type=int, nargs="*")
    g.set_defaults(func=cmd_generate)

    j = sub.add_parser("judge", help="Run kimi + codex judges")
    j.add_argument("--id", type=int, nargs="*")
    j.add_argument("--judges", nargs="*")
    j.set_defaults(func=cmd_judge)

    a = sub.add_parser("aggregate", help="Aggregate results")
    a.add_argument(
        "--id",
        type=int,
        nargs="*",
        help="Restrict aggregation to a subset of prompt IDs (default: all "
             "target prompts). Mirrors generate/judge --id semantics.",
    )
    a.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="Compute a partial-data verdict even if (prompt, judge) ratings "
             "are missing or unparsed. Default: fail fast on incomplete matrix.",
    )
    a.set_defaults(func=cmd_aggregate)

    al = sub.add_parser("all", help="Run full pipeline")
    al.add_argument("--id", type=int, nargs="*")
    al.set_defaults(func=cmd_all)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
