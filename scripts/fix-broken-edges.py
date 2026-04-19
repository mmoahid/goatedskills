#!/usr/bin/env python3
"""
fix-broken-edges.py

Finds and fixes broken edge references in the skill-registry graph at
graphify-out/skill-graph.json (legacy fallback: graphify-out/graph.json).

A "broken edge" is a link where `source` or `target` doesn't match any
node's `id` in the nodes array.

For each broken reference, attempts fuzzy matching (edit distance) to find
the closest valid node ID. Removes edges that cannot be repaired.

Also reports duplicate edges (same source+target pair appearing more than once).
"""

import json
import sys
from pathlib import Path
from collections import Counter


def edit_distance(a: str, b: str) -> int:
    """Compute Levenshtein edit distance between two strings."""
    m, n = len(a), len(b)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            temp = dp[j]
            if a[i - 1] == b[j - 1]:
                dp[j] = prev
            else:
                dp[j] = 1 + min(prev, dp[j], dp[j - 1])
            prev = temp
    return dp[n]


def find_best_match(broken_id: str, valid_ids: set[str], max_distance: int = 5) -> str | None:
    """Find the closest matching node ID for a broken reference.

    Uses edit distance with a maximum threshold. Also checks for
    substring containment as a secondary heuristic.
    """
    best_id = None
    best_dist = max_distance + 1

    for valid_id in sorted(valid_ids):
        dist = edit_distance(broken_id, valid_id)
        if dist < best_dist:
            best_dist = dist
            best_id = valid_id

    if best_dist <= max_distance:
        return best_id

    # Fallback: check if the broken ID is a substring of a valid ID or vice versa
    for valid_id in sorted(valid_ids):
        if broken_id in valid_id or valid_id in broken_id:
            return valid_id

    return None


def main():
    # Default: skill-registry graph; fall back to legacy graph.json if present.
    base = Path(__file__).resolve().parent.parent / "graphify-out"
    graph_path = base / "skill-graph.json"
    if not graph_path.exists():
        legacy = base / "graph.json"
        if legacy.exists():
            graph_path = legacy

    if not graph_path.exists():
        print(f"ERROR: {graph_path} not found")
        sys.exit(1)

    with open(graph_path, "r") as f:
        graph = json.load(f)

    nodes = graph["nodes"]
    links = graph["links"]

    # Step 1: Collect all valid node IDs
    node_ids = {node["id"] for node in nodes}
    print(f"Total nodes: {len(node_ids)}")
    print(f"Total links: {len(links)}")
    print()

    # Step 2: Find broken edges
    broken_edges = []
    clean_edges = []

    for i, link in enumerate(links):
        src = link["source"]
        tgt = link["target"]
        src_ok = src in node_ids
        tgt_ok = tgt in node_ids

        if not src_ok or not tgt_ok:
            broken_edges.append((i, link, src_ok, tgt_ok))
        else:
            clean_edges.append(link)

    print(f"Broken edges found: {len(broken_edges)}")

    if broken_edges:
        print()
        print("=" * 70)
        print("BROKEN EDGE REPORT")
        print("=" * 70)

    fixed_count = 0
    removed_count = 0
    fixes_applied = []

    for idx, link, src_ok, tgt_ok in broken_edges:
        src = link["source"]
        tgt = link["target"]
        print(f"\n  Edge #{idx}: {src} -> {tgt}")

        new_link = dict(link)  # immutable: create new dict
        fixable = True

        if not src_ok:
            match = find_best_match(src, node_ids)
            if match:
                print(f"    SOURCE broken: '{src}' -> best match: '{match}' (dist={edit_distance(src, match)})")
                new_link["source"] = match
            else:
                print(f"    SOURCE broken: '{src}' -> NO MATCH FOUND")
                fixable = False

        if not tgt_ok:
            match = find_best_match(tgt, node_ids)
            if match:
                print(f"    TARGET broken: '{tgt}' -> best match: '{match}' (dist={edit_distance(tgt, match)})")
                new_link["target"] = match
            else:
                print(f"    TARGET broken: '{tgt}' -> NO MATCH FOUND")
                fixable = False

        if fixable:
            clean_edges.append(new_link)
            fixed_count += 1
            fixes_applied.append(
                f"  Fixed: {link['source']} -> {link['target']}  =>  {new_link['source']} -> {new_link['target']}"
            )
            print(f"    ACTION: FIXED")
        else:
            removed_count += 1
            print(f"    ACTION: REMOVED (unfixable)")

    # Step 3: Check for duplicate edges
    print()
    print("=" * 70)
    print("DUPLICATE EDGE CHECK")
    print("=" * 70)

    edge_pairs = Counter()
    for link in clean_edges:
        # Normalize: for undirected graphs, sort the pair
        pair = tuple(sorted([link["source"], link["target"]]))
        edge_pairs[pair] += 1

    duplicates = {pair: count for pair, count in edge_pairs.items() if count > 1}

    if duplicates:
        print(f"\nDuplicate edges found: {len(duplicates)} pairs")
        for (a, b), count in sorted(duplicates.items()):
            print(f"  {a} <-> {b}  (appears {count} times)")

        # Deduplicate: keep first occurrence of each pair
        seen_pairs = set()
        deduped_edges = []
        removed_dupes = 0
        for link in clean_edges:
            pair = tuple(sorted([link["source"], link["target"]]))
            if pair not in seen_pairs:
                seen_pairs.add(pair)
                deduped_edges.append(link)
            else:
                removed_dupes += 1

        clean_edges = deduped_edges
        print(f"\nRemoved {removed_dupes} duplicate edges")
    else:
        print("\nNo duplicate edges found.")

    # Step 4: Save updated graph
    updated_graph = {
        "directed": graph["directed"],
        "multigraph": graph["multigraph"],
        "graph": graph["graph"],
        "nodes": list(nodes),  # new list, not mutating original
        "links": clean_edges,
    }

    with open(graph_path, "w") as f:
        json.dump(updated_graph, f, indent=2, ensure_ascii=False)
        f.write("\n")

    # Final summary
    print()
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"  Broken edges found:    {len(broken_edges)}")
    print(f"  Fixed (fuzzy match):   {fixed_count}")
    print(f"  Removed (unfixable):   {removed_count}")
    print(f"  Duplicates removed:    {len(duplicates) if duplicates else 0}")
    print(f"  Original link count:   {len(links)}")
    print(f"  Final link count:      {len(clean_edges)}")
    print()

    if fixes_applied:
        print("Fixes applied:")
        for fix in fixes_applied:
            print(fix)
        print()

    print(f"Updated graph saved to: {graph_path}")


if __name__ == "__main__":
    main()
