#!/usr/bin/env python3
"""Evaluate broad-recall skill router parameters.

The grid mirrors the handoff request:
    seed_score_threshold: 3.0, 5.0, 7.0
    min_score: 0.1, 0.5, 1.0
    hop_decay: 0.2, 0.3, 0.5
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any


SEED_SCORE_THRESHOLDS = [3.0, 5.0, 7.0]
MIN_SCORES = [0.1, 0.5, 1.0]
HOP_DECAYS = [0.2, 0.3, 0.5]


@dataclass(frozen=True)
class EvaluationCase:
    name: str
    prompt: str
    expected: tuple[str, ...]
    negative: tuple[str, ...] = ()


ADDITIONAL_CASES = [
    EvaluationCase(
        name="Invalid skill manifests and sync",
        prompt=(
            "fix the skipped loading skills warnings about missing YAML "
            "frontmatter and then sync skills"
        ),
        expected=("sync-skills", "skill-comply"),
        negative=("seo-audit", "cold-email"),
    ),
    EvaluationCase(
        name="Parallel phase plan with subagents",
        prompt=(
            "make the phase plan break this into parallel tasks that multiple "
            "agents can run at the same time"
        ),
        expected=("plan", "gstack-autoplan", "agentic-engineering"),
        negative=("cold-email", "seo-audit"),
    ),
    EvaluationCase(
        name="Course certification automation",
        prompt="complete all Anthropic Academy courses and get the certification in one shot",
        expected=("anthropic-academy-course-completion", "course-certification-pipeline"),
        negative=("cold-email",),
    ),
    EvaluationCase(
        name="Vercel deploy workflow",
        prompt="fix the GitHub Actions workflow and deploy the app to Vercel",
        expected=("github", "vercel-deploy", "deployment-patterns"),
        negative=("seo-audit",),
    ),
    EvaluationCase(
        name="Cold outbound deliverability",
        prompt="write a cold outbound email sequence and check deliverability issues",
        expected=("cold-email", "cold-email-verifier", "email-sequence"),
        negative=("playwright",),
    ),
    EvaluationCase(
        name="MCP server for API",
        prompt="build an MCP server around this REST API with tool schemas and auth",
        expected=("mcp-builder", "api-design", "security-review"),
        negative=("seo-audit",),
    ),
    EvaluationCase(
        name="Agent evaluation harness",
        prompt="create an eval harness for an agent and regression test model outputs",
        expected=("agent-eval", "eval-harness", "ai-regression-testing"),
        negative=("cold-email",),
    ),
    EvaluationCase(
        name="Security scan skills corpus",
        prompt="scan the skill corpus for prompt injection and suspicious instructions",
        expected=("security-scan", "skill-comply"),
        negative=("cold-email",),
    ),
]


def load_router(root: Path) -> Any:
    """Load query-skill-graph.py despite the hyphenated filename."""
    scripts_dir = root / "scripts"
    sys.path.insert(0, str(scripts_dir))
    spec = importlib.util.spec_from_file_location(
        "query_skill_graph",
        scripts_dir / "query-skill-graph.py",
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load scripts/query-skill-graph.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_cases(root: Path) -> list[EvaluationCase]:
    """Load regression fixtures and add recent representative prompts."""
    fixture_path = root / "graphify-out" / "query-regression-fixtures.json"
    data = json.loads(fixture_path.read_text(encoding="utf-8"))
    fixture_cases = [
        EvaluationCase(
            name=fixture["name"],
            prompt=fixture["prompt"],
            expected=tuple(fixture.get("must_include_direct", [])),
            negative=tuple(fixture.get("must_exclude_direct", [])),
        )
        for fixture in data.get("fixtures", [])
    ]
    return [*fixture_cases, *ADDITIONAL_CASES]


def percentile(values: list[int], pct: float) -> int:
    """Return nearest-rank percentile for a small list."""
    if not values:
        return 0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(len(ordered) * pct) - 1))
    return ordered[index]


def evaluate_config(
    router: Any,
    graph: dict,
    synonyms: dict[str, list[str]],
    cases: list[EvaluationCase],
    seed_score_threshold: float,
    min_score: float,
    hop_decay: float,
) -> dict:
    """Evaluate one parameter set without mutating cases or graph data."""
    total_expected = 0
    found_expected = 0
    top20_expected = 0
    negative_top20 = 0
    pool_sizes: list[int] = []
    expanded_sizes: list[int] = []
    missing: list[dict] = []
    per_case: list[dict] = []

    for case in cases:
        results, _ = router.query(
            graph,
            case.prompt,
            top_n=None,
            expand_neighbors=True,
            synonyms=synonyms,
            explain=False,
            seed_score_threshold=seed_score_threshold,
            min_score=min_score,
            hop_decay=hop_decay,
        )
        skill_ids = [result["skill"] for result in results]
        top20 = skill_ids[:20]
        expected_ranks = {
            skill_id: (skill_ids.index(skill_id) + 1 if skill_id in skill_ids else None)
            for skill_id in case.expected
        }
        case_missing = [
            skill_id for skill_id, rank in expected_ranks.items()
            if rank is None
        ]
        if case_missing:
            missing.append({"case": case.name, "skills": case_missing})

        total_expected += len(case.expected)
        found_expected += sum(rank is not None for rank in expected_ranks.values())
        top20_expected += sum(
            rank is not None and rank <= 20
            for rank in expected_ranks.values()
        )
        negative_hits = [skill_id for skill_id in case.negative if skill_id in top20]
        negative_top20 += len(negative_hits)
        pool_sizes.append(len(skill_ids))
        expanded_sizes.append(
            sum(1 for result in results if result["match_type"] != "direct")
        )
        per_case.append({
            "name": case.name,
            "pool_size": len(skill_ids),
            "expected_ranks": expected_ranks,
            "negative_top20": negative_hits,
        })

    return {
        "seed_score_threshold": seed_score_threshold,
        "min_score": min_score,
        "hop_decay": hop_decay,
        "recall": found_expected / total_expected if total_expected else 1.0,
        "top20_recall": top20_expected / total_expected if total_expected else 1.0,
        "negative_top20": negative_top20,
        "avg_pool": statistics.mean(pool_sizes) if pool_sizes else 0.0,
        "p95_pool": percentile(pool_sizes, 0.95),
        "max_pool": max(pool_sizes, default=0),
        "avg_expanded": statistics.mean(expanded_sizes) if expanded_sizes else 0.0,
        "missing": missing,
        "cases": per_case,
    }


def recommendation_key(result: dict) -> tuple:
    """Sort key: maximize recall, then minimize precision/candidate cost."""
    return (
        -result["recall"],
        -result["top20_recall"],
        result["negative_top20"],
        result["avg_pool"],
        result["max_pool"],
        -result["seed_score_threshold"],
    )


def format_table(results: list[dict]) -> str:
    lines = [
        "seed  min  decay  recall  top20  neg@20  avg_pool  p95  max",
        "----  ---  -----  ------  -----  ------  --------  ---  ---",
    ]
    for result in sorted(results, key=recommendation_key):
        lines.append(
            f"{result['seed_score_threshold']:<4.1f}  "
            f"{result['min_score']:<3.1f}  "
            f"{result['hop_decay']:<5.1f}  "
            f"{result['recall']:<6.3f}  "
            f"{result['top20_recall']:<5.3f}  "
            f"{result['negative_top20']:<6d}  "
            f"{result['avg_pool']:<8.1f}  "
            f"{result['p95_pool']:<3d}  "
            f"{result['max_pool']:<3d}"
        )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate skill router parameters")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of a table",
    )
    parser.add_argument(
        "--details",
        action="store_true",
        help="Include per-case details in table output",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    router = load_router(root)
    graph_path = root / "graphify-out" / "skill-graph.json"
    graph = router.load_graph(graph_path)
    synonyms = router.load_synonyms(graph_path.parent)
    cases = load_cases(root)

    results = [
        evaluate_config(
            router,
            graph,
            synonyms,
            cases,
            seed_score_threshold,
            min_score,
            hop_decay,
        )
        for seed_score_threshold in SEED_SCORE_THRESHOLDS
        for min_score in MIN_SCORES
        for hop_decay in HOP_DECAYS
    ]
    recommended = sorted(results, key=recommendation_key)[0]

    if args.json:
        print(json.dumps({
            "recommended": recommended,
            "results": results,
        }, indent=2))
        return 0

    print(format_table(results))
    print()
    print(
        "Recommended: "
        f"seed_score_threshold={recommended['seed_score_threshold']}, "
        f"min_score={recommended['min_score']}, "
        f"hop_decay={recommended['hop_decay']}"
    )

    if args.details:
        print("\nPer-case detail for recommendation:")
        for case in recommended["cases"]:
            print(
                f"- {case['name']}: pool={case['pool_size']} "
                f"expected_ranks={case['expected_ranks']} "
                f"negative_top20={case['negative_top20']}"
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
