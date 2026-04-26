"""Generate data/think-catalog.json from operators.json + each operator's SKILL.md frontmatter.

Usage:
    python3 skills/think/scripts/build-catalog.py [--repo-root /path/to/repo]

Reads:
    skills/think/operators.json
    Each operator's SKILL.md (path from operators.json skill_md field)

Writes:
    skills/think/data/think-catalog.json

Exit codes:
    0  — success
    1  — any operator SKILL.md missing or unreadable, or operators.json not found
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def locate_repo_root(script_path: Path) -> Path:
    """Auto-detect repo root as three levels up from scripts/ inside skills/think/."""
    # script lives at <repo>/skills/think/scripts/build-catalog.py
    return script_path.resolve().parent.parent.parent.parent


def load_parse_frontmatter(repo_root: Path):
    """Import parse_frontmatter from scripts/build_skill_graph_lib.py."""
    lib_path = repo_root / "scripts" / "build_skill_graph_lib.py"
    if not lib_path.is_file():
        print(
            f"ERROR: cannot find build_skill_graph_lib.py at {lib_path}",
            file=sys.stderr,
        )
        sys.exit(1)

    sys.path.insert(0, str(lib_path.parent))
    try:
        from build_skill_graph_lib import parse_frontmatter  # type: ignore[import]
    except ImportError as exc:
        print(f"ERROR: failed to import build_skill_graph_lib: {exc}", file=sys.stderr)
        sys.exit(1)

    return parse_frontmatter


def build_catalog(repo_root: Path) -> list[dict]:
    """Read operators.json and enrich each entry with frontmatter from SKILL.md."""
    parse_frontmatter = load_parse_frontmatter(repo_root)

    operators_path = repo_root / "skills" / "think" / "operators.json"
    if not operators_path.is_file():
        print(f"ERROR: operators.json not found at {operators_path}", file=sys.stderr)
        sys.exit(1)

    try:
        operators_data = json.loads(operators_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: cannot read operators.json: {exc}", file=sys.stderr)
        sys.exit(1)

    operators: list[dict] = operators_data.get("operators", [])
    if not operators:
        print("ERROR: operators.json has no 'operators' array", file=sys.stderr)
        sys.exit(1)

    catalog: list[dict] = []
    errors: list[str] = []
    seen_names: set[str] = set()

    # Resolve allowed root once; every skill_md path must resolve inside it.
    skills_root = (repo_root / "skills").resolve()

    for op in operators:
        op_name = op.get("name", "")
        if not op_name:
            errors.append(f"  operator entry missing 'name' field: {op}")
            continue
        if op_name in seen_names:
            errors.append(f"  DUPLICATE operator name in operators.json: {op_name!r}")
            continue
        seen_names.add(op_name)

        skill_md_rel = op.get("skill_md", "")
        if not skill_md_rel:
            errors.append(f"  operator {op_name!r} has no skill_md field")
            continue
        if Path(skill_md_rel).is_absolute():
            errors.append(
                f"  REJECTED (absolute path not allowed): operator {op_name!r} "
                f"→ {skill_md_rel!r}"
            )
            continue

        # Reject absolute paths and parent-directory escapes; the relative path
        # must resolve under repo_root/skills/.
        candidate = (repo_root / skill_md_rel).resolve()
        try:
            candidate.relative_to(skills_root)
        except ValueError:
            errors.append(
                f"  REJECTED (path escapes skills/): operator {op_name!r} → {skill_md_rel!r} "
                f"resolves to {candidate}"
            )
            continue
        skill_md_path = candidate
        if not skill_md_path.is_file():
            errors.append(f"  MISSING: {skill_md_path}")
            continue

        fm = parse_frontmatter(skill_md_path)
        if not fm:
            errors.append(
                f"  WARNING: no parseable frontmatter in {skill_md_path} — using empty dict"
            )
            fm = {}

        # Merge: operators.json fields take precedence; frontmatter fills in name/description
        # if not already present in the catalog entry.
        entry: dict = {
            "name": op.get("name") or fm.get("name", ""),
            "skill_md": skill_md_rel,
            "category": op.get("category", ""),
            "cost": op.get("cost", ""),
            "composes_well_with": op.get("composes_well_with", []),
            "composes_poorly_with": op.get("composes_poorly_with", []),
            "typical_position": op.get("typical_position", ""),
            "suitable_render_modes": op.get("suitable_render_modes", []),
            "description_summary": op.get("description_summary", ""),
            "frontmatter_name": fm.get("name", ""),
            "frontmatter_description": fm.get("description", ""),
            "related_skills": fm.get("related_skills", []),
        }
        catalog.append(entry)

    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        # All validation errors are fatal except those tagged WARNING.
        # WARNING is reserved for soft issues (e.g., parseable but empty frontmatter).
        # MISSING / DUPLICATE / REJECTED / missing-skill_md / missing-name all stop the build.
        fatal = [e for e in errors if "WARNING" not in e]
        if fatal:
            print(
                f"\nERROR: {len(fatal)} validation failure(s) — aborting; "
                f"fix every flagged entry in operators.json before regenerating.",
                file=sys.stderr,
            )
            sys.exit(1)

    return catalog


def write_catalog(catalog: list[dict], repo_root: Path) -> Path:
    """Write think-catalog.json and return the output path."""
    out_path = repo_root / "skills" / "think" / "data" / "think-catalog.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "version": "1.0",
        "generated_by": "skills/think/scripts/build-catalog.py",
        "operator_count": len(catalog),
        "operators": catalog,
    }

    out_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate think-catalog.json from operators.json + SKILL.md frontmatter."
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=None,
        help="Absolute path to repo root. Defaults to auto-detect from script location.",
    )
    args = parser.parse_args()

    repo_root: Path = args.repo_root or locate_repo_root(Path(__file__))
    repo_root = repo_root.resolve()

    if not repo_root.is_dir():
        print(f"ERROR: repo root not a directory: {repo_root}", file=sys.stderr)
        sys.exit(1)

    catalog = build_catalog(repo_root)
    out_path = write_catalog(catalog, repo_root)

    print(f"wrote {len(catalog)} operators to {out_path.relative_to(repo_root)}")


if __name__ == "__main__":
    main()
