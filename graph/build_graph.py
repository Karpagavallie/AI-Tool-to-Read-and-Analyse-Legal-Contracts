"""
graph/build_graph.py

Wires all nodes together into the exact flow shown in the architecture diagram:

__start__ -> classify_contract -> retrieve_clauses -> execute_step_clause
-> create_review_plan -> execute_step -> generate_final_report -> __end__
"""

from langgraph.graph import StateGraph, END

from graph.state import ContractState
from graph.nodes import (
    classify_contract,
    retrieve_clauses,
    execute_step_clause,
    create_review_plan,
    execute_step,
    generate_final_report,
)


def build_graph():
    graph = StateGraph(ContractState)

    graph.add_node("classify_contract", classify_contract)
    graph.add_node("retrieve_clauses", retrieve_clauses)
    graph.add_node("execute_step_clause", execute_step_clause)
    graph.add_node("create_review_plan", create_review_plan)
    graph.add_node("execute_step", execute_step)
    graph.add_node("generate_final_report", generate_final_report)

    graph.set_entry_point("classify_contract")
    graph.add_edge("classify_contract", "retrieve_clauses")
    graph.add_edge("retrieve_clauses", "execute_step_clause")
    graph.add_edge("execute_step_clause", "create_review_plan")
    graph.add_edge("create_review_plan", "execute_step")
    graph.add_edge("execute_step", "generate_final_report")
    graph.add_edge("generate_final_report", END)

    return graph.compile()


# Convenience function for running the whole pipeline on raw text
def analyze_contract(raw_text: str, filename: str = "uploaded_contract"):
    app = build_graph()
    result = app.invoke({"raw_text": raw_text, "filename": filename})
    return result
