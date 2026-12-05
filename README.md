# ResearchMind

### AI-Powered Multi-Agent Research Assistant

ResearchMind is an AI-powered research assistant that automates the process of researching a topic and generating structured, evidence-backed reports.

Instead of manually searching through multiple websites and documents, users can simply enter a research topic and let ResearchMind handle the research process.

It creates a structured research plan, performs parallel web research, extracts relevant information, generates a detailed report, evaluates source credibility, and verifies factual claims against the available evidence.

**Live Application:** https://researchmind-frontend.vercel.app

**GitHub Repository:** https://github.com/aishwaryaverma05/ResearchMind

---

## 1. What Problem Does It Solve?

Researching a topic manually often involves:

- Searching through multiple websites.
- Reading lengthy articles and documents.
- Organizing information into meaningful sections.
- Identifying reliable sources.
- Checking whether factual claims are actually supported by evidence.
- Preparing a structured research report.

ResearchMind brings these steps into a single automated workflow.

The goal is not just to generate a report, but to make the research process more organized, traceable, and evidence-aware.

---

## 2. Key Features

**AI-Powered Research Planning**

- Converts a research topic into a structured research plan.
- Identifies the main research objective and scope.
- Breaks the topic into 3–6 focused subtopics.
- Generates research questions for each subtopic.

**Parallel Web Research**

- Uses LangGraph to coordinate multiple research tasks.
- Researches different subtopics in parallel using the Send API.
- Uses Tavily to retrieve relevant web search results.
- Extracts webpage content to gather additional information.

**PDF Document Analysis**

- Allows users to upload PDF documents.
- Extracts text from uploaded PDFs.
- Divides extracted text into smaller overlapping chunks.
- Generates embeddings using Sentence Transformers.
- Retrieves relevant document chunks using Qdrant similarity search.

**Structured Report Generation**

- Combines information from web research and uploaded documents.
- Generates a structured research report.
- Includes numbered inline citations for web-based factual claims.
- Identifies limitations and insufficient evidence where applicable.

**Source Credibility Assessment**

- Evaluates the credibility of collected web sources.
- Assigns a credibility score from 0 to 10.
- Provides an explanation for each assessment.

**Claim-Level Evidence Verification**

- Extracts important factual claims from the generated report.
- Checks claims against available web sources and uploaded PDF evidence.
- Assigns one of four verification statuses:
  - Supported
  - Partially Supported
  - Unsupported
  - Contradicted
- Provides evidence scores and explanations for individual claims.

**Security and Input Validation**

- Detects common prompt-injection patterns in research queries.
- Validates URLs before extracting webpage content.
- Applies request restrictions to reduce exposure to unsafe URLs.
- Treats retrieved research content as untrusted evidence during report generation.

**Research Data Storage**

- Stores research sessions in PostgreSQL.
- Saves research queries, status, plans, reports, sources, and evidence analysis.
- Supports PostgreSQL hosting through Neon.

---

## 3. How It Works

ResearchMind follows a multi-stage research workflow.

### Research Workflow

1. **User Input:** The user enters a research topic and can optionally upload a PDF document.

2. **Input Validation:** The system validates the research query and checks for common prompt-injection patterns.

3. **Research Planning:** The planning agent generates a structured plan containing the research objective, subtopics, research questions, scope, and key considerations.

4. **Task Distribution:** The supervisor converts the planned subtopics into individual research tasks.

5. **Parallel Research:** LangGraph's Send API dispatches these tasks to multiple research agents, allowing different subtopics to be investigated in parallel.

6. **Information Collection:** Each research agent uses Tavily for web search and extracts relevant webpage content where available.

7. **PDF Retrieval:** If a document is uploaded, its text is extracted, chunked, embedded, and stored in Qdrant. Relevant chunks are retrieved based on the research query.

8. **Report Generation:** The collected research findings and relevant document context are passed to the report-generation component.

9. **Source Evaluation:** The system evaluates the credibility of the selected web sources.

10. **Claim Verification:** Important factual claims are extracted from the report and checked against the collected evidence.

11. **Final Output:** The frontend displays the research plan, generated report, sources, credibility assessments, and claim-verification results.

### Architecture Overview

```mermaid
flowchart TD
    A[User Input] --> B[Input Validation and Guardrails]
    B --> C[Research Planner]
    C --> D[Research Supervisor]
    D --> E[Parallel Research Agents]

    E --> F[Tavily Web Search]
    F --> G[Webpage Extraction]
    G --> H[Research Findings]

    A --> I[Optional PDF Upload]
    I --> J[Text Extraction and Chunking]
    J --> K[Sentence Transformers]
    K --> L[Qdrant Vector Search]
    L --> M[Relevant Document Context]

    H --> N[Report Generation]
    M --> N

    N --> O[Source Credibility Assessment]
    O --> P[Claim Extraction]
    P --> Q[Evidence Verification]
    Q --> R[Final Research Report]
```

---

