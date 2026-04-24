#!/usr/bin/env python3
"""Regression tests for scripts/validate-skill-frontmatter.py.

Focus: every SKILL.md consumed by Claude Code / Codex CLI must begin with a
`---`-delimited YAML block containing `name:` and `description:`. Without
these, the loader silently skips the skill and prints a warning on every
session. These tests pin the validator behavior so sync-skills keeps catching
regressions of the same shape as the original `install/SKILL.md` and
`git-context/SKILL.md` breakages.

Run:
    pytest tests/validate_skill_frontmatter_test.py -v
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"

_spec = importlib.util.spec_from_file_location(
    "validate_skill_frontmatter", SCRIPTS_DIR / "validate-skill-frontmatter.py"
)
validator = importlib.util.module_from_spec(_spec)
# dataclass + `from __future__ import annotations` on Python 3.9 needs the
# module registered in sys.modules before exec, otherwise ClassVar introspection
# trips on sys.modules.get(__module__) returning None.
sys.modules[_spec.name] = validator
_spec.loader.exec_module(validator)

validate_skill = validator.validate_skill
run = validator.run
DEFAULT_REQUIRED_KEYS = validator.DEFAULT_REQUIRED_KEYS


def _write_skill(tmp_path: Path, name: str, body: str) -> Path:
    skill_dir = tmp_path / name
    skill_dir.mkdir()
    skill_path = skill_dir / "SKILL.md"
    skill_path.write_text(body, encoding="utf-8")
    return skill_path


class TestValidateSkill:
    def test_valid_minimal_frontmatter_passes(self, tmp_path: Path):
        skill = _write_skill(
            tmp_path,
            "good",
            "---\nname: good\ndescription: A short description.\n---\n\n# Body\n",
        )
        assert validate_skill(skill, DEFAULT_REQUIRED_KEYS) == []

    def test_missing_opening_delimiter_is_flagged(self, tmp_path: Path):
        """Original `install/SKILL.md` regression: file starts with a heading,
        not `---`. Codex prints `missing YAML frontmatter delimited by ---`."""
        skill = _write_skill(
            tmp_path,
            "install",
            "# Install (Deprecated)\n\nReplaced by setup.\n",
        )
        findings = validate_skill(skill, DEFAULT_REQUIRED_KEYS)
        assert len(findings) == 1
        assert findings[0].kind == "missing_frontmatter"
        assert findings[0].skill == "install"

    def test_unclosed_frontmatter_is_flagged(self, tmp_path: Path):
        skill = _write_skill(
            tmp_path,
            "oops",
            "---\nname: oops\ndescription: forgot to close\n\n# Body\n",
        )
        findings = validate_skill(skill, DEFAULT_REQUIRED_KEYS)
        assert len(findings) == 1
        assert findings[0].kind == "unclosed_frontmatter"

    def test_missing_name_key_is_flagged(self, tmp_path: Path):
        """`git-context/SKILL.md` regression: has frontmatter + description
        but no `name:` key. Loader can't register the skill by name."""
        skill = _write_skill(
            tmp_path,
            "git-context",
            "---\ndescription: Git-aware review\nwhen_to_use: reviewing PRs\n---\n",
        )
        findings = validate_skill(skill, DEFAULT_REQUIRED_KEYS)
        kinds = [(f.kind, f.detail) for f in findings]
        assert ("missing_key", "required key `name` not found in frontmatter") in kinds

    def test_missing_description_key_is_flagged(self, tmp_path: Path):
        skill = _write_skill(
            tmp_path,
            "nameonly",
            "---\nname: nameonly\n---\n",
        )
        findings = validate_skill(skill, DEFAULT_REQUIRED_KEYS)
        kinds = [(f.kind, f.detail) for f in findings]
        assert ("missing_key", "required key `description` not found in frontmatter") in kinds

    def test_block_scalar_description_is_accepted(self, tmp_path: Path):
        """The repo's sync-skills SKILL.md uses `description: >` with an
        indented block. That's valid YAML and must not be flagged."""
        skill = _write_skill(
            tmp_path,
            "blockscalar",
            "---\n"
            "name: blockscalar\n"
            "description: >\n"
            "  A wrapped description that spans\n"
            "  multiple indented lines.\n"
            "---\n",
        )
        assert validate_skill(skill, DEFAULT_REQUIRED_KEYS) == []

    def test_empty_description_with_no_continuation_is_flagged(self, tmp_path: Path):
        skill = _write_skill(
            tmp_path,
            "blank",
            "---\nname: blank\ndescription:\nauthor: me\n---\n",
        )
        findings = validate_skill(skill, DEFAULT_REQUIRED_KEYS)
        kinds = [f.kind for f in findings]
        assert "empty_value" in kinds

    def test_extra_required_keys_enforced(self, tmp_path: Path):
        skill = _write_skill(
            tmp_path,
            "noauthor",
            "---\nname: noauthor\ndescription: x\n---\n",
        )
        findings = validate_skill(skill, list(DEFAULT_REQUIRED_KEYS) + ["author"])
        assert any(f.kind == "missing_key" and "author" in f.detail for f in findings)


class TestRunAgainstDir:
    def test_repo_skills_dir_is_clean(self):
        """End-to-end: the actual repo must have zero findings. If this
        fails in CI, a new skill was added with broken frontmatter."""
        repo_skills = Path(__file__).resolve().parent.parent / "skills"
        findings = run(repo_skills, DEFAULT_REQUIRED_KEYS)
        assert findings == [], (
            "Some SKILL.md in the repo is missing valid frontmatter:\n"
            + "\n".join(f"  [{f.kind}] {f.path}: {f.detail}" for f in findings)
        )

    def test_mixed_dir_reports_one_per_bad_skill(self, tmp_path: Path):
        _write_skill(tmp_path, "good", "---\nname: good\ndescription: x\n---\n")
        _write_skill(tmp_path, "bad", "# no frontmatter here\n")
        findings = run(tmp_path, DEFAULT_REQUIRED_KEYS)
        bad = [f for f in findings if f.skill == "bad"]
        good = [f for f in findings if f.skill == "good"]
        assert len(bad) == 1 and bad[0].kind == "missing_frontmatter"
        assert good == []

    def test_nonexistent_dir_returns_empty(self, tmp_path: Path):
        assert run(tmp_path / "does-not-exist", DEFAULT_REQUIRED_KEYS) == []
