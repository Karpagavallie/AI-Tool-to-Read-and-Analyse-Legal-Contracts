"""
agents/domain_agents.py

Analysis Module — domain-specific agents that interpret and validate clauses.
Each agent analyzes ALL its assigned clauses in a single batched API call,
instead of one call per clause. This keeps total API usage low enough to run
comfortably within free-tier limits (Gemini free tier: 5 requests/min, 20/day).
"""

import json
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from config.default_clauses import DOMAIN_CLAUSE_MAP, DEFAULT_CLAUSES

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

MIN_SECONDS_BETWEEN_CALLS = 13


def _invoke_with_retry(chain, payload, max_retries=5):
    for attempt in range(max_retries):
        try:
            result = chain.invoke(payload)
            time.sleep(MIN_SECONDS_BETWEEN_CALLS)
            return result
        except Exception as e:
            if "RESOURCE_EXHAUSTED" in str(e) or "429" in str(e):
                wait = 30 * (attempt + 1)
                print(f"Rate limited, waiting {wait}s before retry ({attempt + 1}/{max_retries})...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError("Exceeded max retries due to rate limiting.")


AGENT_SYSTEM_PROMPTS = {
    "compliance": (
        "You are a compliance and legal-risk analyst reviewing contract clauses. "
        "Focus on confidentiality, governing law, dispute resolution, and regulatory exposure."
    ),
    "finance": (
        "You are a financial risk analyst reviewing contract clauses. "
        "Focus on payment terms, penalties, auto-renewal liabilities, and financial exposure."
    ),
    "operations": (
        "You are an operations analyst reviewing contract clauses. "
        "Focus on SLAs, termination conditions, responsibilities, and delivery obligations."
    ),
}

BATCH_FINDING_PROMPT = ChatPromptTemplate.from_template(
    """{system_prompt}

You are reviewing MULTIPLE clauses from a {contract_type} at once.
For EACH clause below, decide its status, severity, and a one-sentence note.

Clauses (name -> text found in contract; empty text means not found at all):
---
{clauses_block}
---

Respond ONLY with valid JSON, no markdown fences, no preamble.
Return a JSON array where each item has this exact shape:
{{
  "clause": "<clause name exactly as given above>",
  "status": "present" | "missing" | "ambiguous",
  "severity": "missing_clause" | "ambiguous_clause" | "unfavorable_clause" | "minor_issue" | "none",
  "note": "one sentence explanation a non-lawyer can understand"
}}

Rules:
- If a clause's text is empty, status is "missing" and severity is "missing_clause".
- If a clause exists but is vague/unclear, status is "ambiguous" and severity is "ambiguous_clause" or "unfavorable_clause".
- If a clause is clear and reasonable, status is "present" and severity is "none".
- Return exactly one JSON object per clause listed above, in the same order.
"""
)


def run_domain_agent(domain: str, contract_type: str, extracted_clauses: dict) -> list:
    """
    Runs one domain agent across ALL clauses assigned to it in a SINGLE API call.
    Only checks clauses that are actually relevant to this contract type.
    Returns a list of Finding dicts.
    """
    relevant_clauses = DOMAIN_CLAUSE_MAP.get(domain, [])

    # Only check clauses that are actually expected for THIS contract type —
    # otherwise irrelevant clauses (e.g. "Rent Amount" on an NDA) get
    # incorrectly flagged as missing.
    applicable_clauses = set(DEFAULT_CLAUSES.get(contract_type, DEFAULT_CLAUSES["Other"]))
    relevant_clauses = [c for c in relevant_clauses if c in applicable_clauses]

    system_prompt = AGENT_SYSTEM_PROMPTS.get(domain, "You are a contract analyst.")

    if not relevant_clauses:
        return []

    clauses_block = "\n".join(
        f'- "{name}": {extracted_clauses.get(name, "")}' for name in relevant_clauses
    )

    chain = BATCH_FINDING_PROMPT | llm
    result = _invoke_with_retry(
        chain,
        {
            "system_prompt": system_prompt,
            "contract_type": contract_type,
            "clauses_block": clauses_block,
        },
    )

    raw = result.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    try:
        parsed_list = json.loads(raw)
    except json.JSONDecodeError:
        parsed_list = []

    parsed_by_clause = {}
    if isinstance(parsed_list, list):
        for item in parsed_list:
            if isinstance(item, dict) and "clause" in item:
                parsed_by_clause[item["clause"]] = item

    findings = []
    for clause_name in relevant_clauses:
        clause_text = extracted_clauses.get(clause_name, "")
        parsed = parsed_by_clause.get(clause_name)

        if parsed is None:
            parsed = {
                "status": "missing" if not clause_text else "present",
                "severity": "missing_clause" if not clause_text else "none",
                "note": "Could not parse model output for this clause; defaulted based on presence of text.",
            }

        findings.append(
            {
                "clause": clause_name,
                "status": parsed.get("status", "missing"),
                "severity": parsed.get("severity", "missing_clause"),
                "note": parsed.get("note", ""),
            }
        )

    return findings