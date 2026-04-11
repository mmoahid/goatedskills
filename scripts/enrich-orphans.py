"""Enrich orphan skills (zero edges) by suggesting related_skills via description similarity.

Loads graph.json, identifies orphan nodes, scores them against all non-orphan
skills using Jaccard token similarity, and writes back both SKILL.md frontmatter
and graph.json edges.

Usage:
    python scripts/enrich-orphans.py [--dry-run] [--threshold 0.08] [--max-links 5]
"""
from __future__ import annotations

import argparse
import json
import re
import string
from pathlib import Path

# ── repo root ───────────────────────────────────────────────────────
REPO = Path(__file__).resolve().parent.parent
GRAPH_PATH = REPO / "graphify-out" / "graph.json"
SKILLS_DIR = REPO / "skills"

# ── stopwords (common English words that add noise) ─────────────────
STOPWORDS: set[str] = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "it", "as", "be", "was", "were",
    "are", "been", "being", "this", "that", "these", "those", "has", "have",
    "had", "do", "does", "did", "will", "would", "shall", "should", "may",
    "might", "can", "could", "not", "no", "nor", "so", "if", "then", "than",
    "too", "very", "also", "just", "about", "above", "after", "before",
    "between", "into", "through", "during", "each", "all", "both", "any",
    "such", "when", "where", "how", "what", "which", "who", "whom", "its",
    "you", "your", "we", "our", "use", "used", "using", "user", "users",
    "like", "e", "g", "eg", "i", "ie", "etc", "see", "also",
    # skill-specific noise
    "skill", "skills", "tool", "tools", "when", "want", "wants", "asked",
    "request", "requests", "mentioned", "mentions", "says", "said",
}


# ── tokenizer ───────────────────────────────────────────────────────

def tokenize(text: str) -> set[str]:
    """Lowercase, strip punctuation, remove stopwords, return token set."""
    text = text.lower()
    # replace punctuation with spaces
    text = text.translate(str.maketrans(string.punctuation, " " * len(string.punctuation)))
    tokens = set(text.split())
    return tokens - STOPWORDS


# ── Jaccard similarity ──────────────────────────────────────────────

def jaccard(a: set[str], b: set[str]) -> float:
    """Jaccard similarity between two token sets."""
    if not a or not b:
        return 0.0
    intersection = a & b
    union = a | b
    return len(intersection) / len(union)


# ── graph helpers ───────────────────────────────────────────────────

def load_graph() -> dict:
    with open(GRAPH_PATH, encoding="utf-8") as f:
        return json.load(f)