## 4. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Agent Orchestration | LangGraph |
| LLM Integration | Groq API |
| LLM Model | openai/gpt-oss-120b |
| Web Search | Tavily API |
| Webpage Extraction | Requests, Beautiful Soup |
| PDF Processing | PyPDF |
| Embedding Model | Sentence Transformers |
| Vector Database | Qdrant |
| Data Validation | Pydantic |
| Relational Database | PostgreSQL, Neon |
| Frontend | HTML, CSS, JavaScript |
| Report Rendering | Marked, DOMPurify |
| Frontend Deployment | Vercel |

---

## 5. Project Structure

```text
ResearchMind/
│
├── backend/
│   ├── main.py
│   └── database.py
│
├── config/
│   └── config.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── research/
│   ├── agents.py
│   ├── document_processor.py
│   ├── evidence.py
│   ├── extractor.py
│   ├── graph.py
│   ├── guardrails.py
│   ├── llm.py
│   ├── pipeline.py
│   ├── planner.py
│   ├── planning_models.py
│   ├── processor.py
│   ├── search.py
│   ├── state.py
│   ├── supervisor.py
│   └── vector_store.py
│
├── tests/
│   ├── test_document_processor.py
│   └── test_guardrails.py
│
├── .env.example
├── requirements.txt
└── README.md
```

---

## 6. Getting Started

Follow these steps to run ResearchMind locally.

### Prerequisites

Make sure you have:

- Python 3.10 or later.
- PostgreSQL database.
- Groq API key.
- Tavily API key.

### Step 1: Clone the Repository

```bash
git clone https://github.com/aishwaryaverma05/ResearchMind.git

cd ResearchMind
```

### Step 2: Create a Virtual Environment

**Windows:**

```powershell
python -m venv venv

venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv

source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the root directory.

Add the following variables:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key

DATABASE_URL=your_postgresql_connection_url
```

You can obtain API keys from:

- Groq: https://console.groq.com/
- Tavily: https://tavily.com/

For local PostgreSQL, if `DATABASE_URL` is not configured, set the database credentials using the environment variables supported by `config/config.py`.

Do not upload your `.env` file or expose API keys publicly.

### Step 5: Start the Backend

Run the following command from the project root:

```bash
uvicorn backend.main:app --reload
```

The backend will start at:

```text
http://127.0.0.1:8000
```

FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 6: Run the Frontend

Open the `frontend` directory using a local development server such as VS Code Live Server.

Make sure the frontend API endpoint points to the running backend.

For local development:

```text
http://127.0.0.1:8000/api/research
```

If the frontend and backend are deployed separately, configure the frontend to use the deployed backend URL.

---

## 7. API Endpoint

### Generate Research Report

**Endpoint:**

```http
POST /api/research
```

**Request:** Multipart form data.

| Parameter | Type | Required | Description |
|---|---|---|---|
| query | String | Yes | Research topic |
| document | PDF File | No | Optional research document |

**Input Restrictions:**

- Research query must contain 8–500 characters.
- Only PDF documents are accepted.
- Maximum PDF upload size is 10 MB.

**Response Structure:**

The API returns:

```json
{
  "session_id": "research-session-id",
  "status": "completed",
  "research_plan": {},
  "report": "Generated research report",
  "sources": [],
  "source_assessments": [],
  "verified_claims": []
}
```

---

## 8. Evidence and Verification

An important part of ResearchMind is that it does not stop after generating a report.

It also attempts to evaluate the evidence behind the report.

### Source Credibility

Each selected web source is evaluated based on factors such as:

- Publisher and domain reliability.
- Author information, when available.
- Publication date, when available.
- Relevance and quality of the content.

Each source receives a credibility score between 0 and 10, along with an explanation.

### Claim Verification

The system extracts factual claims from the generated report and evaluates them using the available web and uploaded-document evidence.

| Status | Meaning |
|---|---|
| Supported | Available evidence supports the claim. |
| Partially Supported | Evidence supports only part of the claim. |
| Unsupported | Available evidence does not sufficiently support the claim. |
| Contradicted | Available evidence directly contradicts the claim. |

Each claim also receives an evidence score and an explanation.

These AI-generated assessments are intended to assist human review, not replace independent fact-checking.

---

## 9. Current Implementation Notes

- Qdrant currently uses an in-memory client. Stored document vectors are not persistent across application restarts.
- PostgreSQL stores research session data, but a report-history retrieval API is not currently exposed.
- Webpage extraction depends on website accessibility. If extraction fails, the system can retain the original search-result content.
- PDF processing requires extractable text; scanned PDFs may need OCR support.
- Source credibility and claim verification are LLM-assisted evaluations and should not be treated as guaranteed facts.
- Security checks provide defensive layers but do not guarantee complete protection against every attack.

---

## 10. Future Improvements

Potential areas for further development include:

- Persistent vector storage for uploaded documents.
- Research history and previous report retrieval.
- Stronger citation-to-claim grounding and source verification.
- More comprehensive LLM evaluation.
- Improved security testing and guardrails.
- Better handling of scanned PDFs through OCR.

---

## 11. License

This project is currently available under the repository's applicable licensing terms. See the repository for license information.
