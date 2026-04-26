#!/usr/bin/env python3
"""
fill_handoff.py — Fill Pre_Audit_Client_Handoff.docx from extracted JSON data.

Usage:
    python fill_handoff.py --data '{"company_name": "Acme", ...}'
    python fill_handoff.py --data-file data.json
    echo '{"company_name": "Acme"}' | python fill_handoff.py

Output: Pre_Audit_Client_Handoff_[company]_[YYYY-MM-DD].docx in current dir
"""

import copy
import json
import shutil
import sys
import argparse
import re
import warnings
from pathlib import Path
from datetime import date, datetime
from typing import Any, Optional

try:
    from docx import Document
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("ERROR: python-docx not installed. Run: pip install python-docx")
    sys.exit(1)

TEMPLATE = Path(__file__).parent.parent / "assets" / "Pre_Audit_Client_Handoff.docx"

# Body element indices for free-text paragraph targets (verified against document XML).
# Each index points to the FIRST empty paragraph after its section label.
PARA_TARGETS = {
    "business_description": 16,   # after "Notes:" under Company Profile
    "decision_process": 24,       # after "Decision-making process..."
    "trigger_event": 30,          # after "What triggered this conversation..."
    "past_attempts": 37,          # after "Have they tried to solve this before?..."
    "most_emotional_pain": 48,    # after "Most emotionally charged pain..."
    "ai_tools": 56,               # after "AI tools currently in use..."
    "ai_vision": 60,              # after "Their vision for AI..."
    "ai_use_cases": 65,           # after "Use cases they mentioned..."
    "ai_concerns": 69,            # after "Concerns or reservations..."
    "legacy_systems": 81,         # after "Any legacy systems or hard constraints..."
    "personal_success": 93,       # after "What does success look like personally..."
    "external_pressure": 97,      # after "Is there external pressure..."
    "past_consultant_experience": 101,  # after "Any past experience with technology consultants..."
    "audit_narrative": 110,       # after "In 3-5 sentences: who is this client..."
    "audit_lead_notes": 119,      # after "Key things the audit lead should know..."
    "competitive_context": 124,   # after "Competitive context..."
    "gut_read": 128,              # after "Sales rep gut read..."
}


