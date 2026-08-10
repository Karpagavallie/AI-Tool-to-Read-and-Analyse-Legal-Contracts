# ClauseAI — AI Contract Analysis Tool

A multi-agent LangGraph system that reads a contract, compares it against a
checklist of expected clauses, and produces a risk report — matching the
architecture described in the project proposal.

## How it works

1. **classify_contract** — identifies the contract type (Vendor Agreement, NDA, etc.)
2. **retrieve_clauses** — extracts each expected clause from the contract text
3. **execute_step_clause** — hook for clause pre-processing / vector storage
4. **create_review_plan** — coordinator decides which domain agents run
5. **execute_step** — compliance, finance, and operations agents each analyze
   their assigned clauses
6. **generate_final_report** — combines findings into a scored risk report

Risk is calculated with a transparent, rule-based system: missing or vague
clauses add points to a risk score, which maps to LOW / MODERATE / HIGH.
See `config/default_clauses.py` for the exact checklist and weights.

## Project structure

```
clauseai/
├── app.py                      # Streamlit UI
├── requirements.txt
├── .env.example
├── config/
│   └── default_clauses.py      # Expected clause checklists + risk weights
├── utils/
│   └── document_loader.py      # PDF/DOCX/TXT text extraction
├── agents/
│   └── domain_agents.py        # Compliance / finance / operations agents
├── graph/
│   ├── state.py                # Shared state schema
│   ├── nodes.py                # All 6 pipeline nodes
│   └── build_graph.py          # Wires nodes into the LangGraph pipeline
└── sample_data/
    └── sample_vendor_agreement.txt
```

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .env.example .env
# then edit .env and paste your OPENAI_API_KEY
```

You only need `OPENAI_API_KEY` to run this as-is. Pinecone is scaffolded in
the tech stack but not required for the current implementation — clause
retrieval currently runs on direct LLM extraction, which is simpler to
demo. See "Next Steps" below for where Pinecone plugs in.

## Run it

**Option A — Streamlit UI (recommended for demo)**
```bash
streamlit run app.py
```
Then upload `sample_data/sample_vendor_agreement.txt` (or any PDF/DOCX) in
the browser window that opens.

**Option B — Command line / script**
```python
from graph.build_graph import analyze_contract

with open("sample_data/sample_vendor_agreement.txt") as f:
    text = f.read()

result = analyze_contract(text)
print(result["final_report"])
```

## Try it with the included sample

`sample_data/sample_vendor_agreement.txt` is a realistic vendor agreement
that is intentionally missing a Termination Clause, Force Majeure,
Limitation of Liability, Dispute Resolution, and Indemnification — so you
should see those flagged as risks in the report. This is a good way to
verify the pipeline is working correctly before testing with real contracts.

## Next steps (for later milestones)

- **Pinecone integration**: replace direct LLM extraction in
  `retrieve_clauses` with embedding-based semantic search, so clause
  matching works even when wording differs from the checklist.
- **Human feedback loop**: let a user edit `review_plan` before agents run.
- **PDF report export**: convert `final_report` into a formatted PDF instead
  of plain text.
- **Multi-contract batch mode**: loop `analyze_contract` over a folder of
  files for concurrent processing.
