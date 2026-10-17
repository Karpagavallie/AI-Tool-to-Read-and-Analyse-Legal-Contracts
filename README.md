# AI TOOLS TO READ AND ANALZE LEGAL CANTRACTS AUTOMATICALLY

> **An AI-powered multi-agent system that automatically reads, analyzes, and evaluates legal contracts to generate an explainable risk report.**

**Status:** ✅ Complete and functional

---
## Deployment link 
  https://ai-tool-to-read-and-analyse-legal-contracts-mkeahgukafvxnkivni.streamlit.app/

## 📌 Project Overview

**ClauseAI** is an AI-powered legal contract analysis tool that automates the initial review of legal contracts.

Instead of relying on a single AI agent to analyze an entire contract generically, ClauseAI uses a **coordinator-and-specialist multi-agent architecture** built with **LangGraph**.

The system:

1. 📄 Accepts a legal contract in PDF, DOCX, or TXT format.
2. 🔍 Automatically identifies the contract type.
3. 📑 Extracts and evaluates expected clauses.
4. 🤖 Routes relevant clauses to specialized domain agents.
5. ⚖️ Analyzes the contract from Compliance, Finance, and Operations perspectives.
6. 📊 Calculates a transparent risk score.
7. 📝 Generates a structured contract review report.

The goal is to provide a **transparent, explainable, and automated first-level contract review system**.

---

## ✨ Key Features

### 📄 Multi-Format Contract Upload

Supports multiple document formats:

* PDF
* DOCX
* TXT

---

### 🔍 Automatic Contract Classification

The system automatically identifies the type of uploaded contract:

* Vendor Agreement
* NDA
* Employment Agreement
* Lease Agreement
* Other

---

### 📑 Clause Extraction

ClauseAI extracts expected clauses directly from the uploaded contract and determines whether each relevant clause is:

* Present
* Missing
* Ambiguous

---

### 🤖 Multi-Agent Domain Analysis

The system uses three specialized AI agents:

* **Compliance Agent** — evaluates compliance-related clauses.
* **Finance Agent** — evaluates financial and payment-related clauses.
* **Operations Agent** — evaluates operational and business-related clauses.

Each agent analyzes only the clauses relevant to its domain.

---

### 🎯 Contract-Type-Aware Filtering

ClauseAI evaluates clauses based on the detected contract type.

For example, an NDA should not be penalized for missing a clause such as **Rent Amount**, because that clause is irrelevant to an NDA.

This helps reduce false risk flags.

---

### 📊 Transparent Risk Scoring

The system uses a rule-based weighted scoring methodology.

Missing or ambiguous clauses contribute to the overall risk score.

The final risk level is categorized as:

* 🟢 **LOW**
* 🟡 **MODERATE**
* 🔴 **HIGH**

The scoring methodology is defined in:

```text
config/default_clauses.py
```

This makes every risk score traceable to specific clause findings instead of relying on an unexplained AI-generated score.

---

### 📝 Automated Report Generation

ClauseAI generates a structured report containing:

* Detected contract type
* Clause findings
* Domain-wise analysis
* Missing clauses
* Ambiguous clauses
* Risk score
* Overall risk level
* Prioritized recommendations

---

### 🌐 Web Interface

The project provides a **Streamlit web interface** that allows users to:

* Upload contracts
* Start contract analysis
* View analysis results
* Review risk findings
* Download the generated report

---

### ⚡ Rate-Limit Resilience

API calls are designed to work reliably with free-tier API quotas using:

* Batched API calls
* Retry mechanisms
* Automatic backoff

---

# 🏗️ Architecture

ClauseAI is implemented as a **6-node LangGraph state machine**.

The workflow follows:

```text
                    ┌─────────────────────┐
                    │       START         │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ classify_contract   │
                    │                     │
                    │ Identify contract   │
                    │ type                │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ retrieve_clauses    │
                    │                     │
                    │ Extract expected    │
                    │ clauses             │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ execute_step_clause │
                    │                     │
                    │ Pipeline hook       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ create_review_plan  │
                    │                     │
                    │ Coordinator assigns │
                    │ domain agents       │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │    execute_step     │
                    │                     │
                    │ Compliance          │
                    │ Finance             │
                    │ Operations          │
                    │ agents run          │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ generate_final_     │
                    │ report              │
                    │                     │
                    │ Generate scored     │
                    │ final report        │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │        END          │
                    └─────────────────────┘
```

