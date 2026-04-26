# Pre-Audit Client Handoff — Extraction Schema

All fields map directly to sections in `assets/Pre_Audit_Client_Handoff.docx`.
**Summarize when needed** — if the transcript has relevant context but no clean quote, write a concise AI-generated summary rather than leaving the field blank.
Leave a field `""` only when the transcript contains no signal at all for it.
Use the client's **exact words** for pain points, vision, and concerns wherever possible; fall back to a summary otherwise.

---

## JSON Schema

```json
{
  "handoff_date": "YYYY-MM-DD",
  "sales_rep": "Full name of the sales rep on the call",
  "audit_lead": "Leave blank if unknown",
  "audit_call_date": "Date audit call is scheduled, or blank",

  "company_name": "Legal or trading name",
  "website": "Primary domain, e.g. acme.com",
  "industry": "Industry/sector — be specific, e.g. 'B2B SaaS / HR tech'",
  "employee_count": "Number or range, e.g. '45' or '200–500'",
  "revenue_range": "Revenue range or ARR if mentioned, e.g. '$5M–$10M ARR'",
  "company_stage": "e.g. Startup, Growth, Scale-up, Enterprise",
  "ownership": "Privately held / PE-backed / VC-funded / Public",
  "business_description": "2–4 sentence plain-English description: what they do, who they serve, how they make money",

  "contacts": {
    "primary_contact": {
      "name": "Full name",
      "title": "Job title",
      "involved": "Yes/No or role in project",
      "decision_power": "High / Medium / Low / None",
      "notes": "Any personality notes, communication style, rapport signals"
    },
    "economic_buyer": {
      "name": "",
      "title": "",
      "involved": "",
      "decision_power": "",
      "notes": ""
    },
    "champion": {
      "name": "",
      "title": "",
      "involved": "",
      "decision_power": "",
      "notes": "Why they are championing this — what's in it for them"
    },
    "skeptic": {
      "name": "",
      "title": "",
      "involved": "",
      "decision_power": "",
      "notes": "What their concern or objection is likely to be"
    },
    "other_stakeholder": {
      "name": "",
      "title": "",
      "involved": "",
      "decision_power": "",
      "notes": ""
    }
  },
  "decision_process": "How they evaluate/approve new vendors. Include committee size, timeline, and any procurement process if mentioned.",

  "trigger_event": "What happened that made them explore AI right now — use their exact framing where possible.",
  "timeline": "Any deadline or target date mentioned",
  "urgency_level": "Low / Medium / High / Critical — pick the closest match from transcript signals",
  "past_attempts": "Have they tried to solve this before? What tools did they try, what failed, why did it not work?",

  "pain_points": [
    {
      "pain": "Short label for the pain (use their words if possible)",
      "context": "Detail and context — who said it, when, what situation triggers it",
      "impact": "Estimated business or emotional impact if mentioned"
    }
  ],
  "most_emotional_pain": "The single pain they returned to most or expressed most strongly — quote them if possible",

  "ai_maturity": "None / Early / Some tools / Embedded — pick closest match",
  "ai_strategy": "Yes / No / In progress",
  "ai_tools": "List all AI tools mentioned: ChatGPT, Copilot, etc. Include informal use.",
  "ai_vision": "What did they describe when imagining AI working well? Quote them.",
  "ai_use_cases": "Specific use cases they mentioned or showed interest in",
  "ai_concerns": "Concerns or reservations about AI expressed during the call",

  "tech_tools": {
    "crm": { "name": "e.g. Salesforce, HubSpot", "notes": "" },
    "project_mgmt": { "name": "e.g. Jira, Asana, Monday", "notes": "" },
    "communication": { "name": "e.g. Slack, Teams", "notes": "" },
    "erp_finance": { "name": "e.g. NetSuite, Xero, SAP", "notes": "" },
    "bi_reporting": { "name": "e.g. Looker, PowerBI, Tableau", "notes": "" },
    "other": { "name": "Any other core platforms mentioned", "notes": "" }
  },
  "systems_integration": "Integrated / Partially / Siloed — how connected are their tools?",
  "data_quality": "Poor / Fair / Good / Excellent — their self-assessment",
  "legacy_systems": "Any legacy systems or hard technical constraints mentioned",

  "budget_status": "Defined / Rough range / TBD / Not discussed",
  "budget_approved": "Yes / No / In discussion",
  "investment_range": "Specific number or range if mentioned, e.g. '$30k–$50k'",
  "desired_timeline": "When they want to see results, e.g. 'end of Q3' or '6 months'",

  "personal_success": "What changes personally for the primary contact if this succeeds — career, time, stress relief, etc.",
  "external_pressure": "Board pressure, investor requirement, leadership mandate, competitor threat, etc.",
  "past_consultant_experience": "Any past experience with technology consultants — positive or negative — that will color how they engage",

  "audit_narrative": "3–5 sentences briefing the audit lead: who this client is, why they're here, what the vibe was",
  "top_3_pains": [
    "Pain point 1 in their words",
    "Pain point 2 in their words",
    "Pain point 3 in their words"
  ],
  "audit_lead_notes": "Key things to know before walking in: personalities, sensitivities, political dynamics, anything that will affect the call",
  "competitive_context": "Are they evaluating other vendors? Which ones? Where are we in their process?",
  "gut_read": "Sales rep gut read — how warm is this lead (1–10 or descriptive), what is the most likely objection, any red flags"
}
```

