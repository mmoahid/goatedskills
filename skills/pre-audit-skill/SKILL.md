---
name: pre-audit-skill
description: >
  Populate the Pre-Audit Client Handoff document from a sales call transcript.
  Use when a user provides a sales call transcript (pasted text, file path, or retrieved
  from Fireflies/Granola) and wants to fill out the pre-audit client brief. Triggers on:
  "fill out the handoff", "populate the handoff doc", "pre-audit brief", "extract from
  transcript", "client handoff", or when a sales call transcript is shared for the purpose
  of creating a client intelligence brief before an audit call.
---

# Pre-Audit Client Handoff Populator

Extract client intelligence from a final sales call transcript and produce a filled
`Pre_Audit_Client_Handoff_[Client]_[Date].docx`.

## Inputs

- **Transcript text** — paste directly, or provide a file path
- **Fireflies / Granola** — use `granola-transcript` or Fireflies integration to pull the transcript first, then run this skill on the result
- Optional: `sales_rep`, `audit_lead`, `handoff_date`, `audit_call_date` if not in transcript

## Workflow

### Step 1 — Extract

Read the full transcript and extract all 9 sections into a JSON object matching the schema
in `references/handoff-schema.md`. Read that file now.

Key extraction rules:
- Use the client's **exact words** for pain points, AI vision, and concerns wherever possible — prefer quotes over paraphrase
- **Summarize freely** when the transcript has relevant context but no clean quote — write a clear, concise summary rather than leaving the field blank
- Leave fields `""` only when there is genuinely no signal at all in the transcript
- For checkbox fields (urgency, AI maturity, budget status, etc.) pick the closest matching option based on overall tone and context
- Pain points: extract up to 5 distinct pain points; `top_3_pains` should be the 3 most audit-relevant
- `audit_narrative`: write as if briefing a colleague walking into the room with this client

### Step 2 — Fill the document

Run the fill script with the extracted JSON. Write the JSON to a file first
and pass it via `--data-file` — transcripts frequently contain apostrophes
(`we're`, `client's`) which break single-quoted shell args:

```bash
# Write extracted data to a temp file (apostrophe-safe)
cat > /tmp/handoff_data.json <<'EOF'
{"company_name": "Acme", "...": "..."}
EOF

python skills/pre-audit-skill/scripts/fill_handoff.py --data-file /tmp/handoff_data.json
```

Alternative (stdin, also apostrophe-safe via heredoc):

```bash
python skills/pre-audit-skill/scripts/fill_handoff.py <<'EOF'
{"company_name": "Acme", "...": "..."}
EOF
```

`--data '<json>'` is also supported but only safe when the JSON contains no
single quotes — avoid it for transcript-derived input.

Requires `python-docx`:
```bash
pip install python-docx
```

Output: `Pre_Audit_Client_Handoff_[company-slug]_[YYYY-MM-DD].docx` saved in the current directory.

### Step 3 — Report

Tell the user:
- The output file path
- Any fields left blank due to missing transcript signals (so they can fill manually)
- Any fields where you were uncertain and made a judgment call

## Reference

- **Full field schema + extraction tips**: `references/handoff-schema.md` — read this before extracting
- **Template**: `assets/Pre_Audit_Client_Handoff.docx`
- **Fill script**: `scripts/fill_handoff.py`
