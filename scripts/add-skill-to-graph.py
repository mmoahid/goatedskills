#!/usr/bin/env python3
"""Incrementally add a new skill to an existing graph.json.

Reads the skill's SKILL.md, creates a node + edges, assigns community
from the most-connected neighbor, and appends to graph.json in place.
Does nothing if the skill already exists in the graph.

Usage:
    python3 add-skill-to-graph.py cold-email
    python3 add-skill-to-graph.py cold-email --graph ./graphify-out/graph.json
    python3 add-skill-to-graph.py --all --skills-dir ./skills  # add all missing
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

# Reuse frontmatter parsing from the builder
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_skill_graph_lib import parse_frontmatter, extract_triggers, assign_keyword_category


def load_graph(path: Path) -> dict:
    """Load existing graph.json."""
    return json.loads(path.read_text(encoding="utf-8"))


def save_graph(path: Path, graph: dict) -> None:
    """Write graph.json back."""
    path.write_text(json.dumps(graph, indent=2) + "\n", encoding="utf-8")


def existing_ids(graph: dict) -> set[str]:
    """Get set of all node IDs in the graph."""
    return {n["id"] for n in graph["nodes"]}


def find_neighbor_community(graph: dict, related_skills: list[str]) -> int:
    """Determine community from the most-connected neighbor."""
    ids = existing_ids(graph)
    communities: list[int] = []
    for rs in related_skills:
        if rs in ids:
            for node in graph["nodes"]:
                if node["id"] == rs:
                    communities.append(node.get("community", -1))
                    break
    if communities:
        return Counter(communities).most_common(1)[0][0]
    # New community: max existing + 1
    max_c = max((n.get("community", -1) for n in graph["nodes"]), default=-1)
    return max_c + 1


def add_skill(
    graph: dict,
    skill_name: str,
    skill_dir: Path,
) -> bool:
    """Add a single skill to the graph. Returns True if added, False if skipped."""
    ids = existing_ids(graph)
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        print(f"  SKIP {skill_name}: no SKILL.md", file=sys.stderr)
        return False

    fm = parse_frontmatter(skill_md)
    if not fm.get("description"):
        print(f"  SKIP {skill_name}: no description", file=sys.stderr)
        return False

    skill_id = fm.get("name", skill_name)

    # Check both directory name and frontmatter name to avoid duplicates
    if skill_id in ids or skill_name in ids:
        return False
    related = fm.get("related_skills", [])
    description = fm.get("description", "")
    triggers = extract_triggers(description)
    community = find_neighbor_community(graph, related)

    # Add node
    # file_type must be one of graphify's valid enum: code|document|paper|image|rationale.
    # We use "document" (skills are instructional documents) and carry the fine-grained
    # skill-ness in a separate "category" field.
    graph["nodes"].append({
        "id": skill_id,
        "label": skill_id,
        "description": description,
        "file_type": "document",
        "category": "skill",
        "source_file": f"skills/{skill_dir.name}/SKILL.md",
        "source_location": "L1",
        "community": community,
        "triggers": triggers,
    })

    # Add edges (both directions are captured as one undirected edge)
    for rs in related:
        if rs in ids:
            graph["links"].append({
                "source": skill_id,
                "target": rs,
                "relation": "related_to",
                "confidence": "EXTRACTED",
                "source_file": f"skills/{skill_dir.name}/SKILL.md",
                "source_location": "frontmatter",
                "weight": 1.0,
                "_src": skill_id,
                "_tgt": rs,
                "confidence_score": 1.0,
            })

    # Sort nodes and links for consistency
    graph["nodes"].sort(key=lambda n: n["id"])
    graph["links"].sort(key=lambda l: (l["source"], l["target"]))

    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Add skill(s) to graph.json")
    parser.add_argument("skill_name", nargs="?", help="Skill name to add")
    parser.add_argument(
        "--all", action="store_true",
        help="Add all skills not yet in the graph",
    )
    parser.add_argument(
        "--graph",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "graphify-out" / "skill-graph.json",
    )
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "skills",
    )
    args = parser.parse_args()

    if not args.graph.exists():
        print(f"ERROR: graph not found: {args.graph}", file=sys.stderr)
        print("Run build-skill-graph.py first to create the initial graph.", file=sys.stderr)
        return 1

    graph = load_graph(args.graph)
    ids_before = existing_ids(graph)
    added = 0

    if args.all:
        for d in sorted(args.skills_dir.iterdir()):
            if d.is_dir() and (d / "SKILL.md").exists():
                if add_skill(graph, d.name, d):
                    print(f"  ADDED {d.name}")
                    added += 1
    elif args.skill_name:
        skill_dir = args.skills_dir / args.skill_name
        if not skill_dir.is_dir():
            print(f"ERROR: skill directory not found: {skill_dir}", file=sys.stderr)
            return 1
        if add_skill(graph, args.skill_name, skill_dir):
            print(f"  ADDED {args.skill_name}")
            added += 1
        else:
            print(f"  SKIP {args.skill_name}: already in graph")
    else:
        parser.print_help()
        return 1

    if added > 0:
        save_graph(args.graph, graph)
        print(f"Done: added {added} skills ({len(ids_before)} → {len(existing_ids(graph))})")
    else:
        print("No new skills to add.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
