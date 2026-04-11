#!/usr/bin/env python3
"""Query the skill graph for relevant skills given a task description.

Scores skills by keyword overlap with descriptions and triggers,
expands results with 1-hop neighbors, and returns ranked matches.

Usage:
    python3 query-skill-graph.py "help me write a cold email"
    python3 query-skill-graph.py "refactor the auth module" --top 5
    python3 query-skill-graph.py "build a landing page" --json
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


def tokenize(text: str) -> list[str]:
    """Split text into lowercase tokens, stripping punctuation."""
    return re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", text.lower())


def score_skill(
    node: dict,
    task_tokens: list[str],
    task_lower: str,
) -> float:
    """Score a skill node against the task description."""
    score = 0.0
    skill_id = node["id"]
    description = node.get("description", "").lower()
    triggers = node.get("triggers", [])

    # 1. Exact skill name match in task (strongest signal)
    if skill_id.lower() in task_lower or skill_id.replace("-", " ") in task_lower:
        score += 10.0

    # 2. Trigger phrase matches
    for trigger in triggers:
        if trigger in task_lower:
            score += 5.0

    # 3. Token overlap with description
    desc_tokens = set(tokenize(description))
    # Filter out very common words
    stopwords = {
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
    }
    meaningful_task_tokens = [t for t in task_tokens if t not in stopwords]
    overlap = desc_tokens.intersection(meaningful_task_tokens)
    score += len(overlap) * 1.5

    # 4. Partial word matches (e.g., "email" matches "cold-email")
    for token in meaningful_task_tokens:
        if len(token) >= 4 and token in skill_id.lower():
            score += 2.0

    return score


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
) -> list[dict]:
    """Query the graph for skills matching the task.

    Returns a list of result dicts:
    [{"skill": "name", "score": 5.0, "match_type": "direct|neighbor",
      "community": "Category", "path": "skills/name/SKILL.md"}]
    """
    task_tokens = tokenize(task)
    task_lower = task.lower()

    # Score all skills
    scores: dict[str, float] = {}
    for node in graph["nodes"]:
        if node.get("file_type") != "skill":
            continue
        s = score_skill(node, task_tokens, task_lower)
        if s > 0:
            scores[node["id"]] = s

    # Get top candidates
    ranked = sorted(scores, key=scores.get, reverse=True)[:top_n]

    # Build result set
    node_map = {n["id"]: n for n in graph["nodes"]}
    results: list[dict] = []
    seen: set[str] = set()

    for skill_id in ranked:
        node = node_map[skill_id]
        community_label = get_community_label(graph, node.get("community", -1))
        results.append({
            "skill": skill_id,
            "score": round(scores[skill_id], 2),
            "match_type": "direct",
            "community": community_label,
            "path": node.get("source_file", f"skills/{skill_id}/SKILL.md"),
        })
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
                    results.append({
                        "skill": neighbor,
                        "score": round(scores.get(neighbor, 0), 2),
                        "match_type": "neighbor",
                        "community": community_label,
                        "path": node.get(
                            "source_file", f"skills/{neighbor}/SKILL.md"
                        ),
                    })
                    seen.add(neighbor)

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Query skill graph")
    parser.add_argument("task", help="Task description to match against")
    parser.add_argument("--top", type=int, default=5, help="Top N direct matches")
    parser.add_argument("--no-expand", action="store_true", help="Skip neighbor expansion")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument(
        "--graph",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "graphify-out" / "graph.json",
    )
    args = parser.parse_args()

    if not args.graph.exists():
        print(f"ERROR: graph not found: {args.graph}", file=sys.stderr)
        return 1

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    graph = load_graph(args.graph)
    results = query(graph, args.task, top_n=args.top, expand_neighbors=not args.no_expand)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        if not results:
            print("No matching skills found.")
            return 0

        print(f"## Skill matches for: \"{args.task}\"\n")
        for r in results:
            marker = "MATCH" if r["match_type"] == "direct" else "NEIGHBOR"
            print(
                f"  [{marker}] {r['skill']} "
                f"(score: {r['score']}, community: {r['community']})"
            )
            print(f"    → {r['path']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