### Workflow

```text
START
  ↓
classify_contract
  ↓
retrieve_clauses
  ↓
execute_step_clause
  ↓
create_review_plan
  ↓
execute_step
  ↓
generate_final_report
  ↓
END
```

---

# 🧠 Multi-Agent Design

The multi-agent architecture separates contract analysis into specialized domains.

```text
                         Contract
                            │
                            ▼
                  Contract Classification
                            │
                            ▼
                    Clause Extraction
                            │
                            ▼
                     Review Coordinator
                            │
              ┌─────────────┼─────────────┐
              │             │             │
              ▼             ▼             ▼
        Compliance       Finance      Operations
          Agent           Agent          Agent
              │             │             │
              └─────────────┼─────────────┘
                            │
                            ▼
                    Findings Combined
                            │
                            ▼
                     Risk Calculation
                            │
                            ▼
                     Final Report
```

Each specialized agent evaluates only the clauses relevant to its domain.

---

# 🛠️ Technology Stack

| Component              | Technology                         |
| ---------------------- | ---------------------------------- |
| Programming Language   | Python                             |
| AI Orchestration       | LangGraph                          |
| LLM Framework          | LangChain                          |
| Language Model         | Google Gemini (`gemini-2.5-flash`) |
| Document Parsing       | PyPDF2, python-docx                |
| Web Interface          | Streamlit                          |
| Environment Management | python-dotenv                      |
| Version Control        | Git & GitHub                       |

---

# 📁 Project Structure

```text
clauseai/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
│
├── agents/
│   └── domain_agents.py
│       └── Compliance / Finance / Operations agents
│
├── config/
│   └── default_clauses.py
│       └── Clause checklists + risk scoring rules
│
├── utils/
│   └── document_loader.py
│       └── PDF / DOCX / TXT document parsing
│
├── graph/
│   ├── state.py
│   │   └── Pipeline state schema
│   │
│   ├── nodes.py
│   │   └── LangGraph pipeline node functions
│   │
│   └── build_graph.py
│       └── LangGraph pipeline assembly
│
└── sample_data/
    ├── sample_vendor_agreement.txt
    └── sample_vendor_agreement.pdf
```

---

# 🚀 How to Run

## 1. Clone the Repository

```bash
git clone https://github.com/Karpagavallie/AI-Tool-to-Read-and-Analyse-Legal-Contracts.git
```

Move into the project directory:

```bash
cd AI-Tool-to-Read-and-Analyse-Legal-Contracts
```

---

## 2. Create a Virtual Environment

### Windows

```bash
python -m venv venv
```

Activate it:

