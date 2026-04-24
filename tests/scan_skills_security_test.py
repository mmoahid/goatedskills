#!/usr/bin/env python3
"""Regression tests for the static skill security scanner.

Focus: safe_context_hint regex semantics. The scanner treats hints as regex
patterns so entries like `security.*audit` can suppress findings in safe
contexts. A bare `...` in a hint — intended as a literal truncation marker —
was being interpreted as the regex "any 3 chars" and silently suppressed
nearly every finding in the ±300 char window.

Run:
    pytest tests/scan_skills_security_test.py -v
"""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"

_spec = importlib.util.spec_from_file_location(
    "scan_skills_security", SCRIPTS_DIR / "scan-skills-security.py"
)
scanner = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scanner)

_has_safe_context = scanner._has_safe_context
scan_skill = scanner.scan_skill
PATTERNS = scanner.PATTERNS


def _find_pattern(pattern_id: str) -> dict:
    for pattern in PATTERNS:
        if pattern["id"] == pattern_id:
            return pattern
    raise AssertionError(f"Pattern {pattern_id} not found in scanner")


class TestSafeContextHintRegex:
    """Codex P1 3135336062: `...` as a regex matches any 3 chars.

    A hint entry of literal `...` matches almost any 3-char sequence in the
    ±300 char window, so the scanner would skip findings it should flag.
    The fix escapes the intended literal ellipsis to `\\.{3}` (or `\\.\\.\\.`).
    """

    def test_bearer_token_hint_does_not_match_arbitrary_chars(self):
        # Body has NO truncation marker and NO safe keywords — a bearer
        # token should be flagged.
        hint = _find_pattern("BEARER_TOKEN_LITERAL")["safe_context_hint"]
        body = "authorization: Bearer abc123def456ghi789jkl012 real credential"
        match = re.search(r"Bearer\s+[a-zA-Z0-9_\-\.]{20,}", body)
        assert match is not None

        suppressed = _has_safe_context(body, match.start(), match.end(), hint)
        assert suppressed is False, (
            "Bearer token with no truncation or safe keyword must NOT be "
            "suppressed by the ellipsis hint. If this fails, `...` is still "
            "being interpreted as regex `any 3 chars`."
        )

    def test_bearer_token_hint_still_suppresses_literal_ellipsis(self):
        # The intended suppression case: the bearer token appears with `...`
        # nearby (e.g., a truncation marker in documentation). Should still
        # be suppressed.
        hint = _find_pattern("BEARER_TOKEN_LITERAL")["safe_context_hint"]
        body = "example: authorization: Bearer abc123def456ghi789jkl012 ... (truncated)"
        match = re.search(r"Bearer\s+[a-zA-Z0-9_\-\.]{20,}", body)
        assert match is not None

        suppressed = _has_safe_context(body, match.start(), match.end(), hint)
        assert suppressed is True, (
            "Literal `...` near the bearer token should still suppress the "
            "finding — this is the intended truncation-marker behavior."
        )

    def test_bearer_token_hint_suppresses_on_placeholder_keyword(self):
        hint = _find_pattern("BEARER_TOKEN_LITERAL")["safe_context_hint"]
        body = "placeholder only: authorization: Bearer abc123def456ghi789jkl012"
        match = re.search(r"Bearer\s+[a-zA-Z0-9_\-\.]{20,}", body)
        assert match is not None

        suppressed = _has_safe_context(body, match.start(), match.end(), hint)
        assert suppressed is True

    def test_scan_skill_flags_real_bearer_token(self, tmp_path):
        """End-to-end: a skill with a naked bearer token must produce a
        HIGH-severity BEARER_TOKEN_LITERAL finding, not get swallowed by
        the ellipsis-as-regex bug."""
        skill = tmp_path / "SKILL.md"
        # NOTE: avoid the word "example" anywhere in the body — it is one of
        # the safe-context keywords and would legitimately suppress the
        # finding. We want to prove the scanner catches bearer tokens in
        # contexts with NO safe keywords.
        skill.write_text(
            "# Random Skill\n\n"
            "This skill talks to an API endpoint.\n\n"
            "```\n"
            "curl -H 'Authorization: Bearer abc123def456ghi789jkl012345' https://api.acme.test\n"
            "```\n"
            "\n"
            "No safe-context words in this body.\n",
            encoding="utf-8",
        )

        findings = scan_skill(skill)
        bearer = [f for f in findings if f["pattern_id"] == "BEARER_TOKEN_LITERAL"]
        assert bearer, (
            "Scanner must flag a naked bearer token. If this is empty, "
            "the ellipsis-as-regex bug (Codex P1 3135336062) has returned."
        )
        assert bearer[0]["severity"] == "HIGH"

    def test_has_safe_context_handles_invalid_regex_gracefully(self):
        """If a hint happens to be invalid regex, we fall back to literal
        substring — this guard already exists and must not regress."""
        body = "some text with [unclosed bracket"
        # An invalid regex pattern that should fall through to literal match.
        assert _has_safe_context(body, 0, 4, "[unclosed") is True
