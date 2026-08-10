"""
graph/state.py

The shared state object passed between every node in the LangGraph pipeline.
Matches the flow in the architecture diagram:
__start__ -> classify_contract -> retrieve_clauses -> execute_step_clause
-> create_review_plan -> execute_step -> generate_final_report -> __end__
"""

from typing import TypedDict, List, Dict, Optional


class Finding(TypedDict):
    clause: str
    status: str          # "present" | "missing" | "ambiguous"
    severity: str         # "missing_clause" | "ambiguous_clause" | "unfavorable_clause" | "minor_issue" | "none"
    note: str


class ContractState(TypedDict, total=False):
    # Input phase
    raw_text: str
    filename: str

    # Planning phase
    contract_type: str
    review_plan: List[str]          # which domain agents to run

    # Analysis phase
    extracted_clauses: Dict[str, str]      # clause name -> extracted text (or "" if absent)
    agent_findings: Dict[str, List[Finding]]  # domain -> list of findings

    # Reporting phase
    risk_score: int
    risk_level: str
    final_report: str