```bash
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Configure the API Key

Create a `.env` file from the example file.

### Windows

```bash
copy .env.example .env
```

### macOS / Linux

```bash
cp .env.example .env
```

Then open `.env` and add your Google Gemini API key:

```text
GOOGLE_API_KEY=your_api_key_here
```

> ⚠️ **Never commit your `.env` file to GitHub.**
>
> The `.gitignore` file is configured to prevent `.env` from being uploaded.

You can obtain a Gemini API key from:

https://aistudio.google.com/apikey

---

## 5. Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will open in your browser.

---

# 📄 Using the Application

### Step 1 — Upload a Contract

Upload a contract in one of the supported formats:

```text
PDF
DOCX
TXT
```

### Step 2 — Analyze the Contract

Click:

```text
Analyze Contract
```

### Step 3 — Contract Classification

ClauseAI identifies the contract type.

### Step 4 — Clause Analysis

The system extracts and evaluates the relevant clauses.

### Step 5 — Multi-Agent Review

The Compliance, Finance, and Operations agents analyze the relevant clauses.

### Step 6 — Risk Assessment

The system calculates the overall risk score.

### Step 7 — Review the Report

The final report provides:

* Contract type
* Clause findings
* Domain findings
* Risk score
* Risk level
* Recommendations

---

# 🧪 Validated Test Results

The system has been tested against multiple contract types with verifiable outputs.

## NDA Sample

The system:

* Correctly classified the contract as an NDA.
* Generated a **MODERATE** risk level.
* Produced a risk score of **6 points**.
* Correctly identified two genuinely missing clauses:

  * Governing Law
  * Remedies for Breach
* Correctly excluded irrelevant clause types.

---

## Vendor Agreement Sample

The system:

* Correctly classified the contract as a Vendor Agreement.
* Correctly identified **4 present clauses**.
* Correctly identified **5 missing clauses**:

  * Termination
  * Force Majeure
  * Limitation of Liability
  * Dispute Resolution
  * Indemnification

---

# 💡 Design Decisions

## 1. Risk Scoring Methodology

The original proposal specified that the system should identify contract risks but did not define a specific scoring formula.

Therefore, a **rule-based weighted scoring system** was designed.

This approach provides:

* Transparency
* Explainability
* Consistency
* Traceability

Every risk score can be traced back to specific clause findings.

---

## 2. Batched API Calls

Instead of making an individual API request for every clause, ClauseAI groups related analysis into batched calls.

This improves:

* API efficiency
* Response time
* Reliability
* Free-tier quota usage

Retry and backoff mechanisms are also used to handle temporary API rate limits.

---

## 3. Contract-Type-Aware Analysis

Not every clause applies to every contract.

For example:

```text
NDA
↓
Confidentiality
Non-disclosure
Governing Law
Remedies
```

An NDA should not be penalized for missing:

```text
Rent Amount
```

because that clause is not relevant to an NDA.

This filtering mechanism helps reduce false-positive risk findings.

---

## 4. LLM Provider

ClauseAI currently uses:

```text
Google Gemini
```

with:

```text
gemini-2.5-flash
```

The LangChain-based architecture also makes it possible to switch to other supported LLM providers with minimal changes.

---

# 🔮 Planned Enhancements

The following features were part of the original proposal's later milestones and can be implemented as future enhancements.

### 🔎 Pinecone Vector Search

Replace direct LLM-based clause extraction with embedding-based semantic search for more flexible clause matching.

### ⚡ True Concurrent Processing

Run Compliance, Finance, and Operations agents concurrently instead of sequentially.

### 👤 Human-in-the-Loop Review

Allow users to manually review or modify the generated review plan before the domain agents execute.

### 📄 PDF Report Export

Generate the final contract analysis report as a professionally formatted PDF.

### 📚 Batch Contract Processing

Allow users to upload and analyze multiple contracts in a single run.

---

# 🔐 Security Considerations

* API keys are stored in `.env`.
* `.env` is excluded using `.gitignore`.
* `.env.example` contains only placeholder configuration.
* Sensitive credentials should never be committed to the repository.

> **Important:** This application is an AI-assisted contract review tool and should not be considered a substitute for professional legal advice.

---

# 📈 Future Scope

ClauseAI can be extended into a more comprehensive contract lifecycle management platform by adding:

* Contract comparison
* Contract version tracking
* Clause recommendation
* Contract summarization
* Semantic clause search
* Historical contract analysis
* Automated compliance monitoring
* Email notifications
* User authentication
* Role-based access
* Cloud deployment
* Contract analytics dashboard

---

# 🎯 Project Objective

The primary objective of ClauseAI is to demonstrate how **multi-agent artificial intelligence, LangGraph, and large language models** can be combined to automate the initial analysis of legal contracts.

The project demonstrates an end-to-end workflow:

```text
Contract Upload
      ↓
Contract Classification
      ↓
Clause Extraction
      ↓
Review Planning
      ↓
Multi-Agent Analysis
      ↓
Risk Scoring
      ↓
Recommendations
      ↓
Final Report
```

---

# ✅ Conclusion

**ClauseAI successfully demonstrates an end-to-end multi-agent AI system for automated legal contract risk analysis.**

The system:

* Automatically reads contracts.
* Identifies contract types.
* Extracts relevant clauses.
* Uses specialized domain agents.
* Evaluates compliance, financial, and operational risks.
* Calculates an explainable risk score.
* Generates a structured contract analysis report.

The implementation follows the architecture defined in the original project proposal and has been validated using sample NDA and Vendor Agreement contracts.

---

## 👩‍💻 Author

**Karpagavallie**

B.Tech — Information Technology

---

## 📜 License

This project is licensed under the **MIT License**.
