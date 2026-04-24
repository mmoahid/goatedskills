#!/usr/bin/env python3
"""Validate YAML frontmatter on every SKILL.md in a skills directory.

The Claude Code + Codex CLI skill loaders expect each SKILL.md to begin with
a YAML frontmatter block delimited by `---`, containing at minimum `name:`
and `description:` keys. A missing or malformed block makes the loader
silently skip the skill and print a per-session warning like:

    ⚠ /path/to/skill/SKILL.md: missing YAML frontmatter delimited by ---

This script catches that once at sync time instead of on every user session.

Usage:
    python3 scripts/validate-skill-frontmatter.py [--skills-dir DIR]
                                                  [--json]
                                                  [--require KEY ...]

Exits 0 if all skills are valid, 1 if any skill is malformed. Designed to
drop into the sync-skills workflow before commit/push.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_REQUIRED_KEYS = ("name", "description")


@dataclass
class Finding:
    """One validation problem against a single SKILL.md."""
    path: str
    skill: str
    kind: str          # "missing_frontmatter" | "missing_key" | "unclosed_frontmatter" | "empty_value"
    detail: str


def _iter_skill_files(skills_dir: Path) -> Iterable[Path]:
    """Yield every `<skills_dir>/*/SKILL.md` path, sorted for stable output."""
    if not skills_dir.is_dir():
        return []
    return sorted(p for p in skills_dir.glob("*/SKILL.md") if p.is_file())


# Top-level YAML key matcher. Handles:
#   name: foo
#   description: >
#   description: |
# Rejects nested/list entries (leading whitespace) and comments.
_KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*?)\s*$")


def _extract_frontmatter_keys(body: str) -> tuple[dict[str, str] | None, str | None]:
    """Parse the leading YAML frontmatter block.

    Returns (keys, error). `keys` is a dict of top-level scalar keys to their
    first-line value (may be empty string for block scalars). `error` is a
    string describing why extraction failed, or None on success.
    """
    lines = body.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing opening --- on line 1"

    end_idx: int | None = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None, "opening --- has no matching closing ---"

    keys: dict[str, str] = {}
    for raw in lines[1:end_idx]:
        # Only consider top-level keys (no leading whitespace).
        if not raw or raw[0] in " \t#-":
            continue
        match = _KEY_RE.match(raw)
        if not match:
            continue
        key, value = match.group(1), match.group(2)
        keys.setdefault(key, value)
    return keys, None


def validate_skill(path: Path, required_keys: Iterable[str]) -> list[Finding]:
    """Return findings for one SKILL.md. Empty list = valid."""
    skill_name = path.parent.name
    try:
        body = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return [Finding(
            path=str(path),
            skill=skill_name,
            kind="missing_frontmatter",
            detail=f"unreadable ({exc.__class__.__name__}): {exc}",
        )]

    keys, error = _extract_frontmatter_keys(body)
    if keys is None:
        kind = "unclosed_frontmatter" if error and "closing" in error else "missing_frontmatter"
        return [Finding(path=str(path), skill=skill_name, kind=kind, detail=error or "unknown")]

    findings: list[Finding] = []
    for required in required_keys:
        if required not in keys:
            findings.append(Finding(
                path=str(path),
                skill=skill_name,
                kind="missing_key",
                detail=f"required key `{required}` not found in frontmatter",
            ))
            continue
        # Empty value on the same line is OK *only* if the next non-empty
        # frontmatter line is indented (block scalar like `description: >`).
        # Simpler heuristic: flag only if the key is declared with an empty
        # scalar AND no continuation. Keep it loose — we just want to catch
        # `name:` with nothing on either side.
        if keys[required] == "":
            # Look for an indented continuation within the frontmatter.
            has_continuation = _has_block_continuation(body, required)
            if not has_continuation:
                findings.append(Finding(
                    path=str(path),
                    skill=skill_name,
                    kind="empty_value",
                    detail=f"required key `{required}` has empty value",
                ))
    return findings


def _has_block_continuation(body: str, key: str) -> bool:
    """True if `key:` is followed by indented lines (block scalar continuation)."""
    pattern = re.compile(rf"^{re.escape(key)}\s*:\s*[>|]?\s*$", re.MULTILINE)
    match = pattern.search(body)
    if not match:
        return False
    after = body[match.end():].splitlines()
    for line in after:
        if not line.strip():
            continue
        return line.startswith((" ", "\t"))
    return False


def run(skills_dir: Path, required_keys: Iterable[str]) -> list[Finding]:
    findings: list[Finding] = []
    for skill_file in _iter_skill_files(skills_dir):
        findings.extend(validate_skill(skill_file, required_keys))
    return findings


def _format_text(findings: list[Finding], skills_dir: Path, total: int) -> str:
    if not findings:
        return f"OK — {total} skill(s) in {skills_dir} have valid frontmatter."
    lines = [f"FAIL — {len(findings)} issue(s) across {total} skill(s) in {skills_dir}:"]
    for f in findings:
        lines.append(f"  [{f.kind}] {f.path}")
        lines.append(f"      {f.detail}")
    lines.append("")
    lines.append("Fix each SKILL.md to start with a YAML block like:")
    lines.append("  ---")
    lines.append("  name: my-skill")
    lines.append("  description: One-line what/when/why.")
    lines.append("  ---")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "skills",
        help="Directory containing one subdir per skill (default: repo skills/).",
    )
    parser.add_argument(
        "--require",
        action="append",
        metavar="KEY",
        help="Extra required frontmatter key. May be repeated. "
             f"Defaults to {list(DEFAULT_REQUIRED_KEYS)}.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON instead of text.",
    )
    args = parser.parse_args(argv)

    required_keys = list(DEFAULT_REQUIRED_KEYS) + list(args.require or [])

    skill_files = list(_iter_skill_files(args.skills_dir))
    findings = run(args.skills_dir, required_keys)

    if args.json:
        payload = {
            "skills_dir": str(args.skills_dir),
            "total_skills": len(skill_files),
            "findings": [asdict(f) for f in findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_format_text(findings, args.skills_dir, len(skill_files)))

    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