---

## Extraction Tips by Section

### Company Profile
- Company name: usually stated early or visible in email/LinkedIn context
- Revenue: look for ARR, MRR, revenue mentions, funding round size as proxy
- Stage: "we're a startup", "Series B", "100-year-old company" are signals
- Ownership: VC/PE backing often mentioned when discussing budget authority

### Key Contacts
- Primary contact: the person you spoke with
- Economic buyer: whoever has to sign the contract — often a CEO, CFO, or VP
- Champion: person most excited, uses "we" when describing the vision
- Skeptic: often quiet on the call, or raises "we've tried this before" objections
- Decision power: Low = informed, Medium = influences, High = decides, None = not relevant

### Trigger Event
- Look for: "we just hired a new [role]", "our board asked us to", "our competitor launched X", "we're scaling and can't keep up"
- Urgency signals: specific deadlines, executive pressure, competitor threats, growth pain hitting NOW

### Pain Points
- Record up to 5 distinct pain points
- Use their language — the words they chose matter for the audit
- Impact can be time (hours/week), money (cost, revenue lost), or emotional (frustration, stress)
- Most emotional pain: the one they returned to, spoke about with emotion, or mentioned unprompted

### AI Knowledge
- Maturity levels: None (never used), Early (personal ChatGPT use), Some tools (a few formal deployments), Embedded (AI in core workflows)
- Formal strategy: explicit AI roadmap or budget line vs. ad-hoc experimentation
- Vision: often starts with "imagine if..." or "I'd love to..." — capture the dream

### Technology
- CRM and comm tools almost always mentioned
- Integration: "our tools don't talk to each other" = Siloed; "everything flows into HubSpot" = Integrated
- Data quality signals: "our data is a mess", "we're pretty clean on the CRM side"

### Budget
- Budget signals: "we have budget approved", "we're looking at $X", "we'd need to get board approval"
- Timeline signals: fiscal year end, product launch dates, conference deadlines

### Personal Stake
- "This would free up 10 hours a week for me" = time
- "My team is burning out" = leadership/emotional stakes
- "My job is to grow revenue 3x" = career/performance stakes

### Audit Briefing
- Write the narrative as if briefing a colleague 5 minutes before the call
- Top 3 pains: pick the 3 most likely to be referenced in the audit — must be client's exact words
- Gut read: be honest about warmth level and the single most likely deal-killer