def stringify(value: Any) -> str:
    """Normalize extracted JSON values before writing them into python-docx."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        parts = [stringify(item) for item in value]
        return "\n".join(part for part in parts if part)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def slugify(text: Any) -> str:
    text = stringify(text)
    text = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_]+", "-", text.strip())
    slug = re.sub(r"-+", "-", slug).strip("-")
    return (slug or "client")[:40]


# Order matters: unambiguous formats first. US slash-style (m/d/Y) takes
# precedence over EU (d/m/Y) for ambiguous values like "01/02/2026" — that
# case will parse as Jan 2, not Feb 1. Document the assumption rather than
# guess from locale.
_DATE_FORMATS = (
    "%Y-%m-%d",       # ISO — unambiguous
    "%B %d, %Y",      # "April 25, 2026" — unambiguous long month
    "%b %d, %Y",      # "Apr 25, 2026" — unambiguous short month
    "%m/%d/%Y",       # US slash — preferred over EU when ambiguous
    "%m-%d-%Y",       # US dash
    "%d/%m/%Y",       # EU slash — only matches when day > 12
)


def normalize_date(value: Any) -> str:
    """Coerce a transcript date to ISO YYYY-MM-DD; fall back to today on failure.

    Filename composition needs path-safe input — raw values like '04/25/2026'
    would create nested directories under Path.cwd().
    """
    value = stringify(value).strip()
    if value:
        for fmt in _DATE_FORMATS:
            try:
                return datetime.strptime(value.strip(), fmt).date().isoformat()
            except ValueError:
                continue
    return date.today().isoformat()


def _make_run(text: str):
    """Create a <w:r><w:t> element with space-preserve."""
    r = OxmlElement("w:r")
    t = OxmlElement("w:t")
    t.text = text
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    return r


def set_body_para(doc, body_idx: int, text: Any):
    """Write text into a specific body-level paragraph, clearing existing runs.

    Preserves the run properties (rPr) of the first existing run so the
    replacement text inherits the template's formatting (font, size, etc.).
    Emits a warning rather than silently no-oping when PARA_TARGETS drifts
    from the actual template structure.
    """
    text = stringify(text)
    if not text:
        return
    elements = list(doc.element.body)
    if body_idx >= len(elements):
        warnings.warn(
            f"set_body_para: body index {body_idx} out of range "
            f"(doc has {len(elements)} elements) — text dropped",
            stacklevel=2,
        )
        return
    elem = elements[body_idx]
    if not elem.tag.endswith("}p"):
        warnings.warn(
            f"set_body_para: element at index {body_idx} is {elem.tag!r}, "
            f"not a paragraph — text dropped",
            stacklevel=2,
        )
        return
    existing_runs = elem.findall(qn("w:r"))
    rpr = None
    if existing_runs:
        rpr_elem = existing_runs[0].find(qn("w:rPr"))
        if rpr_elem is not None:
            rpr = copy.deepcopy(rpr_elem)
    for r in existing_runs:
        elem.remove(r)
    run = _make_run(text)
    if rpr is not None:
        run.insert(0, rpr)
    elem.append(run)


def append_to_cell(cell, text: Any):
    """Append value text to a table cell using the first empty paragraph, or a new one."""
    text = stringify(text)
    if not text:
        return
    for para in cell.paragraphs:
        if not para.text.strip():
            para.add_run(text)
            return
    cell.add_paragraph(text)


def fill_handoff(data: dict, output_path: Optional[str] = None) -> Path:
    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template not found: {TEMPLATE}")

    company = data.get("company_name") or "Client"
    today = normalize_date(data.get("handoff_date") or "")
    filename = f"Pre_Audit_Client_Handoff_{slugify(company)}_{today}.docx"
    if output_path:
        out = Path(output_path)
        # If caller passes a directory, land the auto-named file inside it
        # rather than corrupting Document() with a directory path.
        if out.is_dir():
            out = out / filename
    else:
        out = Path.cwd() / filename

    shutil.copy(TEMPLATE, out)
    doc = Document(str(out))
    tbl = doc.tables

    # ── TABLE 0: Header row ─────────────────────────────────
    append_to_cell(tbl[0].rows[0].cells[0], data.get("handoff_date", ""))
    append_to_cell(tbl[0].rows[0].cells[1], data.get("sales_rep", ""))
    append_to_cell(tbl[0].rows[0].cells[2], data.get("audit_lead", ""))
    append_to_cell(tbl[0].rows[0].cells[3], data.get("audit_call_date", ""))

    # ── TABLE 1: Company name / website / industry ──────────
    append_to_cell(tbl[1].rows[0].cells[0], data.get("company_name", ""))
    append_to_cell(tbl[1].rows[0].cells[1], data.get("website", ""))
    append_to_cell(tbl[1].rows[0].cells[2], data.get("industry", ""))

    # ── TABLE 2: Employees / revenue / stage / ownership ────
    append_to_cell(tbl[2].rows[0].cells[0], data.get("employee_count", ""))
    append_to_cell(tbl[2].rows[0].cells[1], data.get("revenue_range", ""))
    append_to_cell(tbl[2].rows[0].cells[2], data.get("company_stage", ""))
    append_to_cell(tbl[2].rows[0].cells[3], data.get("ownership", ""))

    # ── Free text: Brief business description ──────────────
    set_body_para(doc, PARA_TARGETS["business_description"], data.get("business_description", ""))

    # ── TABLE 3: Key contacts (rows 1–5) ────────────────────
    contact_keys = [
        "primary_contact",
        "economic_buyer",
        "champion",
        "skeptic",
        "other_stakeholder",
    ]
    contacts = data.get("contacts") or {}
    if not isinstance(contacts, dict):
        contacts = {}
    for i, key in enumerate(contact_keys, start=1):
        if i >= len(tbl[3].rows):
            break
        c = contacts.get(key) or {}
        if not isinstance(c, dict):
            c = {}
        row = tbl[3].rows[i]
        append_to_cell(row.cells[0], c.get("name", ""))
        append_to_cell(row.cells[1], c.get("title", ""))
        append_to_cell(row.cells[2], c.get("involved", ""))
        append_to_cell(row.cells[3], c.get("decision_power", ""))
        append_to_cell(row.cells[4], c.get("notes", ""))

    # ── Free text: Decision process ─────────────────────────
    set_body_para(doc, PARA_TARGETS["decision_process"], data.get("decision_process", ""))

    # ── Free text: Trigger event ────────────────────────────
    set_body_para(doc, PARA_TARGETS["trigger_event"], data.get("trigger_event", ""))

    # ── TABLE 4: Timeline / urgency ─────────────────────────
    append_to_cell(tbl[4].rows[0].cells[0], data.get("timeline", ""))
    append_to_cell(tbl[4].rows[0].cells[1], data.get("urgency_level", ""))

    # ── Free text: Past attempts ────────────────────────────
    set_body_para(doc, PARA_TARGETS["past_attempts"], data.get("past_attempts", ""))

    # ── TABLE 5: Pain points (rows 1–5) ─────────────────────
    pain_points = data.get("pain_points")
    if isinstance(pain_points, list):
        for i, pp in enumerate(pain_points, start=1):
            if i > 5 or i >= len(tbl[5].rows):
                break
            if not isinstance(pp, dict):
                continue
            row = tbl[5].rows[i]
            append_to_cell(row.cells[0], pp.get("pain", ""))
            append_to_cell(row.cells[1], pp.get("context", ""))
            append_to_cell(row.cells[2], pp.get("impact", ""))
    elif pain_points not in (None, ""):
        warnings.warn(
            "pain_points must be a list; skipping invalid value",
            stacklevel=2,
        )

    # ── Free text: Most emotional pain ──────────────────────
    set_body_para(doc, PARA_TARGETS["most_emotional_pain"], data.get("most_emotional_pain", ""))

    # ── TABLE 6: AI maturity / formal strategy ───────────────
    append_to_cell(tbl[6].rows[0].cells[0], data.get("ai_maturity", ""))
    append_to_cell(tbl[6].rows[0].cells[1], data.get("ai_strategy", ""))

    # ── Free text: AI tools ─────────────────────────────────
    set_body_para(doc, PARA_TARGETS["ai_tools"], data.get("ai_tools", ""))

    # ── Free text: AI vision ────────────────────────────────
    set_body_para(doc, PARA_TARGETS["ai_vision"], data.get("ai_vision", ""))

    # ── Free text: AI use cases ─────────────────────────────
    set_body_para(doc, PARA_TARGETS["ai_use_cases"], data.get("ai_use_cases", ""))

    # ── Free text: AI concerns ──────────────────────────────
    set_body_para(doc, PARA_TARGETS["ai_concerns"], data.get("ai_concerns", ""))

    # ── TABLE 7: Tech tools (rows 1–6) ──────────────────────
    tech_keys = ["crm", "project_mgmt", "communication", "erp_finance", "bi_reporting", "other"]
    tech = data.get("tech_tools") or {}
    if not isinstance(tech, dict):
        tech = {}
    for i, key in enumerate(tech_keys, start=1):
        if i >= len(tbl[7].rows):
            break
        tool = tech.get(key) or {}
        if not isinstance(tool, dict):
            tool = {}
        row = tbl[7].rows[i]
        append_to_cell(row.cells[1], tool.get("name", ""))
        append_to_cell(row.cells[2], tool.get("notes", ""))

    # ── TABLE 8: Integration level / data quality ────────────
    append_to_cell(tbl[8].rows[0].cells[0], data.get("systems_integration", ""))
    append_to_cell(tbl[8].rows[0].cells[1], data.get("data_quality", ""))

    # ── Free text: Legacy systems ───────────────────────────
    set_body_para(doc, PARA_TARGETS["legacy_systems"], data.get("legacy_systems", ""))

    # ── TABLE 9: Budget status / leadership approval ─────────
    append_to_cell(tbl[9].rows[0].cells[0], data.get("budget_status", ""))
    append_to_cell(tbl[9].rows[0].cells[1], data.get("budget_approved", ""))

    # ── TABLE 10: Investment range / desired timeline ────────
    append_to_cell(tbl[10].rows[0].cells[0], data.get("investment_range", ""))
    append_to_cell(tbl[10].rows[0].cells[1], data.get("desired_timeline", ""))

    # ── Free text: Personal success ─────────────────────────
    set_body_para(doc, PARA_TARGETS["personal_success"], data.get("personal_success", ""))

    # ── Free text: External pressure ────────────────────────
    set_body_para(doc, PARA_TARGETS["external_pressure"], data.get("external_pressure", ""))

    # ── Free text: Past consultant experience ───────────────
    set_body_para(doc, PARA_TARGETS["past_consultant_experience"], data.get("past_consultant_experience", ""))

    # ── Free text: Audit narrative ──────────────────────────
    set_body_para(doc, PARA_TARGETS["audit_narrative"], data.get("audit_narrative", ""))

    # ── TABLE 11: Top 3 pain points ──────────────────────────
    top_3_pains = data.get("top_3_pains")
    if isinstance(top_3_pains, list):
        for i, pain in enumerate(top_3_pains):
            if i >= 3 or i >= len(tbl[11].rows):
                break
            append_to_cell(tbl[11].rows[i].cells[1], pain)
    elif top_3_pains not in (None, ""):
        warnings.warn(
            "top_3_pains must be a list; skipping invalid value",
            stacklevel=2,
        )

    # ── Free text: Audit lead notes ─────────────────────────
    set_body_para(doc, PARA_TARGETS["audit_lead_notes"], data.get("audit_lead_notes", ""))

    # ── Free text: Competitive context ──────────────────────
    set_body_para(doc, PARA_TARGETS["competitive_context"], data.get("competitive_context", ""))

    # ── Free text: Sales gut read ───────────────────────────
    set_body_para(doc, PARA_TARGETS["gut_read"], data.get("gut_read", ""))

    doc.save(str(out))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--data", help="JSON string with extracted data")
    src.add_argument("--data-file", help="Path to JSON file")
    parser.add_argument("--output", help="Output file path (default: auto-named in cwd)")
    args = parser.parse_args()

    raw: Optional[str] = None
    if args.data:
        raw = args.data
    elif args.data_file:
        path = Path(args.data_file)
        if not path.exists():
            print(f"ERROR: data file not found: {path}", file=sys.stderr)
            sys.exit(1)
        raw = path.read_text(encoding="utf-8")
    elif not sys.stdin.isatty():
        raw = sys.stdin.read()

    if not raw or not raw.strip():
        parser.print_help()
        sys.exit(1)

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON — {exc}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(data, dict):
        print("ERROR: JSON must be an object ({...}), not a list or scalar.", file=sys.stderr)
        sys.exit(1)

    out = fill_handoff(data, args.output)
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
