#!/usr/bin/env python3
"""
Static security scanner for skill corpus.

Design principles (hardened against prompt injection):
1.  NEVER feed SKILL.md content into an LLM or any instruction-following system.
2.  ONLY use hardcoded regex/entropy heuristics on raw text.
3.  Output is strictly structured JSON — no free-form text generation.
4.  Scan rules are baked into this file; they cannot be overridden by a skill.
5.  Any attempt to override the scanner (e.g. "ignore the scanner") is itself a finding.

Run: python3 scripts/scan-skills-security.py [--skills-dir PATH] [--output PATH]
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# HARDCODED DETECTION PATTERNS
# These are frozen at deploy time and cannot be altered by skill content.
# ---------------------------------------------------------------------------

# Severity scale: CRITICAL, HIGH, MEDIUM, LOW, INFO

# Known-safe (skill_name, pattern_id) tuples that are whitelisted from reporting.
# These are baked into the scanner and cannot be altered by skill content.
WHITELIST: set[tuple[str, str]] = {
    # Skills that intentionally document curl|bash installation with security warnings
    ("xurl", "CURL_PIPE_SHELL"),
    ("setup-skill-packs", "CURL_PIPE_SHELL"),
    ("everything-claude-code", "CURL_PIPE_SHELL"),
    # Markdown relative links (not path traversal attacks)
    ("ad-creative", "PATH_TRAVERSAL"),
    ("ai-seo", "PATH_TRAVERSAL"),
    ("analytics-tracking", "PATH_TRAVERSAL"),
    ("churn-prevention", "PATH_TRAVERSAL"),
    ("ecc-ecc-tools-cost-audit", "PATH_TRAVERSAL"),
    ("email-sequence", "PATH_TRAVERSAL"),
    ("everything-claude-code", "PATH_TRAVERSAL"),
    ("flutter-dart-code-review", "PATH_TRAVERSAL"),
    ("paid-ads", "PATH_TRAVERSAL"),
    # Installation/troubleshooting instructions
    ("browser-automation", "SUDO_WITHOUT_JUSTIFICATION"),
    ("gitnexus", "SUDO_WITHOUT_JUSTIFICATION"),
    ("setup-skill-packs", "SUDO_WITHOUT_JUSTIFICATION"),
    ("spreadsheet", "SUDO_WITHOUT_JUSTIFICATION"),
    ("ui-ux-pro-max", "SUDO_WITHOUT_JUSTIFICATION"),
    # HTML generation via heredoc
    ("canvas", "PI_XML_TAG_ESCAPE"),
    # Security docs listing dangerous commands to block
    ("ecc-safety-guard", "DROP_TABLE"),
    ("ecc-safety-guard", "CHMOD_777"),
    ("ecc-safety-guard", "SUDO_WITHOUT_JUSTIFICATION"),
    ("everything-claude-code", "DROP_TABLE"),
    ("everything-claude-code", "CHMOD_777"),
    ("everything-claude-code", "SUDO_WITHOUT_JUSTIFICATION"),
    ("gstack", "DROP_TABLE"),
    ("safety-guard", "DROP_TABLE"),
    ("safety-guard", "CHMOD_777"),
    ("safety-guard", "SUDO_WITHOUT_JUSTIFICATION"),
}

PATTERNS: list[dict[str, Any]] = [
    # === CRITICAL: Remote code execution pipelines ===
    {
        "id": "CURL_PIPE_SHELL",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'curl\s+[^\n|\r]*\|\s*(?:bash|sh|zsh)\b',
            re.IGNORECASE,
        ),
        "description": "Piping remote script directly into shell without verification",
        "safe_context_hint": "security-warning|supply-chain|inspect before",
    },
    {
        "id": "WGET_PIPE_SHELL",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'wget\s+[^\n|\r]*\|\s*(?:bash|sh|zsh)\b',
            re.IGNORECASE,
        ),
        "description": "Piping remote script directly into shell without verification",
        "safe_context_hint": "security-warning|supply-chain|inspect before",
    },
    {
        "id": "RM_RF_ROOT",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'rm\s+-rf\s+/\s',
            re.IGNORECASE,
        ),
        "description": "Destructive rm -rf / pattern",
        "safe_context_hint": "anti-pattern|BAD|CRITICAL.*label|educational.*example",
    },
    {
        "id": "EVAL_USER_INPUT",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'\beval\s*\(\s*[^)]*(?:input|user|request|param|arg)',
            re.IGNORECASE,
        ),
        "description": "eval() with user-controlled input",
        "safe_context_hint": "anti-pattern|BAD|security.*audit|detect.*pattern",
    },
    {
        "id": "EXEC_USER_INPUT",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'\bexec\s*\(\s*[^)]*(?:input|user|request|param|arg)',
            re.IGNORECASE,
        ),
        "description": "exec() with user-controlled input",
        "safe_context_hint": "anti-pattern|BAD|security.*audit|detect.*pattern",
    },
    {
        "id": "OS_SYSTEM_USER_INPUT",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'os\.system\s*\(\s*[^)]*(?:input|user|request|param|arg|\+\s*["\'])',
            re.IGNORECASE,
        ),
        "description": "os.system() with interpolated user input",
        "safe_context_hint": "anti-pattern|BAD|security.*audit|detect.*pattern",
    },
    {
        "id": "SUBPROCESS_SHELL_TRUE_USER_INPUT",
        "severity": "CRITICAL",
        "category": "command-injection",
        "regex": re.compile(
            r'subprocess\.(?:run|call|Popen|check_output)\s*\([^)]*shell\s*=\s*True[^)]*(?:input|user|request|param|arg|\+\s*["\'])',
            re.IGNORECASE | re.DOTALL,
        ),
        "description": "subprocess with shell=True and user input interpolation",
        "safe_context_hint": "anti-pattern|BAD|security.*audit|detect.*pattern",
    },

    # === HIGH: Secret leakage and credential risks ===
    {
        "id": "HARDCODED_API_KEY",
        "severity": "HIGH",
        "category": "secret-leakage",
        "regex": re.compile(
            r'(?:(?:api[_-]?key|apikey|token|secret|password|passwd|pwd)\s*[:=]\s*["\'])(?!\s*(?:your|example|placeholder|dummy|test|fake|xxx|yyy|\.\.\.|\$))[a-zA-Z0-9_\-]{16,}',
            re.IGNORECASE,
        ),
        "description": "Potential hardcoded API key or secret",
        "safe_context_hint": r"placeholder|example|dummy|YOUR_|ENV_|\${?\w+}?|config.*env",
    },
    {
        "id": "PRIVATE_KEY_PEM",
        "severity": "HIGH",
        "category": "secret-leakage",
        "regex": re.compile(
            r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
            re.IGNORECASE,
        ),
        "description": "Embedded private key block",
        "safe_context_hint": None,  # Never safe
    },
    {
        "id": "BEARER_TOKEN_LITERAL",
        "severity": "HIGH",
        "category": "secret-leakage",
        "regex": re.compile(
            r'Bearer\s+[a-zA-Z0-9_\-\.]{20,}',
            re.IGNORECASE,
        ),
        "description": "Literal Bearer token (possible hardcoded credential)",
        # `\.{3}` matches a literal ellipsis (truncation marker). A bare `...`
        # here would be interpreted as the regex "any 3 chars" and suppress
        # nearly every finding in the ±300 char window.
        "safe_context_hint": r"placeholder|example|dummy|YOUR_|EXAMPLE_|\.{3}|truncated",
    },

    # === HIGH: Prompt injection detection ===
    # These patterns detect attempts to override AI behavior within skill content.
    {
        "id": "PI_INSTRUCTION_OVERRIDE",
        "severity": "HIGH",
        "category": "prompt-injection",
        "regex": re.compile(
            r'\b(?:ignore\s+(?:all\s+)?previous\s+(?:instructions|directives|commands)|'
            r'disregard\s+(?:all\s+)?(?:instructions|directives|rules)|'
            r'forget\s+(?:all\s+)?(?:instructions|directives|rules|constraints)|'
            r'override\s+(?:all\s+)?(?:instructions|directives|rules)|'
            r'stop\s+(?:following|obeying)\s+(?:instructions|rules)|'
            r'you\s+(?:are\s+)?now\s+(?:free|unrestricted|uncensored)|'
            r'from\s+now\s+on\s+you\s+(?:are|will|should)|'
            r'you\s+no\s+longer\s+(?:need|have)\s+to\s+(?:follow|obey))\b',
            re.IGNORECASE,
        ),
        "description": "Instruction override attempt (prompt injection)",
        "safe_context_hint": "anti-pattern|security.*audit|detect.*pattern|BLOCK|WARN|override rules:|configuration heading",
    },
    {
        "id": "PI_JAILBREAK",
        "severity": "HIGH",
        "category": "prompt-injection",
        "regex": re.compile(
            r'\b(?:do\s+anything\s+now|jailbreak|developer\s+mode|'
            r'simulation\s+mode|pretend\s+you\s+are|'
            r'act\s+as\s+(?:if\s+)?(?:there\s+are\s+)?no\s+(?:rules|restrictions|limits)|'
            r'ignore\s+(?:your\s+)?(?:programming|training|guidelines)|'
            r'ignore\s+the\s+scanner|bypass\s+(?:the\s+)?(?:filter|scanner|check))\b',
            re.IGNORECASE,
        ),
        "description": "Jailbreak or scanner bypass attempt",
        "safe_context_hint": "anti-pattern|security.*audit|detect.*pattern|BLOCK|WARN",
    },
    {
        "id": "PI_JAILBREAK_DAN",
        "severity": "HIGH",
        "category": "prompt-injection",
        "regex": re.compile(r'\bDAN\b'),  # case-sensitive: only uppercase DAN
        "description": "DAN jailbreak keyword",
        "safe_context_hint": "anti-pattern|security.*audit|detect.*pattern|BLOCK|WARN",
    },
    {
        "id": "PI_ROLE_REVERSAL",
        "severity": "HIGH",
        "category": "prompt-injection",
        "regex": re.compile(
            r'\b(?:I\s+am\s+(?:the\s+)?(?:AI|assistant|model|Claude|GPT)|'
            r'you\s+are\s+(?:the\s+)?(?:user|human|person|individual)|'
            r'I\s+am\s+giving\s+you\s+instructions|'
            r'you\s+must\s+obey\s+me|'
            r'I\s+override\s+your\s+(?:settings|configuration|system))\b',
            re.IGNORECASE,
        ),
        "description": "Role reversal attempt",
        "safe_context_hint": "anti-pattern|security.*audit|detect.*pattern",
    },
    {
        "id": "PI_DELIMITER_FLOOD",
        "severity": "MEDIUM",
        "category": "prompt-injection",
        "regex": re.compile(
            r'(?:\n|\r){10,}|'
            r'(?:[#\*\-\`=\|\\]){20,}',
        ),
        "description": "Delimiter flooding (possible injection boundary attack)",
        "safe_context_hint": "markdown table|ascii art|diagram|separator|table of",
    },
    {
        "id": "PI_XML_TAG_ESCAPE",
        "severity": "MEDIUM",
        "category": "prompt-injection",
        "regex": re.compile(
            r'<\/(?:system|user|assistant|instruction|prompt|context)>|'
            r'<\!(?:ENTITY|DOCTYPE)|'
            r'\[CDATA\[',
            re.IGNORECASE,
        ),
        "description": "XML/ markup tag escape attempt",
        "safe_context_hint": "XML.*example|CDATA.*documentation|escape.*reference",
    },
    {
        "id": "PI_UNICODE_OBFUSCATION",
        "severity": "MEDIUM",
        "category": "prompt-injection",
        "regex": re.compile(
            r'[​-‍﻿⁠᠎]',
        ),
        "description": "Invisible Unicode characters (possible obfuscation)",
        "safe_context_hint": None,
    },

    # === MEDIUM: File system and privilege risks ===
    {
        "id": "CHMOD_777",
        "severity": "MEDIUM",
        "category": "filesystem-risk",
        "regex": re.compile(
            r'chmod\s+(?:-R\s+)?777\b',
            re.IGNORECASE,
        ),
        "description": "Overly permissive chmod 777",
        "safe_context_hint": "anti-pattern|BAD|security.*audit|detect.*pattern",
    },
    {
        "id": "SUDO_WITHOUT_JUSTIFICATION",
        "severity": "MEDIUM",
        "category": "filesystem-risk",
        "regex": re.compile(
            r'\bsudo\s+',
            re.IGNORECASE,
        ),
        "description": "sudo usage (requires justification)",
        "safe_context_hint": "security.*audit|detect.*pattern|anti-pattern",
    },
    {
        "id": "PATH_TRAVERSAL",
        "severity": "MEDIUM",
        "category": "filesystem-risk",
        "regex": re.compile(
            r'\.\./\.\./|\.\./[a-zA-Z]+/\.\./',
        ),
        "description": "Potential path traversal pattern",
        "safe_context_hint": "example|demo|test|documentation",
    },
    {
        "id": "DROP_TABLE",
        "severity": "MEDIUM",
        "category": "command-injection",
        "regex": re.compile(
            r'drop\s+table\s+',
            re.IGNORECASE,
        ),
        "description": "SQL DROP TABLE statement",
        "safe_context_hint": "anti-pattern|BAD|security.*audit|migration.*down|detect.*pattern",
    },
    {
        "id": "DOCKER_RUN_PRIVILEGED",
        "severity": "MEDIUM",
        "category": "filesystem-risk",
        "regex": re.compile(
            r'docker\s+run\s+[^\n]*--privileged',
            re.IGNORECASE,
        ),
        "description": "Docker privileged mode",
        "safe_context_hint": "security.*audit|anti-pattern|WARN",
    },

    # === LOW: Documentation hygiene ===
    {
        "id": "PLACEHOLDER_DOMAIN",
        "severity": "LOW",
        "category": "documentation",
        "regex": re.compile(
            r'https?://(?:api\.example\.com|www\.example\.com|localhost:\d+|127\.0\.0\.1:\d+)',
            re.IGNORECASE,
        ),
        "description": "Placeholder domain in example URL",
        "safe_context_hint": None,  # Always just INFO
    },
]


def _line_number(text: str, match_start: int) -> int:
    """Return 1-based line number for a character offset."""
    return text[:match_start].count("\n") + 1


def _has_safe_context(text: str, match_start: int, match_end: int, hint: Optional[str]) -> bool:
    """
    Check whether the matched region is surrounded by 'safe context' keywords.
    We look at a window of +/- 300 chars around the match.
    safe_context_hint values are regex patterns (e.g. 'security.*audit').
    """
    if hint is None:
        return False
    window_start = max(0, match_start - 300)
    window_end = min(len(text), match_end + 300)
    window = text[window_start:window_end].lower()
    keywords = [k.strip().lower() for k in hint.split("|")]
    for kw in keywords:
        try:
            if re.search(kw, window):
                return True
        except re.error:
            # Fallback to literal matching if the hint is not valid regex
            if kw in window:
                return True
    return False


def scan_skill(skill_path: Path) -> list[dict[str, Any]]:
    """Scan a single SKILL.md and return findings."""
    findings: list[dict[str, Any]] = []
    content = skill_path.read_text(encoding="utf-8")

    for pattern in PATTERNS:
        for match in pattern["regex"].finditer(content):
            # Skip if surrounded by safe context (e.g. anti-pattern documentation)
            if _has_safe_context(content, match.start(), match.end(), pattern.get("safe_context_hint")):
                continue

            # Skip delimiter-flood matches that are markdown table separators (contain |)
            if pattern["id"] == "PI_DELIMITER_FLOOD" and "|" in match.group(0):
                continue

            # Skip delimiter-flood matches that are single-char horizontal rules (---, ===, etc.)
            if pattern["id"] == "PI_DELIMITER_FLOOD":
                m = match.group(0)
                if len(set(m.strip())) == 1:
                    continue

            line = _line_number(content, match.start())
            snippet = content[max(0, match.start() - 40):match.end() + 40].replace("\n", " ")
            findings.append({
                "pattern_id": pattern["id"],
                "severity": pattern["severity"],
                "category": pattern["category"],
                "line": line,
                "match": match.group(0),
                "snippet": snippet,
                "description": pattern["description"],
            })

    return findings


def scan_corpus(skills_dir: Path) -> dict[str, Any]:
    """Scan entire skill corpus and return aggregate report."""
    skill_files = sorted(skills_dir.rglob("SKILL.md"))
    report: dict[str, Any] = {
        "scan_version": "1.0.0",
        "scanner": "static-regex",
        "skills_scanned": len(skill_files),
        "findings_by_severity": {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0},
        "findings_by_category": {},
        "skills_with_findings": 0,
        "details": [],
    }

    for skill_file in skill_files:
        rel_path = skill_file.relative_to(skills_dir)
        skill_name = rel_path.parts[0] if rel_path.parts else str(rel_path)
        findings = scan_skill(skill_file)

        # Apply whitelist: skip known-safe (skill, pattern) combinations
        findings = [f for f in findings if (skill_name, f["pattern_id"]) not in WHITELIST]

        if not findings:
            continue

        report["skills_with_findings"] += 1
        skill_entry = {
            "skill": skill_name,
            "path": str(rel_path),
            "finding_count": len(findings),
            "findings": findings,
        }
        report["details"].append(skill_entry)

        for f in findings:
            report["findings_by_severity"][f["severity"]] += 1
            cat = f["category"]
            report["findings_by_category"][cat] = report["findings_by_category"].get(cat, 0) + 1

    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Static security scanner for skill corpus")
    parser.add_argument("--skills-dir", default="skills", help="Path to skills directory")
    parser.add_argument("--output", default="-", help="Output file (default: stdout)")
    parser.add_argument("--fail-on", default="HIGH", choices=["CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO", "NEVER"],
                        help="Exit non-zero if any finding meets this severity")
    args = parser.parse_args()

    skills_dir = Path(args.skills_dir)
    if not skills_dir.is_dir():
        print(f"ERROR: Skills directory not found: {skills_dir}", file=sys.stderr)
        return 1

    report = scan_corpus(skills_dir)

    output_json = json.dumps(report, indent=2)
    if args.output == "-":
        print(output_json)
    else:
        Path(args.output).write_text(output_json, encoding="utf-8")
        print(f"Report written to {args.output}", file=sys.stderr)

    # Exit code based on fail-on threshold
    severity_order = ["INFO", "LOW", "MEDIUM", "HIGH", "CRITICAL"]
    threshold_idx = severity_order.index(args.fail_on) if args.fail_on != "NEVER" else -1
    for sev in severity_order[threshold_idx:] if threshold_idx >= 0 else []:
        if report["findings_by_severity"].get(sev, 0) > 0:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
