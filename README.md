# TalkWise – Personalized TED Talks Recommendation System

**Try TalkWise Live:** [https://ted-talk-recommender.vercel.app/](https://ted-talk-recommender.vercel.app/)

TalkWise is a full-stack machine learning web application that helps learners and curious viewers discover relevant TED Talks across a curated catalog of **2,550 presentations**. It combines weighted TF-IDF content modeling, Item-Item Cosine collaborative filtering over **129,557 historical user favorite records**, and adaptive hybrid blending served through a React 19 frontend, an Express API gateway, a Python Starlette/FastAPI ML microservice, and a Supabase PostgreSQL database.

### Live Demo

**Try TalkWise:** https://ted-talk-recommender.vercel.app/

> Deployed with a Vercel React frontend (`https://ted-talk-recommender.vercel.app/`), Render-hosted Express API gateway and Python ML microservice, and Supabase PostgreSQL + Auth.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Key Features](#2-key-features)
3. [Recommendation System](#3-recommendation-system)
4. [Technology Stack](#4-technology-stack)
5. [System Architecture](#5-system-architecture)
6. [Project Structure](#6-project-structure)
7. [Installation and Local Setup](#7-installation-and-local-setup)
8. [Running the Application](#8-running-the-application)
9. [Testing and Quality Assurance](#9-testing-and-quality-assurance)
10. [Deployment](#10-deployment)
11. [Project Documentation](#11-project-documentation)
12. [Future Improvements](#12-future-improvements)
13. [Author / Contributor](#13-author--contributor)
14. [License](#14-license)

---

## 1. Project Overview

Discovering relevant talks inside a multi-decade library of 2,550 TED presentations presents several practical challenges:

- **Keyword Search Limitations:** Basic string matching misses conceptual relationships when talks discuss similar ideas using different vocabulary.
- **Popularity Bias:** Standard view-count feeds disproportionately surface a small set of viral talks (the popularity baseline covers only **1.7%** of the catalog).
- **Cold-Start Gaps:** Pure collaborative filtering cannot recommend newly added talks without prior interaction history (`0.0000` item cold-start recall), nor personalize feeds for brand-new users without saved favorites.

TalkWise addresses these challenges by uniting **content-based NLP representations** (built from titles, speaker profiles, topic tags, descriptions, and spoken transcripts) with **implicit collaborative filtering** and **adaptive cold-start routing**. Authenticated users receive personalized feeds on their dashboard with transparent explanations, while guests and new users still receive topic-calibrated or popularity-backed recommendations.

---

## 2. Key Features

Verified directly in the application source code:

- **Hybrid Personalized Dashboard (`/dashboard`):** Generates personalized talk recommendations via `GET /api/recommendations` using the user's favorited talks and onboarding topic preferences, alongside a trending catalog highlights section.
- **Explainable Recommendation Badges:** Each recommendation includes a signal-derived explanation returned by the hybrid scorer (for example, matching shared topics with a favorited talk, matching onboarding topics, or noting trending fallback status).
- **Onboarding Topic Calibration (`OnboardingModal`):** Prompts new authenticated users to select at least 3 preferred topics so cold-start recommendations can be generated immediately before any favorites are saved.
- **Interactive Catalog Search, Filtering & Sorting (`/browse`):**
  - Combines ML-powered TF-IDF semantic search (`/search`) with PostgreSQL `ilike` matching across `title`, `speaker`, and `description`.
  - Supports topic filtering across 20 curated tags (`GET /api/talks/tags` with HTTP `Cache-Control` headers), sorting (`views`, `published_at`, `title`, `duration_seconds`, and search `relevance`), and server-side pagination.
- **Talk Detail View & Similar Talks (`/talks/:slug`):** Displays speaker occupation, view count, duration, publish date, topic tags, full description, a content-similar talks carousel (`GET /api/talks/:slug/similar`), and an outbound link to watch the talk directly on `ted.com` (`target="_blank"` with `rel="noopener noreferrer"`).
- **Favorites & Activity Logging:** Authenticated users can bookmark or remove favorite talks (`POST`/`DELETE /api/favorites`) and log `view`, `ted_click`, `search`, `favorite`, and `unfavorite` events in `user_activity`.
- **Dual-Identifier Authentication & Account Flows:**
  - Sign up and sign in using either a unique lowercase username (`^[a-z0-9_]{3,30}$`) or an email address (`/login`, `/register`).
  - Email OTP verification (`/verify-email` supporting 6-to-8-digit verification codes), Google OAuth sign-in via Supabase Auth, and dedicated `/forgot-password` and `/reset-password` recovery pages.
  - Self-healing profile initialization and editable profile/preferences management (`/profile`).
- **Tiered Rate Limiting, Media Caching & Graceful Failover:**
  - `authLimiter` (30 requests / 15 min) protects `/api/auth/login`; `catalogLimiter` (1,500 requests / 15 min) serves catalog browsing; `thumbnailLimiter` (5,000 requests / 15 min) with in-memory caching and 7-day `Cache-Control` headers proxies TED oEmbed thumbnails.
  - If the ML microservice is unreachable or times out, the Express backend falls back automatically to PostgreSQL view-based recommendations so the UI remains functional.

---

## 3. Recommendation System

TalkWise's recommendation engine (`ml/src/talkwise_ml/`) combines three complementary signals:

### 1. Content-Based Filtering (`talkwise_ml.content`)
- Constructs a weighted text corpus per talk (`build_weighted_text_corpus` in `ml/src/talkwise_ml/content/vectorizer.py`) combining:
  - **Title** (`3x` repetition)
  - **Speaker** (`2x` repetition) and **Speaker Occupation** (`1x`)
  - **Tags** (`2x` repetition)
  - **Description** (`1x`) and **Transcript** (`1x`)
- Fits an unsupervised L2-normalized `TfidfVectorizer` (`max_features=12000`, `ngram_range=(1, 2)`, `min_df=2`, `max_df=0.90`, `stop_words="english"`, `sublinear_tf=True`) across all **2,550 talks** (`2,550 × 12,000` sparse matrix with `1,196,066` non-zero entries).
- Precomputes top-50 cosine neighbors per talk (`ml/artifacts/content/`, `10.39 MB` total) for fast `/similar/{slug}` lookups and semantic `/search`.

### 2. Collaborative Filtering (`talkwise_ml.collaborative`)
- Uses **129,557 deduplicated implicit favorite interactions** across **12,401 users** and **1,201 matched talks** from the Idiap September 2012 dataset (`data/processed/interactions.csv`).
- Computes Item-Item Cosine similarity across talk interaction vectors and stores top-50 truncated neighbors in a compact artifact (`ml/artifacts/collaborative/collaborative_model.joblib`, `0.35 MB`), allowing instant fold-in scoring for live user favorites without retraining.

### 3. Adaptive Hybrid Blending (`talkwise_ml.hybrid.HybridRecommender`)
For authenticated users with favorited talks, TalkWise min-max normalizes both content and collaborative candidate scores per request and blends them dynamically:

$$S(t) = \alpha \cdot S_{\text{collab}}(t) + (1 - \alpha) \cdot S_{\text{content}}(t)$$

The collaborative weight $\alpha$ adapts to user interaction depth:

| User Profile Depth | Collaborative Weight ($\alpha$) | Content Weight ($1 - \alpha$) | Routing Behavior |
| :--- | :---: | :---: | :--- |
| **0 Favorites (Cold-Start)** | `0.00` | `1.00` | Matches `preferred_tags` via TF-IDF tag vectors, or falls back to view popularity |
| **1–2 Favorites (Sparse)** | `0.25` | `0.75` | Anchored in content similarity with light collaborative discovery |
| **3–4 Favorites (Moderate)** | `0.50` | `0.50` | Equal balance of content similarity and co-favorite patterns |
| **5+ Favorites (Rich)** | `0.65` | `0.35` | Collaborative signals lead while content vectors preserve coverage on newer talks |

---

## 4. Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 19, TypeScript, Vite 6, Tailwind CSS 4 (`@tailwindcss/vite`), React Router 7, Lucide React, `@supabase/supabase-js` |
| **Backend API Gateway** | Node.js, Express 4, TypeScript, Zod, Helmet, `express-rate-limit`, CORS, `@supabase/supabase-js` |
| **Machine Learning** | Python, Starlette / FastAPI, Uvicorn, scikit-learn, SciPy, NumPy, pandas, Joblib, Pydantic |
| **Database & Auth** | Supabase Cloud (PostgreSQL 15 with `citext`, `pg_trgm`, GIN full-text & trigram indexes, RLS policies, and Supabase Auth) |
| **Deployment** | Vercel (Frontend SPA + `/api` rewrite), Render (Dockerized Backend & ML services via `render.yaml`), Docker |

---

## 5. System Architecture

```mermaid
flowchart TD
    User([User Browser]) -->|HTTPS| Frontend["React 19 SPA (Vite / Vercel)"]

    Frontend -->|REST API /api/*| Gateway["Express API Gateway (Node.js / Render)"]
    Frontend -->|Auth Session, OAuth & OTP| SupaAuth["Supabase Auth"]

    Gateway -->|JWT & RLS / Service Role| Postgres[("Supabase PostgreSQL 15")]
    Gateway -->|POST /recommend with X-Internal-Key<br/>GET /similar, /popular, /search| MLService["Starlette / FastAPI ML Service (Render)"]
    Gateway -.->|Popularity Fallback if ML Offline| Postgres
    Gateway -->|Server-Cached oEmbed| TED["TED.com oEmbed API"]

    MLService --> Artifacts["Precomputed Artifacts<br/>(TF-IDF Matrix & Item-Item CF Neighbors)"]
```

---

## 6. Project Structure

```text
personalized-ted-talks-recommender/
├── .gitattributes                  # Enforces consistent LF line endings
├── .gitignore                      # Excludes .env files, .venv, node_modules, dist, raw Idiap archives
├── Dockerfile.backend              # Multi-stage Docker build for Express backend
├── Dockerfile.ml                   # Docker build for Python ML microservice + model artifacts
├── LICENSE                         # MIT License
├── README.md                       # Project documentation
├── render.yaml                     # Render blueprint for talkwise-ml and talkwise-backend
├── vercel.json                     # Vercel build config and /api proxy + SPA rewrites
│
├── frontend/                       # React 19 + TypeScript + Vite SPA
│   ├── .env.example                # Frontend environment variable template
│   ├── package.json
│   ├── vite.config.ts              # Local dev proxy (/api -> 127.0.0.1:5000)
│   └── src/
│       ├── App.tsx                 # Public and protected route definitions
│       ├── components/             # Navbar, Footer, TalkCard, OnboardingModal, ProtectedRoute, SkeletonCard
│       ├── context/                # AuthContext (session, login, OTP, Google OAuth)
│       ├── pages/                  # Landing, Browse, TalkDetail, Dashboard, Profile, Auth, About
│       ├── services/               # Backend API client (api.ts) & Supabase client (supabase.ts)
│       └── types/                  # TypeScript data interfaces
│
├── backend/                        # Node.js + Express + TypeScript API Gateway
│   ├── .env.example                # Backend environment variable template
│   ├── package.json
│   ├── tsconfig.json
│   └── src/
│       ├── app.ts                  # Express app, Helmet, CORS, rate limiters, route mounting
│       ├── index.ts                # HTTP server startup entrypoint
│       ├── config/env.ts           # Environment variable configuration
│       ├── middleware/             # auth.ts (requireAuth / optionalAuth), rateLimiter.ts, errorHandler.ts
│       ├── routes/                 # auth, talks, recommendations, favorites, activity, profile, health
│       └── services/               # supabase.service.ts, ml.service.ts
│
├── ml/                             # Python ML Package, Training Scripts & Serving Microservice
│   ├── requirements.txt            # Pinned Python ML & serving dependencies
│   ├── artifacts/
│   │   ├── collaborative/          # collaborative_model.joblib & metadata.json
│   │   └── content/                # tfidf_vectorizer.joblib, tfidf_matrix.npz, content_neighbors.joblib, metadata.json
│   ├── scripts/                    # build_dataset.py, train_collaborative.py, train_content_and_hybrid.py, evaluate.py
│   ├── service/                    # main.py (ASGI app), loader.py (ModelManager), schemas.py
│   ├── src/talkwise_ml/            # preprocessing, content, collaborative, hybrid, evaluation modules
│   └── tests/                      # 49 automated unittest unit & service tests
│
├── data/
│   ├── ted_main.csv                # Raw Kaggle TED Talks metadata (2,550 rows)
│   ├── transcripts.csv             # Raw Kaggle TED transcripts
│   └── processed/                  # talks_clean.csv, interactions.csv, slug_mapping.json, dataset_stats.json
│
├── supabase/
│   └── migrations/                 # PostgreSQL schema, RLS policies, and auth triggers
│
├── scripts/                        # seed_talks.py, sync_missing_profiles.py, verify_ml_output.py
├── reports/                        # data_validation.md, evaluation_report.md, evaluation_results.json, figures/
├── testing/                        # Master test plan, 83-case QA suite, defect register, RTM, and evidence
├── notebooks/                      # Exploratory analysis & prototyping notebooks/scripts
└── models/                         # Early notebook intermediate pickle files
```

---

## 7. Installation and Local Setup

### Prerequisites

- **Python:** 3.11 – 3.13 (64-bit)
- **Node.js:** v20+ LTS (with `npm`)
- **Git**
- **Supabase Project:** A Supabase project with the SQL migrations in `supabase/migrations/` applied (`20261117000001_initial_schema.sql`, `20261117000002_rls_policies.sql`, `20261117000003_auth_triggers.sql`) and the `talks` table seeded (via `scripts/seed_talks.py` if setting up a fresh database).

### Step 1: Clone the Repository

```bash
git clone https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender.git
cd personalized-ted-talks-recommender
```

### Step 2: Set Up Python Virtual Environment & ML Dependencies

On Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r ml/requirements.txt
```

On macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r ml/requirements.txt
```

### Step 3: Install Backend and Frontend Dependencies

```bash
cd backend && npm install
cd ../frontend && npm install
cd ..
```

### Step 4: Configure Environment Variables

Use `backend/.env.example` and `frontend/.env.example` as templates. Never commit `.env` files or real credentials to Git.

Create `backend/.env`:

```ini
PORT=5000
NODE_ENV=development
FRONTEND_URL=http://localhost:5173

SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_ANON_KEY=your-supabase-publishable-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-supabase-service-role-key

ML_SERVICE_URL=http://127.0.0.1:8000
ML_INTERNAL_KEY=your-shared-internal-ml-secret-key
```

Create `frontend/.env`:

```ini
VITE_SUPABASE_URL=https://your-project-id.supabase.co
VITE_SUPABASE_ANON_KEY=your-supabase-publishable-anon-key
VITE_API_URL=http://localhost:5000/api
```

> **Note:** `ML_INTERNAL_KEY` in `backend/.env` must match the `ML_INTERNAL_KEY` environment variable used by the ML service (if customized). Keeping `SUPABASE_SERVICE_ROLE_KEY` exclusively in `backend/.env` ensures administrative queries and username-to-email login resolution stay strictly server-side.

---

## 8. Running the Application

Start all three services in separate terminals from the repository root:

### Terminal 1 — Start the ML Microservice (Port `8000`)

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "ml/src;."
uvicorn ml.service.main:app --host 127.0.0.1 --port 8000 --reload
```

macOS / Linux:

```bash
source .venv/bin/activate
PYTHONPATH=ml/src:. uvicorn ml.service.main:app --host 127.0.0.1 --port 8000 --reload
```

Verify ML health at `http://127.0.0.1:8000/health`.

### Terminal 2 — Start the Express Backend API (Port `5000`)

```bash
cd backend
npm run dev
```

Verify backend, database, and ML connectivity at `http://localhost:5000/api/health`.

### Terminal 3 — Start the React Frontend (Port `5173`)

```bash
cd frontend
npm run dev
```

Open **`http://localhost:5173`** in your browser.

---

## 9. Testing and Quality Assurance

TalkWise includes both a **49-test automated Python ML unit/service test suite** and an **83-case automated QA execution suite** covering live HTTP endpoints, database checks, and builds.

### Summary of Recorded Results

- **Comprehensive Automated QA Suite (`testing/run_comprehensive_qa.py`):** **83 / 83 formal test cases passed (100.0%)** across API endpoints (`18`), Backend & middleware (`10`), ML service & checks (`16`), Database & RLS (`8`), Inter-service integration (`6`), Security & rate-limiting checks (`7`), Performance latency benchmarks (`5`), Regression checks (`4`), Programmatic E2E journeys (`5`), and Acceptance checks (`4`).
- **Automated Python ML Unit & Integration Suite (`ml/tests/`):** **49 / 49 unit tests passed** (executed independently via `unittest` across `test_collaborative.py` [7], `test_hybrid.py` [11], `test_preprocessing.py` [16], and `test_service.py` [15]).
- **Static Type & Production Builds:** `npm --prefix backend run build` (`tsc`) and `npm --prefix frontend run build` (`tsc -b && vite build`) both completed with exit code `0`.

> **Testing Scope Note:** The `83/83` QA suite and `49/49` ML unit tests are automated/programmatic checks against live local services, build tooling, and database constraints. They should not be interpreted as exhaustive manual cross-browser UI testing of every user flow or a full formal penetration test.

### Running Tests Locally

```powershell
# 1. Run the 49 Python ML unit & service tests
.venv\Scripts\python.exe -m unittest discover ml/tests -v

# 2. Run the 5-seed offline ML benchmark evaluation
$env:PYTHONPATH = "ml/src;."
.venv\Scripts\python.exe ml/scripts/evaluate.py

# 3. Verify backend & frontend TypeScript compilation / builds
npm --prefix backend run build
npm --prefix frontend run build

# 4. Run the 83-case live QA harness (requires ML, Backend, and Frontend servers running)
.venv\Scripts\python.exe -u testing\run_comprehensive_qa.py
```

### Offline ML Evaluation Metrics (`reports/evaluation_report.md`)

Evaluated across **5 fixed random seeds (`42–46`)** using a 20% per-user favorite holdout on `N = 5,656` users ($\ge 5$ favorites) across all `2,550` catalog talks:

| Model Architecture | Precision@10 | Recall@10 | NDCG@10 | MAP@10 | Catalog Coverage@20 | Item Cold-Start Recall@10 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Random Baseline** | 0.0020 ± 0.0004 | 0.0047 ± 0.0018 | 0.0033 ± 0.0011 | 0.0015 ± 0.0007 | 99.9% | — |
| **Popularity Baseline** | 0.0354 ± 0.0018 | 0.1128 ± 0.0036 | 0.0884 ± 0.0050 | 0.0550 ± 0.0042 | 1.7% | 0.0000 |
| **Content-Based (TF-IDF)** | 0.0141 ± 0.0011 | 0.0542 ± 0.0056 | 0.0356 ± 0.0039 | 0.0191 ± 0.0028 | 37.2% | **0.0372** |
| **Collaborative Filtering** | 0.0473 ± 0.0025 | 0.1451 ± 0.0046 | 0.1121 ± 0.0062 | 0.0694 ± 0.0058 | 35.3% | 0.0000 |
| **Hybrid (TalkWise)** | **0.0483 ± 0.0029** | **0.1490 ± 0.0066** | **0.1156 ± 0.0077** | **0.0717 ± 0.0068** | **34.8%** | **0.0372** |

---

## 10. Deployment

TalkWise is deployed using free-tier cloud infrastructure across three platforms:

- **Frontend (Vercel):** Deployed at **[https://ted-talk-recommender.vercel.app/](https://ted-talk-recommender.vercel.app/)**. Configured via [vercel.json](vercel.json) to build `frontend/` into `frontend/dist`, handle SPA route fallbacks (`/(.*) -> /index.html`), and proxy `/api/:match*` requests to the Render backend.
- **Backend API & ML Microservice (Render):** Defined in [render.yaml](render.yaml) as two Docker web services:
  - `talkwise-backend` built from [Dockerfile.backend](Dockerfile.backend) (Node 22 Alpine).
  - `talkwise-ml` built from [Dockerfile.ml](Dockerfile.ml) (Python 3.11 Slim bundling `ml/artifacts/` and `data/processed/`).
- **Database & Auth (Supabase):** Hosted PostgreSQL 15 database (`talks`, `profiles`, `user_preferences`, `favorites`, `user_activity`) with RLS policies, triggers, and Supabase Authentication.

> **Verification Note:** During final submission verification on December 5, 2026, both the deployed Vercel frontend (`https://ted-talk-recommender.vercel.app/` -> HTTP `200 OK`) and the Render backend health endpoint (`https://talkwise-backend.onrender.com/api/health` -> HTTP `200 OK` with `database: "connected"` and `ml_service: "connected"`) responded healthy.

---

## 11. Project Documentation

Additional technical reports and QA documentation included in this repository:

- **ML & Data Validation Reports:**
  - [Benchmark Model Evaluation Report](reports/evaluation_report.md)
  - [Data Validation & Quality Report](reports/data_validation.md)
  - [Idiap Dataset Inspection](reports/idiap_dataset_inspection.md)
- **Quality Assurance & Testing Documentation:**
  - [Testing Suite Index](testing/README.md)
  - [Final Comprehensive QA Report](testing/FINAL_QA_REPORT.md)
  - [Master Test Plan](testing/TEST_PLAN.md)
  - [Test Cases Specification](testing/TEST_CASES.md) & [CSV Register](testing/test_cases.csv)
  - [Test Execution Report](testing/TEST_EXECUTION_REPORT.md) & [Execution Summary JSON](testing/summary/execution_summary.json)
  - [Defect & Risk Register](testing/DEFECT_REGISTER.md)
  - [Requirements Traceability Matrix](testing/REQUIREMENTS_TRACEABILITY_MATRIX.md)
  - [Test Environment Specification](testing/TEST_ENVIRONMENT.md)
  - [Test Inventory](testing/TEST_INVENTORY.md)
  - [Test Summary Report](testing/TEST_SUMMARY.md)

---

## 12. Future Improvements

Potential future enhancements (not currently implemented):

- **Dense Semantic Embeddings:** Augment or complement TF-IDF vectors with compact sentence-transformer embeddings for deeper conceptual similarity matching.
- **Distributed Rate Limiting Store:** Move `express-rate-limit` from in-memory storage to Redis/Upstash if scaling the Express backend across multiple instances.
- **Automated Frontend & Backend Unit Tests:** Add React Testing Library / Vitest component tests in `frontend/` and `node --test` route integration suites in `backend/`, integrated into GitHub Actions CI.
- **Dwell-Time & Watch-Depth Signals:** Incorporate richer interaction weights from `user_activity` directly into online hybrid scoring.

---

## 13. Author / Contributor

- **Shivam Yadav** — Project Contributor & Maintainer
- **Repository:** [https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender](https://github.com/springboardmentor620-ai/personalized-ted-talks-recommender)
- **Branch:** `student/shivam137421`

---

## 14. License

- **Application Source Code:** Released under the [MIT License](LICENSE).
- **Datasets & External Content:**
  - **Idiap TED Dataset (Zenodo):** [CC-BY-NC-ND 3.0](https://creativecommons.org/licenses/by-nc-nd/3.0/) (129,557 favorite records).
  - **Kaggle TED Talks Dataset:** [CC-BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (2,550 talk records and transcripts from 1972–2017).
  - **TED®:** All presentation videos, speaker rights, and trademarks belong to TED Conferences, LLC and their respective speakers. TalkWise is strictly non-commercial and links out to official `ted.com` pages rather than hosting video media.
