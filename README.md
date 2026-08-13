AI TOOL TO READ AND ANALYZE LEGAL CONTRACTS AUTOMATICALLY

ClauseAI — AI-Powered Legal Contract Analysis Tool

Status: Complete and functional. ClauseAI automatically reads a contract, identifies its type, checks it against a checklist of expected clauses using a multi-agent AI system, and generates a scored risk report — fulfilling the objective set out in the original project proposal.

Project Overview

ClauseAI automates contract review using a coordinator-and-specialist multi-agent architecture built on LangGraph. Instead of one AI reading an entire contract generically, the system routes clauses to three specialized domain agents — Compliance, Finance, and Operations — each of which evaluates only the clauses relevant to its area of expertise. Their findings are combined into a single report with a transparent, explainable risk score.

Key Features (Implemented)
✅ Multi-format upload: accepts PDF, DOCX, and TXT contracts
✅ Automatic contract classification: identifies contract type (Vendor Agreement, NDA, Employment Agreement, Lease Agreement, Other)
✅ Clause extraction: pulls each expected clause's text directly from the uploaded contract
✅ Multi-agent domain analysis: Compliance, Finance, and Operations agents each independently assess clauses in their domain
✅ Contract-type-aware filtering: agents only evaluate clauses actually relevant to the detected contract type, avoiding false flags (e.g. an NDA is never penalized for lacking a "Rent Amount" clause)
✅ Transparent risk scoring: missing/ambiguous clauses are weighted and summed into a LOW / MODERATE / HIGH risk level, with the full methodology visible in config/default_clauses.py
✅ Automated report generation: produces a structured report with findings by domain and prioritized recommendations
✅ Web interface: full Streamlit UI with upload, analysis, and downloadable report
✅ Rate-limit resilient: batched API calls and automatic retry/backoff keep the system usable on free-tier API quotas
Architecture

Built as a 6-node LangGraph state machine, matching the system design in the original proposal:

__start__
   → classify_contract        (identifies contract type)
   → retrieve_clauses          (extracts expected clauses from the text)
   → execute_step_clause       (pipeline hook)
   → create_review_plan        (coordinator assigns domain agents)
   → execute_step               (Compliance / Finance / Operations agents run)
   → generate_final_report     (synthesizes findings into a scored report)
   → __end__
Technology Stack
Component	Technology
Orchestration	LangGraph
LLM framework	LangChain
Language model	Google Gemini (gemini-2.5-flash)
Document parsing	PyPDF2, python-docx
Web interface	Streamlit
Environment management	python-dotenv
Project Structure
clauseai/
├── app.py                      # Streamlit web interface
├── requirements.txt
├── .env.example
├── config/
│   └── default_clauses.py      # Clause checklists + risk scoring rules
├── utils/
│   └── document_loader.py      # PDF/DOCX/TXT parsing
├── agents/
│   └── domain_agents.py        # Compliance / Finance / Operations agents
├── graph/
│   ├── state.py                # Pipeline state schema
│   ├── nodes.py                # All 6 pipeline node functions
│   └── build_graph.py          # LangGraph pipeline assembly
└── sample_data/
    ├── sample_vendor_agreement.txt
    └── sample_vendor_agreement.pdf
How to Run
bash
# 1. Set up environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure API key
cp .env.example .env
# Add your GOOGLE_API_KEY (free at https://aistudio.google.com/apikey)

# 4. Launch
streamlit run app.py

Upload any contract (or use the included sample_vendor_agreement.pdf) and click Analyze Contract to generate a full risk report.

Validated Test Results

The system has been tested against multiple contract types with correct, verifiable output:

NDA sample: correctly classified, scored MODERATE risk (6 points), accurately flagged 2 genuinely missing clauses (Governing Law, Remedies for Breach) while correctly excluding irrelevant clause types
Vendor Agreement sample: correctly classified, correctly identified 4 present clauses and 5 missing clauses (Termination, Force Majeure, Limitation of Liability, Dispute Resolution, Indemnification)
Design Decisions
Risk scoring methodology: the proposal specifies that risk should be identified but does not define a scoring formula, so a rule-based, weighted scoring system was designed for transparency — every risk score can be traced back to specific, named clause findings rather than an opaque AI judgment.
Batched API calls: clause extraction and each domain agent's analysis are batched into single calls (rather than one call per clause) for efficiency and to operate reliably within API rate limits.
LLM provider: implemented using Google Gemini for cost efficiency; the LangChain-based architecture allows switching to any other supported provider (OpenAI, Anthropic, etc.) by changing a single line per file.
Planned Enhancements (Beyond Current Scope)

These were part of the original proposal's later milestones and remain documented as natural next steps:

Pinecone vector search: replace direct LLM clause extraction with embedding-based semantic search for more flexible clause matching
True concurrent processing: run domain agents in parallel threads rather than sequentially
Human-in-the-loop review: allow manual adjustment of the review plan before agents run
PDF report export: generate the final report as a formatted PDF
Batch processing: analyze multiple contracts in a single run
Conclusion

ClauseAI successfully demonstrates an end-to-end, multi-agent AI system for automated contract risk analysis, built on the architecture specified in the original project proposal and validated with real test contracts.