def save_graph(graph: dict) -> None:
    """Write graph.json sorted: nodes by id, links by source+target."""
    sorted_nodes = sorted(graph["nodes"], key=lambda n: n["id"])
    sorted_links = sorted(graph["links"], key=lambda l: (l["source"], l["target"]))
    out = {**graph, "nodes": sorted_nodes, "links": sorted_links}
    with open(GRAPH_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
        f.write("\n")


def find_orphans(graph: dict) -> tuple[set[str], set[str]]:
    """Return (orphan_ids, connected_ids)."""
    connected: set[str] = set()
    for link in graph["links"]:
        connected.add(link["source"])
        connected.add(link["target"])
    all_ids = {n["id"] for n in graph["nodes"]}
    orphans = all_ids - connected
    return orphans, connected


def make_edge(source: str, target: str) -> dict:
    """Create a standard graph edge dict."""
    return {
        "source": source,
        "target": target,
        "relation": "related_to",
        "confidence": "INFERRED",
        "source_file": f"skills/{source}/SKILL.md",
        "source_location": "frontmatter",
        "weight": 1.0,
        "_src": source,
        "_tgt": target,
        "confidence_score": 0.8,
    }


# ── SKILL.md frontmatter update ────────────────────────────────────

def read_skill_md(skill_id: str) -> str | None:
    path = SKILLS_DIR / skill_id / "SKILL.md"
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8", errors="ignore")


def update_related_skills_in_frontmatter(skill_id: str, new_related: list[str]) -> bool:
    """Append new_related to the skill's SKILL.md frontmatter.

    Returns True if the file was modified, False otherwise.
    Never overwrites existing related_skills — only appends.
    """
    path = SKILLS_DIR / skill_id / "SKILL.md"
    text = read_skill_md(skill_id)
    if text is None:
        return False

    fm_match = re.match(r"\A(---\s*\n)(.*?)(\n---\s*(?:\n|$))", text, re.DOTALL)
    if not fm_match:
        return False

    fm_open = fm_match.group(1)
    fm_body = fm_match.group(2)
    fm_close = fm_match.group(3)
    rest = text[fm_match.end():]

    # Parse existing related_skills
    existing: list[str] = []
    rs_inline = re.search(r"^related_skills:\s*\[([^\]]*)\]", fm_body, re.MULTILINE)
    rs_block = re.search(r"^related_skills:\s*$", fm_body, re.MULTILINE)

    if rs_inline:
        raw = rs_inline.group(1)
        existing = [s.strip().strip("'\"") for s in raw.split(",") if s.strip()]
        # Dedupe and merge
        merged = list(dict.fromkeys(existing + [r for r in new_related if r not in existing]))
        # Build replacement — use YAML list format
        new_block = "related_skills:\n" + "".join(f"  - {s}\n" for s in merged)
        fm_body = fm_body[:rs_inline.start()] + new_block.rstrip("\n") + fm_body[rs_inline.end():]

    elif rs_block:
        # Block-style: related_skills:\n  - foo\n  - bar
        block_start = rs_block.end()
        lines_after = fm_body[block_start:].split("\n")
        idx = 0
        for line in lines_after:
            if line.strip() == "":
                idx += 1
                continue
            if re.match(r"^\s+-\s+", line):
                val = re.sub(r"^\s+-\s+", "", line).strip().strip("'\"")
                if val:
                    existing.append(val)
                idx += 1
            else:
                break
        merged = list(dict.fromkeys(existing + [r for r in new_related if r not in existing]))
        new_block_lines = "".join(f"\n  - {s}" for s in merged)
        fm_body = fm_body[:rs_block.start()] + "related_skills:" + new_block_lines + "\n" + "\n".join(lines_after[idx:])
        # Clean up any double newlines at the join
        fm_body = re.sub(r"\n{3,}", "\n\n", fm_body)

    else:
        # No related_skills field — add one at the end
        new_block = "\nrelated_skills:\n" + "".join(f"  - {s}\n" for s in new_related)
        fm_body = fm_body.rstrip("\n") + new_block.rstrip("\n")

    new_text = fm_open + fm_body + fm_close + rest
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")
        return True
    return False


# ── community assignment ────────────────────────────────────────────

def assign_community_from_neighbors(
    graph: dict, orphan_id: str, related_ids: list[str]
) -> None:
    """Set the orphan's community to match its most-connected neighbor."""
    node_map = {n["id"]: n for n in graph["nodes"]}
    if orphan_id not in node_map:
        return

    # Count edges per neighbor to find the most-connected one
    edge_counts: dict[str, int] = {}
    for link in graph["links"]:
        for rid in related_ids:
            if link["source"] == rid or link["target"] == rid:
                edge_counts[rid] = edge_counts.get(rid, 0) + 1

    if not edge_counts:
        return

    best = max(edge_counts, key=edge_counts.get)
    if best in node_map and node_map[best].get("community") is not None:
        node_map[orphan_id]["community"] = node_map[best]["community"]


# ── main pipeline ───────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Enrich orphan skills via description similarity")
    parser.add_argument("--dry-run", action="store_true", help="Print suggestions without writing")
    parser.add_argument("--threshold", type=float, default=0.08,
                        help="Minimum Jaccard similarity to suggest a link (default: 0.08)")
    parser.add_argument("--max-links", type=int, default=5,
                        help="Maximum related skills to suggest per orphan (default: 5)")
    args = parser.parse_args()

    graph = load_graph()
    orphan_ids, connected_ids = find_orphans(graph)

    print(f"Graph: {len(graph['nodes'])} nodes, {len(graph['links'])} links")
    print(f"Orphans: {len(orphan_ids)}")
    print(f"Connected: {len(connected_ids)}")
    print(f"Threshold: {args.threshold}, Max links: {args.max_links}")
    print()

    # Build node lookup
    node_map: dict[str, dict] = {n["id"]: n for n in graph["nodes"]}
    all_ids = set(node_map.keys())

    # Tokenize all descriptions
    tokens: dict[str, set[str]] = {}
    for nid, node in node_map.items():
        desc = node.get("description", "") or ""
        # Also fold in the node id (hyphen-split) as extra signal
        name_tokens = set(nid.split("-"))
        tokens[nid] = tokenize(desc) | (name_tokens - STOPWORDS)

    # For each orphan, score against ALL other skills (not just non-orphans)
    # This lets orphan-to-orphan connections form too when relevant
    enriched_count = 0
    new_edge_count = 0
    remaining_orphans: list[str] = []
    details: list[str] = []

    # Collect existing edges for dedup
    existing_edges: set[tuple[str, str]] = set()
    for link in graph["links"]:
        existing_edges.add((link["source"], link["target"]))
        existing_edges.add((link["target"], link["source"]))

    for orphan_id in sorted(orphan_ids):
        orphan_tokens = tokens.get(orphan_id, set())
        if not orphan_tokens:
            remaining_orphans.append(orphan_id)
            continue

        # Score against all other nodes
        scores: list[tuple[str, float]] = []
        for other_id in sorted(all_ids):
            if other_id == orphan_id:
                continue
            other_tokens = tokens.get(other_id, set())
            sim = jaccard(orphan_tokens, other_tokens)
            if sim >= args.threshold:
                scores.append((other_id, sim))

        # Sort by similarity descending, take top N
        scores.sort(key=lambda x: -x[1])
        top = scores[:args.max_links]

        if not top:
            remaining_orphans.append(orphan_id)
            details.append(f"  SKIP {orphan_id}: no matches above threshold")
            continue

        suggested = [s[0] for s in top]
        score_str = ", ".join(f"{s[0]}({s[1]:.3f})" for s in top)
        details.append(f"  {orphan_id} -> [{score_str}]")

        if not args.dry_run:
            # Update SKILL.md frontmatter
            update_related_skills_in_frontmatter(orphan_id, suggested)

            # Add edges (bidirectional) — skip if already exists
            for target_id in suggested:
                if target_id not in all_ids:
                    continue
                if (orphan_id, target_id) not in existing_edges:
                    graph["links"].append(make_edge(orphan_id, target_id))
                    existing_edges.add((orphan_id, target_id))
                    existing_edges.add((target_id, orphan_id))
                    new_edge_count += 1

            # Assign community from most-connected neighbor
            assign_community_from_neighbors(graph, orphan_id, suggested)

        enriched_count += 1

    if not args.dry_run:
        save_graph(graph)

    # ── Summary report ──────────────────────────────────────────────
    print("=" * 60)
    print("ENRICHMENT DETAILS")
    print("=" * 60)
    for d in details:
        print(d)
    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"  Orphans found:        {len(orphan_ids)}")
    print(f"  Orphans enriched:     {enriched_count}")
    print(f"  New edges added:      {new_edge_count}")
    print(f"  Remaining orphans:    {len(remaining_orphans)}")
    if remaining_orphans:
        print(f"  Remaining IDs:        {', '.join(sorted(remaining_orphans))}")
    mode = "DRY RUN" if args.dry_run else "LIVE"
    print(f"  Mode:                 {mode}")
    print()

    # Post-run verification
    if not args.dry_run:
        g2 = load_graph()
        _, still_orphan = find_orphans(g2)
        real_remaining = set(node_map.keys()) - still_orphan - {n["id"] for n in g2["nodes"] if n["id"] in still_orphan}
        # Recompute properly
        connected2: set[str] = set()
        for link in g2["links"]:
            connected2.add(link["source"])
            connected2.add(link["target"])
        final_orphans = set(n["id"] for n in g2["nodes"]) - connected2
        print(f"  POST-RUN: {len(g2['nodes'])} nodes, {len(g2['links'])} links, {len(final_orphans)} orphans remaining")


if __name__ == "__main__":
    main()
