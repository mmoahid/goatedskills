#!/usr/bin/env python3
"""Query the skill graph for relevant skills given a task description.

Scores skills by keyword overlap with descriptions and triggers,
expands results with 1-hop neighbors, and returns ranked matches.
Supports synonym expansion and --explain debugging.

Usage:
    python3 query-skill-graph.py "help me write a cold email"
    python3 query-skill-graph.py "refactor the auth module" --top 5
    python3 query-skill-graph.py "build a landing page" --json
    python3 query-skill-graph.py "page load speed" --explain
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path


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
    if skill_id.lower() in task_lower or skill_id.replace("-", " ") in task_lower:
        score += 10.0
        reasons["name_match"].append(skill_id)

    # 2. Trigger phrase matches
    for trigger in triggers:
        if trigger in task_lower:
            score += 5.0
            reasons["trigger_match"].append(trigger)

    # 3. Token overlap with description
    desc_tokens = set(tokenize(description))
    meaningful_task_tokens = [t for t in task_tokens if t not in STOPWORDS]
    overlap = desc_tokens.intersection(meaningful_task_tokens)
    score += len(overlap) * 1.5
    if overlap:
        reasons["token_overlap"] = sorted(overlap)

    # 4. Partial word matches (e.g., "email" matches "cold-email")
    for token in meaningful_task_tokens:
        if len(token) >= 4 and token in skill_id.lower():
            score += 2.0
            reasons["partial_match"].append(f"{token} in {skill_id}")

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


def query(
    graph: dict,
    task: str,
    top_n: int = 5,
    expand_neighbors: bool = True,
    synonyms: dict[str, list[str]] | None = None,
    explain: bool = False,
) -> tuple[list[dict], dict]:
    """Query the graph for skills matching the task.

    Returns (results, debug_info).
    results: [{"skill": "name", "score": 5.0, "match_type": "direct|neighbor",
               "community": "Category", "path": "skills/name/SKILL.md",
               "explanation": {...}}]
    debug_info: {"original_tokens": [...], "expanded_tokens": [...],
                 "synonym_expansions": {...}}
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
    }

    # Score all skills
    scores: dict[str, float] = {}
    explanations: dict[str, dict] = {}
    for node in graph["nodes"]:
        # Filter by category=="skill" (new schema). Fall back to legacy file_type=="skill"
        # for graphs built before the graphify-compat migration.
        is_skill = node.get("category") == "skill" or node.get("file_type") == "skill"
        if not is_skill:
            continue
        s, expl = score_skill(node, task_tokens, task_lower, explain=explain)
        if s > 0:
            scores[node["id"]] = s
            if explain:
                explanations[node["id"]] = expl

    # Get top candidates
    ranked = sorted(scores, key=scores.get, reverse=True)[:top_n]

    # Build result set
    node_map = {n["id"]: n for n in graph["nodes"]}
    results: list[dict] = []
    seen: set[str] = set()

    for skill_id in ranked:
        node = node_map[skill_id]
        community_label = get_community_label(graph, node.get("community", -1))
        result = {
            "skill": skill_id,
            "score": round(scores[skill_id], 2),
            "match_type": "direct",
            "community": community_label,
            "path": node.get("source_file", f"skills/{skill_id}/SKILL.md"),
        }
        if explain and skill_id in explanations:
            result["explanation"] = explanations[skill_id]
        results.append(result)
        seen.add(skill_id)

    # Expand with 1-hop neighbors
    if expand_neighbors:
        for skill_id in ranked[:3]:  # Only expand top 3
            for neighbor in get_neighbors(graph, skill_id):
                if neighbor not in seen and neighbor in node_map:
                    node = node_map[neighbor]
                    community_label = get_community_label(
                        graph, node.get("community", -1)
                    )
                    result = {
                        "skill": neighbor,
                        "score": round(scores.get(neighbor, 0), 2),
                        "match_type": "neighbor",
                        "community": community_label,
                        "path": node.get(
                            "source_file", f"skills/{neighbor}/SKILL.md"
                        ),
                    }
                    if explain:
                        result["explanation"] = {
                            "expanded_from": skill_id,
                            "relationship": "1-hop neighbor",
                        }
                    results.append(result)
                    seen.add(neighbor)

    return results, debug_info


def main() -> int:
    parser = argparse.ArgumentParser(description="Query skill graph")
    parser.add_argument("task", help="Task description to match against")
    parser.add_argument("--top", type=int, default=5, help="Top N direct matches")
    parser.add_argument("--no-expand", action="store_true", help="Skip neighbor expansion")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--explain", action="store_true", help="Show scoring breakdown for each match")
    parser.add_argument("--no-synonyms", action="store_true", help="Disable synonym expansion")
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
    )

    if args.json:
        output = {"results": results}
        if args.explain:
            output["debug"] = debug_info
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
            marker = "MATCH" if r["match_type"] == "direct" else "NEIGHBOR"
            print(
                f"  [{marker}] {r['skill']} "
                f"(score: {r['score']}, community: {r['community']})"
            )
            print(f"    -> {r['path']}")

            if args.explain and "explanation" in r:
                expl = r["explanation"]
                if r["match_type"] == "neighbor":
                    print(f"    why: neighbor of {expl.get('expanded_from', '?')}")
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
