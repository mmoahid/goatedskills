"""Shared utilities for skill graph scripts.

Extracted from build-skill-graph.py so add-skill-to-graph.py and
query-skill-graph.py can reuse them without duplication.
"""
from __future__ import annotations

import re
from pathlib import Path


# ── Frontmatter parsing ─────────────────────────────────────────────

def parse_frontmatter(path: Path) -> dict:
    """Extract name, description, and related_skills from SKILL.md frontmatter."""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return {}

    fm_match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.DOTALL)
    if not fm_match:
        return {}

    fm = fm_match.group(1)
    result: dict = {}

    # Name
    name_match = re.search(r"^name:\s*(.+)", fm, re.MULTILINE)
    if name_match:
        result["name"] = name_match.group(1).strip().strip("'\"")

    # Description (handles multiline YAML)
    desc_match = re.search(r"^description:\s*(.*)", fm, re.MULTILINE)
    if desc_match:
        remainder = desc_match.group(1).strip()
        lines: list[str] = []
        if remainder and remainder not in (">", "|", ">-", "|-"):
            lines.append(remainder.strip("'\""))

        fm_lines = fm.splitlines()
        for i, line in enumerate(fm_lines):
            if line.startswith("description:"):
                for follow in fm_lines[i + 1:]:
                    if not follow.startswith((" ", "\t")):
                        break
                    stripped = follow.strip()
                    if stripped:
                        lines.append(stripped)
                break
        result["description"] = re.sub(r"\s+", " ", " ".join(lines)).strip()

    # Related skills — handle both inline [a, b] and block list (- a\n- b) YAML
    rs_inline = re.search(r"^related_skills:\s*\[([^\]]*)\]", fm, re.MULTILINE)
    if rs_inline:
        raw = rs_inline.group(1)
        result["related_skills"] = [
            s.strip().strip("'\"")
            for s in raw.split(",")
            if s.strip() and s.strip() not in ("''", '""')
        ]
    else:
        # Try block list format:
        #   related_skills:
        #     - skill-a
        #     - skill-b
        rs_block = re.search(r"^related_skills:\s*$", fm, re.MULTILINE)
        if rs_block:
            fm_lines = fm.splitlines()
            items: list[str] = []
            for i, line in enumerate(fm_lines):
                if line.strip() == "related_skills:":
                    for follow in fm_lines[i + 1:]:
                        stripped = follow.strip()
                        if stripped.startswith("- "):
                            val = stripped[2:].strip().strip("'\"")
                            if val:
                                items.append(val)
                        elif not stripped:
                            continue
                        else:
                            break
                    break
            result["related_skills"] = items
        else:
            result["related_skills"] = []

    return result


def extract_triggers(description: str) -> list[str]:
    """Pull trigger phrases from a description string."""
    triggers: list[str] = []

    # Look for quoted trigger phrases
    for match in re.finditer(r'"([^"]{3,40})"', description):
        triggers.append(match.group(1).lower())
    for match in re.finditer(r"'([^']{3,40})'", description):
        triggers.append(match.group(1).lower())

    # Extract "when the user says/asks/mentions" patterns
    for match in re.finditer(
        r"(?:when the user (?:says|asks|mentions|wants to)|use when)\s+(.{10,80}?)(?:\.|,|$)",
        description,
        re.IGNORECASE,
    ):
        triggers.append(match.group(1).strip().lower())

    return triggers[:10]


# ── Category assignment ──────────────────────────────────────────────

CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "Marketing & Content": [
        "ad", "email", "seo", "content", "copy", "marketing", "brand",
        "headline", "creative", "campaign", "landing page", "outbound",
    ],
    "Code Quality": [
        "review", "refactor", "test", "debug", "lint", "qa", "code quality",
        "dead code", "duplication",
    ],
    "Frontend & UI": [
        "react", "ui", "css", "design", "component", "frontend", "widget",
        "tailwind", "shadcn", "animation",
    ],
    "Backend & Infrastructure": [
        "api", "database", "server", "auth", "backend", "schema", "migration",
        "endpoint", "prisma", "supabase",
    ],
    "DevOps & Deployment": [
        "deploy", "docker", "ci", "build", "vercel", "kubernetes", "pipeline",
    ],
    "AI & LLM": [
        "llm", "ai", "model", "evaluation", "prompt", "agent", "mcp",
        "anthropic", "claude", "openai",
    ],
    "Product & Business": [
        "pricing", "churn", "referral", "analytics", "strategy", "conversion",
        "onboarding", "retention", "paywall", "ab test",
    ],
    "Documentation & Knowledge": [
        "docs", "readme", "changelog", "documentation", "knowledge", "wiki",
        "memory", "note",
    ],
    "Skill Management": [
        "skill", "plugin", "oracle", "find", "sync", "install",
    ],
    "Communication": [
        "slack", "meeting", "email", "communication", "granola", "jira",
        "transcript",
    ],
    "Development Workflow": [
        "git", "commit", "pr", "branch", "workflow", "plan", "phase",
        "gitnexus",
    ],
    "Data & Analytics": [
        "data", "analytics", "schema", "xlsx", "spreadsheet", "csv",
    ],
    "Media & Design": [
        "video", "image", "design", "animation", "figma", "screenshot",
        "slide", "presentation", "marp",
    ],
    "Security": [
        "security", "auth", "vulnerability", "owasp", "encryption",
    ],
}


def assign_keyword_category(description: str) -> str:
    """Assign a category based on keyword frequency in the description."""
    desc_lower = description.lower()
    scores: dict[str, int] = {}
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in desc_lower)
        if score > 0:
            scores[category] = score
    if scores:
        return max(scores, key=scores.get)
    return "General"
