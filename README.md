# JATAYU
### Journal Analysis, Tracking, and Academic Yield Utility
> **Discover. Analyze. Innovate.**

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Frontend-Next.js%2014-black.svg)](https://nextjs.org)
[![TypeScript](https://img.shields.io/badge/Language-TypeScript%20%2F%20Python-blue.svg)](https://www.typescriptlang.org)
[![Integrations](https://img.shields.io/badge/Registries-OpenAlex%20%7C%20arXiv%20%7C%20Crossref%20%7C%20PubMed%20%7C%20TinyFish-lime.svg)](https://openalex.org)

JATAYU is an autonomous AI research intelligence and literature discovery platform. Built to feel like a high-performance scientific research workspace combining the ontological exploration of ResearchRabbit, the synthesis power of Elicit, the coverage of Semantic Scholar, and an autonomous AI scientific laboratory.

---

## Architecture Overview

```mermaid
flowchart TD
    subgraph UI ["Frontend (Next.js 14 App Router)"]
        Landing["/ Landing & Global Topic Search"]
        Dashboard["/dashboard Research Command Center"]
        Wizard["/research/new 5-Step Project Creation"]
        Workspace["/research/[id] 8 Sub-Views Workspace"]
        Graph["/knowledge-graph React Flow Ontological Graph"]
        Discover["/discover Federated Search (OpenAlex/arXiv/TinyFish)"]
        Gaps["/gap-analysis 12-Category Limitation Matrix"]
        Opportunities["/opportunities Feasibility-Scored Proposals"]
        LitReview["/literature-review Thematic Synthesis & Citations"]
        Reports["/reports Dossier Library & Multi-Format Exports"]
        Settings["/settings Academic Profile & API Keys"]
    end

    subgraph Orchestration ["Autonomous Multi-Agent System (10 Agents)"]
        A1["Agent 1: Research Planner"] --> A2["Agent 2: Academic Discovery"]
        A2 --> A3["Agent 3: Paper Ranking"]
        A3 --> A4["Agent 4: Paper Retrieval & Extraction"]
        A4 --> A5["Agent 5: 17-Dimension Paper Analyzer"]
        A5 --> A6["Agent 6: Cross-Paper Synthesis"]
        A6 --> A7["Agent 7: 12-Category Gap Detector"]
        A7 --> A8["Agent 8: Research Opportunity Generator"]
        A8 --> A9["Agent 9: Novelty Validator"]
        A9 --> A10["Agent 10: Final Report Agent"]
    end

    subgraph Backend ["FastAPI Async Engine"]
        API["REST & SSE Streaming Endpoints"]
        PDF["PyMuPDF Section & Full-Text Extractor"]
        Export["ReportLab (PDF) / python-docx / BibTeX / CSV"]
        DB[(PostgreSQL / SQLite jatayu.db)]
    end

    subgraph Sources ["Official Academic Registries & AI Agents"]
        OA["OpenAlex Works API (250M+ items)"]
        AR["arXiv HTTPS Atom Preprints"]
        CR["Crossref Official DOIs"]
        PM["NCBI PubMed Biomedical"]
        SS["Semantic Scholar Graph"]
        TF["TinyFish AI Agent & Web Search API"]
    end

    UI <--> API
    API <--> Orchestration
    Orchestration <--> Sources
    API <--> PDF
    API <--> Export
    API <--> DB
```

---

## Key Features

1. **Autonomous 10-Agent Pipeline with Real-Time SSE Streaming:**
   - **Research Planner:** Generates multi-angle academic search queries, synonyms, and inclusion/exclusion criteria.
   - **Academic Discovery:** Queries OpenAlex, arXiv, Crossref, PubMed, Semantic Scholar, and TinyFish AI Agent concurrently.
   - **Paper Ranking:** Multi-factor scoring (citation velocity, recency decay, topic relevance, venue prestige).
   - **Retrieval & Extraction:** PyMuPDF open-access PDF downloader and section extractor (`Abstract`, `Methodology`, `Results`, `Limitations`, `Future Work`).
   - **Paper Analyzer:** Evaluates each paper across 17 structured scientific dimensions.
   - **Cross-Paper Synthesis:** Thematic clustering, consensus detection, and methodology comparison matrix.
   - **Research Gap Detector:** Maps limitations into 12 structured academic gap categories (A through L).
   - **Opportunity Generator:** Formulates actionable research directions stratified by implementation tier (Beginner, Intermediate, Advanced) with 5-dimension feasibility scorecards.
   - **Novelty Validator:** Prior art verification against existing literature to prevent re-inventing known solutions.
   - **Final Report Agent:** Produces a publication-grade literature review dossier.

2. **Real Academic Data Only (Zero Hallucinated Papers):**
   - Direct integration with open scholarly APIs via polite pool headers.
   - Clear visual differentiation between abstract-only analysis and full-text analyzed papers.

3. **TinyFish AI Agent Integration:**
   - Dedicated client (`backend/app/integrations/tinyfish.py`) querying `agent.tinyfish.ai` / `api.search.tinyfish.ai`.
   - Federated discovery across preprints and lab archives.
   - Configurable via `backend/.env` or directly through the `/settings` UI page.

4. **Interactive Scientific Visualization & Workspace:**
   - **React Flow Ontological Graph:** Node clusters (Papers, Methods, Gaps, Opportunities) with directional edges.
   - **Split-Screen Paper Reader:** Inspect paper metadata, sections, and extracted limitations alongside AI analysis.
   - **Literature Matrix:** Side-by-side comparison of objectives, datasets, methods, and limitations.
   - **Multi-Format Export:** Instant downloads in PDF (ReportLab), Word (.docx), BibTeX, and CSV matrix.
   - **Contextual RAG Chat:** Ask questions about specific papers or the synthesized project literature.

5. **Design System:**
   - Dark-mode-first scientific aesthetic (`#090B0A` background, `#151B16` surfaces, `#283229` borders).
   - Restrained lime green (`#B7F34A`) accents reserved for primary CTAs and active states.
   - Inter and Space Grotesk typography.

---

## Project Structure

```
Jatayu-ai/
├── backend/
│   ├── app/
│   │   ├── agents/          # 10 Autonomous agents + Orchestrator
│   │   ├── api/             # FastAPI REST & SSE endpoints
│   │   ├── core/            # Config, Security, Database, SSE events
│   │   ├── integrations/    # OpenAlex, arXiv, Crossref, PubMed, TinyFish
│   │   ├── models/          # 28 Normalized SQLAlchemy models
│   │   ├── schemas/         # Pydantic request/response schemas
│   │   ├── services/        # PDF processing, LLM abstraction, Document export
│   │   └── main.py          # FastAPI application entrypoint
│   ├── scripts/
│   │   └── seed.py          # Database initializer and demonstration seed
│   ├── tests/               # Pytest suite (agents, auth, academic integrations)
│   ├── .env.example
│   ├── jatayu.db            # SQLite database with seeded project
│   └── requirements.txt
├── frontend/
│   ├── app/                 # Next.js 14 App Router routes (17 pages)
│   │   ├── (auth)/          # /login, /register, /onboarding
│   │   ├── dashboard/       # Research command center
│   │   ├── discover/        # Federated academic discovery
│   │   ├── gap-analysis/    # Research gap matrix
│   │   ├── knowledge-graph/ # React Flow graph
│   │   ├── library/         # Paper repository
│   │   ├── literature-review/# Thematic synthesis & citations
│   │   ├── opportunities/   # Research proposals & feasibility
│   │   ├── reports/         # Dossiers & exports
│   │   ├── research/        # /research/new & /research/[id] workspace
│   │   └── settings/        # API key manager & user profile
│   ├── components/          # AppShell, Sidebar, Header, UI widgets
│   ├── lib/                 # TanStack Query, Zustand store, API client
│   └── tailwind.config.ts   # Dark scientific color system
├── docker-compose.yml       # Containerized deployment configuration
└── README.md
```

---

## Quick Start Guide

### Prerequisites
- Python 3.10+
- Node.js 18+ and npm
- (Optional) TinyFish API Key, Google Gemini API Key, or OpenAI API Key

### 1. Backend Setup

```bash
cd backend

# Create and activate Python virtual environment
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env to add your keys (e.g., TINYFISH_API_KEY="...")

# Initialize and seed the database with baseline scientific project
python -m scripts.seed

# Run automated tests
pytest tests/

# Launch backend server (port 8000)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API documentation will be available at: `http://localhost:8000/docs`

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start Next.js development server (port 3000)
npm run dev
```

Visit `http://localhost:3000` to access JATAYU.

Default Seeded Account:
- **Email:** `researcher@jatayu.ai`
- **Password:** `jatayu2025`

---

## Configuring the TinyFish AI Agent API Key

If you have a TinyFish API key, you can activate it in either of two ways:

### Method A: Environment File
Add the following line to `backend/.env`:
```env
TINYFISH_API_KEY="your-tinyfish-api-key-here"
```

### Method B: In-App UI
1. Navigate to **Settings** (`/settings`) in the JATAYU web interface.
2. In the **API Integrations & Agent Providers** section, paste your key into the **TinyFish AI Agent API** input.
3. Click **Update API Keys**. The system validates the key, updates the runtime settings, and shows **Connected & Active**.

---

## Academic API Registries Summary

| Provider | Type | Personal Key Required? | Status in JATAYU |
| :--- | :--- | :---: | :--- |
| **OpenAlex** | Works API (250M+ records) | No (Polite pool active) | **Active** |
| **arXiv** | Atom Query API (Preprints) | No | **Active** |
| **Crossref** | Works DOI Metadata | No (Mailto polite pool) | **Active** |
| **PubMed** | NCBI Entrez e-utils | No (Optional key for high rate) | **Active** |
| **Semantic Scholar** | Graph API | Optional | **Active** |
| **TinyFish AI Agent** | Web & Deep Scientific Search | Yes | **Integrated** |

---

## Production Deployment

### Docker Compose
```bash
docker-compose up -d --build
```

- **Frontend:** Next.js on port `3000`
- **Backend:** FastAPI on port `8000`
- **Database:** PostgreSQL on port `5432` with pgvector
- **Cache:** Redis on port `6379`
