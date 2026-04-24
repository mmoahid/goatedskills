#!/usr/bin/env python3
"""Query the skill graph for relevant skills given a task description.

Router acts as a broad-recall engine: keyword matching finds seeds,
then graph structure (neighbors up to 2 hops, communities) expands
the candidate pool for downstream LLM filtering.

Usage:
    python3 query-skill-graph.py "help me write a cold email"
    python3 query-skill-graph.py "refactor the auth module" --top 5
    python3 query-skill-graph.py "build a landing page" --json
    python3 query-skill-graph.py "page load speed" --explain
    python3 query-skill-graph.py "deploy to vercel" --top 0 --min-score 0.5
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import shlex
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable


def load_graph(path: Path) -> dict:
    """Load graph.json."""
    return json.loads(path.read_text(encoding="utf-8"))


def load_synonyms(graph_dir: Path) -> dict[str, list[str]]:
    """Load synonyms.json if it exists."""
    syn_path = graph_dir / "synonyms.json"
    if syn_path.exists():
        data = json.loads(syn_path.read_text(encoding="utf-8"))
        return data.get("synonyms", {})
    return {}


def tokenize(text: str) -> list[str]:
    """Split text into lowercase tokens, stripping punctuation."""
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())


STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "to", "of", "in", "for",
    "on", "with", "at", "by", "from", "as", "into", "through", "during",
    "before", "after", "above", "below", "between", "out", "off", "over",
    "under", "again", "further", "then", "once", "here", "there", "when",
    "where", "why", "how", "all", "each", "every", "both", "few", "more",
    "most", "other", "some", "such", "no", "nor", "not", "only", "own",
    "same", "so", "than", "too", "very", "just", "also", "and", "but",
    "or", "if", "while", "this", "that", "these", "those", "it", "its",
    "use", "user", "skill", "when", "what", "which", "who",
    "me", "my", "i", "help", "want", "need", "make", "get", "let",
    "please", "create", "build", "write", "add",
}

DEFAULT_SEED_SCORE_THRESHOLD = 5.0
DEFAULT_MIN_SCORE = 1.0
DEFAULT_HOP_DECAY = 0.2

MATCH_TYPE_WEIGHTS = {
    "direct": 1.0,
    "neighbor_1hop": 0.75,
    "neighbor_2hop": 0.55,
    "community": 0.45,
}


def _promote_match_type(current: str | None, candidate: str) -> str:
    """Return whichever match type carries stronger evidence weight.

    Invoked when graph expansion upgrades a skill's score. Without this,
    a skill first tagged `community` (weakest) would keep that label even
    after a 1-hop or 2-hop path contributed the higher score, which in
    turn underweights the candidate in downstream precision ranking.
    `direct` is never downgraded.
    """
    if current is None:
        return candidate
    current_weight = MATCH_TYPE_WEIGHTS.get(current, 0.0)
    candidate_weight = MATCH_TYPE_WEIGHTS.get(candidate, 0.0)
    return candidate if candidate_weight > current_weight else current


def expand_with_synonyms(
    tokens: list[str],
    synonyms: dict[str, list[str]],
) -> tuple[list[str], dict[str, list[str]]]:
    """Expand tokens using synonym map. Returns (expanded_tokens, expansion_log)."""
    expanded = list(tokens)
    log: dict[str, list[str]] = {}
    for token in tokens:
        if token in synonyms:
            new_tokens = [t for t in synonyms[token] if t not in expanded]
            if new_tokens:
                expanded.extend(new_tokens)
                log[token] = new_tokens
    return expanded, log


def score_skill(
    node: dict,
    task_tokens: list[str],
    task_lower: str,
    original_tokens: list[str] | None = None,
    explain: bool = False,
) -> tuple[float, dict]:
    """Score a skill node against the task description.

    Returns (score, explanation_dict).
    """
    score = 0.0
    reasons: dict[str, list] = {
        "name_match": [],
        "trigger_match": [],
        "token_overlap": [],
        "partial_match": [],
    }
    skill_id = node["id"]
    description = node.get("description", "").lower()
    triggers = node.get("triggers", [])

    # 1. Exact skill name match in task (strongest signal)
    # Require word boundaries so "ck" doesn't match inside "track"
    label = node.get("label", skill_id)
    name_patterns = [
        r'\b' + re.escape(skill_id.lower()) + r'\b',
        r'\b' + re.escape(skill_id.replace("-", " ").lower()) + r'\b',
        r'\b' + re.escape(label.lower()) + r'\b',
        r'\b' + re.escape(label.replace("-", " ").lower()) + r'\b',
    ]
    # Namespace-prefix aliases: `ecc-ck` should still name-match on `/ck` so
    # users don't have to type the prefix. Prefixes are identity metadata,
    # not part of how people invoke the skill.
    stripped_name = skill_id.lower()
    for _ns in ("ecc-", "impeccable-", "gstack-"):
        if stripped_name.startswith(_ns):
            stripped_name = stripped_name[len(_ns):]
            break
    if stripped_name != skill_id.lower():
        name_patterns.extend([
            r'\b' + re.escape(stripped_name) + r'\b',
            r'\b' + re.escape(stripped_name.replace("-", " ")) + r'\b',
        ])
    if any(re.search(p, task_lower) for p in name_patterns):
        score += 10.0
        reasons["name_match"].append(skill_id)

    # 2. Trigger phrase matches — require whole-word/phrase boundaries.
    # Use (?<!\w)…(?!\w) instead of \b so triggers that start/end with
    # punctuation (e.g. "/phase-plan", "a/b test,") still match correctly.
    for trigger in triggers:
        t = trigger.lower()
        pattern = re.escape(t)
        if t[0].isalnum() or t[0] == "_":
            pattern = r'\b' + pattern
        else:
            pattern = r'(?<!\w)' + pattern
        if t[-1].isalnum() or t[-1] == "_":
            pattern = pattern + r'\b'
        else:
            pattern = pattern + r'(?!\w)'
        if re.search(pattern, task_lower):
            score += 5.0
            reasons["trigger_match"].append(trigger)

    # 3. Synonym-derived name match — if an expanded token exactly matches
    # the skill id or label, give a moderate boost so synonym expansion
    # actually helps route to the target skill. Only apply when the match
    # comes from synonym expansion (not an original task token) to avoid
    # double-counting simple exact matches.
    if (skill_id.lower() in task_tokens or label.lower() in task_tokens) and (
        original_tokens is None
        or (skill_id.lower() not in original_tokens and label.lower() not in original_tokens)
    ):
        score += 3.0
        reasons.setdefault("synonym_name_match", []).append(skill_id)

    # 4. Token overlap with description
    desc_tokens = set(tokenize(description))
    meaningful_task_tokens = [t for t in task_tokens if t not in STOPWORDS]
    overlap = desc_tokens.intersection(meaningful_task_tokens)
    score += len(overlap) * 1.5
    if overlap:
        reasons["token_overlap"] = sorted(overlap)

    # 5. Partial word matches (e.g., "email" matches "cold-email")
    # Only match complete hyphen-separated segments; score first-segment
    # matches higher than secondary segments to avoid generic tokens like
    # "search" leaking into "brave-search".
    # Namespace prefixes (ecc-, impeccable-, gstack-) are organizational,
    # not semantic — strip them so the primary segment is the real first word.
    segment_source = skill_id.lower()
    for ns in ("ecc-", "impeccable-", "gstack-"):
        if segment_source.startswith(ns):
            segment_source = segment_source[len(ns):]
            break
    segments = segment_source.split("-")
    task_token_counts = Counter(meaningful_task_tokens)
    matched_segments: set[str] = set()
    for token, count in task_token_counts.items():
        if len(token) >= 4:
            if token == segments[0]:
                score += count * 2.0
                reasons["partial_match"].append(f"{token} in {skill_id} (primary)")
                matched_segments.add(segments[0])
            elif token in segments:
                score += count * 0.5
                reasons["partial_match"].append(f"{token} in {skill_id} (secondary)")
                matched_segments.add(token)
    # Compound bonus: when multiple segments of a hyphenated skill match,
    # the skill is more likely relevant than a single-word generic match.
    if len(matched_segments) >= 2:
        score += 5.0
        reasons.setdefault("compound_match", []).append(
            f"{len(matched_segments)} segments matched in {skill_id}"
        )

    explanation = reasons if explain else {}
    return score, explanation


def get_neighbors(graph: dict, skill_id: str) -> list[str]:
    """Get 1-hop neighbors of a skill via links."""
    neighbors: list[str] = []
    for link in graph["links"]:
        if link["source"] == skill_id:
            neighbors.append(link["target"])
        elif link["target"] == skill_id:
            neighbors.append(link["source"])
    return neighbors


def get_community_label(graph: dict, community_id: int) -> str:
    """Get the category label for a community from the most common category."""
    from build_skill_graph_lib import assign_keyword_category
    members = [
        n for n in graph["nodes"]
        if n.get("community") == community_id
    ]
    if not members:
        return "Unknown"
    cats = [assign_keyword_category(m.get("description", "")) for m in members]
    return Counter(cats).most_common(1)[0][0]


def get_community_labels(graph: dict) -> dict[int, str]:
    """Build community labels once per query."""
    from build_skill_graph_lib import assign_keyword_category

    community_categories: dict[int, list[str]] = {}
    for node in graph["nodes"]:
        community_id = node.get("community")
        if community_id is None:
            continue
        category = assign_keyword_category(node.get("description", ""))
        community_categories.setdefault(community_id, []).append(category)

    return {
        community_id: Counter(categories).most_common(1)[0][0]
        for community_id, categories in community_categories.items()
        if categories
    }


def precision_rank_score(candidate: dict) -> float:
    """Score candidates for precision-stage ranking using match-type priors."""
    score = float(candidate.get("score", 0.0))
    match_type = candidate.get("match_type", "community")
    return score * MATCH_TYPE_WEIGHTS.get(match_type, MATCH_TYPE_WEIGHTS["community"])


def build_precision_filter_payload(
    graph: dict,
    task: str,
    candidates: list[dict],
    max_candidates: int | None = 60,
) -> dict:
    """Build the JSON payload sent to a downstream LLM precision filter.

    The payload is intentionally provider-agnostic: callers can send it to any
    LLM client or command. Candidate records are copied so downstream mutation
    cannot alter the broad-recall results returned by query().
    """
    node_map = {n["id"]: n for n in graph["nodes"]}

    ranked_candidates = sorted(
        enumerate(candidates),
        key=lambda item: (
            precision_rank_score(item[1]),
            float(item[1].get("score", 0.0)),
            -item[0],
        ),
        reverse=True,
    )
    if max_candidates is not None:
        ranked_candidates = ranked_candidates[:max_candidates]

    payload_candidates: list[dict] = []
    for _, candidate in ranked_candidates:
        skill_id = candidate["skill"]
        node = node_map.get(skill_id, {})
        match_type = candidate.get("match_type", "community")
        match_type_weight = MATCH_TYPE_WEIGHTS.get(match_type, MATCH_TYPE_WEIGHTS["community"])
        payload_candidates.append({
            "skill": skill_id,
            "score": candidate.get("score", 0.0),
            "match_type": match_type,
            "match_type_weight": match_type_weight,
            "rank_hint": round(precision_rank_score(candidate), 3),
            "community": candidate.get("community", ""),
            "path": candidate.get("path", node.get("source_file", f"skills/{skill_id}/SKILL.md")),
            "description": node.get("description", ""),
            "triggers": list(node.get("triggers", [])),
            "explanation": copy.deepcopy(candidate.get("explanation", {})),
        })

    return {
        "task": task,
        "instructions": (
            "Select the smallest set of skills that should be loaded for the task. "
            "Prefer direct matches when semantically plausible. Treat neighbor_1hop "
            "as supporting evidence, and require stronger semantic evidence for "
            "neighbor_2hop or community-only candidates. Return JSON with "
            "selected_skills as skill IDs or objects containing a skill field."
        ),
        "match_type_weights": dict(MATCH_TYPE_WEIGHTS),
        "candidates": payload_candidates,
    }


def parse_precision_filter_response(
    response: str | dict | list,
    candidates: list[dict],
) -> list[str]:
    """Parse a precision-filter response into known skill IDs."""
    if isinstance(response, str):
        parsed = json.loads(response)
    else:
        parsed = response

    if isinstance(parsed, dict):
        selected = (
            parsed.get("selected_skills")
            or parsed.get("skills")
            or parsed.get("results")
            or []
        )
    elif isinstance(parsed, list):
        selected = parsed
    else:
        raise ValueError("Precision filter response must be a JSON object or list")

    known_skills = {candidate["skill"] for candidate in candidates}
    selected_ids: list[str] = []
    seen: set[str] = set()
    for item in selected:
        if isinstance(item, str):
            skill_id = item
        elif isinstance(item, dict):
            skill_id = item.get("skill") or item.get("id") or item.get("name")
        else:
            continue

        if skill_id in known_skills and skill_id not in seen:
            selected_ids.append(skill_id)
            seen.add(skill_id)

    return selected_ids


def filter_candidates_by_ids(
    candidates: list[dict],
    selected_skill_ids: list[str],
    max_results: int | None = None,
) -> list[dict]:
    """Return selected candidates in selected_skill_ids order without mutation."""
    candidate_map = {candidate["skill"]: candidate for candidate in candidates}
    selected: list[dict] = []
    for skill_id in selected_skill_ids:
        candidate = candidate_map.get(skill_id)
        if candidate is None:
            continue
        selected.append(copy.deepcopy(candidate))
        if max_results is not None and len(selected) >= max_results:
            break
    return selected


def heuristic_precision_filter(
    candidates: list[dict],
    max_results: int | None = 5,
) -> list[dict]:
    """Deterministic precision-stage fallback using match-type weights."""
    ranked = sorted(
        enumerate(candidates),
        key=lambda item: (
            precision_rank_score(item[1]),
            float(item[1].get("score", 0.0)),
            -item[0],
        ),
        reverse=True,
    )
    if max_results is not None:
        ranked = ranked[:max_results]
    return [copy.deepcopy(candidate) for _, candidate in ranked]


def filter_with_llm_precision(
    graph: dict,
    task: str,
    candidates: list[dict],
    selector: Callable[[dict], str | dict | list],
    max_results: int | None = 5,
    max_candidates: int | None = 60,
) -> tuple[list[dict], dict]:
    """Filter broad-recall candidates through an injected LLM selector."""
    payload = build_precision_filter_payload(
        graph,
        task,
        candidates,
        max_candidates=max_candidates,
    )
    response = selector(payload)
    # Validate the selector response against the subset we actually sent,
    # not the full candidate pool. Otherwise a selector could smuggle in
    # IDs that were capped out by max_candidates, bypassing the cap.
    selected_skill_ids = parse_precision_filter_response(response, payload["candidates"])
    selected = filter_candidates_by_ids(
        candidates,
        selected_skill_ids,
        max_results=max_results,
    )
    debug_info = {
        "mode": "llm_selector",
        "candidate_count": len(payload["candidates"]),
        "selected_skills": selected_skill_ids[:max_results],
    }
    return selected, debug_info


def run_precision_filter_command(command: str, payload: dict) -> str:
    """Run an external LLM precision-filter command with JSON over stdin."""
    completed = subprocess.run(
        shlex.split(command),
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        stderr = completed.stderr.strip()
        raise RuntimeError(
            f"Precision filter command failed with exit code "
            f"{completed.returncode}: {stderr}"
        )
    return completed.stdout


def filter_with_precision_command(
    graph: dict,
    task: str,
    candidates: list[dict],
    command: str,
    max_results: int | None = 5,
    max_candidates: int | None = 60,
) -> tuple[list[dict], dict]:
    """Filter candidates by delegating selection to an external command."""
    payload = build_precision_filter_payload(
        graph,
        task,
        candidates,
        max_candidates=max_candidates,
    )
    response = run_precision_filter_command(command, payload)
    # Validate against the sent payload subset so a command returning an
    # ID that was never in the prompt cannot bypass the max_candidates cap.
    selected_skill_ids = parse_precision_filter_response(response, payload["candidates"])
    selected = filter_candidates_by_ids(
        candidates,
        selected_skill_ids,
        max_results=max_results,
    )
    debug_info = {
        "mode": "llm_command",
        "candidate_count": len(payload["candidates"]),
        "selected_skills": selected_skill_ids[:max_results],
    }
    return selected, debug_info


def query(
    graph: dict,
    task: str,
    top_n: int | None = None,
    expand_neighbors: bool = True,
    synonyms: dict[str, list[str]] | None = None,
    explain: bool = False,
    neighbor_hops: int = 2,
    community_expand: bool = True,
    seed_score_threshold: float = DEFAULT_SEED_SCORE_THRESHOLD,
    min_score: float = DEFAULT_MIN_SCORE,
    hop_decay: float = DEFAULT_HOP_DECAY,
) -> tuple[list[dict], dict]:
    """Query the graph for skills matching the task.

    Router acts as a broad-recall engine: keyword matching finds seeds,
    then graph structure (neighbors, communities) expands the candidate
    pool. Downstream LLM filtering handles precision.

    Returns (results, debug_info).
    results: [{"skill": "name", "score": 5.0,
               "match_type": "direct|neighbor_1hop|neighbor_2hop|community",
               "community": "Category", "path": "skills/name/SKILL.md",
               "explanation": {...}}]
    debug_info: {"original_tokens": [...], "expanded_tokens": [...],
                 "synonym_expansions": {...}, "params": {...}}
    """
    task_tokens = tokenize(task)
    task_lower = task.lower()

    # Synonym expansion
    synonym_log: dict[str, list[str]] = {}
    if synonyms:
        task_tokens, synonym_log = expand_with_synonyms(task_tokens, synonyms)

    debug_info = {
        "original_tokens": tokenize(task),
        "expanded_tokens": task_tokens,
        "synonym_expansions": synonym_log,
        "params": {
            "neighbor_hops": neighbor_hops,
            "community_expand": community_expand,
            "seed_score_threshold": seed_score_threshold,
            "min_score": min_score,
            "hop_decay": hop_decay,
        },
    }

    # ── Phase 1: score all skills via keyword/token overlap ──
    direct_scores: dict[str, float] = {}
    direct_explanations: dict[str, dict] = {}
    for node in graph["nodes"]:
        is_skill = node.get("category") == "skill" or node.get("file_type") == "skill"
        if not is_skill:
            continue
        s, expl = score_skill(
            node, task_tokens, task_lower, original_tokens=debug_info["original_tokens"], explain=True
        )
        if s > 0:
            direct_scores[node["id"]] = s
            direct_explanations[node["id"]] = expl

    # ── Phase 2: graph expansion (broad recall) ──
    node_map = {n["id"]: n for n in graph["nodes"]}
    expanded_scores: dict[str, float] = dict(direct_scores)
    expanded_explanations: dict[str, dict] = dict(direct_explanations)
    match_types: dict[str, str] = {sid: "direct" for sid in direct_scores}

    if expand_neighbors:
        seeds = [sid for sid in direct_scores if direct_scores[sid] > 0]
        for seed in seeds:
            seed_score = direct_scores[seed]
            if seed_score < seed_score_threshold:
                continue
            expl = direct_explanations.get(seed, {})
            has_strong_reason = (
                bool(expl.get("name_match"))
                or bool(expl.get("trigger_match"))
                or bool(expl.get("synonym_name_match"))
                or len(expl.get("token_overlap", [])) >= 2
                or len(expl.get("partial_match", [])) >= 1
                or len(expl.get("compound_match", [])) >= 1
            )
            if not has_strong_reason:
                continue

            # 1-hop neighbors
            for n1 in get_neighbors(graph, seed):
                bonus = seed_score * hop_decay
                if n1 not in expanded_scores or bonus > expanded_scores[n1]:
                    expanded_scores[n1] = bonus
                    match_types[n1] = _promote_match_type(match_types.get(n1), "neighbor_1hop")
                    if explain:
                        expanded_explanations[n1] = {
                            "expanded_from": seed,
                            "relationship": "1-hop neighbor",
                            "seed_score": seed_score,
                        }

            # 2-hop neighbors
            if neighbor_hops >= 2:
                for n1 in get_neighbors(graph, seed):
                    for n2 in get_neighbors(graph, n1):
                        if n2 == seed:
                            continue
                        bonus = seed_score * (hop_decay ** 2)
                        if n2 not in expanded_scores or bonus > expanded_scores[n2]:
                            expanded_scores[n2] = bonus
                            match_types[n2] = _promote_match_type(match_types.get(n2), "neighbor_2hop")
                            if explain:
                                expanded_explanations[n2] = {
                                    "expanded_from": seed,
                                    "relationship": "2-hop neighbor",
                                    "seed_score": seed_score,
                                }

            # Community expansion
            if community_expand:
                seed_community = node_map[seed].get("community")
                if seed_community is not None:
                    for node in graph["nodes"]:
                        nid = node["id"]
                        if nid == seed:
                            continue
                        if node.get("community") == seed_community:
                            bonus = seed_score * hop_decay
                            if nid not in expanded_scores or bonus > expanded_scores[nid]:
                                expanded_scores[nid] = bonus
                                match_types[nid] = _promote_match_type(match_types.get(nid), "community")
                                if explain:
                                    expanded_explanations[nid] = {
                                        "expanded_from": seed,
                                        "relationship": "community",
                                        "community": seed_community,
                                        "seed_score": seed_score,
                                    }

    # ── Phase 3: filter and rank ──
    filtered = {
        k: v for k, v in expanded_scores.items()
        if v >= min_score
    }
    ranked = sorted(filtered, key=filtered.get, reverse=True)
    if top_n is not None:
        ranked = ranked[:top_n]

    results: list[dict] = []
    community_labels = get_community_labels(graph)
    for skill_id in ranked:
        node = node_map.get(skill_id)
        if node is None:
            continue
        community_label = community_labels.get(node.get("community"), "Unknown")
        result: dict = {
            "skill": skill_id,
            "score": round(expanded_scores[skill_id], 2),
            "match_type": match_types.get(skill_id, "direct"),
            "community": community_label,
            "path": node.get("source_file", f"skills/{skill_id}/SKILL.md"),
        }
        if explain and skill_id in expanded_explanations:
            result["explanation"] = expanded_explanations[skill_id]
        results.append(result)

    return results, debug_info


def main() -> int:
    parser = argparse.ArgumentParser(description="Query skill graph")
    parser.add_argument("task", help="Task description to match against")
    parser.add_argument("--top", type=int, default=None, help="Top N results (default: no limit)")
    parser.add_argument("--no-expand", action="store_true", help="Skip neighbor expansion")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--explain", action="store_true", help="Show scoring breakdown for each match")
    parser.add_argument("--no-synonyms", action="store_true", help="Disable synonym expansion")
    parser.add_argument("--neighbor-hops", type=int, default=2, help="Neighbor expansion depth (default: 2)")
    parser.add_argument("--no-community", action="store_true", help="Skip community expansion")
    parser.add_argument(
        "--seed-threshold",
        type=float,
        default=DEFAULT_SEED_SCORE_THRESHOLD,
        help=f"Min seed score to trigger expansion (default: {DEFAULT_SEED_SCORE_THRESHOLD})",
    )
    parser.add_argument(
        "--min-score",
        type=float,
        default=DEFAULT_MIN_SCORE,
        help=f"Min score for a skill to be included (default: {DEFAULT_MIN_SCORE})",
    )
    parser.add_argument(
        "--hop-decay",
        type=float,
        default=DEFAULT_HOP_DECAY,
        help=f"Score decay per graph hop (default: {DEFAULT_HOP_DECAY})",
    )
    parser.add_argument(
        "--precision",
        action="store_true",
        help="Apply deterministic match-type-weighted precision filtering",
    )
    parser.add_argument(
        "--llm-filter-cmd",
        help=(
            "External LLM selector command. Receives precision-filter JSON on "
            "stdin and returns JSON with selected_skills."
        ),
    )
    parser.add_argument(
        "--precision-top",
        type=int,
        default=5,
        help="Max results after precision filtering (default: 5)",
    )
    parser.add_argument(
        "--precision-candidates",
        type=int,
        default=60,
        help="Max broad candidates sent to the LLM precision filter (default: 60)",
    )
    # Default reads the skill-registry graph. Legacy path (graphify-out/graph.json)
    # is tried as a fallback for graphs built before the skill-graph.json split.
    parser.add_argument(
        "--graph",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "graphify-out" / "skill-graph.json",
    )
    args = parser.parse_args()

    if not args.graph.exists():
        # Legacy fallback: pre-split graphs lived at graphify-out/graph.json
        legacy = args.graph.parent / "graph.json"
        if legacy.exists():
            print(f"WARN: {args.graph} not found, falling back to legacy {legacy}", file=sys.stderr)
            args.graph = legacy
        else:
            print(f"ERROR: graph not found: {args.graph}", file=sys.stderr)
            return 1

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    graph = load_graph(args.graph)

    synonyms = {}
    if not args.no_synonyms:
        synonyms = load_synonyms(args.graph.parent)

    results, debug_info = query(
        graph,
        args.task,
        top_n=args.top,
        expand_neighbors=not args.no_expand,
        synonyms=synonyms,
        explain=args.explain,
        neighbor_hops=args.neighbor_hops,
        community_expand=not args.no_community,
        seed_score_threshold=args.seed_threshold,
        min_score=args.min_score,
        hop_decay=args.hop_decay,
    )
    precision_debug: dict[str, Any] = {}

    if args.llm_filter_cmd:
        try:
            results, precision_debug = filter_with_precision_command(
                graph,
                args.task,
                results,
                args.llm_filter_cmd,
                max_results=args.precision_top,
                max_candidates=args.precision_candidates,
            )
        except (OSError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
            print(f"ERROR: precision filter failed: {exc}", file=sys.stderr)
            return 1
    elif args.precision:
        broad_candidate_count = len(results)
        results = heuristic_precision_filter(results, max_results=args.precision_top)
        precision_debug = {
            "mode": "heuristic",
            "candidate_count": broad_candidate_count,
            "selected_skills": [r["skill"] for r in results],
        }

    if args.json:
        output = {"results": results}
        if args.explain:
            output["debug"] = debug_info
            if precision_debug:
                output["precision_filter"] = precision_debug
        print(json.dumps(output, indent=2))
    else:
        if not results:
            print("No matching skills found.")
            if args.explain:
                print(f"\n  Tokens: {debug_info['original_tokens']}")
                if debug_info["synonym_expansions"]:
                    print(f"  Expanded: {debug_info['expanded_tokens']}")
                    for src, targets in debug_info["synonym_expansions"].items():
                        print(f"    {src} -> {', '.join(targets)}")
                else:
                    print("  No synonym expansions applied.")
            return 0

        print(f'## Skill matches for: "{args.task}"\n')

        if args.explain and debug_info["synonym_expansions"]:
            print("  Synonym expansions:")
            for src, targets in debug_info["synonym_expansions"].items():
                print(f"    {src} -> {', '.join(targets)}")
            print()

        for r in results:
            mt = r["match_type"]
            if mt == "direct":
                marker = "MATCH"
            elif mt == "neighbor_1hop":
                marker = "N1"
            elif mt == "neighbor_2hop":
                marker = "N2"
            elif mt == "community":
                marker = "COM"
            else:
                marker = mt.upper()
            print(
                f"  [{marker}] {r['skill']} "
                f"(score: {r['score']}, community: {r['community']})"
            )
            print(f"    -> {r['path']}")

            if args.explain and "explanation" in r:
                expl = r["explanation"]
                if r["match_type"] != "direct":
                    rel = expl.get("relationship", "graph-expanded")
                    src = expl.get("expanded_from", "?")
                    print(f"    why: {rel} from {src}")
                else:
                    parts = []
                    if expl.get("name_match"):
                        parts.append(f"name={expl['name_match']}")
                    if expl.get("trigger_match"):
                        parts.append(f"triggers={expl['trigger_match']}")
                    if expl.get("token_overlap"):
                        parts.append(f"tokens={expl['token_overlap']}")
                    if expl.get("partial_match"):
                        parts.append(f"partial={expl['partial_match']}")
                    if parts:
                        print(f"    why: {', '.join(parts)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
