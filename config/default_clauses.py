"""
config/default_clauses.py

Defines the "expected clause" checklist per contract type.
This is the core reference ClauseAI compares uploaded contracts against.
Any expected clause missing from the contract is flagged as a risk.
"""

DEFAULT_CLAUSES = {
    "Vendor Agreement": [
        "Payment Terms",
        "Termination Clause",
        "Force Majeure",
        "Confidentiality",
        "Limitation of Liability",
        "Service Level Agreement (SLA)",
        "Dispute Resolution",
        "Auto-Renewal Terms",
        "Indemnification",
    ],
    "NDA": [
        "Definition of Confidential Information",
        "Term / Duration",
        "Exclusions from Confidentiality",
        "Obligations of Receiving Party",
        "Remedies for Breach",
        "Governing Law",
    ],
    "Employment Agreement": [
        "Compensation",
        "Termination Conditions",
        "Non-Compete",
        "Confidentiality",
        "Benefits",
        "Job Duties / Scope of Work",
        "Governing Law",
    ],
    "Lease Agreement": [
        "Rent Amount and Due Date",
        "Security Deposit",
        "Maintenance Responsibilities",
        "Termination / Notice Period",
        "Renewal Terms",
        "Late Payment Penalty",
    ],
    "Other": [
        "Payment Terms",
        "Termination Clause",
        "Confidentiality",
        "Governing Law",
        "Dispute Resolution",
    ],
}

# Domain routing: which agent is responsible for which clauses.
DOMAIN_CLAUSE_MAP = {
    "compliance": [
        "Confidentiality",
        "Definition of Confidential Information",
        "Exclusions from Confidentiality",
        "Governing Law",
        "Non-Compete",
        "Dispute Resolution",
    ],
    "finance": [
        "Payment Terms",
        "Rent Amount and Due Date",
        "Security Deposit",
        "Late Payment Penalty",
        "Compensation",
        "Auto-Renewal Terms",
    ],
    "operations": [
        "Service Level Agreement (SLA)",
        "Termination Clause",
        "Termination Conditions",
        "Termination / Notice Period",
        "Maintenance Responsibilities",
        "Job Duties / Scope of Work",
        "Force Majeure",
        "Limitation of Liability",
        "Indemnification",
        "Remedies for Breach",
        "Renewal Terms",
        "Term / Duration",
        "Obligations of Receiving Party",
        "Benefits",
    ],
}

# Risk scoring weights (rule-based, explainable — see project doubt-resolution)
RISK_WEIGHTS = {
    "missing_clause": 3,
    "ambiguous_clause": 2,
    "unfavorable_clause": 2,
    "minor_issue": 1,
}

RISK_THRESHOLDS = {
    "HIGH": 10,
    "MODERATE": 5,
    "LOW": 0,
}


def get_risk_level(score: int) -> str:
    if score >= RISK_THRESHOLDS["HIGH"]:
        return "HIGH"
    elif score >= RISK_THRESHOLDS["MODERATE"]:
        return "MODERATE"
    return "LOW"
