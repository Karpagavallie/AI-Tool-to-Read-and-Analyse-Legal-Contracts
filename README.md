AI TOOL TO READ AND ANALYZE LEGAL CONTRACTS AUTOMATICALLY

A multi-agent LangGraph system that reads a contract, compares it against a checklist of expected clauses, and produces a risk report — matching the architecture described in the project proposal.

How it works
classify_contract — identifies the contract type (Vendor Agreement, NDA, etc.)
retrieve_clauses — extracts each expected clause from the contract text
execute_step_clause — hook for clause pre-processing / vector storage
create_review_plan — coordinator decides which domain agents run
execute_step — compliance, finance, and operations agents each analyze their assigned clauses
generate_final_report — combines findings into a scored risk report

Risk is calculated with a transparent, rule-based system: missing or vague clauses add points to a risk score, which maps to LOW / MODERATE / HIGH. See config/default_clauses.py for the exact checklist and weights.

API call efficiency: clause retrieval and each domain agent's analysis are batched into a single API call each (rather than one call per clause), keeping a full contract analysis to ~5 total calls. This also means each domain agent only checks clauses actually relevant to the detected contract type — e.g. an NDA is never checked against Vendor-Agreement-only clauses like "Rent Amount," which keeps the risk score accurate and free of noise.

Project structure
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
    ├── sample_vendor_agreement.txt
    └── sample_vendor_agreement.pdf
Setup
bash
# 1. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .env.example .env
# then edit .env and paste your GOOGLE_API_KEY

This project currently runs on Google Gemini (gemini-2.5-flash), not OpenAI. You need a GOOGLE_API_KEY — get one free at https://aistudio.google.com/apikey.

Note on billing: Gemini's free tier is limited (5 requests/minute, 20/day). The code is written with batching and automatic retry/backoff to stay within these limits (~5 total API calls per contract analysis), so a handful of test runs per day should fit comfortably. If you hit persistent quota errors, enabling billing on your Google Cloud project removes the cap entirely and costs a fraction of a cent per run.

Provider is swappable: the code uses LangChain's model wrapper classes, so switching to OpenAI, Anthropic, or another provider only requires changing the llm = ChatGoogleGenerativeAI(...) line in agents/domain_agents.py and graph/nodes.py to a different LangChain chat model class, plus the matching API key in .env.

Pinecone is scaffolded in the tech stack but not required for the current implementation — clause retrieval currently runs on direct LLM extraction, which is simpler to demo. See "Next steps" below for where Pinecone plugs in.

Run it

Option A — Streamlit UI (recommended for demo)

bash
streamlit run app.py

Then upload sample_data/sample_vendor_agreement.pdf (or any PDF/DOCX/TXT contract) in the browser window that opens, and click Analyze Contract.

Option B — Command line / script

python
from graph.build_graph import analyze_contract

with open("sample_data/sample_vendor_agreement.txt") as f:
    text = f.read()

result = analyze_contract(text)
print(result["final_report"])

Try it with the included sample

sample_data/sample_vendor_agreement.pdf is a realistic vendor agreement that is intentionally missing a Termination Clause, Force Majeure, Limitation of Liability, Dispute Resolution, and Indemnification — so you should see those flagged as risks in the report, alongside four clauses that are present and correctly marked OK (Payment Terms, Confidentiality, SLA, Auto-Renewal Terms). This is a good way to verify the pipeline is working correctly before testing with real contracts.

FUTURE IMPLEMENTAION 
Pinecone integration: replace direct LLM extraction in retrieve_clauses with embedding-based semantic search, so clause matching works even when wording differs from the checklist.

True parallel processing: run the three domain agents concurrently (e.g. with Python threads) instead of sequentially, to better match the "parallel processing" description in the original proposal.

Human feedback loop: let a user edit review_plan before agents run.
PDF report export: convert final_report into a formatted PDF instead of plain text.
Multi-contract batch mode: loop analyze_contract over a folder of files for concurrent processing.