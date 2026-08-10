"""
graph/nodes.py

Every node from the architecture diagram, implemented as a function:
classify_contract -> retrieve_clauses -> execute_step_clause ->
create_review_plan -> execute_step -> generate_final_report

Total API calls for a full run: 1 (classify) + 1 (retrieve all clauses)
+ 3 (one per domain agent, each batched) = 5 calls total.
"""

import json

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate

from config.default_clauses import DEFAULT_CLAUSES, RISK_WEIGHTS, get_risk_level
from agents.domain_agents import run_domain_agent, _invoke_with_retry
from graph.state import ContractState

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)


CLASSIFY_PROMPT = ChatPromptTemplate.from_template(
    """Classify the following contract into exactly one of these types:
Vendor Agreement, NDA, Employment Agreement, Lease Agreement, Other.

Respond with ONLY the type name, nothing else.

Contract text (first portion):
{text}
"""
)


def classify_contract(state: ContractState) -> ContractState:
    chain = CLASSIFY_PROMPT | llm
    result = _invoke_with_retry(chain, {"text": state["raw_text"][:3000]})
    contract_type = result.content.strip()

    if contract_type not in DEFAULT_CLAUSES:
        contract_type = "Other"

    state["contract_type"] = contract_type
    return state


BATCH_EXTRACT_PROMPT = ChatPromptTemplate.from_template(
    """You are extracting specific clauses from a contract.

Clauses to find (return one result per clause, in this exact order):
{clause_list}

Contract text:
---
{text}
---

Respond ONLY with valid JSON, no markdown fences, no preamble.
Return a JSON object where each key is the exact clause name and the value is
either the relevant excerpt (max 3 sentences) if found, or the literal string
"NOT_FOUND" if that clause does not exist anywhere in the contract.

Example shape:
{{
  "Payment Terms": "...excerpt...",
  "Force Majeure": "NOT_FOUND"
}}
"""
)


def retrieve_clauses(state: ContractState) -> ContractState:
    contract_type = state["contract_type"]
    expected_clauses = DEFAULT_CLAUSES.get(contract_type, DEFAULT_CLAUSES["Other"])
    clause_list = "\n".join(f"- {name}" for name in expected_clauses)

    chain = BATCH_EXTRACT_PROMPT | llm
    result = _invoke_with_retry(chain, {"clause_list": clause_list, "text": state["raw_text"]})

    raw = result.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

    try:
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            parsed = {}
    except json.JSONDecodeError:
        parsed = {}

    extracted = {}
    for clause_name in expected_clauses:
        value = parsed.get(clause_name, "NOT_FOUND")
        extracted[clause_name] = "" if value == "NOT_FOUND" else value

    state["extracted_clauses"] = extracted
    return state


def execute_step_clause(state: ContractState) -> ContractState:
    return state


def create_review_plan(state: ContractState) -> ContractState:
    state["review_plan"] = ["compliance", "finance", "operations"]
    return state


def execute_step(state: ContractState) -> ContractState:
    agent_findings = {}
    for domain in state["review_plan"]:
        findings = run_domain_agent(
            domain=domain,
            contract_type=state["contract_type"],
            extracted_clauses=state["extracted_clauses"],
        )
        agent_findings[domain] = findings

    state["agent_findings"] = agent_findings
    return state


def generate_final_report(state: ContractState) -> ContractState:
    total_score = 0
    for domain, findings in state["agent_findings"].items():
        for f in findings:
            total_score += RISK_WEIGHTS.get(f["severity"], 0)

    state["risk_score"] = total_score
    state["risk_level"] = get_risk_level(total_score)

    lines = []
    lines.append("=" * 45)
    lines.append("CLAUSEAI — CONTRACT ANALYSIS REPORT")
    lines.append("=" * 45)
    lines.append(f"Contract Type: {state['contract_type']}")
    lines.append(f"Risk Score: {state['risk_score']}")
    lines.append(f"Risk Level: {state['risk_level']}")
    lines.append("")

    domain_titles = {
        "compliance": "COMPLIANCE FINDINGS",
        "finance": "FINANCIAL FINDINGS",
        "operations": "OPERATIONAL FINDINGS",
    }

    all_recommendations = []

    for domain, findings in state["agent_findings"].items():
        lines.append("-" * 45)
        lines.append(domain_titles.get(domain, domain.upper()))
        lines.append("-" * 45)
        for f in findings:
            if f["status"] == "present":
                symbol = "OK "
            elif f["status"] == "ambiguous":
                symbol = "WARN"
            else:
                symbol = "MISSING"
            lines.append(f"[{symbol}] {f['clause']}: {f['note']}")
            if f["severity"] != "none":
                all_recommendations.append(f"Address '{f['clause']}' — {f['note']}")
        lines.append("")

    lines.append("-" * 45)
    lines.append("RECOMMENDATIONS")
    lines.append("-" * 45)
    if all_recommendations:
        for i, rec in enumerate(all_recommendations, 1):
            lines.append(f"{i}. {rec}")
    else:
        lines.append("No significant issues found.")

    lines.append("=" * 45)

    state["final_report"] = "\n".join(lines)
    return state