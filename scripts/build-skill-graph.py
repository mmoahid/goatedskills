#!/usr/bin/env python3
"""Build a graphify-compatible knowledge graph from SKILL.md frontmatter.

Reads every SKILL.md in the skills directory, extracts name/description/
related_skills from frontmatter, builds a graph with Louvain community
detection, and writes graphify-compatible output files.

Usage:
    python3 build-skill-graph.py                          # defaults
    python3 build-skill-graph.py --skills-dir ./skills    # custom path
    python3 build-skill-graph.py --out-dir ./graphify-out # custom output
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

try:
    import networkx as nx
except ImportError:
    print("ERROR: networkx required — pip install networkx", file=sys.stderr)
    sys.exit(1)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_skill_graph_lib import (
    parse_frontmatter,
    extract_triggers,
    assign_keyword_category,
    CATEGORY_KEYWORDS,
)


def detect_communities(G: nx.Graph) -> dict[str, int]:
    """Run Louvain community detection, return node→community_id mapping."""
    try:
        from networkx.algorithms.community import louvain_communities
        communities = louvain_communities(G, seed=42)
        mapping: dict[str, int] = {}
        for idx, comm in enumerate(communities):
            for node in comm:
                mapping[node] = idx
        return mapping
    except Exception:
        # Fallback: use keyword categories
        mapping = {}
        categories = sorted(set(CATEGORY_KEYWORDS.keys()))
        cat_to_id = {c: i for i, c in enumerate(categories)}
        cat_to_id["General"] = len(categories)
        for node in G.nodes:
            desc = G.nodes[node].get("description", "")
            cat = assign_keyword_category(desc)
            mapping[node] = cat_to_id[cat]
        return mapping


def label_communities(
    G: nx.Graph, community_map: dict[str, int]
) -> dict[int, dict]:
    """Generate community labels from member descriptions."""
    communities: dict[int, list[str]] = {}
    for node, cid in community_map.items():
        communities.setdefault(cid, []).append(node)

    labeled: dict[int, dict] = {}
    for cid, members in sorted(communities.items()):
        # Derive label from most common keyword category among members
        cats = [
            assign_keyword_category(G.nodes[m].get("description", ""))
            for m in members
        ]
        most_common = Counter(cats).most_common(1)[0][0]
        labeled[cid] = {
            "id": cid,
            "label": most_common,
            "members": sorted(members),
            "size": len(members),
        }
    return labeled


# ── Graph building ───────────────────────────────────────────────────

def build_graph(skills_dir: Path) -> tuple[dict, dict]:
    """Build the full graph from SKILL.md files.

    Returns (graph_payload, community_info).
    """
    G = nx.Graph()
    skill_dirs = sorted(
        d for d in skills_dir.iterdir()
        if d.is_dir() and (d / "SKILL.md").exists()
    )

    # Parse all skills
    parsed: dict[str, dict] = {}
    for d in skill_dirs:
        fm = parse_frontmatter(d / "SKILL.md")
        if not fm.get("description"):
            continue
        skill_id = fm.get("name", d.name)
        parsed[skill_id] = {
            "dir_name": d.name,
            "description": fm.get("description", ""),
            "related_skills": fm.get("related_skills", []),
            "triggers": extract_triggers(fm.get("description", "")),
        }

    # Build networkx graph
    # file_type must be one of graphify's valid enum: code|document|paper|image|rationale.
    # Skills are instructional documents → file_type="document"; fine-grained skill-ness
    # lives in the "category" attribute.
    for skill_id, data in parsed.items():
        G.add_node(
            skill_id,
            label=skill_id,
            description=data["description"],
            file_type="document",
            category="skill",
            source_file=f"skills/{data['dir_name']}/SKILL.md",
            source_location="L1",
            triggers=data["triggers"],
        )

    for skill_id, data in parsed.items():
        for related in data["related_skills"]:
            if related in parsed:
                G.add_edge(
                    skill_id,
                    related,
                    relation="related_to",
                    confidence="EXTRACTED",
                    source_file=f"skills/{data['dir_name']}/SKILL.md",
                    source_location="frontmatter",
                    weight=1.0,
                    confidence_score=1.0,
                )

    # Community detection
    community_map = detect_communities(G)
    for node, cid in community_map.items():
        G.nodes[node]["community"] = cid

    community_info = label_communities(G, community_map)

    # Build graphify-compatible payload
    nodes = []
    for node_id, attrs in G.nodes(data=True):
        nodes.append({
            "id": node_id,
            "label": attrs.get("label", node_id),
            "description": attrs.get("description", ""),
            "file_type": attrs.get("file_type", "document"),
            "category": attrs.get("category", "skill"),
            "source_file": attrs.get("source_file", ""),
            "source_location": attrs.get("source_location", "L1"),
            "community": attrs.get("community", -1),
            "triggers": attrs.get("triggers", []),
        })

    links = []
    for u, v, attrs in G.edges(data=True):
        links.append({
            "source": u,
            "target": v,
            "relation": attrs.get("relation", "related_to"),
            "confidence": attrs.get("confidence", "EXTRACTED"),
            "source_file": attrs.get("source_file", ""),
            "source_location": attrs.get("source_location", ""),
            "weight": attrs.get("weight", 1.0),
            "_src": u,
            "_tgt": v,
            "confidence_score": attrs.get("confidence_score", 1.0),
        })

    payload = {
        "directed": False,
        "multigraph": False,
        "graph": {
            "name": "goatedskills",
            "generated_at": dt.datetime.now().astimezone().isoformat(),
            "generator": "build-skill-graph.py",
        },
        "nodes": sorted(nodes, key=lambda n: n["id"]),
        "links": sorted(links, key=lambda l: (l["source"], l["target"])),
        "hyperedges": [],
    }

    return payload, community_info


# ── Report generation ────────────────────────────────────────────────

def generate_report(payload: dict, community_info: dict) -> str:
    """Generate a GRAPH_REPORT.md from the graph payload."""
    nodes = payload["nodes"]
    links = payload["links"]
    now = dt.datetime.now().strftime("%Y-%m-%d")

    # God nodes (most connected)
    edge_counts: dict[str, int] = Counter()
    for link in links:
        edge_counts[link["source"]] += 1
        edge_counts[link["target"]] += 1

    god_nodes = edge_counts.most_common(15)

    lines = [
        f"# Skill Graph Report ({now})",
        "",
        "## Summary",
        f"- {len(nodes)} skill nodes, {len(links)} relationship edges, "
        f"{len(community_info)} communities detected",
        f"- All edges are EXTRACTED from SKILL.md frontmatter related_skills fields",
        "",
        "## God Nodes (most connected — your hub skills)",
    ]

    for i, (node_id, count) in enumerate(god_nodes, 1):
        node = next((n for n in nodes if n["id"] == node_id), None)
        desc = (node["description"][:80] + "...") if node else ""
        lines.append(f"{i}. `{node_id}` — {count} edges — {desc}")

    lines.extend(["", "## Communities", ""])

    for cid, info in sorted(community_info.items()):
        members = info["members"]
        label = info["label"]
        lines.append(f"### Community {cid} — \"{label}\" ({info['size']} skills)")
        lines.append(f"Members: {', '.join(members[:20])}")
        if len(members) > 20:
            lines.append(f"  (+{len(members) - 20} more)")
        lines.append("")

    # Skills with no edges (orphans)
    connected = set()
    for link in links:
        connected.add(link["source"])
        connected.add(link["target"])
    orphans = [n["id"] for n in nodes if n["id"] not in connected]

    if orphans:
        lines.extend([
            "## Orphan Skills (no related_skills edges)",
            f"{len(orphans)} skills have no connections: {', '.join(orphans[:30])}",
        ])
        if len(orphans) > 30:
            lines.append(f"  (+{len(orphans) - 30} more)")
        lines.append("")

    return "\n".join(lines)


# ── Main ─────────────────────────────────────────────────────────────

def main() -> int:
    parser = argparse.ArgumentParser(description="Build skill knowledge graph")
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "skills",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "graphify-out",
    )
    args = parser.parse_args()

    if not args.skills_dir.is_dir():
        print(f"ERROR: skills directory not found: {args.skills_dir}", file=sys.stderr)
        return 1

    print(f"Scanning {args.skills_dir} ...")
    payload, community_info = build_graph(args.skills_dir)

    args.out_dir.mkdir(parents=True, exist_ok=True)

    # Skill-registry graph lives at skill-graph.json (not graph.json) so it
    # doesn't collide with graphify's full AST graph at graphify-out/graph.json.
    graph_path = args.out_dir / "skill-graph.json"
    graph_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    report = generate_report(payload, community_info)
    report_path = args.out_dir / "SKILL_GRAPH_REPORT.md"
    report_path.write_text(report + "\n", encoding="utf-8")

    print(
        f"Done: {len(payload['nodes'])} nodes, {len(payload['links'])} edges, "
        f"{len(community_info)} communities"
    )
    print(f"  graph: {graph_path}")
    print(f"  report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
